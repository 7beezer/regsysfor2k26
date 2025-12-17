"""
Management command to identify and clean up orphaned data in Google Sheets.
This finds registrations in sheets that no longer exist in the database and removes them.
"""
from django.core.management.base import BaseCommand
from django.db.models import Q
from api.models import Registration
from sheets.enhanced_sync import delete_registration_from_sheets
import re


class Command(BaseCommand):
    help = 'Identify and clean up orphaned data in Google Sheets for deleted registrations'

    def add_arguments(self, parser):
        parser.add_argument(
            '--verify-only',
            action='store_true',
            help='Only identify orphaned data without cleaning',
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Skip confirmation prompt (use with caution)',
        )
        parser.add_argument(
            '--registration-id',
            type=str,
            help='Check/cleanup a specific registration ID only',
        )

    def handle(self, *args, **options):
        if options['verify_only']:
            self.stdout.write(
                self.style.WARNING('VERIFY MODE - Identifying orphaned data only')
            )
            orphaned_count = self.identify_orphaned_data(options['registration_id'])
            if orphaned_count > 0:
                self.stdout.write(
                    self.style.WARNING(f'\nFound {orphaned_count} orphaned registration(s) in sheets')
                )
            else:
                self.stdout.write(
                    self.style.SUCCESS('\nNo orphaned data found in sheets')
                )
            return

        if not options['force']:
            orphaned_count = self.identify_orphaned_data(options['registration_id'])
            
            if orphaned_count > 0:
                self.stdout.write(
                    self.style.WARNING(
                        f'\nFound {orphaned_count} orphaned registration(s) in Google Sheets'
                    )
                )
                self.stdout.write(
                    'These registrations exist in sheets but not in the database.'
                )
                self.stdout.write(
                    'This could happen if registrations were deleted from the database'
                )
                self.stdout.write(
                    'but the sheet cleanup failed or was incomplete.'
                )
            else:
                self.stdout.write(
                    self.style.SUCCESS('\nNo orphaned data found - sheets are clean')
                )
                return
            
            response = input(f'\nClean up {orphaned_count} orphaned registration(s)? (yes/no): ')
            if response.lower() not in ['yes', 'y']:
                self.stdout.write(
                    self.style.ERROR('Operation cancelled by user')
                )
                return

        self.stdout.write(
            self.style.SUCCESS('Starting orphaned data cleanup...')
        )
        
        cleaned_count = self.cleanup_orphaned_data(options['registration_id'])
        
        if cleaned_count > 0:
            self.stdout.write(
                self.style.SUCCESS(
                    f'\n[SUCCESS] Cleaned up {cleaned_count} orphaned registration(s)'
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS('\nNo orphaned data found to clean up')
            )

    def identify_orphaned_data(self, specific_registration_id=None):
        """Identify registrations that exist in sheets but not in database."""
        try:
            # Get all existing registration IDs from database
            existing_registrations = set(
                Registration.objects.all().values_list('registration_id', flat=True)
            )
            
            # Import the spreadsheet client to get sheet data
            from sheets.client import get_spreadsheet
            
            spreadsheet = get_spreadsheet()
            if not spreadsheet:
                self.stdout.write(
                    self.style.ERROR('Google Sheets not configured')
                )
                return 0
            
            orphaned_count = 0
            
            # Check main Registrations worksheet
            try:
                main_worksheet = spreadsheet.worksheet('Registrations')
                all_values = main_worksheet.get_values()
                
                if len(all_values) > 1:  # Has data beyond headers
                    headers = all_values[0]
                    registration_id_col = None
                    
                    # Find Registration ID column
                    for i, header in enumerate(headers):
                        if header == 'Registration ID':
                            registration_id_col = i
                            break
                    
                    if registration_id_col is not None:
                        for row_num, row in enumerate(all_values[1:], 2):  # Skip header
                            if len(row) > registration_id_col:
                                registration_id = row[registration_id_col]
                                if registration_id and registration_id not in existing_registrations:
                                    self.stdout.write(
                                        f'Orphaned registration in main sheet: {registration_id} (row {row_num})'
                                    )
                                    orphaned_count += 1
                                    
                                    if specific_registration_id and registration_id == specific_registration_id:
                                        return 1  # Found the specific one
                                        
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'Error checking main sheet: {str(e)}')
                )
            
            # Check event worksheets
            try:
                worksheets = spreadsheet.worksheets()
                
                for worksheet in worksheets:
                    worksheet_title = worksheet.title
                    
                    # Skip the main Registrations worksheet
                    if worksheet_title == 'Registrations':
                        continue
                    
                    # This could be an event worksheet
                    try:
                        all_values = worksheet.get_values()
                        
                        if len(all_values) > 1:  # Has data beyond headers
                            headers = all_values[0]
                            registration_id_col = None
                            
                            # Find Registration ID column
                            for i, header in enumerate(headers):
                                if header == 'Registration ID':
                                    registration_id_col = i
                                    break
                            
                            if registration_id_col is not None:
                                for row_num, row in enumerate(all_values[1:], 2):  # Skip header
                                    if len(row) > registration_id_col:
                                        registration_id = row[registration_id_col]
                                        if registration_id and registration_id not in existing_registrations:
                                            self.stdout.write(
                                                f'Orphaned registration in {worksheet_title} sheet: {registration_id} (row {row_num})'
                                            )
                                            orphaned_count += 1
                                            
                                            if specific_registration_id and registration_id == specific_registration_id:
                                                return 1  # Found the specific one
                                                
                    except Exception as e:
                        self.stdout.write(
                            self.style.ERROR(f'Error checking {worksheet_title} sheet: {str(e)}')
                        )
                        
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'Error checking event sheets: {str(e)}')
                )
            
            return orphaned_count
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Failed to identify orphaned data: {str(e)}')
            )
            return 0

    def cleanup_orphaned_data(self, specific_registration_id=None):
        """Clean up orphaned data from Google Sheets."""
        try:
            # Get all existing registration IDs from database
            existing_registrations = set(
                Registration.objects.all().values_list('registration_id', flat=True)
            )
            
            # Import the spreadsheet client to get sheet data
            from sheets.client import get_spreadsheet
            
            spreadsheet = get_spreadsheet()
            if not spreadsheet:
                self.stdout.write(
                    self.style.ERROR('Google Sheets not configured')
                )
                return 0
            
            cleaned_count = 0
            registration_ids_to_cleanup = set()
            
            # First pass: identify all orphaned registration IDs
            # Check main Registrations worksheet
            try:
                main_worksheet = spreadsheet.worksheet('Registrations')
                all_values = main_worksheet.get_values()
                
                if len(all_values) > 1:  # Has data beyond headers
                    headers = all_values[0]
                    registration_id_col = None
                    
                    # Find Registration ID column
                    for i, header in enumerate(headers):
                        if header == 'Registration ID':
                            registration_id_col = i
                            break
                    
                    if registration_id_col is not None:
                        for row in all_values[1:]:  # Skip header
                            if len(row) > registration_id_col:
                                registration_id = row[registration_id_col]
                                if registration_id and registration_id not in existing_registrations:
                                    registration_ids_to_cleanup.add(registration_id)
                                    
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'Error checking main sheet: {str(e)}')
                )
            
            # Check event worksheets and collect orphaned IDs
            try:
                worksheets = spreadsheet.worksheets()
                
                for worksheet in worksheets:
                    worksheet_title = worksheet.title
                    
                    # Skip the main Registrations worksheet
                    if worksheet_title == 'Registrations':
                        continue
                    
                    try:
                        all_values = worksheet.get_values()
                        
                        if len(all_values) > 1:  # Has data beyond headers
                            headers = all_values[0]
                            registration_id_col = None
                            
                            # Find Registration ID column
                            for i, header in enumerate(headers):
                                if header == 'Registration ID':
                                    registration_id_col = i
                                    break
                            
                            if registration_id_col is not None:
                                for row in all_values[1:]:  # Skip header
                                    if len(row) > registration_id_col:
                                        registration_id = row[registration_id_col]
                                        if registration_id and registration_id not in existing_registrations:
                                            registration_ids_to_cleanup.add(registration_id)
                                            
                    except Exception as e:
                        self.stdout.write(
                            self.style.ERROR(f'Error checking {worksheet_title} sheet: {str(e)}')
                        )
                        
            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(f'Error checking event sheets: {str(e)}')
                )
            
            # Second pass: clean up each orphaned registration
            for registration_id in registration_ids_to_cleanup:
                if specific_registration_id and registration_id != specific_registration_id:
                    continue
                    
                try:
                    # Create a temporary registration object for cleanup
                    temp_registration = type('TempRegistration', (), {
                        'registration_id': registration_id,
                        'school_email': 'orphaned@cleanup.com',
                        'school_name': 'Orphaned Registration',
                    })()
                    
                    # Use the existing delete function
                    delete_registration_from_sheets(temp_registration)
                    
                    self.stdout.write(
                        self.style.SUCCESS(f'Cleaned up orphaned registration: {registration_id}')
                    )
                    cleaned_count += 1
                    
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(f'Failed to cleanup {registration_id}: {str(e)}')
                    )
            
            return cleaned_count
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Failed to cleanup orphaned data: {str(e)}')
            )
            return 0