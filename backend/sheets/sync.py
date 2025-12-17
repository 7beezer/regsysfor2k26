"""
Enhanced Google Sheets sync with separate worksheets for each event.
Maintains backward compatibility with the existing Registrations worksheet
while adding event-specific worksheets with participant details.

This module now uses the enhanced sync functionality by default.
"""
# Import all enhanced sync functions to maintain backward compatibility
from .enhanced_sync import (
    sync_registration_to_sheets as enhanced_sync_registration_to_sheets,
    delete_registration_from_sheets as enhanced_delete_registration_from_sheets,
    sync_all_registrations_to_event_sheets,
    sync_registration_to_main_sheet,
    sync_registration_to_event_sheets
)
import logging

logger = logging.getLogger(__name__)

# Maintain backward compatibility by providing the same function names
# but using the enhanced functionality underneath
sync_registration_to_sheets = enhanced_sync_registration_to_sheets
delete_registration_from_sheets = enhanced_delete_registration_from_sheets
