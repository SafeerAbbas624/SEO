# Quick Start Guide

Get your SERP Checker & SEO Tools application running in minutes!

## 🚀 Quick Setup (5 minutes)

### Step 1: Install Backend Dependencies

```bash
cd backend
python -m venv venv

# On Windows:
venv\Scripts\activate

# On Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### Step 2: Configure Backend

Create a `.env` file in the `backend` directory:

```bash
# Copy the example file
cp .env.example .env
```

The default configuration will work for local development. You can use SQLite database initially.

### Step 3: Start Backend Server

```bash
# Make sure you're in the backend directory with venv activated
python app.py
```

You should see:
```
* Running on http://0.0.0.0:5000
```

### Step 4: Install Frontend Dependencies

Open a **new terminal** window:

```bash
cd frontend
npm install
```

### Step 5: Start Frontend Server

```bash
npm run dev
```

You should see:
```
- Local:        http://localhost:3000
```

### Step 6: Access the Application

1. Open your browser and go to: **http://localhost:3000**
2. You'll be redirected to the sign-in page
3. Use these credentials:
   - **Email:** `safeerabbas.624@gmail.com`
   - **Password:** `password123`
4. Click "Sign In"

## ✅ You're Ready!

You should now see the **Local SERP Checker** home page.

## 🎯 Try It Out

### Test the SERP Checker:

1. Enter a keyword: `cleaning`
2. Enter a location: `Chicago, IL`
3. Click "Generate Search Links"
4. You'll see 10 Google Search links and 10 Google Maps links
5. Click any link to open it in a new tab

### View Search History:

1. Click the "History" tab
2. See all your previous searches
3. Click "View Details" to see scraped data

## 🔧 Optional: Google API Setup

To use **Google Search Console** and **Google Sheets Link Checker**, you need to set up Google API credentials:

### 1. Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable these APIs:
   - Google Search Console API
   - Google Sheets API
   - Google Drive API

### 2. Create OAuth 2.0 Credentials

1. Go to "Credentials" in your Google Cloud Project
2. Click "Create Credentials" → "OAuth 2.0 Client ID"
3. Choose "Web application"
4. Add authorized redirect URIs:
   - `http://localhost:5000/oauth2callback`
5. Download the credentials as `credentials.json`
6. Place `credentials.json` in the `backend/` directory

### 3. Update .env File

```env
GOOGLE_CLIENT_ID=your-client-id-here
GOOGLE_CLIENT_SECRET=your-client-secret-here
GOOGLE_REDIRECT_URI=http://localhost:5000/oauth2callback
```

### 4. Restart Backend

```bash
# Stop the backend (Ctrl+C)
# Start it again
python app.py
```

Now you can use all features including Google Search Console and Sheets Checker!

## 📝 Common Issues

### Backend won't start?

**Error:** `ModuleNotFoundError: No module named 'flask'`

**Solution:** Make sure your virtual environment is activated:
```bash
# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### Frontend won't start?

**Error:** `Cannot find module 'next'`

**Solution:** Install dependencies:
```bash
cd frontend
npm install
```

### Can't sign in?

**Error:** "Authentication required" or CORS errors

**Solution:** 
1. Make sure backend is running on port 5000
2. Make sure frontend is running on port 3000
3. Check that `.env.local` in frontend has:
   ```
   NEXT_PUBLIC_API_URL=http://localhost:5000
   ```

### Database errors?

**Error:** `OperationalError: no such table`

**Solution:** The database tables are created automatically. If you see this error:
1. Stop the backend
2. Delete `backend/serp_checker.db` if it exists
3. Start the backend again - tables will be recreated

## 🎓 Next Steps

1. **Explore the SERP Checker:**
   - Try different keywords and locations
   - Check the search history
   - View detailed results

2. **Set up Google APIs:**
   - Follow the optional setup above
   - Test Google Search Console integration
   - Try the Link Checker

3. **Customize:**
   - Modify the hardcoded credentials in `backend/.env`
   - Adjust scraping settings in `backend/utils/scraper.py`
   - Customize the UI in `frontend/components/`

## 📚 Documentation

For detailed information, see:
- [README.md](README.md) - Full documentation
- [Backend API Documentation](backend/README.md) - API endpoints
- [Frontend Components](frontend/README.md) - Component structure

## 🆘 Need Help?

If you encounter any issues:
1. Check the terminal output for error messages
2. Verify all dependencies are installed
3. Make sure both backend and frontend are running
4. Check that ports 3000 and 5000 are not in use by other applications

Happy SEO analyzing! 🚀

