# Master Prompt: CODE 2K26 Registration System Revamp

You are an expert full-stack developer. Your task is to migrate the CODE 2K26 school symposium registration system from a legacy UUID-based identification mechanism to a secure, JWT-authenticated dashboard system. Below is the complete specification. Follow every detail precisely.

---

## 1. CODEBASE OVERVIEW (Read Before Touching Anything)

The repo at `regsysfor2k26/` has this structure:

```
backend/                        ← Django 4.2 + DRF
  api/                          ← Core app: models, views, serializers, urls
  config/                       ← Django settings, root urls, wsgi
  sheets/                       ← Google Sheets sync engine (DO NOT MODIFY)
    client.py                   ← gspread credentials loader
    enhanced_sync.py            ← Dual-sheet sync: main + per-event worksheets
    sync.py                     ← delete_registration_from_sheets()
  pdf/                          ← PDF generation engine (DO NOT MODIFY)
    generator.py                ← generate_registration_pdf(), generate_event_participants_pdf()
  emails/                       ← Email service (DO NOT MODIFY)
    service.py                  ← send_registration_email(), send_registration_update_email()
    templates/                  ← registration_email.html, registration_update_email.html
  api/management/commands/      ← Custom management scripts (DO NOT MODIFY)
    populate_events.py          ← Seeds the 17 events (THE SOURCE OF TRUTH for event data)
    cleanup_orphaned_sheets_data.py
    reset_event_ids.py
    cleanup_events.py
    sync_event_sheets.py
    test_duplicate_fix.py
  utils/
    code_generator.py           ← generate_school_code(model) utility
    id_generator.py
  requirements.txt
frontend/                       ← React 18 CRA
  src/
    App.js
    index.js / index.css
    services/api.js             ← Axios instance
    components/
      Admin/                    ← Old admin .jsx files (leave in place, do not delete)
      Layout/                   ← Old layout .jsx files (leave in place)
      Registration/             ← Old wizard .jsx files (leave in place)
      UI/                       ← ErrorBoundary.jsx, LoadingSpinner.jsx, etc. (leave in place)
  package.json
```

### DO NOT MODIFY these files/directories under any circumstances:
- `backend/sheets/` (entire directory)
- `backend/pdf/generator.py`
- `backend/emails/` (entire directory)
- `backend/api/management/` (entire directory)
- `backend/utils/` (entire directory)
- All original frontend `.jsx` files under `components/`

---

## 2. WHAT THE ORIGINAL SYSTEM WAS

- **Auth:** No real login. Schools registered once and got a `registration_id` (UUID) + `school_code`. They accessed/edited their registration by entering these IDs into forms.
- **Model:** `Registration` had a `registration_id = UUIDField()` as the primary identifier.
- **Frontend:** Multi-step wizard forms (`RegistrationWizard`, `EditRegistrationWizard`). No sessions or tokens.
- **Admin:** Separate password-protected admin portal at `/admin` using `Authorization: Bearer authenticated` header.

---

## 3. WHAT YOU ARE BUILDING

A complete overhaul to:
- **Auth:** Email + password login with JWT tokens (`djangorestframework-simplejwt`). Each school has a Django `User` account linked to their `Registration`.
- **Dashboard:** A clean authenticated school portal to view and edit participants.
- **Admin:** Rebuilt admin portal with a custom `AdminToken` header (NOT `Authorization`) to avoid JWT collision.
- **Design:** Modern clean minimalist UI. Inter font, high-contrast, generous whitespace, subtle entrance animations only. NO card hover lifts.

---

## 4. BACKEND CHANGES

### 4.1 Install dependency
Add to `requirements.txt`:
```
djangorestframework-simplejwt==5.3.1
```

### 4.2 `backend/config/settings.py`

Add `rest_framework_simplejwt` to `INSTALLED_APPS`.

Update `REST_FRAMEWORK`:
```python
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 50,
    'DEFAULT_RENDERER_CLASSES': ['rest_framework.renderers.JSONRenderer'],
    'DEFAULT_PARSER_CLASSES': ['rest_framework.parsers.JSONParser'],
}
```

Add CORS header allowlist (after existing CORS settings):
```python
from corsheaders.defaults import default_headers
CORS_ALLOW_HEADERS = list(default_headers) + ['AdminToken']
```

Ensure this env-configurable setting exists:
```python
ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD', 'admin123')
```

**Important:** The `EventViewSet` router must be registered with `pagination_class = None` overriding the global default, otherwise the events list will be paginated and break the frontend event grid.

### 4.3 `backend/api/models.py`

Replace the old `Registration` model. The new model has NO `registration_id` UUID field. It is identified by `school_code` (auto-generated) and linked to a Django `User`:

```python
from django.contrib.auth.models import User
from utils.code_generator import generate_school_code

class Registration(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='registration')
    school_code = models.CharField(max_length=10, unique=True, db_index=True)
    school_name = models.CharField(max_length=200)
    school_email = models.EmailField(max_length=200, db_index=True, validators=[EmailValidator()], verbose_name='Teacher In-Charge Email')
    teacher_name = models.CharField(max_length=100)
    teacher_mobile = models.CharField(max_length=15, validators=[RegexValidator(regex=r'^\+?1?\d{9,15}$', message="Phone number must be in format: '+999999999'. Up to 15 digits.")])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['school_code']),
            models.Index(fields=['school_email']),
            models.Index(fields=['-created_at']),
        ]

    def save(self, *args, **kwargs):
        if not self.school_code:
            self.school_code = generate_school_code(Registration)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.school_name} ({self.school_code}) - {self.user.username}"
```

Keep the `Event` and `Participant` models exactly as-is.

### 4.4 Wipe and recreate migrations

```bash
# Delete old migration files (keep __init__.py)
del backend\api\migrations\0001_*.py
del backend\api\migrations\0002_*.py
del backend\api\migrations\0003_*.py
del backend\db.sqlite3  # if exists

# Recreate
python manage.py makemigrations
python manage.py migrate

# Seed the 17 events
python manage.py populate_events
```

### 4.5 `backend/api/serializers.py`

Write the following serializers from scratch:

**`EventSerializer`** — `id, name, code, max_participants, grade_min, grade_max, is_active`

**`ParticipantSerializer`** (read) — includes `event_name`, `event_code` from source

**`ParticipantCreateSerializer`** (write) — validates grade is within event's `grade_min`/`grade_max`

**`SignUpSerializer`** — Takes `email, password, school_name, teacher_name, teacher_mobile`. Creates a Django `User` (username = email) and a linked `Registration` atomically in `create()`. Validates email uniqueness.

**`RegistrationSerializer`** (read) — Nests `participants`. Includes `school_code, school_name, school_email, teacher_name, teacher_mobile, event_count, created_at, updated_at`.

**`RegistrationUpdateSerializer`** (write) — Accepts nested `participants` list. In `update()`: deletes all existing participants, recreates them with `order` set by index. Validates per-event max participant count.

### 4.6 `backend/api/views.py`

Write these views:

**`SignUpView(generics.CreateAPIView)`** — `AllowAny`. Calls `SignUpSerializer`. After save, fires `enhanced_sync_registration_to_sheets(registration)` and `send_registration_email(registration)` non-blocking (catch exceptions, log them, never raise to client).

**`EventViewSet(ReadOnlyModelViewSet)`** — `AllowAny`. Queryset: `Event.objects.filter(is_active=True)`. No pagination.

**`RegistrationViewSet(ViewSet)`** — `IsAuthenticated`. Three actions:
- `list` → `request.user.registration`
- `create` (used as update via POST) → `RegistrationUpdateSerializer`, then sync+email
- `destroy` → deletes `request.user` (CASCADE removes registration). Before deleting, capture `school_code`, `school_email`, `school_name`. Delete user. Then fire Google Sheets cleanup in a **daemon background thread** using `threading.Thread`. Pass the data as a plain dict, not the deleted model object (it no longer exists). Reconstruct a temporary object inside the thread using `type('Temp', (), {...})()`.

**`admin_login`** — `AllowAny`, POST. Checks `request.data.get('password') == settings.ADMIN_PASSWORD`. Returns `{success: True}` or 401.

**`admin_registrations`** — `AdminOnly`, GET. Returns paginated `Registration` queryset with search on `school_code`, `school_name`, `school_email`.

**`admin_events_with_counts`** — `AdminOnly`, GET. Returns events annotated with `participant_count`.

**`admin_event_participants`** — `AdminOnly`, GET `/admin/events/<event_id>/participants/`. Returns full participant list with nested registration info.

**`admin_registration_pdf`** — `AdminOnly`, GET `/admin/registrations/<school_id>/pdf/`. Looks up `Registration.objects.get(id=school_id)`. Imports and calls `from pdf.generator import generate_registration_pdf` and returns the `FileResponse` directly. Do NOT reimplement PDF logic inline — the real generator has timeout protection, A4 grid layout, and file caching.

**`admin_event_pdf`** — `AdminOnly`, GET `/admin/events/<event_id>/pdf/`. Imports and calls `from pdf.generator import generate_event_participants_pdf` and returns the `FileResponse` directly.

### 4.7 `backend/api/permissions.py`

```python
class AdminOnly(permissions.BasePermission):
    """Uses custom AdminToken header to avoid JWT interception."""
    def has_permission(self, request, view):
        return request.headers.get('AdminToken', '') == 'authenticated'
```

### 4.8 `backend/api/urls.py`

```
POST   /api/auth/signup/                          → SignUpView
POST   /api/auth/login/                           → TokenObtainPairView (simplejwt)
GET    /api/events/                               → EventViewSet (router)
GET    /api/registration/                         → RegistrationViewSet.list
POST   /api/registration/                         → RegistrationViewSet.create (update)
DELETE /api/registration/                         → RegistrationViewSet.destroy
POST   /api/admin/login/                          → admin_login
GET    /api/admin/registrations/                  → admin_registrations
GET    /api/admin/events/                         → admin_events_with_counts
GET    /api/admin/events/<int:event_id>/participants/ → admin_event_participants
GET    /api/admin/registrations/<int:school_id>/pdf/  → admin_registration_pdf
GET    /api/admin/events/<int:event_id>/pdf/          → admin_event_pdf
```

### 4.9 `backend/api/admin.py`

Remove any reference to `registration_id`. Expose `user`, `school_code`, `school_name`, `school_email`, `teacher_name`, `teacher_mobile` in list display.

---

## 5. CRITICAL: Fix `registration_id` references in preserved files

The preserved files (`sheets/enhanced_sync.py`, `pdf/generator.py`, `emails/service.py`, management commands) still reference `registration.registration_id` or pass it to Sheets. This field no longer exists. Replace every occurrence of `registration.registration_id` with `registration.school_code` across all backend Python files.

Also update:
- `emails/service.py` context dict: rename key `'registration_id'` → `'school_code'`, value = `registration.school_code`
- `emails/templates/registration_email.html`: replace `{{ registration_id }}` → `{{ school_code }}`
- `emails/templates/registration_update_email.html`: same

Run this verification after to confirm zero remaining references:
```bash
grep -r "registration\.registration_id" backend/ --include="*.py"
# Must return nothing
```

---

## 6. THE 17 EVENTS (Populate via `python manage.py populate_events`)

These are already defined in `api/management/commands/populate_events.py`. DO NOT hardcode them elsewhere. After running migrations, simply run:
```bash
python manage.py populate_events
```

For reference, the events are:
| Name | Code | Grade Min | Grade Max | Max Participants |
|---|---|---|---|---|
| Encredx | encredx | 1 | 12 | 1 |
| CODE++ | code++ | 6 | 12 | 2 |
| RoboWars | robowars | 6 | 12 | 2 |
| RoboSoccer | robosoccer | 6 | 12 | 3 |
| Filmmaking | filmmaking | 6 | 12 | 4 |
| Quiz | quiz | 6 | 12 | 2 |
| Gaming | gaming | 6 | 12 | 2 |
| Group Discussion | groupdiscussion | 6 | 12 | 1 |
| Ideathon | ideathon | 6 | 12 | 2 |
| Admad | admad | 6 | 12 | 1 |
| Surprise | surprise | 9 | 12 | 2 |
| Web Development | webdev | 9 | 12 | 2 |
| Scratch | scratch | 2 | 5 | 1 |
| Tux Paint | tuxpaint | 1 | 5 | 1 |
| AI in Fashion | aiinfashion | 1 | 5 | 1 |
| Eclipse | eclipse | 6 | 12 | 1 |
| Photography | photography | 6 | 12 | 1 |

---

## 7. FRONTEND CHANGES

### 7.1 Install dependency
```bash
npm install react-router-dom
```

### 7.2 `frontend/src/index.css` — Design System

This is not a plain utility sheet. The design should feel like a **real product** — think Linear, Vercel, or Liveblocks. Clean, confident, and fast. Not a government form portal.

---

#### TYPOGRAPHY & BRAND

Import two Google Fonts:
```css
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@400;500;600&display=swap');
```

- **Brand wordmark font:** `Space Grotesk` — used exclusively for `code2k26`. It renders the brand name with a geometric, techy elegance. Lowercase always. Bold weight (700). Never capitalize it.
- **Body font:** `Inter` — clean, readable, everywhere else.

The brand `code2k26` should appear as a wordmark logo on every page (nav/header) — a `<span>` or `<div>` with:
```css
.brand {
  font-family: 'Space Grotesk', sans-serif;
  font-weight: 700;
  font-size: 1.25rem;
  letter-spacing: -0.03em;
  color: var(--text-primary);
}
```
It should look like a product name, not a page title.

---

#### COLOR PALETTE

Use a **light base with a controlled dark accent system**. Do NOT go full dark mode (too heavy for a school form system). Instead use a near-white surface with sharp dark ink and a single electric accent:

```css
:root {
  --bg-color: #f8f8f7;           /* warm off-white, not pure white */
  --surface-color: #ffffff;
  --surface-raised: #fafaf9;     /* slightly elevated card bg */
  --text-primary: #0f0f0e;       /* near-black, rich */
  --text-secondary: #706f6c;     /* warm gray */
  --text-muted: #a8a29e;
  --border-color: #e8e8e6;
  --border-strong: #d4d4d0;
  --accent: #1a1a1a;             /* for primary buttons: rich black */
  --accent-hover: #2d2d2d;
  --accent-ring: rgba(15, 15, 14, 0.12);
  --error-color: #dc2626;
  --success-color: #059669;
  --radius: 8px;
  --radius-lg: 12px;
  --shadow-xs: 0 1px 2px rgba(0,0,0,0.04);
  --shadow-sm: 0 1px 3px rgba(0,0,0,0.06), 0 1px 2px rgba(0,0,0,0.04);
  --shadow-md: 0 4px 12px rgba(0,0,0,0.08), 0 2px 4px rgba(0,0,0,0.04);
}
```

---

#### LAYOUT

```css
body {
  font-family: 'Inter', -apple-system, sans-serif;
  background-color: var(--bg-color);
  color: var(--text-primary);
  line-height: 1.6;
  -webkit-font-smoothing: antialiased;
}

.container {
  width: 100%;
  max-width: 1080px;
  margin: 0 auto;
  padding: 0 1.5rem;
}

.min-h-screen { min-height: 100vh; }
.flex-center { display: flex; align-items: center; justify-content: center; }
```

---

#### CARDS

Cards should feel like sheets of paper with subtle depth — not flat boxes:

```css
.card {
  background: var(--surface-color);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-sm);
  padding: 2rem;
  animation: fadeUp 0.35s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}

/* Auth cards (login, signup) get a slightly warmer feel */
.card-auth {
  max-width: 420px;
  width: 100%;
  padding: 2.5rem;
}
```

**NO `.card:hover` transform.** Cards don't bounce.

---

#### ANIMATIONS

```css
@keyframes fadeUp {
  from { opacity: 0; transform: translateY(10px); }
  to   { opacity: 1; transform: translateY(0); }
}

@keyframes fadeIn {
  from { opacity: 0; }
  to   { opacity: 1; }
}
```

Stagger consecutive cards using `animation-delay` inline style if rendering a list.

---

#### BUTTONS

```css
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  padding: 0.625rem 1.25rem;
  font-size: 0.875rem;
  font-weight: 500;
  font-family: 'Inter', sans-serif;
  border-radius: var(--radius);
  border: 1px solid transparent;
  cursor: pointer;
  transition: all 0.15s cubic-bezier(0.4, 0, 0.2, 1);
  white-space: nowrap;
}

.btn:active { transform: scale(0.97); }

.btn-primary {
  background: var(--accent);
  color: #fff;
  border-color: var(--accent);
  box-shadow: var(--shadow-xs);
}
.btn-primary:hover { background: var(--accent-hover); }

.btn-secondary {
  background: var(--surface-color);
  color: var(--text-primary);
  border-color: var(--border-strong);
  box-shadow: var(--shadow-xs);
}
.btn-secondary:hover { background: var(--surface-raised); }

.btn-danger {
  background: transparent;
  color: var(--error-color);
  border-color: transparent;
}
.btn-danger:hover { background: #fef2f2; }

.btn:disabled { opacity: 0.5; cursor: not-allowed; }
```

---

#### FORMS

```css
.form-group { margin-bottom: 1.25rem; }

.form-label {
  display: block;
  font-size: 0.8125rem;
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: 0.375rem;
  letter-spacing: 0.01em;
}

.form-input {
  width: 100%;
  padding: 0.625rem 0.875rem;
  font-size: 0.9375rem;
  font-family: 'Inter', sans-serif;
  color: var(--text-primary);
  background: var(--surface-color);
  border: 1px solid var(--border-strong);
  border-radius: var(--radius);
  box-shadow: var(--shadow-xs);
  transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

.form-input::placeholder { color: var(--text-muted); }

.form-input:focus {
  outline: none;
  border-color: var(--text-primary);
  box-shadow: 0 0 0 3px var(--accent-ring);
}
```

---

#### SPECIFIC COMPONENTS

**Nav / Page Header (all authenticated pages):**
```
Left: brand wordmark "code2k26" in Space Grotesk Bold
Right: action buttons (logout, etc.)
Border-bottom: 1px solid var(--border-color)
Height: ~60px, sticky
Background: white/95% + blur backdrop-filter
```

**Landing Page (Home.js):**
- Full viewport hero section
- `code2k26` wordmark centered, large (3–4rem), Space Grotesk Bold
- One-liner tagline below in `--text-secondary`
- Two side-by-side CTA buttons: "Register School" (primary) and "School Login" (secondary)
- Subtle grid or dot pattern in the background (CSS only, `radial-gradient` or `background-image` with repeating dots at low opacity)
```css
/* dot grid background */
background-image: radial-gradient(circle, #d4d4d0 1px, transparent 1px);
background-size: 24px 24px;
```
- This should look like a SaaS landing hero, not a school website

**Dashboard Header:**
```
Left: brand + school code badge (small rounded pill: "C26-042")
Right: logout button
```

**Event cards on dashboard:**
- Each event is a card section with event name + `(x/y participants)` count badge on the right
- The count badge: small pill, `background: #f0f0ef; border-radius: 999px; padding: 2px 10px; font-size: 0.75rem`
- "+ Add Participant" button is text-only with a `+` prefix, not a full-width button

---

#### TYPOGRAPHY SCALE

```css
h1 { font-size: 2rem; font-weight: 600; letter-spacing: -0.03em; line-height: 1.2; }
h2 { font-size: 1.375rem; font-weight: 600; letter-spacing: -0.02em; }
h3 { font-size: 1.0625rem; font-weight: 600; letter-spacing: -0.01em; }
p  { color: var(--text-secondary); font-size: 0.9375rem; }

.text-muted  { color: var(--text-muted); font-size: 0.8125rem; }
.error-message { color: var(--error-color); font-size: 0.8125rem; margin-top: 0.25rem; }
```

---

#### FEEL REFERENCE

Think: **Linear.app**, **Vercel dashboard**, **Cal.com** — startup-grade minimalism. Everything has breathing room. Nothing is cluttered. The brand `code2k26` is the hero of every page.



### 7.3 `frontend/src/services/api.js`

Axios instance with `baseURL: 'http://localhost:8000/api'`. Request interceptor: attach `Authorization: Bearer <access_token>` from `localStorage`. Response interceptor: on 401, clear `access_token` from localStorage and redirect to `/login` — but ONLY if the token was present (prevents redirect loops on admin/public endpoints).

### 7.4 `frontend/src/App.js`

Full rewrite using `react-router-dom`. Lazy load all page components with `React.lazy`. Wrap everything in `<ErrorBoundary>` and `<Suspense>`.

Routes:
- `/` → `Home`
- `/login` → `Login`
- `/signup` → `SignUp`
- `/dashboard` → `ProtectedRoute` → `SchoolDashboard`
- `/admin/login` → `AdminLogin`
- `/admin/dashboard` → `AdminProtectedRoute` → `AdminDashboard`
- `/admin/event-participants` → `AdminProtectedRoute` → `AdminEventParticipants`
- `*` → redirect to `/`

`ProtectedRoute`: checks `localStorage.getItem('access_token')`, redirects to `/login` if absent.
`AdminProtectedRoute`: checks `localStorage.getItem('admin_token') === 'authenticated'`, redirects to `/admin/login` if not.

### 7.5 New Components to Create

Create these as **new `.js` files** (do not touch existing `.jsx` files):

#### `frontend/src/components/UI/LoadingSpinner.js`
Simple centered spinner using pure CSS animation. Props: `size` (`small`/`large`).

#### `frontend/src/components/UI/ErrorBoundary.js`
React class component. Catches render errors, shows a clean error card with "Reload Page" button.

#### `frontend/src/components/Layout/Home.js`
Landing page. Show: event name "CODE 2K26", tagline, two CTA buttons: "Register Your School" (`/signup`) and "School Login" (`/login`). Subtle, minimalist.

#### `frontend/src/components/Auth/Login.js`
- Fields: `Email`, `Password`
- On submit: `POST /api/auth/login/` with `{username: email, password}`
- On success: store `access_token` in localStorage, redirect to `/dashboard`
- Link to `/signup`

#### `frontend/src/components/Auth/SignUp.js`
- Fields: `School Name`, `Teacher Name`, `Teacher Mobile`, `Email`, `Password` (in that order — UX matters)
- Password field: `minLength="8"`
- Phone placeholder: `+919999999999`
- On submit: `POST /api/auth/signup/` with `{school_name, teacher_name, teacher_mobile, email, password}`
- **Auto-login after signup:** immediately follow with `POST /api/auth/login/` using `{username: email, password}`, store tokens, redirect to `/dashboard` — do NOT show 'school code' screen first. The school code is visible on the dashboard.
- Error handling: parse DRF validation error response (`err.response.data`) and display field-level errors
- Link to `/login`

#### `frontend/src/components/Dashboard/SchoolDashboard.js`
The authenticated school management portal.

On mount: 
1. `GET /api/events/` → store available events
2. `GET /api/registration/` → store registration + current participants

Display:
- School info header (school name, code, teacher)
- For each active event: show a section with event name and grade range. Allow adding participants (name + grade input). Enforce `max_participants` per event client-side. Grade must be within event's `grade_min`–`grade_max`.
- "Save Changes" button → `POST /api/registration/` with the full participants array
- "Delete Registration" button → `DELETE /api/registration/` with confirmation

State shape for participants: flat array `[{event: eventId, event_name, name, grade}, ...]`. Event ID may be a nested object (`p.event.id`) when loaded from the API, or a plain integer when newly added. Always normalize on save: `event: p.event?.id ?? p.event`.

On save, send: `{ school_name, teacher_name, teacher_mobile, participants: [{event: eventId, name, grade: parseInt(grade)}, ...] }` — flat array of all participants across all events.

Validate before sending:
- Empty participant names → show error, do not submit
- Grade within `event.grade_min` – `event.grade_max` (enforced via `min`/`max` on input, verified in serializer)

"Delete Registration" button → `DELETE /api/registration/` with `window.confirm()` before firing. After success, clear localStorage tokens and redirect to `/`.

#### `frontend/src/components/Admin/AdminLogin.js`
- Single password field
- On submit: `POST /api/admin/login/` with `{password}`
- On success: `localStorage.setItem('admin_token', 'authenticated')`, redirect to `/admin/dashboard`

#### `frontend/src/components/Admin/AdminDashboard.js`
- On mount: `GET /api/admin/registrations/?search=` with header `{AdminToken: 'authenticated'}` (NOT `Authorization`)
- Show list of all registrations: school name, code, email, participant count
- Search input (debounced)
- "Download PDF" per registration: `GET /api/admin/registrations/<id>/pdf/` with `{AdminToken: 'authenticated'}`
- Link to `/admin/event-participants` for per-event view

#### `frontend/src/components/Admin/AdminEventParticipants.js`
- On mount: `GET /api/admin/events/` with `{AdminToken: 'authenticated'}`
- Dropdown to select event
- On event select: `GET /api/admin/events/<id>/participants/` with `{AdminToken: 'authenticated'}`
- Show participant table: school name, participant name, grade
- "Download Event PDF" → `GET /api/admin/events/<id>/pdf/` with `{AdminToken: 'authenticated'}`

---

## 8. AUTH FLOW SUMMARY

```
School signs up   → POST /api/auth/signup/ → User + Registration created
School logs in    → POST /api/auth/login/  → Returns {access, refresh} JWT tokens
Authenticated       → All /api/registration/ calls carry:  Authorization: Bearer <access_token>
Admin logs in     → POST /api/admin/login/ → password check against ADMIN_PASSWORD env var
Admin API calls   → All /api/admin/* calls carry:  AdminToken: authenticated
```

The `AdminToken` header is used **instead of** `Authorization` specifically to avoid `JWTAuthentication` intercepting admin requests (it would reject the non-JWT string "authenticated").

---

## 9. THINGS TO AVOID

1. **Never put `registration_id` anywhere.** The field does not exist anymore. Use `school_code`.
2. **Never call `pdf/generator.py` logic inline** — always import and call `generate_registration_pdf(registration)` and `generate_event_participants_pdf(event)` from `pdf.generator`.
3. **Never add hover lift effects** to cards. Cards do not move on hover — only `:active` button compress (`scale(0.97)`) and fadeUp entrance animation.
4. **Never hardcode events** in frontend or backend. Only source of truth is `populate_events.py`.
5. **Never delete old `.jsx` frontend components** — they exist and are tracked by git. Create new `.js` files alongside them.
6. **Never use `Authorization: Bearer authenticated`** for admin calls — JWT middleware will intercept and reject it. Always use `AdminToken: authenticated` header.
7. **Admin components use bare `axios` directly** (not the `api.js` interceptor instance) since the proxy would attach the school JWT token. Import `axios` separately in admin components.
8. **Never paginate the `/api/events/` endpoint** — set `pagination_class = None` on `EventViewSet` explicitly, else the React dashboard will receive `{count, results: [...]}` instead of a plain array and break.
9. **School code format is `C26-###`** (e.g., `C26-042`). Generated by `utils/code_generator.py`. Never generate manually or store in the User model.

---

## 10. VERIFICATION CHECKLIST

After implementation, verify:

- [ ] `python manage.py runserver` starts without errors
- [ ] `python manage.py populate_events` seeds 17 events
- [ ] `GET /api/events/` returns the 17 events with grade ranges
- [ ] `POST /api/auth/signup/` creates User + Registration, returns `school_code`
- [ ] `POST /api/auth/login/` returns `{access, refresh}` tokens
- [ ] `GET /api/registration/` with valid Bearer token returns registration + participants
- [ ] `POST /api/registration/` with participants array saves correctly, enforces max cap
- [ ] `POST /api/admin/login/` with correct password returns `{success: true}`
- [ ] `GET /api/admin/registrations/` with `AdminToken: authenticated` returns paginated list
- [ ] `GET /api/admin/events/` returns events with participant counts
- [ ] `grep -r "registration\.registration_id" backend/ --include="*.py"` → zero results
- [ ] Frontend: signup → login → dashboard loads with events
- [ ] Frontend: admin login → admin dashboard loads registrations
- [ ] Animations: cards fade in on load, buttons compress on click, nothing lifts on hover
