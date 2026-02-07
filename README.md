# SERP Checker & SEO Tools

A comprehensive multi-page authenticated web application for SEO professionals featuring Local SERP Checker, Google Search Console integration, and Google Sheets Link Checker.

## Features

### 🔐 Authentication
- Secure sign-in with hardcoded credentials
- Session-based authentication
- Protected routes

**Demo Credentials:**
- Email: `safeerabbas.624@gmail.com`
- Password: `password123`

### 📊 Page 1: Local SERP Checker (Home Page)
- Generate localized Google Search and Google Maps URLs
- 10 pages for Google Search (start: 0, 10, 20, ..., 90)
- 10 pages for Google Maps (start: 0, 20, 40, ..., 180)
- Scrape top 10 organic search results (avoiding social media)
- Extract and analyze:
  - Title tags
  - Meta descriptions
  - Headings (H1-H6)
  - HTML content
- Calculate keyword density for all fields
- Compare custom URLs with top results
- Search history with detailed results

### 🔍 Page 2: Google Search Console Dashboard
- OAuth2 integration with Google Search Console API
- Fetch ALL pages without 1,000-page limit
- Display comprehensive metrics:
  - Total clicks, impressions, CTR, position
  - Query, page, country, and device performance
- Automatic rate limit handling
- Date range filtering

### 📝 Page 3: Google Sheets Link Checker
- Google Sheets API integration
- Select input/output sheets from Google Drive
- Column header mapping
- Automated link checking with SeleniumBase
- HTTP error detection (400, 401, 403, 404, 500, etc.)
- Write errors to output sheet

## Tech Stack

### Backend
- **Framework:** Flask (Python)
- **Database:** SQLite (development) / PostgreSQL (production)
- **Scraping:** SeleniumBase
- **APIs:** Google Search Console API, Google Sheets API
- **Authentication:** Flask-Session with bcrypt

### Frontend
- **Framework:** Next.js 14 with TypeScript
- **Styling:** Tailwind CSS
- **State Management:** React Context API
- **HTTP Client:** Fetch API

## Project Structure

```
abbas_project/
├── backend/
│   ├── app.py                 # Flask application entry point
│   ├── models.py              # Database models
│   ├── requirements.txt       # Python dependencies
│   ├── routes/
│   │   ├── auth.py           # Authentication routes
│   │   ├── serp_checker.py   # SERP checker routes
│   │   ├── google_console.py # Google Search Console routes
│   │   └── sheets_checker.py # Sheets checker routes
│   └── utils/
│       ├── url_generator.py  # URL generation utilities
│       ├── keyword_density.py # Keyword density calculator
│       └── scraper.py        # SeleniumBase scraper
├── frontend/
│   ├── app/
│   │   ├── page.tsx          # Home page (SERP Checker)
│   │   ├── signin/           # Sign-in page
│   │   ├── google-console/   # Google Console page
│   │   └── sheets-checker/   # Sheets Checker page
│   ├── components/
│   │   ├── Navigation.tsx    # Navigation component
│   │   ├── SERPChecker.tsx   # Main SERP checker component
│   │   └── serp/             # SERP sub-components
│   └── lib/
│       └── auth-context.tsx  # Authentication context
└── README.md
```

## Setup Instructions

### Prerequisites
- Python 3.9+
- Node.js 18+
- Google Cloud Project with Search Console and Sheets APIs enabled

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file:
```bash
cp .env.example .env
```

5. Update `.env` with your configuration:
```env
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///serp_checker.db
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
GOOGLE_REDIRECT_URI=http://localhost:5000/oauth2callback
```

6. Download Google API credentials:
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create OAuth 2.0 credentials
   - Download as `credentials.json` and place in `backend/` directory

7. Run the Flask application:
```bash
python app.py
```

The backend will run on `http://localhost:5000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. The `.env.local` file is already configured:
```env
NEXT_PUBLIC_API_URL=http://localhost:5000
```

4. Run the development server:
```bash
npm run dev
```

The frontend will run on `http://localhost:3000`

## Usage

1. **Sign In:**
   - Navigate to `http://localhost:3000`
   - You'll be redirected to the sign-in page
   - Use the demo credentials to sign in

2. **SERP Checker:**
   - Enter a keyword (e.g., "cleaning")
   - Enter a location (e.g., "Chicago, IL")
   - Click "Generate Search Links"
   - Click on any generated link to open in a new tab
   - The scraper will automatically extract data

3. **Google Search Console:**
   - Navigate to the "Search Console" tab
   - Click "Authorize with Google"
   - Select your property
   - Choose date range
   - Fetch data (bypasses 1,000-page limit)

4. **Link Checker:**
   - Navigate to the "Link Checker" tab
   - Authorize with Google
   - Select input and output sheets
   - Map columns
   - Run link checker

## API Endpoints

### Authentication
- `POST /api/auth/signin` - Sign in
- `POST /api/auth/signout` - Sign out
- `GET /api/auth/check` - Check authentication status

### SERP Checker
- `POST /api/serp/generate-urls` - Generate search URLs
- `POST /api/serp/scrape-google` - Scrape Google search results
- `POST /api/serp/scrape-maps` - Scrape Google Maps results
- `GET /api/serp/history` - Get search history
- `GET /api/serp/history/<id>` - Get search details

### Google Search Console
- `GET /api/gsc/auth-url` - Get OAuth URL
- `POST /api/gsc/oauth-callback` - Handle OAuth callback
- `GET /api/gsc/sites` - List sites
- `POST /api/gsc/data` - Fetch search analytics data

### Sheets Checker
- `GET /api/sheets/auth-url` - Get OAuth URL
- `POST /api/sheets/oauth-callback` - Handle OAuth callback
- `GET /api/sheets/list-sheets` - List Google Sheets
- `POST /api/sheets/get-headers` - Get sheet headers
- `POST /api/sheets/check-links` - Check links

## Development Notes

- The application uses session-based authentication with secure cookies
- SeleniumBase runs in undetected Chrome mode to avoid bot detection
- Google API rate limits are automatically handled with retry logic
- All scraped data is stored in the database for historical analysis

## Future Enhancements

- [ ] Implement background task processing with Celery
- [ ] Add Redis for session storage
- [ ] Deploy to production (Docker + Kubernetes)
- [ ] Add more scraping options and filters
- [ ] Implement data export functionality
- [ ] Add charts and visualizations for Search Console data
- [ ] Implement bulk URL checking
- [ ] Add email notifications for completed tasks

## License

MIT License - feel free to use this project for your own purposes.

