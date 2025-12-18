# Quick Deployment Reference

## Backend (Railway)

**Required Environment Variables:**
```
SECRET_KEY=<random-50-char-string>
DEBUG=False
ALLOWED_HOSTS=<your-app>.railway.app
CORS_ALLOWED_ORIGINS=https://<your-vercel-app>.vercel.app
ADMIN_PASSWORD=<secure-password>
```

**Optional (Google Sheets):**
```
GOOGLE_SHEETS_CREDENTIALS_JSON=<json-content>
GOOGLE_SHEETS_SPREADSHEET_ID=<spreadsheet-id>
```

## Frontend (Vercel)

**Required Environment Variables:**
```
REACT_APP_API_URL=https://<your-railway-app>.railway.app/api
```

## Deployment Steps

1. **Deploy Backend to Railway:**
   - Connect GitHub repo
   - Add PostgreSQL database
   - Set environment variables
   - Railway auto-deploys

2. **Deploy Frontend to Vercel:**
   - Connect GitHub repo
   - Set root directory to `frontend`
   - Add `REACT_APP_API_URL` environment variable
   - Vercel auto-deploys

3. **Update CORS:**
   - Add Vercel URL to Railway's `CORS_ALLOWED_ORIGINS`
   - Railway will redeploy automatically

See [DEPLOYMENT.md](./DEPLOYMENT.md) for detailed instructions.
