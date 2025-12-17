"""
Management command to clean all data from Google Sheets while preserving structure.
This command removes all registration and participant data but keeps worksheet headers and structure.
"""
from django.core.management.base import BaseCommand
from sheets.enhanced_sync import clean_google_sheet, verify_sheet_structure


class Command(BaseCommand):
    help = 'Clean all data from Google Sheets while preserving worksheet structure and headers'

    def add_arguments(self, parser):
        parser.add_argument(
            '--verify-only',
            action='store_true',
            help='Only verify worksheet structure without cleaning data',
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Skip confirmation prompt (use with caution)',
        )

    def handle(self, *args, **options):
        if options['verify_only']:
            self.stdout.write(
                self.style.WARNING('VERIFY MODE - Checking worksheet structure only')
            )
            if verify_sheet_structure():
                self.stdout.write(
                    self.style.SUCCESS('[OK] Worksheet structure verification passed')
                )
            else:
                self.stdout.write(
                    self.style.ERROR('[FAIL] Worksheet structure verification failed')
                )
            return

        if not options['force']:
            self.stdout.write(
                self.style.WARNING(
                    '\n!!! WARNING: This will delete ALL data from Google Sheets !!!\n'
                    'This action cannot be undone!\n'
                    'Worksheet structure and headers will be preserved.'
                )
            )
            
            response = input('\nAre you sure you want to continue? (yes/no): ')
            if response.lower() not in ['yes', 'y']:
                self.stdout.write(
                    self.style.ERROR('Operation cancelled by user')
                )
                return

        self.stdout.write(
            self.style.SUCCESS('Starting Google Sheet cleanup...')
        )
        
        try:
            success = clean_google_sheet()
            
            if success:
                self.stdout.write(
                    self.style.SUCCESS(
                        '\n[SUCCESS] Google Sheet cleanup completed!'
                    )
                )
                self.stdout.write(
                    '\nCleanup Summary:'
                )
                self.stdout.write(
                    '- All data rows removed from worksheets'
                )
                self.stdout.write(
                    '- Worksheet structure and headers preserved'
                )
                self.stdout.write(
                    '- Ready for fresh data sync'
                )
                
                # Verify structure after cleanup
                self.stdout.write(
                    '\nVerifying worksheet structure...'
                )
                if verify_sheet_structure():
                    self.stdout.write(
                        self.style.SUCCESS('[OK] Worksheet structure verified after cleanup')
                    )
                else:
                    self.stdout.write(
                        self.style.ERROR('[FAIL] Worksheet structure verification failed')
                    )
            else:
                self.stdout.write(
                    self.style.ERROR('[ERROR] Google Sheet cleanup failed')
                )
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'[ERROR] Unexpected error during cleanup: {str(e)}')
            )
            raise