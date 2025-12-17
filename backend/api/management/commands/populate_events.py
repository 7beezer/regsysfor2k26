"""
Management command to populate events with proper names and grade ranges.
Based on CODE2K26 event specifications.
"""
from django.core.management.base import BaseCommand
from api.models import Event


class Command(BaseCommand):
    help = 'Populate events with proper names and grade ranges'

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

        created_count = 0
        updated_count = 0

        for event_data in events_data:
            event, created = Event.objects.update_or_create(
                code=event_data['code'],
                defaults={
                    'name': event_data['name'],
                    'grade_min': event_data['grade_min'],
                    'grade_max': event_data['grade_max'],
                    'max_participants': event_data['max_participants'],
                    'is_active': True,
                }
            )
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'✓ Created: {event.name} ({event.code})')
                )
            else:
                updated_count += 1
                self.stdout.write(
                    self.style.WARNING(f'✓ Updated: {event.name} ({event.code})')
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'\nSummary: {created_count} events created, {updated_count} events updated'
            )
        )
