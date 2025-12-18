# CODE2K26 Deployment Guide

Complete step-by-step guide to deploy your registration system to Railway (backend) and Vercel (frontend).

---

## Prerequisites

- GitHub account with your code pushed
- Railway account (free tier): [railway.app](https://railway.app)
- Vercel account (free tier): [vercel.com](https://vercel.com)

---

## Part 1: Deploy Backend to Railway

### Step 1: Create Railway Project

1. Go to [railway.app](https://railway.app) and sign in with GitHub
2. Click **"New Project"**
3. Select **"Deploy from GitHub repo"**
4. Choose your `regsysfor2k26` repository
5. Railway will detect it as a Python project

### Step 2: Configure Backend Root Directory

⚠️ **CRITICAL: Railway must deploy ONLY the backend**

1. In Railway, go to **"Settings"** tab
2. Find **"Root Directory"** under Service section
3. Set it to: `backend`
4. Click **"Save Changes"**

### Step 3: Add PostgreSQL Database

1. In your Railway project, click **"New"**
2. Select **"Database"** → **"Add PostgreSQL"**
3. Railway automatically creates the database
4. `DATABASE_URL` environment variable is auto-set

### Step 4: Set Environment Variables

1. Click on your backend service
2. Go to **"Variables"** tab
3. Add these variables:

```bash
SECRET_KEY=<generate-random-50-char-string>
DEBUG=False
ALLOWED_HOSTS=*.railway.app
CORS_ALLOWED_ORIGINS=http://localhost:3000
ADMIN_PASSWORD=<your-secure-password>
```

**To generate SECRET_KEY:**
```python
# Run in Python terminal
import secrets
print(secrets.token_urlsafe(50))
```

**Optional - Google Sheets Integration:**
```bash
GOOGLE_SHEETS_CREDENTIALS_JSON=<paste-entire-json-from-file>
GOOGLE_SHEETS_SPREADSHEET_ID=<your-spreadsheet-id>
```

### Step 5: Deploy Backend

1. Railway automatically deploys after you save settings
2. Wait for deployment (check **"Deployments"** tab)
3. Once complete, go to **"Settings"** → **"Networking"**
4. Copy your Railway URL (e.g., `your-app-production-abc123.up.railway.app`)

### Step 6: Test Backend

1. Visit: `https://<your-railway-url>/api/events/`
2. You should see JSON with list of events
3. If not, check Railway logs for errors

---

## Part 2: Deploy Frontend to Vercel

### Step 1: Create Vercel Project

1. Go to [vercel.com](https://vercel.com) and sign in with GitHub
2. Click **"Add New"** → **"Project"**
3. Import your `regsysfor2k26` repository
4. Vercel will detect it as Create React App

### Step 2: Configure Frontend Root Directory

⚠️ **CRITICAL: Vercel must deploy ONLY the frontend**

1. In project configuration, set:
   - **Root Directory**: `frontend` ← **MUST SET THIS**
   - **Framework Preset**: Create React App (auto-detected)
   - **Build Command**: `npm run build` (auto-set)
   - **Output Directory**: `build` (auto-set)

### Step 3: Set Environment Variable

1. In **"Environment Variables"** section, add:

```bash
REACT_APP_API_URL=https://<your-railway-url>/api
```

Replace `<your-railway-url>` with your actual Railway domain from Part 1, Step 5.

### Step 4: Deploy Frontend

1. Click **"Deploy"**
2. Wait for build to complete (1-2 minutes)
3. Copy your Vercel URL (e.g., `regsysfor2k26.vercel.app`)

### Step 5: Update Backend CORS

1. Go back to Railway
2. Go to **"Variables"** tab
3. Update `CORS_ALLOWED_ORIGINS`:

```bash
CORS_ALLOWED_ORIGINS=https://<your-vercel-url>,http://localhost:3000
```

4. Railway will auto-redeploy

---

## Part 3: Test Everything

### Test 1: Frontend Loads

1. Visit your Vercel URL
2. Home page should load
3. Check browser console for errors

### Test 2: Registration Flow

1. Click **"Register Now"**
2. Fill out school information
3. Select events
4. Add participant names
5. Submit registration
6. Should see success page with registration ID

### Test 3: Admin Portal

1. Go to `https://<your-vercel-url>/admin/login`
2. Enter your admin password
3. Dashboard should load with registrations
4. Test search, edit, and PDF download

### Test 4: Database

1. In Railway, click PostgreSQL database
2. Go to **"Data"** tab
3. Verify tables exist: `api_event`, `api_registration`, `api_participant`
4. Check data is being saved

---

## Troubleshooting

### Backend Issues

**Problem: 500 Error**
- Check Railway logs: Deployments → View Logs
- Common causes: Missing env vars, migration errors

**Problem: Events not showing**
- Check Railway logs for `populate_events` command
- Verify migrations ran successfully

**Problem: Database connection error**
- Verify PostgreSQL service is running
- Check `DATABASE_URL` is set (should be automatic)

### Frontend Issues

**Problem: CORS errors**
- Verify `CORS_ALLOWED_ORIGINS` in Railway includes Vercel URL
- Check `REACT_APP_API_URL` in Vercel is correct
- Ensure Railway backend is accessible

**Problem: Blank page**
- Verify `vercel.json` exists in `frontend` directory
- Check Vercel build logs for errors
- Ensure Root Directory is set to `frontend`

**Problem: API not connecting**
- Check `REACT_APP_API_URL` has `/api` at the end
- Verify Railway backend is deployed and running
- Check browser network tab for failed requests

### Google Sheets Issues

**Problem: Data not syncing**
- Verify `GOOGLE_SHEETS_CREDENTIALS_JSON` is valid JSON
- Check spreadsheet ID is correct
- Review Railway logs for Google Sheets errors

---

## Environment Variables Reference

### Railway (Backend)

| Variable | Required | Example |
|----------|----------|---------|
| `SECRET_KEY` | Yes | Random 50-char string |
| `DEBUG` | Yes | `False` |
| `ALLOWED_HOSTS` | Yes | `*.railway.app` |
| `DATABASE_URL` | Auto | Auto-provided |
| `CORS_ALLOWED_ORIGINS` | Yes | `https://your-app.vercel.app` |
| `ADMIN_PASSWORD` | Yes | Your secure password |
| `GOOGLE_SHEETS_CREDENTIALS_JSON` | Optional | Full JSON content |
| `GOOGLE_SHEETS_SPREADSHEET_ID` | Optional | From Sheets URL |

### Vercel (Frontend)

| Variable | Required | Example |
|----------|----------|---------|
| `REACT_APP_API_URL` | Yes | `https://your-app.railway.app/api` |

---

## Post-Deployment Checklist

- [ ] Backend API returns events at `/api/events/`
- [ ] Frontend loads without errors
- [ ] Registration flow works end-to-end
- [ ] Admin login works
- [ ] Admin dashboard shows registrations
- [ ] Search and edit work
- [ ] PDF download works
- [ ] Database saves data correctly
- [ ] Google Sheets syncs (if configured)

---

## Updating After Deployment

**Backend Updates:**
1. Push changes to GitHub
2. Railway auto-redeploys
3. Migrations run automatically

**Frontend Updates:**
1. Push changes to GitHub
2. Vercel auto-redeploys
3. Build runs automatically

---

## Important Notes

✅ **Railway deploys:** Django backend only (from `backend` directory)  
✅ **Vercel deploys:** React frontend only (from `frontend` directory)  
✅ **Database:** PostgreSQL on Railway (migrations run automatically)  
✅ **Domains:** Use default Railway and Vercel domains (no custom domain needed)  
✅ **Email:** Disabled by default (console backend)

---

**Need Help?**
- Railway Docs: [docs.railway.app](https://docs.railway.app)
- Vercel Docs: [vercel.com/docs](https://vercel.com/docs)

**Deployment Date:** December 18, 2024  
**System:** CODE2K26 Registration System
