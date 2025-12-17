# CODE2K26 Registration System - Admin Guide

## Table of Contents
1. [Management Commands](#management-commands)
2. [Data Formats](#data-formats)
3. [Admin Interface](#admin-interface)
4. [Common Tasks](#common-tasks)
5. [Troubleshooting](#troubleshooting)
6. [Database Backups](#database-backups)

---

## Management Commands

All management commands are located in `backend/api/management/commands/` and are run from the backend directory:

```bash
cd backend
python manage.py <command_name>
```

### 1. populate_events

**Purpose:** Create all 17 official CODE2K26 events with correct grade ranges and max participants.

**When to use:**
- Initial database setup
- After database reset/cleanup
- To restore official events

**Usage:**
```bash
python manage.py populate_events
```

**Output Example:**
```
✓ Successfully created 17 events
Events created:
  1. Encredx (Grade 1-12) - 1 participant
  2. CODE++ (Grade 1-12) - 2 participants
  ...
  17. Photography (Grade 1-12) - 1 participant
```

**What it does:**
- Creates 17 official events with their correct names
- Sets appropriate grade ranges (min-max)
- Sets max participant limits per event
- All events created as `is_active=True`

**Notes:**
- Safe to run multiple times (checks if events exist)
- Does NOT delete existing registrations
- Grade ranges must match the official event specifications

---

### 2. cleanup_events

**Purpose:** Remove test/unofficial events from the database, keeping only the 17 official events.

**When to use:**
- After development/testing with fake events
- Before production deployment
- When database has duplicate or test events

**Usage:**
```bash
python manage.py cleanup_events
```

**Confirmation:**
```
Events to be DELETED:
  - TestEvent1 (testevent1)
  - TestEvent2 (testevent2)

Type "yes" to confirm deletion: yes
✓ Deleted 2 test events
```

**What it does:**
- Lists all events NOT in the official 17
- Asks for confirmation before deletion
- Deletes non-official events
- Preserves all registrations for official events
- Related participants are deleted via CASCADE

**⚠️ WARNING:**
- This WILL delete registrations for test events
- Type "yes" to confirm - typos won't execute
- No undo available after deletion

---

### 3. reset_event_ids

**Purpose:** Reset database event IDs to be sequential (1-17) and recreate all 17 official events.

**When to use:**
- After many deletions left gaps in IDs
- To clean up database for production
- When IDs are no longer sequential

**Usage:**
```bash
python manage.py reset_event_ids
```

**Confirmation:**
```
This will delete all events and recreate them with IDs 1-17. Type "yes" to confirm: yes
✓ Deleted all events
✓ Reset ID sequence
✓ Successfully created 17 events with IDs 1-17
```

**What it does:**
- Deletes ALL events (including registrations)
- Resets SQLite auto-increment counter
- Recreates the 17 official events with IDs 1-17
- Sets all events as `is_active=True`

**⚠️ WARNING:**
- This DELETES ALL REGISTRATIONS
- Only use when resetting the entire database
- Cannot be undone
- Requires "yes" confirmation

---

## Data Formats

### Event Data Structure

Events are stored in the database with the following fields:

```python
{
    "id": 1,                          # Auto-incrementing primary key (1-17)
    "name": "Encredx",                # Event name
    "code": "encredx",                # URL-safe identifier
    "max_participants": 1,            # Maximum participants allowed (varies per event)
    "grade_min": 1,                   # Minimum grade requirement
    "grade_max": 12,                  # Maximum grade requirement
    "is_active": true                 # Active status
}
```

**Important constraints:**
- `name`: Must be unique
- `code`: Must be unique, lowercase letters/numbers/underscores only
- `grade_min` and `grade_max`: Must be between 1-12
- `grade_min <= grade_max` always

---

### Participant Data Structure

Participants are stored as part of a registration with the following structure:

```python
{
    "id": 1,
    "registration_id": 5,             # FK to Registration
    "event_id": 3,                    # FK to Event
    "name": "John Doe",               # Participant name
    "grade": 8,                       # Grade (1-12)
    "order": 1                        # Order within event (1-based)
}
```

**Important constraints:**
- `name`: 1-100 characters
- `grade`: Must be integer between 1-12
- `grade`: Must be within `event.grade_min` and `event.grade_max`
- `order`: Unique per (registration, event) combination

---

### Registration Data Structure

```python
{
    "id": 1,
    "school_name": "Delhi Public School",
    "school_email": "contact@dps.edu.in",
    "school_contact": "+91-9999999999",
    "school_code": "DPS001",
    "created_at": "2025-12-17T10:30:00Z",
    "updated_at": "2025-12-17T10:30:00Z",
    "participants": [
        {
            "event": 3,
            "name": "John Doe",
            "grade": 8
        },
        {
            "event": 5,
            "name": "Jane Smith",
            "grade": 9
        }
    ]
}
```

---

### Grade Validation Rules

**When a participant is registered:**

1. Grade must be a whole number between 1-12
2. Grade must fall within the event's grade range:
   ```
   event.grade_min <= participant.grade <= event.grade_max
   ```
3. All participants in the same registration can have different grades

**Example:**
- Event "Encredx" accepts grades 1-12 ✓
- Event "Scratch" accepts grades 3-8
- Registering a grade 2 student for Scratch ✗ (Below minimum)
- Registering a grade 9 student for Scratch ✗ (Above maximum)

---

## Admin Interface

Access the admin panel at: `http://localhost:8000/admin/`

### Event Management

**View Events:**
1. Navigate to "Events" in the admin dashboard
2. See all 17 official events with:
   - ID
   - Name
   - Code
   - Grade Range (min-max)
   - Max Participants
   - Active Status

**Add/Edit Event:**
1. Click on event name to edit
2. Fields available:
   - Name
   - Code
   - Grade Min/Max
   - Max Participants
   - Is Active (checkbox)

**⚠️ Do NOT:**
- Change event codes (breaks existing links)
- Change grade ranges (breaks validation)
- Delete events manually (use cleanup_events command)

---

### Registration Management

**View All Registrations:**
1. Navigate to "Registrations" in admin
2. See all registrations with:
   - School Name
   - School Email
   - School Code
   - Created/Updated dates
   - Number of participants

**View Registration Details:**
1. Click on school name to view full registration
2. See all participants with their events and grades
3. View contact information

**Edit Registration:**
1. Click on registration to open
2. Edit school details:
   - School Name
   - School Email
   - School Contact
   - School Code
3. Edit participants in the "Participants" section:
   - Add new participants
   - Edit names and grades
   - Delete participants
   - Change event assignments
4. Click "Save"

**Add Participant to Registration:**
1. Open registration
2. Scroll to "Participants" inline section
3. Click "Add another Participant"
4. Select Event
5. Enter Name
6. Enter Grade (will validate against event's grade range)
7. Save

---

### Participant Inline Management

When editing a registration, participants are shown in a table:

| Event | Name | Grade | Order |
|-------|------|-------|-------|
| Encredx | John Doe | 8 | 1 |
| CODE++ | Jane Smith | 9 | 1 |

**Actions:**
- Click name/grade to edit
- Delete row to remove participant
- Click "+" to add new participant

**Validation:**
- Saving invalid grade (outside event range) shows error
- Must enter both name and grade
- Event assignment is required

---

## Common Tasks

### Task 1: Register a New School

**Via Admin Panel:**
1. Navigate to Registrations
2. Click "Add Registration"
3. Enter school details
4. Click "Save and continue editing"
5. Add participants:
   - Click "Add another Participant"
   - Select event
   - Enter name
   - Enter grade (must be within event's grade range)
   - Save
6. Repeat for additional participants

**Via API:**
```bash
POST /api/register/
Content-Type: application/json

{
    "school_name": "Delhi Public School",
    "school_email": "contact@dps.edu.in",
    "school_contact": "+91-9999999999",
    "school_code": "DPS001",
    "participants": [
        {
            "event": 1,
            "name": "John Doe",
            "grade": 8
        },
        {
            "event": 3,
            "name": "Jane Smith",
            "grade": 9
        }
    ]
}
```

---

### Task 2: Edit an Existing Registration

**Method 1 - Admin Panel:**
1. Navigate to Registrations
2. Click on school name
3. Edit school details or participants
4. Click "Save"

**Method 2 - Frontend Admin:**
1. Go to admin dashboard → Registrations
2. Click "Edit" button on registration
3. Modify school/participant details
4. Submit form

---

### Task 3: View Registrations by Event

**Via Admin:**
1. Navigate to Events
2. Click on event name
3. See "Recent Registrations" section showing schools registered for this event
4. Click on registration to view details

---

### Task 4: Generate Registration PDF

**Current Status:** PDFs are generated automatically when registrations are created.

**Manually generate:**
- Use `/api/registrations/{id}/pdf/` endpoint
- PDF will show all registered events with participant names and grades

---

### Task 5: View Event Statistics

**Via Admin Dashboard:**
1. Events section shows:
   - Total events: 17
   - Active events: All (17)
   - Total registrations per event

**Via Frontend Admin:**
- Dashboard shows registration count per event

---

## Troubleshooting

### Problem: "Grade X is not within event's grade range"

**Cause:** Participant grade is outside event's grade_min to grade_max range

**Solution:**
- Check event's grade requirements
- Edit participant's grade to fall within range
- Or register for different event that allows the grade

**Example:**
- Event: Scratch (grades 3-8)
- Trying to register: Grade 2 student
- Solution: Register for event allowing grade 2, OR
- Adjust participant to grade 3+

---

### Problem: Cannot delete test event

**Cause:** Has dependent registrations/participants

**Solution:**
1. Delete registrations for that event first, OR
2. Use `cleanup_events` command (handles cascades automatically)

---

### Problem: Duplicate events in database

**Cause:** Multiple runs of `populate_events` without cleanup

**Solution:**
1. Run `cleanup_events` to remove test events
2. Run `reset_event_ids` for complete reset
3. Or manually delete duplicates via admin panel

---

### Problem: Event IDs not sequential (e.g., 1, 2, 5, 10...)

**Cause:** Many event deletions left gaps

**Solution:**
```bash
python manage.py reset_event_ids
```
This will reset all IDs to 1-17 sequentially.

---

### Problem: Registrations lost after running management command

**Cause:** Ran `reset_event_ids` which deletes all events and registrations

**Solution:**
- Check database backup (if available)
- If no backup, registrations are permanently deleted
- Always backup before running destructive commands

---

## Database Backups

### Backup the Database

**Location:** `backend/db.sqlite3`

**Before making changes:**
```bash
# Copy database file
copy backend\db.sqlite3 backend\db.sqlite3.backup

# Or use version control
git add backend/db.sqlite3
git commit -m "Backup before management command"
```

**Full backup with migrations:**
```bash
# Backup database
copy backend\db.sqlite3 backend\db_backup_$(date +%Y%m%d_%H%M%S).sqlite3

# Or script backup
cd backend
python manage.py dumpdata > backup_$(date +%Y%m%d_%H%M%S).json
```

---

### Restore from Backup

**Method 1 - File Copy:**
```bash
copy backend\db.sqlite3.backup backend\db.sqlite3
```

**Method 2 - From JSON Dump:**
```bash
cd backend
python manage.py loaddata backup_20251217_120000.json
```

---

## Important Notes

### Grade System

- Grades are integers from 1-12 (matching Indian school system)
- Each event has min/max grade requirements
- All 17 official events accept grades 1-12
- Validation happens at both database and API level

### Event Codes

- Used for URLs and identification
- Must be unique
- Use lowercase, no spaces
- Examples: `encredx`, `robowars`, `code++`

### School Codes

- Unique identifier for each school
- Used in registrations
- Can be same as school name or a code you assign

### Participant Names

- Can be any name (supports Unicode)
- Maximum 100 characters
- Displayed on certificates/PDFs

---

## Contact & Support

For issues with:
- **Database/Backend:** Check logs in `backend/`
- **Admin Interface:** Check browser console for errors
- **Specific Commands:** Run `python manage.py <command> --help`

---

**Last Updated:** December 17, 2025  
**Version:** 1.0  
**System:** CODE2K26 Registration System
