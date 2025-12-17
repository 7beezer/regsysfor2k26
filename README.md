# CODE 2K26 Registration System

A full-stack registration system for CODE club's CODE2K26 symposium, built with React frontend and Django REST API backend.

## Quick Start

### Backend Setup
```bash
cd backend
pip install -r requirements.txt
python manage.py migrate
python manage.py populate_events
python manage.py runserver
```

### Frontend Setup
```bash
cd frontend
npm install
npm start
```

## Documentation

📚 **Complete documentation is available in [`backend/docs/`](./backend/docs/)**

### Getting Started
- **[Setup Guide](./backend/docs/SETUP_GUIDE.md)** - Complete installation and configuration
- **[User Manual](./backend/docs/USER_MANUAL.md)** - End-user registration guide

### Administration
- **[Admin Guide](./backend/docs/ADMIN_GUIDE.md)** - Comprehensive admin manual
- **[Google Sheets Setup](./backend/docs/GOOGLE_SHEETS_SETUP.md)** - Integration configuration

### Technical Documentation
- **[Architecture](./backend/docs/ARCHITECTURE.md)** - System design and architecture
- **[PDF Setup](./backend/docs/PDF_SETUP.md)** - PDF generation configuration
- **[Font Setup](./backend/docs/FONT_SETUP.md)** - Font configuration guide
- **[Project Plan](./backend/docs/PROJECT_PLAN.md)** - Original project specification

## Features

- ✅ Multi-step registration wizard
- ✅ Admin portal for managing registrations
- ✅ Google Sheets integration
- ✅ Email notifications
- ✅ PDF generation
- ✅ Pixelated monochrome design
- ✅ Performance optimized

## Tech Stack

**Backend:** Django 4.2.7, Django REST Framework, SQLite/PostgreSQL  
**Frontend:** React 18.2, React Router, Axios  
**Integrations:** Google Sheets API, SMTP Email, PDF Generation

## Project Structure

```
regsysfor2k26/
├── backend/          # Django backend
├── frontend/         # React frontend
├── requirements.txt  # Python dependencies
└── docs/            # Documentation (in backend/docs/)
```

## License

Developed for CODE Club - CODE2K26 Symposium  
Developer: Aryan Chauhan