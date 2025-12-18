# Deployment Guide: CODE2K26 Registration System

Complete guide for deploying the CODE2K26 Registration System to Vercel (frontend) and Railway (backend).

## Prerequisites

- GitHub account
- Vercel account (free tier available)
- Railway account (free tier available)
- Your codebase pushed to a GitHub repository

## Part 1: Backend Deployment (Railway)

### Step 1: Create Railway Project

1. Go to [Railway.app](https://railway.app) and sign in
2. Click **"New Project"**
3. Select **"Deploy from GitHub repo"**
4. Choose your `regsysfor2k26` repository
5. Railway will automatically detect it as a Python project

### Step 2: Add PostgreSQL Database

1. In your Railway project dashboard, click **"New"**
2. Select **"Database"** → **"Add PostgreSQL"**
3. Railway will automatically create a PostgreSQL database
4. The `DATABASE_URL` environment variable will be automatically set

### Step 3: Configure Environment Variables

1. Click on your backend service in Railway
2. Go to **"Variables"** tab
3. Add the following environment variables:

```bash
# Required Variables
SECRET_KEY=<generate-a-random-secret-key>
DEBUG=False
ALLOWED_HOSTS=*.railway.app
CORS_ALLOWED_ORIGINS=https://<your-vercel-app>.vercel.app,http://localhost:3000

# Admin Password
ADMIN_PASSWORD=<your-secure-admin-password>

# Optional: Google Sheets Integration
GOOGLE_SHEETS_CREDENTIALS_JSON=<paste-entire-json-content-here>
GOOGLE_SHEETS_SPREADSHEET_ID=<your-spreadsheet-id>

# Email is disabled by default (console backend)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

**Notes:**
- Use `*.railway.app` for `ALLOWED_HOSTS` to work with Railway's default domain
- Railway will auto-generate a domain like `your-app-production-abc123.up.railway.app`
- Vercel will auto-generate a domain like `your-app.vercel.app`
- You'll update `CORS_ALLOWED_ORIGINS` with your actual Vercel URL after deployment

**To generate a SECRET_KEY:**
```python
# Run this in Python
import secrets
print(secrets.token_urlsafe(50))
```

**For Google Sheets JSON:**
- Open your `google-sheets-credentials.json` file
- Copy the entire JSON content (including curly braces)
- Paste it as the value for `GOOGLE_SHEETS_CREDENTIALS_JSON`

### Step 4: Configure Build Settings

1. In Railway, go to **"Settings"** tab
2. Under **"Build"**, set:
   - **Root Directory**: `backend`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn config.wsgi --bind 0.0.0.0:$PORT`

3. Under **"Deploy"**, add:
   - **Release Command**: `python manage.py migrate && python manage.py populate_events`

### Step 5: Deploy

1. Railway will automatically deploy your backend
2. Wait for the deployment to complete (check the **"Deployments"** tab)
3. Once deployed, Railway will auto-generate a public domain
4. Go to **"Settings"** → **"Networking"** to find your domain
5. Copy your Railway domain (e.g., `your-app-production-abc123.up.railway.app`)
   - This is your default Railway domain - no custom domain needed!

### Step 6: Verify Backend Deployment

1. Visit `https://<your-railway-domain>/api/events/`
   - Example: `https://your-app-production-abc123.up.railway.app/api/events/`
2. You should see a JSON response with the list of events
3. Check Railway logs for any errors

## Part 2: Frontend Deployment (Vercel)

### Step 1: Create Vercel Project

1. Go to [Vercel.com](https://vercel.com) and sign in
2. Click **"Add New"** → **"Project"**
3. Import your `regsysfor2k26` repository from GitHub
4. Vercel will detect it as a Create React App project

### Step 2: Configure Build Settings

1. In the project configuration:
   - **Framework Preset**: Create React App
   - **Root Directory**: `frontend`
   - **Build Command**: `npm run build`
   - **Output Directory**: `build`

### Step 3: Configure Environment Variables

1. In **"Environment Variables"** section, add:

```bash
REACT_APP_API_URL=https://<your-railway-domain>.railway.app/api
```

Replace `<your-railway-domain>` with your actual Railway domain from Part 1, Step 5.

### Step 4: Deploy

1. Click **"Deploy"**
2. Vercel will build and deploy your frontend
3. Wait for deployment to complete (usually 1-2 minutes)
4. Vercel auto-generates a domain based on your repo name
5. Copy your Vercel URL (e.g., `regsysfor2k26.vercel.app`)
   - This is your default Vercel domain - no custom domain needed!

### Step 5: Update Backend CORS Settings

1. Go back to Railway
2. Update the `CORS_ALLOWED_ORIGINS` environment variable:

```bash
CORS_ALLOWED_ORIGINS=https://<your-vercel-domain>.vercel.app,http://localhost:3000
```

3. Railway will automatically redeploy with the new settings

### Step 6: Verify Frontend Deployment

1. Visit your Vercel URL
2. The home page should load correctly
3. Try navigating to the registration page
4. Check browser console for any API connection errors

## Part 3: Testing the Deployment

### Test Registration Flow

1. Go to your Vercel URL
2. Click **"Register Now"**
3. Fill out the registration form:
   - School information
   - Select events
   - Add participant names
4. Submit the registration
5. Verify you receive a registration ID on the success page

### Test Admin Portal

1. Navigate to `https://<your-vercel-url>/admin/login`
2. Enter your admin password (from Railway environment variables)
3. Verify the dashboard loads with registrations
4. Test search functionality
5. Try editing a registration
6. Test PDF download

### Check Database

1. In Railway, click on your PostgreSQL database
2. Go to **"Data"** tab
3. Verify tables exist: `api_event`, `api_registration`, `api_participant`
4. Check that data is being saved correctly

## Troubleshooting

### Backend Issues

**Problem**: 500 Internal Server Error
- Check Railway logs: **Deployments** → Click on deployment → **View Logs**
- Common issues:
  - Missing environment variables
  - Database migration errors
  - Invalid SECRET_KEY

**Problem**: Database connection errors
- Verify `DATABASE_URL` is set (should be automatic)
- Check PostgreSQL service is running in Railway

**Problem**: Events not showing up
- Check Railway logs for `populate_events` command
- Manually run: Go to Railway → **Settings** → **Deploy** → Add trigger to run migrations

### Frontend Issues

**Problem**: API connection errors (CORS)
- Verify `CORS_ALLOWED_ORIGINS` in Railway includes your Vercel URL
- Check that `REACT_APP_API_URL` in Vercel is correct
- Ensure Railway backend is deployed and accessible

**Problem**: Blank page or routing issues
- Verify `vercel.json` is in the `frontend` directory
- Check Vercel build logs for errors
- Ensure `outputDirectory` is set to `build`

**Problem**: Environment variables not working
- Vercel requires `REACT_APP_` prefix for Create React App
- Redeploy after changing environment variables

### Google Sheets Integration

**Problem**: Data not syncing to Google Sheets
- Verify `GOOGLE_SHEETS_CREDENTIALS_JSON` is set correctly
- Check that the JSON is valid (no extra quotes or escaping)
- Verify `GOOGLE_SHEETS_SPREADSHEET_ID` is correct
- Check Railway logs for Google Sheets errors

## Post-Deployment Checklist

- [ ] Backend API is accessible and returns events
- [ ] Frontend loads without errors
- [ ] Registration flow works end-to-end
- [ ] Admin login works
- [ ] Admin dashboard displays registrations
- [ ] Search and filter work in admin panel
- [ ] Edit registration works
- [ ] PDF download works
- [ ] Database is saving data correctly
- [ ] Google Sheets sync works (if configured)

## Updating the Deployment

### Update Backend
1. Push changes to GitHub
2. Railway will automatically redeploy
3. Migrations will run automatically via release command

### Update Frontend
1. Push changes to GitHub
2. Vercel will automatically redeploy
3. Build will run automatically

## Environment Variables Reference

### Backend (Railway)

| Variable | Required | Description | Example |
|----------|----------|-------------|---------|
| `SECRET_KEY` | Yes | Django secret key | Random 50-char string |
| `DEBUG` | Yes | Debug mode | `False` |
| `ALLOWED_HOSTS` | Yes | Allowed hostnames | `your-app.railway.app` |
| `DATABASE_URL` | Auto | PostgreSQL connection | Auto-provided by Railway |
| `CORS_ALLOWED_ORIGINS` | Yes | Frontend URLs | `https://your-app.vercel.app` |
| `ADMIN_PASSWORD` | Yes | Admin portal password | Your secure password |
| `GOOGLE_SHEETS_CREDENTIALS_JSON` | Optional | Service account JSON | Full JSON content |
| `GOOGLE_SHEETS_SPREADSHEET_ID` | Optional | Spreadsheet ID | From Google Sheets URL |
| `EMAIL_BACKEND` | Optional | Email backend | `console` (default) |

### Frontend (Vercel)

| Variable | Required | Description | Example |
|----------|----------|-------------|---------|
| `REACT_APP_API_URL` | Yes | Backend API URL | `https://your-app.railway.app/api` |

## Support

For issues specific to:
- **Railway**: Check [Railway Docs](https://docs.railway.app)
- **Vercel**: Check [Vercel Docs](https://vercel.com/docs)
- **Django**: Check [Django Docs](https://docs.djangoproject.com)
- **React**: Check [React Docs](https://react.dev)

---

**Deployment Guide Version**: 1.0  
**Last Updated**: December 18, 2024  
**System**: CODE2K26 Registration System
