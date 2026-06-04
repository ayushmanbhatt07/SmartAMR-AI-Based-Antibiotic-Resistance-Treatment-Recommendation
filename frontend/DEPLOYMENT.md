# Production Deployment Guide

## SmartAMR Frontend Deployment

This guide covers deploying the SmartAMR frontend to production.

## Pre-Deployment Checklist

- [ ] Backend API is live and accessible
- [ ] Environment variables configured for production
- [ ] SSL certificate ready (HTTPS)
- [ ] CDN/storage configured for assets
- [ ] Error tracking service (Sentry) configured
- [ ] Analytics service configured
- [ ] Database backups enabled
- [ ] Monitoring and alerting set up

## Option 1: Docker Deployment

### Build Docker Image

```dockerfile
FROM node:20-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci --legacy-peer-deps
COPY . .
RUN npm run build:prod

FROM node:20-alpine
WORKDIR /app
RUN npm install -g serve
COPY --from=builder /app/dist ./dist
EXPOSE 5173
ENV NODE_ENV=production
HEALTHCHECK --interval=30s --timeout=3s --start-period=40s --retries=3 \
  CMD node -e "require('http').get('http://localhost:5173', (r) => {if (r.statusCode !== 200) throw new Error(r.statusCode)})"
CMD ["serve", "-s", "dist", "-l", "5173"]
```

### Docker Compose

```yaml
version: '3.8'

services:
  frontend:
    build: ./frontend
    ports:
      - "5173:5173"
    environment:
      - VITE_API_URL=http://backend:8000
    depends_on:
      - backend
    restart: unless-stopped

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=mysql://user:pass@db:3306/smartamr
    depends_on:
      - db
    restart: unless-stopped

  db:
    image: mysql:8.0
    environment:
      - MYSQL_ROOT_PASSWORD=rootpass
      - MYSQL_DATABASE=smartamr
    volumes:
      - mysql_data:/var/lib/mysql
    restart: unless-stopped

volumes:
  mysql_data:
```

## Option 2: Vercel Deployment

### 1. Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin <your-repo-url>
git push -u origin main
```

### 2. Configure Vercel
- Go to https://vercel.com
- Click "New Project"
- Import from GitHub
- Configure environment variables:
  - `VITE_API_URL`: Your production API URL

### 3. Deploy
```bash
npm install -g vercel
vercel --prod
```

## Option 3: AWS Amplify

### 1. Connect GitHub Repository
- Go to AWS Amplify Console
- Click "New App" > "Host web app"
- Select GitHub and authorize
- Select repository and branch

### 2. Configure Build Settings
```yaml
version: 1
frontend:
  phases:
    preBuild:
      commands:
        - npm ci
    build:
      commands:
        - npm run build:prod
  artifacts:
    baseDirectory: dist
    files:
      - '**/*'
  cache:
    paths:
      - node_modules/**/*
```

### 3. Environment Variables
Set in Amplify Console:
- `VITE_API_URL`: Production API URL

## Option 4: Nginx + PM2

### 1. Build Application
```bash
npm run build:prod
```

### 2. Install PM2
```bash
npm install -g pm2
```

### 3. Serve with PM2
```bash
pm2 serve ./dist 5173 --name "smartamr-frontend"
pm2 save
pm2 startup
```

### 4. Nginx Configuration
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:5173;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }

    # API Proxy
    location /api/ {
        proxy_pass http://your-backend.com/;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## Option 5: Heroku

### 1. Create Procfile
```
web: npm run preview
```

### 2. Create heroku.yml
```yaml
build:
  docker:
    web: Dockerfile
run:
  web: npm run preview
```

### 3. Deploy
```bash
heroku login
heroku create your-app-name
heroku config:set VITE_API_URL=https://your-api.com
git push heroku main
```

## Security Best Practices

### 1. Environment Variables
- Never commit `.env.production`
- Use service vaults (AWS Secrets Manager, HashiCorp Vault)
- Rotate secrets regularly

### 2. CORS Configuration
Frontend should only accept requests from your backend:

```typescript
// Backend CORS config
CORS_ORIGINS=https://your-domain.com
```

### 3. HTTPS
- Always use HTTPS in production
- Use SSL/TLS certificates
- Enable HSTS headers

### 4. Content Security Policy
```nginx
add_header Content-Security-Policy "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'";
```

### 5. Rate Limiting
```nginx
limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
limit_req zone=api burst=20 nodelay;
```

## Performance Optimization

### 1. Enable Gzip Compression
```nginx
gzip on;
gzip_types text/plain text/css text/xml text/javascript application/x-javascript application/xml+rss;
gzip_vary on;
```

### 2. Cache Static Assets
```nginx
location ~* \.(js|css|png|jpg|jpeg|svg)$ {
    expires 1y;
    add_header Cache-Control "public, immutable";
}
```

### 3. Service Worker (Optional)
```bash
npm install workbox-cli --save-dev
workbox generateSW workbox.config.js
```

### 4. Code Splitting
Already enabled in `vite.config.ts`

### 5. Image Optimization
- Use WebP format
- Lazy load images
- CDN delivery (CloudFlare, AWS CloudFront)

## Monitoring & Logging

### 1. Server Logs
```bash
pm2 logs smartamr-frontend
```

### 2. Sentry Integration
```typescript
import * as Sentry from "@sentry/react";

Sentry.init({
  dsn: "your-sentry-dsn",
  environment: import.meta.env.MODE,
  tracesSampleRate: 1.0,
});
```

### 3. Application Performance Monitoring
- New Relic
- Datadog 
- Elastic APM

### 4. Uptime Monitoring
- Pingdom
- StatusPage.io
- Uptime Robot

## Rollback Procedure

### Docker
```bash
docker run -d -p 5173:5173 smartamr:v1.0.0  # Previous version
```

### Vercel
- Automatic rollback from Deployments tab

### AWS Amplify
- Choose previous build from Deployments

### Heroku
```bash
heroku releases
heroku rollback v123
```

## Post-Deployment

1. **Smoke Tests**
   - Load home page
   - Test login flow
   - Create new prediction
   - View results
   - Chat with AI

2. **Performance Tests**
   ```bash
   npm install -g lighthouse
   lighthouse https://your-domain.com --view
   ```

3. **Security Scan**
   ```bash
   npm audit
   ```

4. **Monitor Error Rates**
   - Check Sentry dashboard
   - Review server logs
   - Monitor API response times

5. **User Feedback**
   - Gather feedback from pilot users
   - Monitor analytics
   - Track conversion metrics

## Troubleshooting

### 404 on Refresh
Ensure server redirects all routes to `index.html`:

```nginx
location / {
    try_files $uri /index.html;
}
```

### CORS Errors
Check backend CORS configuration and ensure frontend URL is whitelisted

### Slow Loads
- Check bundle size: `npm run build:prod -- --analyze`
- Enable gzip compression
- Use CDN for assets
- Check database query performance

### Memory Issues
```bash
# Increase Node memory
NODE_OPTIONS=--max-old-space-size=4096
```

## Reference URLs

- [Vite Deployment Guide](https://vitejs.dev/guide/static-deploy.html)
- [Docker Best Practices](https://docs.docker.com/develop/dev-best-practices/)
- [Nginx Configuration](https://nginx.org/en/docs/)
- [React Production Optimization](https://react.dev/reference/react/StrictMode)

---

Choose the deployment option that best fits your infrastructure and requirements.
