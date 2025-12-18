# Quick Start Deployment Guide

**Using default Railway and Vercel domains - no custom domain needed!**

## 1. Deploy Backend to Railway

1. **Create Railway Project**
   - Go to [railway.app](https://railway.app)
   - Click "New Project" → "Deploy from GitHub repo"
   - Select `regsysfor2k26` repository

2. **Add PostgreSQL**
   - Click "New" → "Database" → "Add PostgreSQL"
   - Railway auto-provides `DATABASE_URL`

3. **Set Environment Variables**
   ```bash
   SECRET_KEY=<generate-random-50-char-string>
   DEBUG=False
   ALLOWED_HOSTS=*.railway.app
   CORS_ALLOWED_ORIGINS=http://localhost:3000
   ADMIN_PASSWORD=<your-secure-password>
   ```

4. **Deploy**
   - Railway auto-deploys
   - Wait for completion
   - Copy your Railway URL from Settings → Networking
   - Example: `https://your-app-production-abc123.up.railway.app`

5. **Test Backend**
   - Visit: `https://<your-railway-url>/api/events/`
   - Should see JSON with events list

## 2. Deploy Frontend to Vercel

1. **Create Vercel Project**
   - Go to [vercel.com](https://vercel.com)
   - Click "Add New" → "Project"
   - Import `regsysfor2k26` from GitHub

2. **Configure**
   - Root Directory: `frontend`
   - Framework: Create React App (auto-detected)
   - Build Command: `npm run build` (auto-set)
   - Output Directory: `build` (auto-set)

3. **Set Environment Variable**
   ```bash
   REACT_APP_API_URL=https://<your-railway-url>/api
   ```
   Replace `<your-railway-url>` with your actual Railway domain

4. **Deploy**
   - Click "Deploy"
   - Wait for completion
   - Copy your Vercel URL
   - Example: `https://regsysfor2k26.vercel.app`

## 3. Update CORS

1. **Go back to Railway**
   - Open your backend project
   - Go to "Variables"
   - Update `CORS_ALLOWED_ORIGINS`:
   ```bash
   CORS_ALLOWED_ORIGINS=https://<your-vercel-url>,http://localhost:3000
   ```

2. **Railway auto-redeploys**
   - Wait for redeployment to complete

## 4. Test Everything

1. **Visit your Vercel URL**
   - Example: `https://regsysfor2k26.vercel.app`
   - Home page should load

2. **Test Registration**
   - Click "Register Now"
   - Fill out form
   - Submit
   - Should see success page with registration ID

3. **Test Admin**
   - Go to `/admin/login`
   - Enter your admin password
   - Should see dashboard with registrations

## Done! 🎉

Your app is now live with:
- **Backend**: Railway default domain
- **Frontend**: Vercel default domain
- **Database**: PostgreSQL on Railway
- **No custom domain needed**

---

## Optional: Google Sheets Integration

If you want to enable Google Sheets sync:

1. **Get your credentials JSON**
   - Open `google-sheets-credentials.json`
   - Copy the entire JSON content

2. **Add to Railway**
   - Go to Railway → Variables
   - Add new variable:
   ```bash
   GOOGLE_SHEETS_CREDENTIALS_JSON=<paste-entire-json-here>
   GOOGLE_SHEETS_SPREADSHEET_ID=<your-spreadsheet-id>
   ```

3. **Railway auto-redeploys**
   - Registrations will now sync to Google Sheets

---

**Need help?** See [DEPLOYMENT.md](./DEPLOYMENT.md) for detailed instructions.
