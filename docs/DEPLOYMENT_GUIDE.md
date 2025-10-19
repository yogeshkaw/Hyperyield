# HyperYield Deployment Guide

## 🚀 Complete Deployment Guide for HyperYield Platform

This guide covers deploying both the backend (FastAPI) and frontend (Next.js) for the HyperYield DeFi platform.

---

## 📋 Prerequisites

### Required
- **Node.js** >= 18.0.0
- **Python** >= 3.11
- **PostgreSQL** >= 14 (for production)
- **Redis** >= 7.0 (for caching)
- **Git** for version control

### Optional
- **Docker** & **Docker Compose** (recommended)
- **nginx** (for reverse proxy)
- **pm2** (for Node.js process management)

---

## 🏗️ Architecture Overview

```
Production Architecture:
┌─────────────────────────────────────────────┐
│           Load Balancer / CDN               │
│              (Cloudflare/Vercel)            │
└─────────────────────────────────────────────┘
                    │
        ┌───────────┴───────────┐
        │                       │
┌───────▼─────────┐   ┌────────▼────────┐
│   Frontend      │   │    Backend      │
│   Next.js       │   │    FastAPI      │
│   (Port 3000)   │   │   (Port 8000)   │
└─────────────────┘   └─────────────────┘
                              │
                    ┌─────────┴─────────┐
                    │                   │
            ┌───────▼──────┐   ┌────────▼────────┐
            │  PostgreSQL  │   │     Redis       │
            │  (Port 5432) │   │   (Port 6379)   │
            └──────────────┘   └─────────────────┘
```

---

## 🔧 Environment Setup

### 1. Backend Configuration

Create `/backend/.env`:

```bash
# Backend Environment Configuration

# Application
ENVIRONMENT=production
DEBUG=false
APP_NAME=HyperYield
APP_VERSION=1.0.0

# Server
HOST=0.0.0.0
PORT=8000
WORKERS=4

# Security
SECRET_KEY=your-super-secret-key-change-in-production
JWT_SECRET=your-jwt-secret-key-change-in-production
ALLOWED_ORIGINS=https://hyperyield.io,https://www.hyperyield.io

# Database
DATABASE_URL=postgresql://hyperyield:password@localhost:5432/hyperyield
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=10

# Redis
REDIS_URL=redis://localhost:6379/0
REDIS_MAX_CONNECTIONS=50

# MultiversX
MULTIVERSX_API_URL=https://api.multiversx.com
MULTIVERSX_GATEWAY_URL=https://gateway.multiversx.com
MULTIVERSX_CHAIN_ID=1

# Azure OpenAI (for AI agents)
AZURE_OPENAI_ENDPOINT=https://your-instance.openai.azure.com/
AZURE_OPENAI_API_KEY=your-azure-openai-key
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4
AZURE_OPENAI_API_VERSION=2024-02-15-preview

# Civic Pass
CIVIC_API_KEY=your-civic-api-key
CIVIC_GATEKEEPER_NETWORK=your-gatekeeper-network-address

# xExchange
XEXCHANGE_GRAPHQL_URL=https://graph.xexchange.com/graphql
XEXCHANGE_API_URL=https://api.xexchange.com

# Monitoring
SENTRY_DSN=your-sentry-dsn
LOG_LEVEL=INFO

# Rate Limiting
RATE_LIMIT_PER_MINUTE=60
RATE_LIMIT_BURST=100

# CORS
CORS_ALLOW_CREDENTIALS=true
CORS_MAX_AGE=3600
```

### 2. Frontend Configuration

Create `/frontend/.env.production`:

```bash
# Frontend Production Environment

# Backend API
NEXT_PUBLIC_API_URL=https://api.hyperyield.io

# MultiversX
NEXT_PUBLIC_MULTIVERSX_CHAIN=mainnet
NEXT_PUBLIC_MULTIVERSX_API=https://api.multiversx.com
NEXT_PUBLIC_MULTIVERSX_GATEWAY=https://gateway.multiversx.com

# Civic Pass
NEXT_PUBLIC_CIVIC_GATEKEEPER_NETWORK=your-gatekeeper-network

# Features
NEXT_PUBLIC_ENABLE_MULTI_DEX=true
NEXT_PUBLIC_ENABLE_AI_AGENTS=true
NEXT_PUBLIC_ENABLE_IDENTITY=true
NEXT_PUBLIC_ENABLE_REALTIME=true

# Analytics
NEXT_PUBLIC_VERCEL_ANALYTICS_ID=your-vercel-analytics-id
NEXT_PUBLIC_GA_ID=your-google-analytics-id

# WebSocket
NEXT_PUBLIC_WS_URL=wss://api.hyperyield.io/ws

# UI
NEXT_PUBLIC_DEFAULT_THEME=system
NEXT_PUBLIC_REFRESH_INTERVAL=60000
NEXT_PUBLIC_DEBUG=false
```

---

## 🐳 Docker Deployment (Recommended)

### 1. Create Docker Compose Configuration

Create `/docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  # PostgreSQL Database
  postgres:
    image: postgres:15-alpine
    container_name: hyperyield-postgres
    environment:
      POSTGRES_DB: hyperyield
      POSTGRES_USER: hyperyield
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    restart: unless-stopped
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U hyperyield"]
      interval: 10s
      timeout: 5s
      retries: 5

  # Redis Cache
  redis:
    image: redis:7-alpine
    container_name: hyperyield-redis
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data
    ports:
      - "6379:6379"
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  # Backend API
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: hyperyield-backend
    env_file:
      - ./backend/.env
    ports:
      - "8000:8000"
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
    volumes:
      - ./backend/logs:/app/logs

  # Frontend
  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
      args:
        - NEXT_PUBLIC_API_URL=${NEXT_PUBLIC_API_URL}
    container_name: hyperyield-frontend
    ports:
      - "3000:3000"
    depends_on:
      - backend
    restart: unless-stopped
    environment:
      - NODE_ENV=production

  # nginx Reverse Proxy
  nginx:
    image: nginx:alpine
    container_name: hyperyield-nginx
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf:ro
      - ./nginx/ssl:/etc/nginx/ssl:ro
      - ./nginx/logs:/var/log/nginx
    depends_on:
      - frontend
      - backend
    restart: unless-stopped

volumes:
  postgres_data:
  redis_data:

networks:
  default:
    name: hyperyield-network
```

### 2. Backend Dockerfile

Create `/backend/Dockerfile`:

```dockerfile
# Build stage
FROM python:3.11-slim as builder

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Runtime stage
FROM python:3.11-slim

WORKDIR /app

# Copy Python dependencies from builder
COPY --from=builder /root/.local /root/.local

# Copy application code
COPY . .

# Make sure scripts are executable
RUN chmod +x /app/scripts/*.sh || true

# Create non-root user
RUN useradd -m -u 1000 hyperyield && \
    chown -R hyperyield:hyperyield /app

USER hyperyield

# Set PATH
ENV PATH=/root/.local/bin:$PATH

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')"

# Run application
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

### 3. Frontend Dockerfile

Create `/frontend/Dockerfile`:

```dockerfile
# Dependencies stage
FROM node:18-alpine AS deps

WORKDIR /app

# Copy package files
COPY package.json package-lock.json* ./

# Install dependencies
RUN npm ci --only=production

# Builder stage
FROM node:18-alpine AS builder

WORKDIR /app

# Copy dependencies
COPY --from=deps /app/node_modules ./node_modules

# Copy source code
COPY . .

# Set build-time environment variables
ARG NEXT_PUBLIC_API_URL
ENV NEXT_PUBLIC_API_URL=$NEXT_PUBLIC_API_URL

# Build application
RUN npm run build

# Runner stage
FROM node:18-alpine AS runner

WORKDIR /app

# Set production environment
ENV NODE_ENV=production

# Create non-root user
RUN addgroup --system --gid 1001 nodejs && \
    adduser --system --uid 1001 nextjs

# Copy built application
COPY --from=builder /app/public ./public
COPY --from=builder --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=builder --chown=nextjs:nodejs /app/.next/static ./.next/static

USER nextjs

EXPOSE 3000

ENV PORT 3000

# Run application
CMD ["node", "server.js"]
```

### 4. nginx Configuration

Create `/nginx/nginx.conf`:

```nginx
events {
    worker_connections 1024;
}

http {
    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;
    limit_req_zone $binary_remote_addr zone=web_limit:10m rate=30r/s;

    # Upstream servers
    upstream backend {
        server backend:8000;
    }

    upstream frontend {
        server frontend:3000;
    }

    # HTTP redirect to HTTPS
    server {
        listen 80;
        server_name hyperyield.io www.hyperyield.io;

        location /.well-known/acme-challenge/ {
            root /var/www/certbot;
        }

        location / {
            return 301 https://$host$request_uri;
        }
    }

    # HTTPS server
    server {
        listen 443 ssl http2;
        server_name hyperyield.io www.hyperyield.io;

        # SSL configuration
        ssl_certificate /etc/nginx/ssl/fullchain.pem;
        ssl_certificate_key /etc/nginx/ssl/privkey.pem;
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers HIGH:!aNULL:!MD5;

        # Security headers
        add_header X-Frame-Options "SAMEORIGIN" always;
        add_header X-Content-Type-Options "nosniff" always;
        add_header X-XSS-Protection "1; mode=block" always;
        add_header Referrer-Policy "no-referrer-when-downgrade" always;

        # Frontend
        location / {
            limit_req zone=web_limit burst=50 nodelay;
            proxy_pass http://frontend;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection 'upgrade';
            proxy_set_header Host $host;
            proxy_cache_bypass $http_upgrade;
        }

        # Backend API
        location /api/ {
            limit_req zone=api_limit burst=20 nodelay;
            proxy_pass http://backend;
            proxy_http_version 1.1;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # WebSocket
        location /ws {
            proxy_pass http://backend;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "Upgrade";
            proxy_set_header Host $host;
        }
    }
}
```

### 5. Deploy with Docker Compose

```bash
# Build and start all services
docker-compose -f docker-compose.prod.yml up -d --build

# Check service health
docker-compose -f docker-compose.prod.yml ps

# View logs
docker-compose -f docker-compose.prod.yml logs -f

# Stop services
docker-compose -f docker-compose.prod.yml down
```

---

## 🖥️ Manual Deployment (Without Docker)

### Backend Deployment

```bash
# 1. Navigate to backend directory
cd backend

# 2. Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run database migrations
alembic upgrade head

# 5. Start the backend with Gunicorn
gunicorn src.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --access-logfile logs/access.log \
  --error-logfile logs/error.log \
  --log-level info
```

### Frontend Deployment

```bash
# 1. Navigate to frontend directory
cd frontend

# 2. Install dependencies
npm ci --only=production

# 3. Build the application
npm run build

# 4. Start the frontend
npm start

# Or use PM2 for process management
pm2 start npm --name "hyperyield-frontend" -- start
pm2 save
pm2 startup
```

---

## 🔒 SSL/TLS Configuration

### Using Let's Encrypt with Certbot

```bash
# Install Certbot
sudo apt-get install certbot python3-certbot-nginx

# Obtain SSL certificate
sudo certbot --nginx -d hyperyield.io -d www.hyperyield.io

# Auto-renewal (add to crontab)
0 12 * * * /usr/bin/certbot renew --quiet
```

---

## 📊 Monitoring & Logging

### 1. Application Monitoring

Create `/backend/src/middleware/monitoring.py`:

```python
from prometheus_client import Counter, Histogram, generate_latest
import time

# Metrics
REQUEST_COUNT = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint', 'status'])
REQUEST_DURATION = Histogram('http_request_duration_seconds', 'HTTP request duration')

@app.middleware("http")
async def monitor_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    duration = time.time() - start_time

    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=request.url.path,
        status=response.status_code
    ).inc()

    REQUEST_DURATION.observe(duration)

    return response

@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type="text/plain")
```

### 2. Log Aggregation

Use **Elasticsearch + Kibana** or **Grafana Loki** for centralized logging.

---

## 🚀 Deployment Checklist

### Pre-Deployment
- [ ] All environment variables configured
- [ ] SSL certificates obtained
- [ ] Database migrations tested
- [ ] Secrets rotated (JWT, API keys)
- [ ] CORS origins configured
- [ ] Rate limiting configured
- [ ] Backup strategy in place

### Deployment
- [ ] Build Docker images
- [ ] Run database migrations
- [ ] Start services
- [ ] Verify health checks
- [ ] Check logs for errors
- [ ] Test critical endpoints

### Post-Deployment
- [ ] Smoke test all features
- [ ] Monitor error rates
- [ ] Check performance metrics
- [ ] Verify SSL/TLS
- [ ] Test WebSocket connections
- [ ] Backup database

---

## 🔄 CI/CD Pipeline

### GitHub Actions Example

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run tests
        run: |
          cd backend
          pip install -r requirements.txt
          pytest

  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Deploy to server
        uses: appleboy/ssh-action@master
        with:
          host: ${{ secrets.SERVER_HOST }}
          username: ${{ secrets.SERVER_USER }}
          key: ${{ secrets.SERVER_SSH_KEY }}
          script: |
            cd /var/www/hyperyield
            git pull origin main
            docker-compose -f docker-compose.prod.yml up -d --build
```

---

## 🆘 Troubleshooting

### Common Issues

**1. Backend won't start**
```bash
# Check logs
docker-compose logs backend

# Verify database connection
docker-compose exec backend python -c "from src.database import engine; engine.connect()"
```

**2. Frontend build fails**
```bash
# Clear cache and rebuild
rm -rf .next node_modules
npm install
npm run build
```

**3. WebSocket connection fails**
```bash
# Check nginx WebSocket configuration
# Ensure proxy_set_header Upgrade $http_upgrade;
```

---

## 📱 Platform-Specific Deployment

### Vercel (Frontend)

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
cd frontend
vercel --prod
```

### Railway (Backend)

```bash
# Install Railway CLI
npm i -g @railway/cli

# Deploy
cd backend
railway up
```

### AWS EC2

See detailed guide: `docs/AWS_DEPLOYMENT.md`

---

## 🎯 Performance Optimization

### 1. Enable Caching

```python
# Backend caching
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend

@app.on_event("startup")
async def startup():
    redis = aioredis.from_url("redis://localhost")
    FastAPICache.init(RedisBackend(redis), prefix="fastapi-cache")
```

### 2. Database Connection Pooling

```python
# Increase pool size for production
engine = create_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=10,
    pool_pre_ping=True
)
```

### 3. Frontend Optimization

```javascript
// next.config.js
module.exports = {
  compress: true,
  images: {
    domains: ['your-image-cdn.com'],
    formats: ['image/avif', 'image/webp'],
  },
  swcMinify: true,
}
```

---

## 📞 Support

For deployment assistance:
- **Documentation**: https://docs.hyperyield.io
- **Discord**: https://discord.gg/hyperyield
- **Email**: support@hyperyield.io

---

**Last Updated**: October 17, 2025
**Version**: 1.0.0
**Status**: Production Ready ✅
