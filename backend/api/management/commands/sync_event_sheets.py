"""
Management command to sync registrations to event-specific worksheets.
This command helps populate the new event worksheets with existing registration data.
"""
from django.core.management.base import BaseCommand
from sheets.enhanced_sync import sync_all_registrations_to_event_sheets


class Command(BaseCommand):
    help = 'Sync all existing registrations to event-specific worksheets'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be synced without actually doing it',
        )

    def handle(self, *args, **options):
        if options['dry_run']:
            self.stdout.write(
                self.style.WARNING('DRY RUN MODE - No actual changes will be made')
            )
            self.stdout.write(
                'This would sync all existing registrations to their respective event worksheets.'
            )
            self.stdout.write(
                'Event worksheets will be created for each unique event name found in registrations.'
            )
            return
        
        self.stdout.write(
            self.style.SUCCESS('Starting sync of all registrations to event worksheets...')
        )
        
        try:
            sync_all_registrations_to_event_sheets()
            
            self.stdout.write(
                self.style.SUCCESS(
                    '\n[SUCCESS] Successfully synced all registrations to event worksheets!'
                )
            )
            self.stdout.write(
                '\nEvent worksheets are now available in your Google Spreadsheet:'
            )
            self.stdout.write(
                '- Each event has its own worksheet named after the event'
            )
            self.stdout.write(
                '- Each row contains participant details with grade information'
            )
            self.stdout.write(
                '- The main "Registrations" worksheet is maintained for backward compatibility'
            )
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'[ERROR] Error during sync: {str(e)}')
            )
            raise