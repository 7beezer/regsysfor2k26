# CODE2K26 Registration System - Project Plan

## Project Overview

**Name:** CODE2K26 Registration System  
**Overview:** Build a multi-step registration system for CODE2K26 symposium with React frontend and Django backend, featuring admin portal, Google Sheets sync, email notifications, and a monochrome pixelated aesthetic inspired by Cobalt and Poolsuite.

## Architecture Overview

```
┌─────────────────┐
│   Main Site     │
│  (Register Btn) │
└────────┬────────┘
         │ (redirects to subdomain)
         ▼
┌─────────────────────────────────────┐
│     React Frontend (register.*)     │
│  - Multi-step registration wizard   │
│  - Admin portal UI                  │
│  - Pixelated mono design            │
└──────────────┬──────────────────────┘
               │ (REST API)
               ▼
┌─────────────────────────────────────┐
│      Django Backend (API)           │
│  - Registration endpoints           │
│  - Admin authentication             │
│  - Google Sheets sync               │
│  - Email service                    │
└──────────────┬──────────────────────┘
               │
       ┌───────┴────────┐
       ▼                ▼
┌─────────────┐  ┌──────────────┐
│ PostgreSQL/ │  │ Google Sheets│
│   SQLite    │  │   API        │
└─────────────┘  └──────────────┘
```

## Project Structure

```
regsys/
├── backend/                    # Django project
│   ├── config/                # Django settings
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   ├── api/                   # DRF app
│   │   ├── models.py          # Registration, Event, Participant models
│   │   ├── serializers.py
│   │   ├── views.py           # API views
│   │   ├── admin.py           # Django admin config
│   │   └── permissions.py
│   ├── sheets/                # Google Sheets integration
│   │   ├── client.py          # Gspread client wrapper
│   │   └── sync.py            # Sync logic (read/write)
│   ├── emails/                # Email service
│   │   ├── templates/         # HTML email templates
│   │   └── service.py         # Email sending logic
│   ├── pdf/                   # PDF generation
│   │   ├── generator.py       # PDF generation service
│   │   └── templates/         # PDF templates (HTML/CSS)
│   ├── utils/                 # Utilities
│   │   ├── id_generator.py    # Registration ID generator
│   │   └── code_generator.py  # School code generator
│   └── manage.py
│
├── frontend/                   # React app
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Registration/
│   │   │   │   ├── SchoolInfoStep.jsx
│   │   │   │   ├── EventSelectionStep.jsx
│   │   │   │   ├── ParticipantStep.jsx
│   │   │   │   └── RegistrationWizard.jsx
│   │   │   ├── Admin/
│   │   │   │   ├── Login.jsx
│   │   │   │   ├── Dashboard.jsx
│   │   │   │   ├── RegistrationList.jsx
│   │   │   │   └── EditRegistration.jsx
│   │   │   ├── UI/
│   │   │   │   ├── PixelatedButton.jsx
│   │   │   │   ├── PixelatedInput.jsx
│   │   │   │   ├── PixelatedCard.jsx
│   │   │   │   ├── ErrorBoundary.jsx
│   │   │   │   ├── LoadingSpinner.jsx
│   │   │   │   └── SkeletonLoader.jsx
│   │   │   └── Layout/
│   │   │       └── App.jsx
│   │   ├── services/
│   │   │   ├── api.js          # Axios instance with error handling
│   │   │   └── auth.js         # Admin auth
│   │   ├── hooks/              # Custom hooks
│   │   │   ├── useDebounce.js  # Debounce hook for search
│   │   │   └── usePagination.js # Pagination hook
│   │   ├── styles/
│   │   │   ├── globals.css     # Pixelated styles, Consolas font
│   │   │   ├── components.css
│   │   │   └── animations.css  # Transition animations
│   │   └── App.js
│   └── package.json
│
└── requirements.txt
```

## Design System

**Typography:** Consolas monospace font throughout

**Color Palette:** Strict black (#000000) and white (#FFFFFF) monochrome

**Pixelated Elements:**

- Use CSS `image-rendering: pixelated` for border images
- Create pixelated borders using CSS `border-image` with 1px pixel patterns
- Text boxes with pixelated outlines using `box-shadow` technique
- Pixelated corners using CSS clip-path or border-image tricks

**Aesthetic Inspiration:**

- **Cobalt.tools:** Retro terminal aesthetic, clean minimalism
- **Poolsuite:** Playful retro vibes, pixel art elements
- Combine: Terminal-like interface with pixelated retro borders

## Implementation Details

### Backend (Django)

**Models** (`backend/api/models.py`):

- `Event`: Configurable events with participant limits
  - `name`, `code`, `max_participants`, `is_active`
- `Registration`: Main registration record
  - `registration_id` (UUID-based, formatted), `school_code`, `school_name`, `school_email`, `teacher_name`, `teacher_mobile`, `created_at`, `updated_at`
- `Participant`: Event participants
  - ForeignKey to Registration and Event, `name`, `order`

**API Endpoints** (`backend/api/views.py`):

- `POST /api/register/` - Create new registration
- `GET /api/register/{id}/` - Get registration details
- `PUT /api/register/{id}/` - Update registration (admin)
- `DELETE /api/register/{id}/` - Delete registration (admin)
- `GET /api/events/` - List active events
- `POST /api/admin/login/` - Admin authentication
- `GET /api/admin/registrations/` - List all registrations (admin)
- `GET /api/admin/search/` - Search by registration ID or school code
- `GET /api/admin/registrations/{id}/pdf/` - Generate and download PDF for a registration (admin)

**Google Sheets Integration** (`backend/sheets/sync.py`):

- Use `gspread` library with service account credentials
- Sync on registration create/update/delete
- Map Django models to Sheets columns
- Handle sheet creation if not exists

**Email Service** (`backend/emails/service.py`):

- Django email backend (SMTP)
- HTML email templates with mono black/white design
- Send on registration create and update
- Include registration ID, school details, events, participants

**PDF Generation** (`backend/pdf/generator.py`):

- Use `weasyprint` or `reportlab` for PDF generation
- HTML template with mono black/white styling matching email design
- Generate PDF with registration details, events, and participants
- Use Consolas font in PDF
- Return PDF as downloadable response

**Utilities**:

- `id_generator.py`: Generate formatted registration IDs (XXXX-XXXX-XXXX-XXXX format)
- `code_generator.py`: Generate school codes (C##-### format)

### Frontend (React)

**Registration Flow** (`frontend/src/components/Registration/`):

1. `SchoolInfoStep.jsx`: School name, email, teacher name, mobile
2. `EventSelectionStep.jsx`: Checkbox grid of available events
3. Dynamic `ParticipantStep.jsx`: For each selected event, collect participant names (up to max_participants)
4. `RegistrationWizard.jsx`: Orchestrates steps, progress indicator, form validation

**Admin Portal** (`frontend/src/components/Admin/`):

- `Login.jsx`: Password-only admin login (no username)
- `Dashboard.jsx`: List of all registrations with search/filter
- `EditRegistration.jsx`: Edit existing registration (same form as registration, pre-filled)
- `RegistrationList.jsx`: Display registrations in cards with edit/delete/download PDF actions

**UI Components** (`frontend/src/components/UI/`):

- `PixelatedButton.jsx`: Reusable button with pixelated border, hover/focus/disabled states
- `PixelatedInput.jsx`: Input field with pixelated border and Consolas font, validation states
- `PixelatedCard.jsx`: Card container with pixelated styling
- `ErrorBoundary.jsx`: Error boundary component with pixelated fallback UI
- `LoadingSpinner.jsx`: Pixelated loading indicator
- `SkeletonLoader.jsx`: Skeleton loading states for lists

**Styling** (`frontend/src/styles/globals.css`):

- Import Consolas font
- Pixelated border utilities using CSS techniques
- Global black/white theme
- Pixelated text box effects using `box-shadow` and `outline`

### Configuration

**Django Settings**:

- CORS configuration for React frontend
- Database (SQLite for dev, PostgreSQL ready)
- Email backend configuration
- Google Sheets API credentials path
- Admin password (environment variable)

**React Configuration**:

- Use Create React App (no Vite)
- Proxy API requests to Django backend
- Environment variables for API base URL

## Performance Optimization

### Frontend Optimizations

**Code Splitting & Lazy Loading**:

- Use React.lazy() for route-based code splitting (Registration, Admin routes)
- Lazy load PDF download functionality
- Dynamic imports for heavy components

**Bundle Optimization**:

- Minimize dependencies (avoid heavy UI libraries)
- Use CSS-in-JS sparingly (prefer CSS modules)
- Optimize font loading (Consolas - use system font or preload)

**Rendering Optimization**:

- Memoize expensive components (React.memo)
- Use useMemo/useCallback for derived data and event handlers
- Virtual scrolling for large registration lists in admin (react-window or custom)
- Debounce search/filter inputs

**Asset Optimization**:

- Inline critical CSS (minimal for mono design)
- No external images (pure CSS pixelated design)
- Compress and minify production builds

**Network Optimization**:

- Request debouncing for form validation
- Optimistic UI updates where appropriate
- Pagination for admin registration list (limit initial load)

### Backend Optimizations

**Database**:

- Add database indexes on frequently queried fields (registration_id, school_code, school_email)
- Use select_related/prefetch_related for related objects
- Pagination for list endpoints (default 20-50 items per page)
- Database query optimization and monitoring

**Caching**:

- Cache events list (rarely changes) - Django cache framework
- Cache static responses where appropriate
- Redis/Memcached for production (optional, can start with in-memory cache)

**Async Operations**:

- Email sending as background task (Celery optional, or Django background tasks)
- Google Sheets sync as background task (non-blocking)
- PDF generation can be synchronous (admin-only, acceptable latency)

**API Optimization**:

- Use DRF pagination classes
- Optimize serializers (only return needed fields)
- Compression middleware (gzip) for responses
- Rate limiting for registration endpoint (prevent abuse)

## Reliability & Error Handling

### Frontend Reliability

**Error Boundaries**:

- Wrap main app in error boundary
- Separate error boundaries for Registration and Admin sections
- Fallback UI with pixelated styling matching design

**Form Validation**:

- Client-side validation before submission
- Real-time validation feedback
- Clear error messages in Consolas font, pixelated error styling

**Loading States**:

- Skeleton loaders with pixelated borders
- Loading indicators for async operations
- Disable buttons during submission (prevent double-submit)

**Network Error Handling**:

- Retry logic for failed requests (exponential backoff)
- Offline detection and messaging
- Graceful degradation if API unavailable
- Clear error messages for users

**Data Validation**:

- Validate registration IDs format client-side
- Phone number validation (format checking)
- Email validation

### Backend Reliability

**Validation**:

- Comprehensive serializer validation
- Model-level validation
- Unique constraints on registration_id, school_code
- Email format validation
- Phone number validation

**Error Handling**:

- Custom exception handlers in DRF
- Meaningful error responses (not exposing internals)
- Logging for debugging (without sensitive data)

**Data Integrity**:

- Database transactions for registration creation
- Atomic operations for updates
- Handle Google Sheets sync failures gracefully (log, don't fail registration)

**Email & PDF Resilience**:

- Queue failed emails for retry
- Fallback if PDF generation fails (return error, don't crash)
- Handle missing template files gracefully

**Monitoring & Logging**:

- Log registration events (create, update, delete)
- Log admin actions
- Error tracking (consider Sentry for production)

## Aesthetic Refinements

### Visual Polish

**Animations & Transitions**:

- Smooth transitions between registration steps (fade/slide)
- Subtle hover effects on buttons (pixelated border highlight)
- Loading animations with pixelated style
- Smooth form validation feedback (no jarring changes)
- Transition duration: 200-300ms (snappy, not slow)

**Typography**:

- Consistent font sizing scale
- Proper line-height for readability
- Text alignment consistency
- Proper spacing between form elements

**Spacing & Layout**:

- Consistent padding/margin system (4px/8px base unit)
- Proper visual hierarchy
- Adequate whitespace (not cramped, not too spacious)
- Responsive design (mobile-friendly, pixelated design scales well)

**Interactive Elements**:

- Clear focus states (pixelated outline)
- Hover states for buttons (invert colors or border change)
- Disabled states (grayed out, non-interactive)
- Active/pressed states for buttons

**Color Refinements**:

- Pure black (#000000) and white (#FFFFFF) for text/backgrounds
- Subtle gray (#808080) for disabled/secondary elements (if needed)
- Ensure sufficient contrast (WCAG AA compliance)

**Pixelated Design Consistency**:

- Consistent pixelated border width/style throughout
- Uniform corner treatments
- Matching pixelation level across all elements
- Clean, crisp pixelated edges (not blurry)

**Polish Details**:

- Smooth scrolling behavior
- Proper cursor states (pointer for clickable elements)
- Consistent button sizes and styles
- Professional, clean appearance despite retro aesthetic

## Key Files to Create

1. `backend/config/settings.py` - Django configuration
2. `backend/api/models.py` - Data models
3. `backend/api/views.py` - API endpoints
4. `backend/sheets/sync.py` - Google Sheets sync
5. `backend/emails/service.py` - Email sending
6. `backend/pdf/generator.py` - PDF generation service
7. `frontend/src/components/Registration/RegistrationWizard.jsx` - Main registration component
8. `frontend/src/components/Admin/Dashboard.jsx` - Admin interface
9. `frontend/src/components/UI/ErrorBoundary.jsx` - Error handling component
10. `frontend/src/styles/globals.css` - Pixelated styling system
11. `frontend/src/styles/animations.css` - Transitions and animations
12. `frontend/src/hooks/useDebounce.js` - Performance optimization hook
13. `requirements.txt` - Python dependencies
14. `frontend/package.json` - React dependencies

## Dependencies

**Backend:**

- Django, djangorestframework, django-cors-headers
- gspread, google-auth (Google Sheets)
- weasyprint or reportlab (PDF generation)
- python-dotenv

**Frontend:**

- react, react-dom, react-router-dom
- axios (with interceptors for error handling)
- create-react-app (no Vite)
- react-window (optional, for virtual scrolling if needed)

## Success Criteria

1. **Functional Requirements:**
   - Multi-step registration wizard works flawlessly
   - Admin panel allows full CRUD operations
   - Google Sheets sync works in real-time
   - Email notifications sent successfully
   - PDF generation produces correct outputs

2. **Performance Requirements:**
   - Registration completion under 30 seconds
   - Admin operations response under 2 seconds
   - Support for 1000+ concurrent registrations
   - 99.9% uptime during event registration period

3. **User Experience Requirements:**
   - Intuitive registration flow with clear progress indicators
   - Mobile-responsive design
   - Clear error messages and validation feedback
   - Professional appearance despite retro aesthetic

4. **Technical Requirements:**
   - Clean, maintainable code with comprehensive documentation
   - Proper error handling and logging
   - Security best practices implemented
   - Scalable architecture for future enhancements

---

**Project Status:** ✅ **COMPLETED**  
**Last Updated:** December 17, 2025  
**Version:** 1.0  
**System:** CODE2K26 Registration System