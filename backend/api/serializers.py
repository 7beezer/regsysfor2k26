"""
Serializers for CODE2K26 Registration System.
"""
from rest_framework import serializers
from .models import Event, Registration, Participant


class EventSerializer(serializers.ModelSerializer):
    """Serializer for Event model."""
    class Meta:
        model = Event
        fields = ['id', 'name', 'code', 'max_participants', 'grade_min', 'grade_max', 'is_active']


class ParticipantSerializer(serializers.ModelSerializer):
    """Serializer for Participant model."""
    event_name = serializers.CharField(source='event.name', read_only=True)
    event_code = serializers.CharField(source='event.code', read_only=True)

    class Meta:
        model = Participant
        fields = ['id', 'event', 'event_name', 'event_code', 'name', 'grade', 'order']


class ParticipantCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating participants."""
    class Meta:
        model = Participant
        fields = ['event', 'name', 'grade']
        # Note: 'order' is not included - it's set automatically in create()
    
    def validate(self, attrs):
        """Validate grade is within event's range."""
        event = attrs.get('event')
        grade = attrs.get('grade')
        
        if event and grade:
            if grade < event.grade_min or grade > event.grade_max:
                raise serializers.ValidationError(
                    f"Grade {grade} is not valid for event {event.name}. "
                    f"Valid grades are {event.grade_min}-{event.grade_max}."
                )
        
        return attrs


class RegistrationSerializer(serializers.ModelSerializer):
    """Serializer for Registration model with participants."""
    participants = ParticipantSerializer(many=True, read_only=True)
    event_count = serializers.SerializerMethodField()

    class Meta:
        model = Registration
        fields = [
            'id', 'registration_id', 'school_code', 'school_name',
            'school_email', 'teacher_name', 'teacher_mobile',
            'participants', 'event_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['registration_id', 'school_code', 'created_at', 'updated_at']

    def get_event_count(self, obj):
        return obj.participants.values('event').distinct().count()


class RegistrationCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating registrations with participants."""
    participants = ParticipantCreateSerializer(many=True, required=False)

    class Meta:
        model = Registration
        fields = [
            'school_name', 'school_email', 'teacher_name',
            'teacher_mobile', 'participants'
        ]

    def validate(self, data):
        """Validate participants against event limits."""
        participants_data = data.get('participants', [])
        
        if not participants_data:
            raise serializers.ValidationError("At least one participant is required.")
        
        # Group participants by event
        # Note: nested serializer validation runs first, so participant['event'] is an Event instance
        event_participant_counts = {}
        for participant in participants_data:
            event = participant.get('event')
            if event is None:
                continue
            # Get the ID from the Event instance
            event_id = event.id if hasattr(event, 'id') else event
            event_participant_counts[event_id] = event_participant_counts.get(event_id, 0) + 1
        
        # Check limits
        for event_id, count in event_participant_counts.items():
            try:
                event = Event.objects.get(id=event_id, is_active=True)
                if count > event.max_participants:
                    raise serializers.ValidationError(
                        f"Event {event.name} allows maximum {event.max_participants} participant(s) per school, "
                        f"but {count} provided."
                    )
            except Event.DoesNotExist:
                raise serializers.ValidationError(f"Event with id {event_id} does not exist or is not active.")
        
        return data

    def create(self, validated_data):
        """Create registration with participants."""
        participants_data = validated_data.pop('participants', [])
        registration = Registration.objects.create(**validated_data)
        
        for idx, participant_data in enumerate(participants_data, start=1):
            # Remove 'order' if it exists (we set it ourselves)
            participant_data_clean = {k: v for k, v in participant_data.items() if k != 'order'}
            Participant.objects.create(
                registration=registration,
                order=idx,
                **participant_data_clean
            )
        
        return registration


class RegistrationUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating registrations."""
    participants = ParticipantCreateSerializer(many=True, required=False)

    class Meta:
        model = Registration
        fields = [
            'school_name', 'school_email', 'teacher_name',
            'teacher_mobile', 'participants'
        ]

    def validate(self, data):
        """Validate participants against event limits."""
        participants_data = data.get('participants')
        if participants_data is None:
            return data
        
        if not participants_data:
            raise serializers.ValidationError("At least one participant is required.")
        
        # Group participants by event
        # Note: nested serializer validation runs first, so participant['event'] is an Event instance
        event_participant_counts = {}
        for participant in participants_data:
            event = participant.get('event')
            if event is None:
                continue
            # Get the ID from the Event instance
            event_id = event.id if hasattr(event, 'id') else event
            event_participant_counts[event_id] = event_participant_counts.get(event_id, 0) + 1
        
        # Check limits
        for event_id, count in event_participant_counts.items():
            try:
                event = Event.objects.get(id=event_id, is_active=True)
                if count > event.max_participants:
                    raise serializers.ValidationError(
                        f"Event {event.name} allows maximum {event.max_participants} participant(s) per school, "
                        f"but {count} provided."
                    )
            except Event.DoesNotExist:
                raise serializers.ValidationError(f"Event with id {event_id} does not exist or is not active.")
        
        return data

    def update(self, instance, validated_data):
        """Update registration and participants."""
        participants_data = validated_data.pop('participants', None)
        
        # Update registration fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        # Update participants if provided
        if participants_data is not None:
            # Delete existing participants
            instance.participants.all().delete()
            
            # Create new participants
            for idx, participant_data in enumerate(participants_data, start=1):
                Participant.objects.create(
                    registration=instance,
                    order=idx,
                    **participant_data
                )
        
        return instance

