# Google API Setup Guide

This guide will help you set up Google API credentials for the Google Search Console and Google Sheets features.

## Prerequisites

- Python 3.11 or 3.12 installed
- Google account with access to Google Search Console and/or Google Sheets

## Step 1: Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Select a project" → "New Project"
3. Enter project name: `SERP Checker App`
4. Click "Create"

## Step 2: Enable Required APIs

1. In the Google Cloud Console, go to "APIs & Services" → "Library"
2. Search for and enable the following APIs:
   - **Google Search Console API**
   - **Google Sheets API**
   - **Google Drive API**

## Step 3: Create OAuth 2.0 Credentials

1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "OAuth client ID"
3. If prompted, configure the OAuth consent screen:
   - User Type: **External**
   - App name: `SERP Checker App`
   - User support email: Your email
   - Developer contact: Your email
   - Click "Save and Continue"
   - Scopes: Skip this step (click "Save and Continue")
   - Test users: Add your email address
   - Click "Save and Continue"

4. Create OAuth Client ID:
   - Application type: **Web application**
   - Name: `SERP Checker Web Client`
   - Authorized redirect URIs: Add these URLs:
     - `http://localhost:5000/oauth-callback`
     - `http://localhost:3000/oauth-callback`
   - Click "Create"

5. Download the credentials:
   - Click the download icon (⬇) next to your newly created OAuth client
   - Save the file as `credentials.json` in the `backend` folder

## Step 4: Configure Environment Variables

1. Open `backend/.env` (create it if it doesn't exist)
2. Add the following:

```
AUTH_EMAIL=safeerabbas.624@gmail.com
AUTH_PASSWORD=password123
SECRET_KEY=your-secret-key-here
GOOGLE_REDIRECT_URI=http://localhost:5000/oauth-callback
```

## Step 5: Install Python 3.11 and Dependencies

1. Download Python 3.11.10 from: https://www.python.org/downloads/release/python-31110/
2. Install Python 3.11 (make sure to check "Add Python to PATH")
3. Verify installation:
   ```powershell
   py -3.11 --version
   ```

4. Install dependencies with Python 3.11:
   ```powershell
   cd backend
   py -3.11 -m pip install -r requirements.txt
   ```

## Step 6: Run the Application

1. Start the backend with Python 3.11:
   ```powershell
   cd backend
   py -3.11 -u app.py
   ```

2. Start the frontend (in a separate terminal):
   ```powershell
   npm run dev
   ```

## Step 7: Authorize the Application

### For Google Search Console:
1. Go to http://localhost:3000/google-console
2. Click "Authorize with Google"
3. Sign in with your Google account
4. Grant the requested permissions
5. You'll be redirected back to the app

### For Google Sheets:
1. Go to http://localhost:3000/sheets-checker
2. Click "Authorize with Google"
3. Sign in with your Google account
4. Grant the requested permissions
5. You'll be redirected back to the app

## Troubleshooting

### "Access blocked: This app's request is invalid"
- Make sure you added your email as a test user in the OAuth consent screen
- Verify the redirect URIs are correctly configured

### "credentials.json not found"
- Make sure the file is in the `backend` folder
- Check the file name is exactly `credentials.json`

### "Module not found" errors
- Make sure you're using Python 3.11: `py -3.11 -u app.py`
- Reinstall dependencies: `py -3.11 -m pip install -r requirements.txt`

## Security Notes

- Never commit `credentials.json` to version control
- Keep your `.env` file secure
- For production, use proper secret management

