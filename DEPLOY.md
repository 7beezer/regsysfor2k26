# code2k26 — Production Deployment Guide

> Vercel (frontend) + Render.com (backend) — **$0 cost**

## Architecture

```
┌─────────────────────┐     ┌─────────────────────┐
│  Vercel (free)       │────▶│  Render.com (free)   │
│  React static + CDN │     │  Django + SQLite     │
│  yourdomain.com     │     │  api.yourdomain.com  │
└─────────────────────┘     └─────────────────────┘
                                   │
                ┌──────────────────┼──────────────────┐
                │                  │                  │
        ┌───────▼───────┐  ┌───────▼───────┐  ┌───────▼────────┐
        │ Gmail SMTP    │  │ Google        │  │ UptimeRobot    │
        │ (App Passwords│  │ Sheets API    │  │ (Prevents      │
        │  for reset)   │  │ (Service Acc) │  │  spindowns)    │
        └───────────────┘  └───────────────┘  └────────────────┘
```

---

## Part 1: Backend Deployment (Render.com)

### Step 1: Create a Render account
1. Go to [render.com](https://render.com) → Sign up (free)
2. Connect your GitHub account.

### Step 2: Generate a SECRET_KEY
Run this command locally in your terminal to get a random string:
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### Step 3: Create a Web Service
1. Click **New → Web Service**
2. Connect your `regsysfor2k26` GitHub repo.
3. Settings:
   | Setting | Value |
   |---------|-------|
   | **Name** | `code2k26-api` |
   | **Root Directory** | `backend` |
   | **Runtime** | Python 3 |
   | **Build Command** | `pip install -r requirements.txt && python manage.py migrate && python manage.py populate_events && python manage.py collectstatic --noinput` |
   | **Start Command** | `gunicorn config.wsgi:application --bind 0.0.0.0:$PORT` |
   | **Instance Type** | Free |

4. Scroll down to **Environment Variables** and add these:

   | Key | Value |
   |-----|-------|
   | `SECRET_KEY` | *(paste the key you generated in step 2)* |
   | `DEBUG` | `False` |
   | `ALLOWED_HOSTS` | `code2k26-api.onrender.com,api.yourdomain.com` |
   | `CORS_ALLOWED_ORIGINS` | `https://yourdomain.com,https://www.yourdomain.com` |
   | `FRONTEND_URL` | `https://yourdomain.com` |
   | `ADMIN_PASSWORD` | *(use something strong to protect admin panel)* |
   | `EMAIL_BACKEND` | `django.core.mail.backends.smtp.EmailBackend` |
   | `EMAIL_HOST` | `smtp.gmail.com` |
   | `EMAIL_PORT` | `587` |
   | `EMAIL_USE_TLS` | `True` |
   | `EMAIL_HOST_USER` | `your-club-email@gmail.com` |
   | `EMAIL_HOST_PASSWORD` | *(Wait for Part 3 to get this)* |
   | `DEFAULT_FROM_EMAIL` | `code2k26@yourdomain.com` |
   | `GOOGLE_SHEETS_SPREADSHEET_ID`| *(Wait for Part 4 to get this)* |
   | `GOOGLE_SHEETS_CREDENTIALS_JSON`| *(Wait for Part 4 to get this)* |

5. Click **Create Web Service**. Let it deploy.

---

## Part 2: Prevent Render Free Tier Spindown (UptimeRobot)

Render's free tier goes to sleep after 15 minutes of inactivity. To keep your API fast and responsive 24/7 during the registration month:

1. Go to [uptimerobot.com](https://uptimerobot.com/) and sign up for a free account.
2. Click **Add New Monitor**.
3. Settings:
   - **Monitor Type:** HTTP(s)
   - **Friendly Name:** code2k26 API Keep-Alive
   - **URL (or IP):** `https://code2k26-api.onrender.com/api/events/` (Or your custom API domain)
   - **Monitoring Interval:** 14 minutes
4. Click **Create Monitor**. 
*Now UptimeRobot will ping your server every 14 minutes, completely preventing the 15-minute sleep timeout.*

---

## Part 3: Gmail SMTP Setup (For Password Resets)

You need to allow the server to send password reset emails using your club's Gmail account.

1. Go to [myaccount.google.com/security](https://myaccount.google.com/security) while logged into your club's Gmail.
2. Scroll to "How you sign in to Google" and ensure **2-Step Verification** is ON.
3. Use the search bar at the top of the Google Account page and type **"App passwords"**. Click on it.
4. Give it a name like `code2k26-prod`.
5. Click **Create/Generate**.
6. Google will give you a **16-character password** (e.g., `abcd efgh ijkl mnop`).
7. Go back to your Render Dashboard → Service → Environment Variables.
8. Set `EMAIL_HOST_PASSWORD` to this 16-character string (without spaces: `abcdefghijklmnop`).

---

## Part 4: Google Sheets Setup (Highly Detailed)

To let the backend modify a spreadsheet, you must generate a *Service Account* (a bot user).

### Step 1: Create a Google Cloud Project & Enable APIs
1. Go to the [Google Cloud Console](https://console.cloud.google.com/).
2. In the top nav bar, click the project dropdown and click **New Project**.
3. Name it `code2k26-reg` and click **Create**. Ensure it is selected at the top.
4. Go to **APIs & Services** (left menu) → **Library**.
5. Search for **Google Sheets API** → Click it → Click **Enable**.
6. Go back to Library → Search for **Google Drive API** → Click it → Click **Enable**.

### Step 2: Create the Service Account
1. Go to **APIs & Services** → **Credentials**.
2. Click **+ CREATE CREDENTIALS** at the top → select **Service account**.
3. **Name:** `sheets-bot`. Click **Create and Continue**.
4. Skip the role selection (you don't need one) and click **Done**.

### Step 3: Get the JSON Key
1. At the bottom of the Credentials page, under "Service Accounts", click the email address of the bot you just created (it will end in `...iam.gserviceaccount.com`).
2. Go to the **KEYS** tab at the top.
3. Click **ADD KEY** → **Create new key**.
4. Choose **JSON** and click **Create**. A file will download to your computer.

### Step 4: Share your Spreadsheet with the Bot
1. Open the JSON file you downloaded in a text editor like Notepad or VS Code.
2. Find the line that says `"client_email": "sheets-bot@code2k26...iam.gserviceaccount.com"`. Copy that email address.
3. Open your actual Google Sheet where you want the data.
4. Click the big green **Share** button top right.
5. Paste the `client_email` into the box, make sure they are an **Editor**, and click Send.
6. Look at the URL of your spreadsheet. It looks like:
   `https://docs.google.com/spreadsheets/d/`**`1BxiMVs0X_abc123...`**`/edit#gid=0`
7. Copy that middle part — that is your `GOOGLE_SHEETS_SPREADSHEET_ID`.

### Step 5: Save to Render Variables
1. Go to Render Dashboard → Environment Variables.
2. Set `GOOGLE_SHEETS_SPREADSHEET_ID` to the ID from Step 4.6.
3. To set `GOOGLE_SHEETS_CREDENTIALS_JSON`, you need the JSON file as **one continuous line** of text. Open a terminal where your downloaded JSON is and run:
   ```bash
   python -c "import json; print(json.dumps(json.load(open('DOWNLOADED_FILENAME.json'))))"
   ```
4. Copy the output and paste it as the value for `GOOGLE_SHEETS_CREDENTIALS_JSON` on Render.

---

## Part 5: Frontend Deployment (Vercel)

### Step 1: Deploy to Vercel
1. Go to [vercel.com](https://vercel.com) → Sign up with GitHub.
2. Click **Add New → Project**.
3. Import your `regsysfor2k26` repo.
4. Expand the **"Build and Output Settings"** section just to verify:
   - Framework Preset should be **Create React App**.
   - Root Directory should be typed as `frontend`.
5. Expand **Environment Variables**:
   ```
   REACT_APP_API_URL | https://code2k26-api.onrender.com/api
   ```
   *(If you set up a custom domain for your API in Part 6, use that instead)*
6. Click **Deploy**. Vercel will build and host it securely.

---

## Part 6: Custom Domains (Optional but Recommended)

### Frontend (User-facing)
1. In Vercel, go to Project → **Settings → Domains**.
2. Type `yourdomain.com` and hit Add. 
3. Vercel will show you the exact DNS records (A Record: `76.76.21.21` or a CNAME) you need to paste into your domain provider (GoDaddy, Namecheap, Cloudflare, etc).

### Backend (API)
1. In Render, go to Web Service → **Settings → Custom Domains**.
2. Type `api.yourdomain.com` and hit Add.
3. Render will give you a CNAME record (e.g., `code2k26-api.onrender.com`). Add this CNAME record to your domain provider.
4. **Important**: Go to Render Environment Variables and update `ALLOWED_HOSTS` to include `api.yourdomain.com` so Django accepts the traffic. Update Vercel's `REACT_APP_API_URL` to point to `https://api.yourdomain.com/api` as well.

---

## Part 7: Security Summary & Verification

### Built-in Defenses
- **Admin Password:** Protected by `ADMIN_PASSWORD` (not stored in database).
- **Brute Force:** Login attempts are throttled at 10 requests per minute per IP.
- **Tokens:** JWTs expire rapidly (30 min) and automatically rotate.
- **SQL Injection/XSS:** Handled natively by Django ORM and React.

### Zero-Day Checklist (Before Opening Registrations)
```
[ ] Render Environment Variables match this guide exactly.
[ ] Your UptimeRobot monitor is green and tracking.
[ ] You can do a full signup flow on the live Vercel URL.
[ ] The signup flow successfully writes to the Google Sheet.
[ ] You can access the Admin Dashboard using the strong ADMIN_PASSWORD.
[ ] The 'Forgot Password' flow successfully delivers an email via Gmail SMTP.
```
