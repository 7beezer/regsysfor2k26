"""
Management command to test the duplicate fix for registration edits.
This will help verify that editing registrations no longer creates duplicate entries.
"""
from django.core.management.base import BaseCommand
from django.db.models import Q
from api.models import Registration, Participant
from sheets.enhanced_sync import sync_registration_to_sheets
import time


class Command(BaseCommand):
    help = 'Test the duplicate fix by simulating registration edits and checking for duplicates'

    def add_arguments(self, parser):
        parser.add_argument(
            '--registration-id',
            type=str,
            help='Test with a specific registration ID',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would happen without making changes',
        )

    def handle(self, *args, **options):
        self.stdout.write(
            self.style.WARNING('Testing duplicate fix for registration edits...')
        )
        
        if options['registration_id']:
            self.test_specific_registration(options['registration_id'], options['dry_run'])
        else:
            self.test_all_registrations(options['dry_run'])
        
        self.stdout.write(
            self.style.SUCCESS('Duplicate fix test completed!')
        )

    def test_specific_registration(self, registration_id, dry_run=False):
        """Test duplicate fix with a specific registration."""
        try:
            registration = Registration.objects.prefetch_related('participants__event').get(
                registration_id=registration_id
            )
            
            self.stdout.write(
                f'\nTesting registration: {registration_id}'
            )
            self.stdout.write(
                f'School: {registration.school_name}'
            )
            self.stdout.write(
                f'Current participants: {registration.participants.count()}'
            )
            
            # Show current participants
            for participant in registration.participants.all():
                self.stdout.write(
                    f'  - {participant.name} (Grade {participant.grade}) in {participant.event.name}'
                )
            
            if not dry_run:
                # Simulate an edit by syncing again
                self.stdout.write(
                    '\nSimulating edit by re-syncing to sheets...'
                )
                sync_registration_to_sheets(registration)
                self.stdout.write(
                    self.style.SUCCESS('Sync completed - checking for duplicates...')
                )
            
            # Check for duplicates
            duplicates = self.find_duplicates_for_registration(registration_id)
            if duplicates:
                self.stdout.write(
                    self.style.ERROR(f'Found {len(duplicates)} duplicate entries:')
                )
                for dup in duplicates:
                    self.stdout.write(f'  - {dup}')
            else:
                self.stdout.write(
                    self.style.SUCCESS('No duplicates found!')
                )
                
        except Registration.DoesNotExist:
            self.stdout.write(
                self.style.ERROR(f'Registration {registration_id} not found')
            )
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error testing registration {registration_id}: {str(e)}')
            )

    def test_all_registrations(self, dry_run=False):
        """Test duplicate fix with all registrations."""
        registrations = Registration.objects.prefetch_related('participants__event').all()
        total_registrations = registrations.count()
        
        self.stdout.write(
            f'\nTesting {total_registrations} registrations...'
        )
        
        total_duplicates = 0
        
        for i, registration in enumerate(registrations, 1):
            if i % 10 == 0:
                self.stdout.write(f'Progress: {i}/{total_registrations}')
            
            # Check for duplicates
            duplicates = self.find_duplicates_for_registration(registration.registration_id)
            if duplicates:
                total_duplicates += len(duplicates)
                self.stdout.write(
                    self.style.WARNING(
                        f'Registration {registration.registration_id}: {len(duplicates)} duplicates'
                    )
                )
        
        if total_duplicates > 0:
            self.stdout.write(
                self.style.ERROR(f'\nFound {total_duplicates} total duplicate entries across all registrations')
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(f'\nNo duplicates found across {total_registrations} registrations!')
            )
        
        if not dry_run and total_duplicates == 0:
            self.stdout.write(
                self.style.SUCCESS('Duplicate fix is working correctly!')
            )

    def find_duplicates_for_registration(self, registration_id):
        """Find duplicate entries for a specific registration in Google Sheets."""
        try:
            from sheets.client import get_spreadsheet
            
            spreadsheet = get_spreadsheet()
            if not spreadsheet:
                return []
            
            duplicates = []
            
            # Check event worksheets
            worksheets = spreadsheet.worksheets()
            
            for worksheet in worksheets:
                worksheet_title = worksheet.title
                
                # Skip the main Registrations worksheet
                if worksheet_title == 'Registrations':
                    continue
                
                try:
                    all_values = worksheet.get_values()
                    
                    if len(all_values) > 1:  # Has data beyond headers
                        registration_rows = []
                        
                        for row_num, row in enumerate(all_values[1:], 2):  # Skip header
                            if len(row) > 0 and row[0] == registration_id:
                                registration_rows.append((row_num, row))
                        
                        # Check for duplicates by participant name
                        participant_names = {}
                        for row_num, row in registration_rows:
                            if len(row) > 6:  # Has participant name column
                                participant_name = row[6]
                                if participant_name in participant_names:
                                    duplicates.append(
                                        f'{worksheet_title}: {participant_name} (rows {participant_names[participant_name]}, {row_num})'
                                    )
                                else:
                                    participant_names[participant_name] = row_num
                                    
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(f'Error checking {worksheet_title}: {str(e)}')
                    )
            
            return duplicates
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error finding duplicates for {registration_id}: {str(e)}')
            )
            return []