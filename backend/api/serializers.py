"""
Serializers for CODE2K26 Registration System (JWT-based auth).
"""
from django.contrib.auth.models import User
from django.db import transaction
from rest_framework import serializers
from .models import Event, Registration, Participant


class EventSerializer(serializers.ModelSerializer):
    """Serializer for Event model."""
    class Meta:
        model = Event
        fields = ['id', 'name', 'code', 'max_participants', 'grade_min', 'grade_max', 'is_active']


class ParticipantSerializer(serializers.ModelSerializer):
    """Read serializer for Participant model."""
    event_name = serializers.CharField(source='event.name', read_only=True)
    event_code = serializers.CharField(source='event.code', read_only=True)

    class Meta:
        model = Participant
        fields = ['id', 'event', 'event_name', 'event_code', 'name', 'grade', 'order']


class ParticipantCreateSerializer(serializers.ModelSerializer):
    """Write serializer for creating participants."""
    class Meta:
        model = Participant
        fields = ['event', 'name', 'grade']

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


class SignUpSerializer(serializers.Serializer):
    """Serializer for school registration (signup)."""
    email = serializers.EmailField()
    password = serializers.CharField(min_length=8, write_only=True)
    school_name = serializers.CharField(max_length=200)
    teacher_name = serializers.CharField(max_length=100)
    teacher_mobile = serializers.CharField(max_length=15)

    def validate_email(self, value):
        """Ensure email is unique."""
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("A school with this email is already registered.")
        return value

    @transaction.atomic
    def create(self, validated_data):
        """Create a Django User and linked Registration atomically."""
        email = validated_data['email']
        password = validated_data['password']

        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
        )

        registration = Registration.objects.create(
            user=user,
            school_name=validated_data['school_name'],
            school_email=email,
            teacher_name=validated_data['teacher_name'],
            teacher_mobile=validated_data['teacher_mobile'],
        )

        return registration


class RegistrationSerializer(serializers.ModelSerializer):
    """Read serializer for Registration model with nested participants."""
    participants = ParticipantSerializer(many=True, read_only=True)
    event_count = serializers.SerializerMethodField()

    class Meta:
        model = Registration
        fields = [
            'id', 'school_code', 'school_name',
            'school_email', 'teacher_name', 'teacher_mobile',
            'participants', 'event_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['school_code', 'created_at', 'updated_at']

    def get_event_count(self, obj):
        return obj.participants.values('event').distinct().count()


class RegistrationUpdateSerializer(serializers.ModelSerializer):
    """Write serializer for updating registration with participants."""
    participants = ParticipantCreateSerializer(many=True, required=False)

    class Meta:
        model = Registration
        fields = [
            'school_name', 'teacher_name', 'teacher_mobile', 'participants'
        ]

    def validate(self, data):
        """Validate participants against event limits."""
        participants_data = data.get('participants')
        if participants_data is None:
            return data

        # Group participants by event
        event_participant_counts = {}
        for participant in participants_data:
            event = participant.get('event')
            if event is None:
                continue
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
        """Update registration and replace all participants."""
        participants_data = validated_data.pop('participants', None)

        # Update registration fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        # Replace participants if provided
        if participants_data is not None:
            # Delete all existing participants
            instance.participants.all().delete()

            # Create new participants with order set by index
            for idx, participant_data in enumerate(participants_data, start=1):
                Participant.objects.create(
                    registration=instance,
                    order=idx,
                    **participant_data
                )

        return instance
