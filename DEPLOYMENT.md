# Deployment Guide

This guide covers deploying the SERP Checker & SEO Tools application to production.

## 🐳 Docker Deployment (Recommended)

### Prerequisites
- Docker and Docker Compose installed
- Google Cloud credentials configured
- Domain name (optional)

### Step 1: Create Docker Files

**backend/Dockerfile:**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    chromium \
    chromium-driver \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 5000

# Run the application
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "app:app"]
```

**frontend/Dockerfile:**
```dockerfile
FROM node:18-alpine AS builder

WORKDIR /app

# Copy package files
COPY package*.json ./
RUN npm ci

# Copy application code
COPY . .

# Build the application
RUN npm run build

# Production image
FROM node:18-alpine

WORKDIR /app

COPY --from=builder /app/.next ./.next
COPY --from=builder /app/node_modules ./node_modules
COPY --from=builder /app/package.json ./package.json
COPY --from=builder /app/public ./public

EXPOSE 3000

CMD ["npm", "start"]
```

**docker-compose.yml:**
```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: serp_checker
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  backend:
    build: ./backend
    environment:
      DATABASE_URL: postgresql://postgres:${DB_PASSWORD}@postgres:5432/serp_checker
      REDIS_URL: redis://redis:6379/0
      SECRET_KEY: ${SECRET_KEY}
      GOOGLE_CLIENT_ID: ${GOOGLE_CLIENT_ID}
      GOOGLE_CLIENT_SECRET: ${GOOGLE_CLIENT_SECRET}
      GOOGLE_REDIRECT_URI: ${GOOGLE_REDIRECT_URI}
    volumes:
      - ./backend:/app
      - ./backend/credentials.json:/app/credentials.json
    ports:
      - "5000:5000"
    depends_on:
      - postgres
      - redis

  frontend:
    build: ./frontend
    environment:
      NEXT_PUBLIC_API_URL: ${NEXT_PUBLIC_API_URL}
    ports:
      - "3000:3000"
    depends_on:
      - backend

volumes:
  postgres_data:
```

### Step 2: Environment Variables

Create `.env` file in the root directory:

```env
# Database
DB_PASSWORD=your-secure-password

# Backend
SECRET_KEY=your-secret-key-here
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
GOOGLE_REDIRECT_URI=https://yourdomain.com/oauth2callback

# Frontend
NEXT_PUBLIC_API_URL=https://api.yourdomain.com
```

### Step 3: Deploy

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## ☁️ Cloud Deployment Options

### Option 1: AWS (EC2 + RDS)

1. **Launch EC2 Instance:**
   - Ubuntu 22.04 LTS
   - t3.medium or larger
   - Security groups: Allow ports 80, 443, 22

2. **Set up RDS PostgreSQL:**
   - PostgreSQL 15
   - db.t3.micro for testing
   - Enable automatic backups

3. **Install Docker on EC2:**
```bash
sudo apt update
sudo apt install docker.io docker-compose -y
sudo usermod -aG docker ubuntu
```

4. **Deploy Application:**
```bash
git clone your-repo
cd abbas_project
# Configure .env
docker-compose up -d
```

5. **Set up Nginx:**
```bash
sudo apt install nginx -y
```

**Nginx config (/etc/nginx/sites-available/serp-checker):**
```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }

    location /api {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

6. **Enable SSL with Let's Encrypt:**
```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d yourdomain.com
```

### Option 2: Vercel (Frontend) + Heroku (Backend)

**Frontend on Vercel:**
1. Push code to GitHub
2. Import project in Vercel
3. Set environment variables
4. Deploy

**Backend on Heroku:**
1. Create Heroku app
2. Add PostgreSQL addon
3. Set environment variables
4. Deploy:
```bash
heroku login
cd backend
git init
heroku git:remote -a your-app-name
git add .
git commit -m "Deploy"
git push heroku main
```

### Option 3: DigitalOcean App Platform

1. Create new app
2. Connect GitHub repository
3. Configure components:
   - Frontend: Next.js
   - Backend: Python
   - Database: PostgreSQL
4. Set environment variables
5. Deploy

## 🔒 Production Checklist

### Security
- [ ] Change default credentials
- [ ] Use strong SECRET_KEY
- [ ] Enable HTTPS/SSL
- [ ] Set up firewall rules
- [ ] Configure CORS properly
- [ ] Use environment variables for secrets
- [ ] Enable rate limiting
- [ ] Set up monitoring and alerts

### Performance
- [ ] Enable Redis caching
- [ ] Configure CDN for static assets
- [ ] Optimize database queries
- [ ] Set up database connection pooling
- [ ] Enable gzip compression
- [ ] Implement background task queue (Celery)

### Monitoring
- [ ] Set up application logging
- [ ] Configure error tracking (Sentry)
- [ ] Set up uptime monitoring
- [ ] Configure database backups
- [ ] Set up performance monitoring

### Database
- [ ] Run migrations
- [ ] Set up automated backups
- [ ] Configure connection pooling
- [ ] Optimize indexes
- [ ] Set up read replicas (if needed)

## 📊 Scaling Considerations

### Horizontal Scaling
- Use load balancer (AWS ALB, Nginx)
- Run multiple backend instances
- Use Redis for session storage
- Implement Celery for background tasks

### Vertical Scaling
- Increase server resources
- Optimize database queries
- Add database indexes
- Use caching strategically

## 🔧 Maintenance

### Regular Tasks
- Monitor error logs
- Review performance metrics
- Update dependencies
- Backup database
- Review security patches

### Updates
```bash
# Pull latest code
git pull origin main

# Rebuild and restart
docker-compose down
docker-compose build
docker-compose up -d
```

## 🆘 Troubleshooting

### Common Issues

**Database connection errors:**
- Check DATABASE_URL is correct
- Verify PostgreSQL is running
- Check firewall rules

**OAuth not working:**
- Update redirect URIs in Google Console
- Verify credentials.json is present
- Check GOOGLE_REDIRECT_URI matches

**Scraping fails:**
- Ensure Chrome/Chromium is installed
- Check SeleniumBase version
- Verify network connectivity

## 📝 Environment Variables Reference

### Backend
- `SECRET_KEY` - Flask secret key
- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `GOOGLE_CLIENT_ID` - Google OAuth client ID
- `GOOGLE_CLIENT_SECRET` - Google OAuth client secret
- `GOOGLE_REDIRECT_URI` - OAuth redirect URI

### Frontend
- `NEXT_PUBLIC_API_URL` - Backend API URL

---

For development setup, see [QUICKSTART.md](QUICKSTART.md)

