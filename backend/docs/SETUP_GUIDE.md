# CODE2K26 Registration System - Setup Guide

## Table of Contents
1. [System Requirements](#system-requirements)
2. [Backend Setup](#backend-setup)
3. [Frontend Setup](#frontend-setup)
4. [Environment Configuration](#environment-configuration)
5. [Database Setup](#database-setup)
6. [Google Sheets Integration](#google-sheets-integration)
7. [Email Configuration](#email-configuration)
8. [Running the System](#running-the-system)
9. [Troubleshooting](#troubleshooting)

## System Requirements

- **Python**: 3.8 or higher
- **Node.js**: 16 or higher
- **npm**: 8 or higher
- **Git**: For version control

## Backend Setup

### 1. Create Virtual Environment

```bash
# Navigate to project directory
cd regsysfor2k26

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 2. Install Dependencies

```bash
# Install Python dependencies
pip install -r requirements.txt
```

### 3. Database Setup

```bash
# Navigate to backend directory
cd backend

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Create sample events
python manage.py populate_events

# Create superuser (optional)
python manage.py createsuperuser
```

### 4. Environment Configuration

Create a `.env` file in the `backend` directory:

```env
# Django Settings
SECRET_KEY=your-super-secret-key-here-at-least-50-characters-long-for-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database Configuration
DB_NAME=code2k26_registration
DB_USER=code2k26_user
DB_PASSWORD=your-secure-database-password
DB_HOST=localhost
DB_PORT=5432

# Admin Configuration
ADMIN_PASSWORD=your-secure-admin-password-here

# Email Configuration
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-specific-password
DEFAULT_FROM_EMAIL=your-email@gmail.com

# Google Sheets Integration
GOOGLE_SHEETS_CREDENTIALS_PATH=../google-sheets-credentials.json
GOOGLE_SHEETS_SPREADSHEET_ID=your-spreadsheet-id

# Cache Configuration
REDIS_URL=redis://localhost:6379/1

# Security Settings
SECURE_SSL_REDIRECT=True
SECURE_BROWSER_XSS_FILTER=True
SECURE_CONTENT_TYPE_NOSNIFF=True
X_FRAME_OPTIONS=DENY
SECURE_HSTS_SECONDS=31536000
SECURE_HSTS_INCLUDE_SUDOMAINS=True
SECURE_HSTS_PRELOAD=True

# CORS Settings
CORS_ALLOWED_ORIGINS=http://localhost:3000

# Logging Configuration
LOG_LEVEL=INFO
```

### 5. Run Backend Server

```bash
# From backend directory
python manage.py runserver
```

Backend will be available at: http://localhost:8000

## Frontend Setup

### 1. Navigate to Frontend Directory

```bash
cd frontend
```

### 2. Install Dependencies

```bash
npm install
```

### 3. Environment Configuration (Optional)

Create a `.env` file in the `frontend` directory:

```env
REACT_APP_API_URL=http://localhost:8000/api
```

### 4. Run Frontend Server

```bash
npm start
```

Frontend will be available at: http://localhost:3000

## Google Sheets Integration

### 1. Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable Google Sheets API

### 2. Create Service Account

1. Go to "Credentials" in the left sidebar
2. Click "Create Credentials" → "Service Account"
3. Fill in service account details
4. Download the JSON key file
5. Save it as `google-sheets-credentials.json` in the project root

### 3. Configure Spreadsheet

1. Create a new Google Spreadsheet
2. Share it with the service account email (found in the JSON file)
3. Give it "Editor" permissions
4. Copy the Spreadsheet ID from the URL
5. Add it to your `.env` file as `GOOGLE_SHEETS_SPREADSHEET_ID`

### 4. Verify Setup

```bash
# Test the integration
cd backend
python ../test_sheets_integration.py
```

## Email Configuration

### Gmail SMTP Setup

1. Enable 2-factor authentication on your Gmail account
2. Generate an App Password:
   - Go to Google Account settings
   - Security → 2-Step Verification → App passwords
   - Generate password for "Mail"
3. Use the app password in `EMAIL_HOST_PASSWORD`

### Other Email Providers

Update the `.env` file with your email provider's settings:

```env
EMAIL_HOST=your-smtp-server.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@domain.com
EMAIL_HOST_PASSWORD=your-password
```

## Running the System

### Development Mode

1. **Start Backend:**
   ```bash
   cd backend
   python manage.py runserver
   ```

2. **Start Frontend (in another terminal):**
   ```bash
   cd frontend
   npm start
   ```

3. **Access the application:**
   - Registration: http://localhost:3000
   - Admin Panel: http://localhost:3000/admin/login
   - Django Admin: http://localhost:8000/admin

### Production Mode

1. **Set up production database** (PostgreSQL recommended)
2. **Configure environment variables** for production
3. **Set DEBUG=False**
4. **Use proper web server** (nginx + gunicorn)
5. **Set up SSL certificates**

## Troubleshooting

### Backend Issues

**Migration Errors:**
```bash
# Reset migrations if needed
cd backend
rm -rf api/migrations/0*.py
python manage.py makemigrations
python manage.py migrate
```

**Google Sheets Not Working:**
1. Check credentials file path in `.env`
2. Verify spreadsheet sharing with service account
3. Check Django logs for error messages

**Email Not Sending:**
1. Verify SMTP settings in `.env`
2. Check if app password is correct (for Gmail)
3. Check spam folder for test emails

### Frontend Issues

**API Connection Errors:**
1. Verify backend is running on port 8000
2. Check CORS settings in backend
3. Verify API URL in frontend `.env`

**Build Errors:**
```bash
# Clear npm cache
npm cache clean --force
# Delete node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

### Database Issues

**Database Not Found:**
1. Ensure database exists
2. Check connection settings in `.env`
3. Run migrations again

**Data Issues:**
```bash
# Reset events to official list
python manage.py cleanup_events
python manage.py populate_events
```

## Next Steps

After successful setup:

1. **Test Registration Flow:** Create a test registration
2. **Test Admin Panel:** Log in and manage registrations
3. **Verify Integrations:** Check email and Google Sheets sync
4. **Configure Production:** Set up for production deployment

---

**For more detailed information, see:**
- [Admin Guide](./ADMIN_GUIDE.md) - Comprehensive admin documentation
- [Architecture Guide](./ARCHITECTURE.md) - System design and architecture
- [API Reference](./API_REFERENCE.md) - Complete API documentation