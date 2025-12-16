# CODE 2K26 Registration System

A full-stack registration system for CODE club's CODE2K26 symposium, built with React frontend and Django REST API backend.

## Features

- Multi-step registration wizard
- Admin portal for managing registrations
- Google Sheets integration
- Email notifications with beautiful HTML templates
- PDF generation for each registration
- Pixelated monochrome design aesthetic
- Performance optimized and reliable

## Tech Stack

**Backend:**
- Django 4.2.7
- Django REST Framework
- SQLite (development) / PostgreSQL (production)
- Google Sheets API (gspread)
- WeasyPrint (PDF generation)

**Frontend:**
- React 18.2
- React Router
- Axios
- Create React App

## Project Structure

```
regsys/
├── backend/          # Django backend
├── frontend/         # React frontend
└── requirements.txt  # Python dependencies
```

## Setup Instructions

### Backend Setup

1. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   Create a `.env` file in the root directory (use `.env.example` as reference):
   ```env
   SECRET_KEY=your-secret-key-here
   DEBUG=True
   ADMIN_PASSWORD=your-admin-password
   EMAIL_HOST_USER=your-email@gmail.com
   EMAIL_HOST_PASSWORD=your-app-password
   GOOGLE_SHEETS_CREDENTIALS_PATH=path/to/service_account.json
   GOOGLE_SHEETS_SPREADSHEET_ID=your-spreadsheet-id
   ```

4. **Run migrations:**
   ```bash
   cd backend
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create superuser (optional, for Django admin):**
   ```bash
   python manage.py createsuperuser
   ```

6. **Load sample events (optional):**
   You can create events through Django admin or add them directly to the database.

7. **Run development server:**
   ```bash
   python manage.py runserver
   ```
   Backend will run on http://localhost:8000

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Configure environment variables (optional):**
   Create `.env` file in frontend directory:
   ```env
   REACT_APP_API_URL=http://localhost:8000/api
   ```

4. **Start development server:**
   ```bash
   npm start
   ```
   Frontend will run on http://localhost:3000

## Google Sheets Integration

1. **Create a Google Cloud Project** and enable Google Sheets API
2. **Create a Service Account** and download the JSON credentials file
3. **Share your Google Sheet** with the service account email (found in the JSON file)
4. **Set environment variables:**
   - `GOOGLE_SHEETS_CREDENTIALS_PATH`: Path to your service account JSON file
   - `GOOGLE_SHEETS_SPREADSHEET_ID`: Your spreadsheet ID (from the URL)

## Usage

### Registration Flow

1. Visit the homepage
2. Click "Register" to start a new registration
3. Fill in school information
4. Select events to register for
5. Enter participant names for each selected event
6. Submit registration
7. Receive confirmation email with registration ID

### Admin Portal

1. Navigate to `/admin/login`
2. Enter admin password (set in `.env` as `ADMIN_PASSWORD`)
3. View all registrations
4. Edit, delete, or download PDF for any registration
5. Search registrations by ID, school code, name, or email

## API Endpoints

### Public Endpoints
- `GET /api/events/` - List all active events
- `POST /api/register/` - Create new registration
- `GET /api/register/{id}/` - Get registration details

### Admin Endpoints (require authentication)
- `POST /api/admin/login/` - Admin login
- `GET /api/admin/registrations/` - List all registrations
- `GET /api/admin/search/?q={query}` - Search registrations
- `GET /api/admin/registrations/{id}/pdf/` - Download PDF
- `PUT /api/register/{id}/` - Update registration
- `DELETE /api/register/{id}/` - Delete registration

## Design

The system uses a monochrome (black and white) pixelated design aesthetic inspired by Cobalt.tools and Poolsuite, using the Consolas monospace font throughout.

## Development

- Backend API: http://localhost:8000
- Frontend: http://localhost:3000
- Django Admin: http://localhost:8000/admin

## Production Deployment

1. Set `DEBUG=False` in environment variables
2. Set a secure `SECRET_KEY`
3. Configure production database (PostgreSQL recommended)
4. Set up proper email backend (SMTP)
5. Configure static files serving
6. Set up proper CORS origins
7. Use environment variables for all sensitive data
8. Enable HTTPS

## License

Developed for CODE Club - CODE2K26 Symposium

Developer: Aryan Chauhan


