"""
Management command to reset event IDs to sequential 1-17.
"""
from django.core.management.base import BaseCommand
from api.models import Event
from django.db import connection


class Command(BaseCommand):
    help = 'Reset event IDs to sequential 1-17'

    def handle(self, *args, **options):
        # Define events with their specifications
        events_data = [
            {
                'name': 'Encredx',
                'code': 'encredx',
                'grade_min': 1,
                'grade_max': 12,
                'max_participants': 1,
            },
            {
                'name': 'CODE++',
                'code': 'code++',
                'grade_min': 6,
                'grade_max': 12,
                'max_participants': 2,
            },
            {
                'name': 'RoboWars',
                'code': 'robowars',
                'grade_min': 6,
                'grade_max': 12,
                'max_participants': 2,
            },
            {
                'name': 'RoboSoccer',
                'code': 'robosoccer',
                'grade_min': 6,
                'grade_max': 12,
                'max_participants': 3,
            },
            {
                'name': 'Filmmaking',
                'code': 'filmmaking',
                'grade_min': 6,
                'grade_max': 12,
                'max_participants': 4,
            },
            {
                'name': 'Quiz',
                'code': 'quiz',
                'grade_min': 6,
                'grade_max': 12,
                'max_participants': 2,
            },
            {
                'name': 'Gaming',
                'code': 'gaming',
                'grade_min': 6,
                'grade_max': 12,
                'max_participants': 2,
            },
            {
                'name': 'Group Discussion',
                'code': 'groupdiscussion',
                'grade_min': 6,
                'grade_max': 12,
                'max_participants': 1,
            },
            {
                'name': 'Ideathon',
                'code': 'ideathon',
                'grade_min': 6,
                'grade_max': 12,
                'max_participants': 2,
            },
            {
                'name': 'Admad',
                'code': 'admad',
                'grade_min': 6,
                'grade_max': 12,
                'max_participants': 1,
            },
            {
                'name': 'Surprise',
                'code': 'surprise',
                'grade_min': 9,
                'grade_max': 12,
                'max_participants': 2,
            },
            {
                'name': 'Web Development',
                'code': 'webdev',
                'grade_min': 9,
                'grade_max': 12,
                'max_participants': 2,
            },
            {
                'name': 'Scratch',
                'code': 'scratch',
                'grade_min': 2,
                'grade_max': 5,
                'max_participants': 1,
            },
            {
                'name': 'Tux Paint',
                'code': 'tuxpaint',
                'grade_min': 1,
                'grade_max': 5,
                'max_participants': 1,
            },
            {
                'name': 'AI in Fashion',
                'code': 'aiinfashion',
                'grade_min': 1,
                'grade_max': 5,
                'max_participants': 1,
            },
            {
                'name': 'Eclipse',
                'code': 'eclipse',
                'grade_min': 6,
                'grade_max': 12,
                'max_participants': 1,
            },
            {
                'name': 'Photography',
                'code': 'photography',
                'grade_min': 6,
                'grade_max': 12,
                'max_participants': 1,
            },
        ]

        # Confirm action
        confirm = input('This will delete all events and recreate them with IDs 1-17. Type "yes" to confirm: ')
        if confirm.lower() != 'yes':
            self.stdout.write(self.style.WARNING('✗ Operation cancelled.'))
            return

        # Delete all events
        Event.objects.all().delete()
        self.stdout.write(self.style.SUCCESS('✓ Deleted all events'))

        # Reset the auto-increment sequence
        with connection.cursor() as cursor:
            cursor.execute('DELETE FROM sqlite_sequence WHERE name="api_event"')
        self.stdout.write(self.style.SUCCESS('✓ Reset ID sequence'))

        # Recreate events
        for idx, event_data in enumerate(events_data, start=1):
            Event.objects.create(
                id=idx,
                name=event_data['name'],
                code=event_data['code'],
                grade_min=event_data['grade_min'],
                grade_max=event_data['grade_max'],
                max_participants=event_data['max_participants'],
                is_active=True,
            )

        self.stdout.write(
            self.style.SUCCESS(f'\n✓ Successfully created 17 events with IDs 1-17')
        )
