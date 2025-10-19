# Docker Setup Guide

## Overview

HyperYield is fully containerized using Docker and Docker Compose for easy deployment and development. This guide covers both production and development setups.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     HyperYield Stack                        │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐    ┌──────────────┐    ┌─────────────┐ │
│  │   Frontend   │───▶│   Backend    │───▶│  PostgreSQL │ │
│  │   Next.js    │    │   FastAPI    │    │  Database   │ │
│  │  Port: 3000  │    │  Port: 8000  │    │ Port: 5432  │ │
│  └──────────────┘    └──────────────┘    └─────────────┘ │
│         │                    │                             │
│         │                    │            ┌─────────────┐ │
│         │                    └───────────▶│    Redis    │ │
│         │                                 │    Cache    │ │
│         │                                 │ Port: 6379  │ │
│         │                                 └─────────────┘ │
│         │                                                 │
│         └─────────────────────────────────────────────────┤
│                        Browser                             │
└─────────────────────────────────────────────────────────────┘
```

## Prerequisites

- Docker Engine 20.10+
- Docker Compose 2.0+
- 4GB RAM minimum (8GB recommended)
- 10GB free disk space

## Quick Start

### Production Deployment

1. **Clone and navigate to the project:**
   ```bash
   cd hyperyield
   ```

2. **Create environment file:**
   ```bash
   cp .env.example .env
   ```

3. **Edit `.env` and add your API keys:**
   ```bash
   nano .env
   # or
   vim .env
   ```

4. **Start all services:**
   ```bash
   docker-compose up -d
   ```

5. **Check service health:**
   ```bash
   docker-compose ps
   ```

6. **View logs:**
   ```bash
   # All services
   docker-compose logs -f

   # Specific service
   docker-compose logs -f backend
   docker-compose logs -f frontend
   ```

7. **Access the application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Development Setup

1. **Start development environment:**
   ```bash
   docker-compose -f docker-compose.dev.yml up -d
   ```

2. **Development includes:**
   - Hot-reload for both frontend and backend
   - pgAdmin for database management (http://localhost:5050)
   - Redis Commander for cache inspection (http://localhost:8081)

3. **Access development tools:**
   - pgAdmin: http://localhost:5050
     - Email: admin@hyperyield.local
     - Password: admin
   - Redis Commander: http://localhost:8081

## Service Details

### Frontend (Next.js)

**Production:**
- Built with multi-stage Docker build
- Standalone output for minimal image size
- Runs as non-root user (nextjs:1001)
- Health checks enabled

**Development:**
- Hot-reload enabled
- Source code mounted as volume
- Full TypeScript support

**Ports:**
- Production: 3000
- Development: 3000

### Backend (FastAPI)

**Production:**
- Multi-stage build with Python 3.11-slim
- Uvicorn with 4 workers
- Runs as non-root user (appuser:1000)
- Health checks enabled

**Development:**
- Hot-reload enabled
- Source code mounted as volume
- Debug mode active

**Ports:**
- Production: 8000
- Development: 8000

### PostgreSQL Database

**Configuration:**
- PostgreSQL 16 Alpine
- Persistent volume for data
- Automatic backups possible
- Health checks enabled

**Ports:**
- Production: 5432
- Development: 5433

**Connection:**
```
Host: postgres (within Docker network) or localhost (from host)
Port: 5432 (production) / 5433 (development)
Database: hyperyield / hyperyield_dev
User: hyperyield
Password: See .env file
```

### Redis Cache

**Configuration:**
- Redis 7 Alpine
- AOF persistence enabled
- Password protected
- Health checks enabled

**Ports:**
- Production: 6379
- Development: 6380

## Environment Variables

### Required Variables

```bash
# Database
POSTGRES_PASSWORD=changeme
REDIS_PASSWORD=changeme

# LLM (at least one required)
OPENAI_API_KEY=sk-...
# or
ANTHROPIC_API_KEY=sk-ant-...
```

### Optional Variables

```bash
# Azure OpenAI
AZURE_OPENAI_API_KEY=...
AZURE_OPENAI_ENDPOINT=...
AZURE_OPENAI_DEPLOYMENT=...

# Vector Database
PINECONE_API_KEY=...
PINECONE_ENVIRONMENT=us-east-1

# Monitoring
SENTRY_DSN=...

# xExchange
XEXCHANGE_DATA_SOURCE=real  # or 'mock' for testing
```

## Docker Commands Reference

### Starting Services

```bash
# Production
docker-compose up -d

# Development
docker-compose -f docker-compose.dev.yml up -d

# Start specific service
docker-compose up -d backend

# Rebuild and start
docker-compose up -d --build
```

### Stopping Services

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (CAUTION: deletes data)
docker-compose down -v

# Stop specific service
docker-compose stop backend
```

### Viewing Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f postgres

# Last 100 lines
docker-compose logs --tail=100 backend
```

### Managing Services

```bash
# Restart service
docker-compose restart backend

# Execute command in container
docker-compose exec backend bash
docker-compose exec frontend sh

# View running containers
docker-compose ps

# View resource usage
docker stats
```

### Database Operations

```bash
# Access PostgreSQL shell
docker-compose exec postgres psql -U hyperyield -d hyperyield

# Backup database
docker-compose exec postgres pg_dump -U hyperyield hyperyield > backup.sql

# Restore database
cat backup.sql | docker-compose exec -T postgres psql -U hyperyield -d hyperyield

# Run migrations
docker-compose exec backend alembic upgrade head
```

### Cleanup

```bash
# Remove stopped containers
docker-compose rm

# Remove unused images
docker image prune -a

# Remove unused volumes
docker volume prune

# Remove all unused Docker resources
docker system prune -a --volumes
```

## Building Images

### Build All Images

```bash
docker-compose build
```

### Build Specific Image

```bash
# Backend
docker-compose build backend

# Frontend
docker-compose build frontend
```

### Build Without Cache

```bash
docker-compose build --no-cache
```

### Build for Different Platforms

```bash
# For ARM64 (Apple Silicon)
docker buildx build --platform linux/arm64 -t hyperyield-backend ./backend

# For AMD64
docker buildx build --platform linux/amd64 -t hyperyield-backend ./backend

# Multi-platform build
docker buildx build --platform linux/amd64,linux/arm64 -t hyperyield-backend ./backend
```

## Production Deployment

### Using Docker Swarm

```bash
# Initialize swarm
docker swarm init

# Deploy stack
docker stack deploy -c docker-compose.yml hyperyield

# List services
docker stack services hyperyield

# View logs
docker service logs -f hyperyield_backend

# Remove stack
docker stack rm hyperyield
```

### Using Kubernetes

Convert docker-compose to Kubernetes manifests:

```bash
# Install kompose
curl -L https://github.com/kubernetes/kompose/releases/download/v1.31.2/kompose-linux-amd64 -o kompose
chmod +x kompose
sudo mv kompose /usr/local/bin/

# Convert
kompose convert -f docker-compose.yml

# Apply to cluster
kubectl apply -f .
```

## Monitoring & Health Checks

### Service Health Status

```bash
# Check all services
docker-compose ps

# Check specific service health
docker inspect --format='{{.State.Health.Status}}' hyperyield-backend
```

### Health Check Endpoints

- Backend: http://localhost:8000/health
- Frontend: http://localhost:3000

### Custom Health Checks

```bash
# Backend health
curl http://localhost:8000/health

# Frontend health
curl http://localhost:3000

# Database health
docker-compose exec postgres pg_isready -U hyperyield
```

## Troubleshooting

### Services Won't Start

```bash
# Check logs
docker-compose logs

# Check if ports are already in use
lsof -i :3000
lsof -i :8000
lsof -i :5432

# Remove all containers and start fresh
docker-compose down -v
docker-compose up -d
```

### Database Connection Issues

```bash
# Check database is running
docker-compose ps postgres

# Check database logs
docker-compose logs postgres

# Test connection
docker-compose exec postgres psql -U hyperyield -d hyperyield -c "SELECT 1"
```

### Permission Issues

```bash
# Fix volume permissions (Linux)
sudo chown -R 1000:1000 ./backend
sudo chown -R 1001:1001 ./frontend

# Reset Docker
docker-compose down -v
docker system prune -a --volumes
```

### Out of Memory

```bash
# Increase Docker memory limit (Docker Desktop)
# Settings → Resources → Memory: 8GB

# Check memory usage
docker stats

# Reduce workers in backend
# Edit docker-compose.yml, change --workers 4 to --workers 2
```

### Image Size Too Large

```bash
# Check image sizes
docker images | grep hyperyield

# Use multi-stage builds (already configured)
# Clean up build cache
docker builder prune
```

## Performance Optimization

### Production Optimizations

1. **Enable BuildKit:**
   ```bash
   export DOCKER_BUILDKIT=1
   docker-compose build
   ```

2. **Use Layer Caching:**
   - Dependencies are cached in separate layers
   - Only rebuild when dependencies change

3. **Multi-stage Builds:**
   - Already configured in Dockerfiles
   - Reduces final image size by 60-70%

4. **Resource Limits:**
   ```yaml
   # Add to docker-compose.yml
   services:
     backend:
       deploy:
         resources:
           limits:
             cpus: '2'
             memory: 2G
           reservations:
             cpus: '1'
             memory: 1G
   ```

### Development Optimizations

1. **Use Cached Dependencies:**
   ```bash
   # Backend: requirements are cached
   # Frontend: node_modules volume prevents reinstalls
   ```

2. **Reduce Build Context:**
   - .dockerignore files exclude unnecessary files
   - Faster builds and smaller images

## Security Best Practices

1. **Non-root Users:**
   - Backend runs as `appuser` (UID 1000)
   - Frontend runs as `nextjs` (UID 1001)

2. **Secrets Management:**
   - Use `.env` file (never commit)
   - Use Docker secrets in production:
     ```bash
     echo "mypassword" | docker secret create postgres_password -
     ```

3. **Network Isolation:**
   - Services communicate via internal network
   - Only expose necessary ports

4. **Read-only Filesystem:**
   ```yaml
   # Add to docker-compose.yml
   services:
     backend:
       read_only: true
       tmpfs:
         - /tmp
   ```

## Backup & Recovery

### Database Backup

```bash
# Automated backup script
#!/bin/bash
BACKUP_DIR="./backups"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p $BACKUP_DIR

docker-compose exec -T postgres pg_dump -U hyperyield hyperyield | gzip > $BACKUP_DIR/backup_$DATE.sql.gz

# Keep only last 7 days
find $BACKUP_DIR -name "backup_*.sql.gz" -mtime +7 -delete
```

### Volume Backup

```bash
# Backup all volumes
docker run --rm -v hyperyield_postgres_data:/data -v $(pwd)/backups:/backup alpine tar czf /backup/postgres_data.tar.gz /data
docker run --rm -v hyperyield_redis_data:/data -v $(pwd)/backups:/backup alpine tar czf /backup/redis_data.tar.gz /data
```

### Restore

```bash
# Restore database
gunzip < backup.sql.gz | docker-compose exec -T postgres psql -U hyperyield hyperyield

# Restore volume
docker run --rm -v hyperyield_postgres_data:/data -v $(pwd)/backups:/backup alpine tar xzf /backup/postgres_data.tar.gz -C /
```

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Build and Deploy

on:
  push:
    branches: [main]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Build images
        run: docker-compose build

      - name: Run tests
        run: docker-compose run --rm backend pytest

      - name: Push images
        run: |
          echo ${{ secrets.DOCKER_PASSWORD }} | docker login -u ${{ secrets.DOCKER_USERNAME }} --password-stdin
          docker-compose push
```

## Additional Resources

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Reference](https://docs.docker.com/compose/compose-file/)
- [FastAPI Docker Guide](https://fastapi.tiangolo.com/deployment/docker/)
- [Next.js Docker Guide](https://nextjs.org/docs/deployment#docker-image)

## Support

For issues or questions:
1. Check logs: `docker-compose logs`
2. Review this documentation
3. Open an issue on GitHub
