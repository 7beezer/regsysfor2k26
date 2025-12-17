"""
Management command to remove events not in the official CODE2K26 event list.
"""
from django.core.management.base import BaseCommand
from api.models import Event


class Command(BaseCommand):
    help = 'Remove events that are not in the official CODE2K26 event list'

    def handle(self, *args, **options):
        # Official event list (from the provided image)
        official_events = {
            'encredx',
            'code++',
            'robowars',
            'robosoccer',
            'filmmaking',
            'quiz',
            'gaming',
            'groupdiscussion',
            'ideathon',
            'admad',
            'surprise',
            'webdev',
            'scratch',
            'tuxpaint',
            'aiinfashion',
            'eclipse',
            'photography',
        }

        # Get all events
        all_events = Event.objects.all()
        
        # Find events to delete
        events_to_delete = []
        for event in all_events:
            if event.code.lower() not in official_events:
                events_to_delete.append(event)
        
        if not events_to_delete:
            self.stdout.write(
                self.style.SUCCESS('✓ All existing events are in the official list. No deletions needed.')
            )
            return
        
        # Display events to be deleted
        self.stdout.write(
            self.style.WARNING(f'\nFound {len(events_to_delete)} event(s) to delete:\n')
        )
        for event in events_to_delete:
            self.stdout.write(f'  - {event.name} ({event.code})')
        
        # Confirm deletion
        confirm = input('\nAre you sure you want to delete these events? Type "yes" to confirm: ')
        
        if confirm.lower() != 'yes':
            self.stdout.write(self.style.WARNING('✗ Deletion cancelled.'))
            return
        
        # Delete events
        count = len(events_to_delete)
        for event in events_to_delete:
            event.delete()
        
        self.stdout.write(
            self.style.SUCCESS(f'\n✓ Successfully deleted {count} event(s).')
        )
