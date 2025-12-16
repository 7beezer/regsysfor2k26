"""
Management command to create sample events for CODE2K26.
"""
from django.core.management.base import BaseCommand
from api.models import Event


class Command(BaseCommand):
    help = 'Create sample events for CODE2K26'

    def handle(self, *args, **options):
        events_data = [
            {'name': 'Digital Imaging', 'code': 'DIGIMG', 'max_participants': 1},
            {'name': 'Photography', 'code': 'PHOTO', 'max_participants': 1},
            {'name': 'Ideathon', 'code': 'IDEATHON', 'max_participants': 1},
            {'name': 'Group Discussion', 'code': 'GD', 'max_participants': 1},
            {'name': 'Surprise', 'code': 'SURPRISE', 'max_participants': 1},
            {'name': 'Web D', 'code': 'WEB', 'max_participants': 1},
            {'name': 'Pycode', 'code': 'PYCODE', 'max_participants': 2},
            {'name': 'Robowars', 'code': 'ROBOWARS', 'max_participants': 1},
            {'name': 'Tux Paint', 'code': 'TUXPAINT', 'max_participants': 1},
            {'name': 'Quiz', 'code': 'QUIZ', 'max_participants': 1},
            {'name': 'Gaming', 'code': 'GAMING', 'max_participants': 1},
            {'name': 'Frame Fusion', 'code': 'FRAMEFUSION', 'max_participants': 1},
        ]

        created_count = 0
        updated_count = 0

        for event_data in events_data:
            event, created = Event.objects.update_or_create(
                code=event_data['code'],
                defaults={
                    'name': event_data['name'],
                    'max_participants': event_data['max_participants'],
                    'is_active': True,
                }
            )
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Created event: {event.name}')
                )
            else:
                updated_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Updated event: {event.name}')
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'\nCompleted! Created: {created_count}, Updated: {updated_count}'
            )
        )


