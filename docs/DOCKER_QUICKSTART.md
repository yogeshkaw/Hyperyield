# Docker Quick Start Guide

Get HyperYield running in minutes with Docker!

## Prerequisites

- Docker Desktop installed ([Download](https://www.docker.com/products/docker-desktop))
- 4GB RAM minimum
- 10GB free disk space

## 🚀 Quick Start (5 minutes)

### 1. Get the Code
```bash
cd hyperyield
```

### 2. Configure Environment
```bash
# Copy environment template
cp .env.example .env

# Edit with your API keys
nano .env  # or use your favorite editor
```

**Minimum required in `.env`:**
```bash
POSTGRES_PASSWORD=your_secure_password
REDIS_PASSWORD=your_secure_password
OPENAI_API_KEY=sk-your-openai-key
```

### 3. Start Everything
```bash
# Using Makefile (recommended)
make up

# Or using docker-compose directly
docker-compose up -d
```

### 4. Access the Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## 🛠️ Development Mode

For active development with hot-reload:

```bash
# Start development environment
make dev

# Access development tools
# - Frontend: http://localhost:3000 (hot-reload)
# - Backend: http://localhost:8000 (hot-reload)
# - pgAdmin: http://localhost:5050
# - Redis Commander: http://localhost:8081
```

## 📋 Common Commands

### Using Makefile

```bash
# View all commands
make help

# Start services
make up

# Stop services
make down

# View logs
make logs

# View backend logs only
make logs-backend

# Restart services
make restart

# Database shell
make db-shell

# Backend shell
make shell

# Run migrations
make migrate

# Backup database
make backup
```

### Using Docker Compose

```bash
# Start
docker-compose up -d

# Stop
docker-compose down

# Logs
docker-compose logs -f

# Restart single service
docker-compose restart backend

# Rebuild
docker-compose up -d --build
```

## 🔍 Checking Status

```bash
# View running containers
docker-compose ps

# Check health
make health

# View resource usage
docker stats
```

Expected output:
```
Name                    Status              Ports
hyperyield-frontend     Up (healthy)        0.0.0.0:3000->3000/tcp
hyperyield-backend      Up (healthy)        0.0.0.0:8000->8000/tcp
hyperyield-postgres     Up (healthy)        0.0.0.0:5432->5432/tcp
hyperyield-redis        Up (healthy)        0.0.0.0:6379->6379/tcp
```

## 🐛 Troubleshooting

### Services Won't Start

```bash
# Check logs
make logs

# Or specific service
docker-compose logs backend
docker-compose logs frontend
```

### Port Already in Use

```bash
# Find what's using port 3000
lsof -i :3000

# Kill process
kill -9 <PID>

# Or use different ports in docker-compose.yml
```

### Database Connection Failed

```bash
# Check database status
docker-compose ps postgres

# Restart database
docker-compose restart postgres

# Check logs
docker-compose logs postgres
```

### Clean Slate

```bash
# Stop everything and remove volumes (CAUTION: deletes data)
make clean

# Start fresh
make up
```

## 📊 Accessing Services

### Frontend (Next.js)
- URL: http://localhost:3000
- Features: Multi-agent dashboard, trading interface

### Backend API
- URL: http://localhost:8000
- Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

### PostgreSQL Database
```bash
# Using make
make db-shell

# Or directly
docker-compose exec postgres psql -U hyperyield -d hyperyield
```

### pgAdmin (Development Only)
- URL: http://localhost:5050
- Email: admin@hyperyield.local
- Password: admin

## 🔄 Development Workflow

### Making Code Changes

**Frontend:**
1. Edit files in `frontend/src/`
2. Changes auto-reload in browser
3. No restart needed

**Backend:**
1. Edit files in `backend/src/`
2. Uvicorn auto-reloads
3. No restart needed

### Running Tests

```bash
# Backend tests
make test

# Or directly
docker-compose exec backend pytest

# With coverage
docker-compose exec backend pytest --cov=src
```

### Database Migrations

```bash
# Create migration
docker-compose exec backend alembic revision --autogenerate -m "description"

# Apply migrations
make migrate

# Or directly
docker-compose exec backend alembic upgrade head
```

## 💾 Backup & Restore

### Backup

```bash
# Quick backup
make backup

# Manual backup
docker-compose exec -T postgres pg_dump -U hyperyield hyperyield > backup.sql
```

### Restore

```bash
# From backup file
cat backup.sql | docker-compose exec -T postgres psql -U hyperyield -d hyperyield
```

## 🧹 Cleanup

```bash
# Stop services (keep data)
make down

# Remove everything including data
make clean

# Clean Docker system (free up space)
make prune
```

## 📈 Performance Tips

### Optimize Docker Desktop

1. **Increase Resources:**
   - Docker Desktop → Settings → Resources
   - Memory: 4-8GB
   - CPUs: 4
   - Disk: 20GB

2. **Enable BuildKit:**
   ```bash
   export DOCKER_BUILDKIT=1
   ```

3. **Use Volume Caching:**
   - Already configured in docker-compose files

### Reduce Build Time

```bash
# Use layer caching
docker-compose build

# Build without cache (slower, cleaner)
docker-compose build --no-cache

# Build specific service
docker-compose build backend
```

## 🔐 Security Notes

1. **Never commit `.env` file**
2. **Use strong passwords** for database and Redis
3. **Keep API keys secure**
4. **Update base images regularly:**
   ```bash
   docker-compose pull
   docker-compose up -d
   ```

## 🎯 Next Steps

After getting services running:

1. **Connect Wallet**: Visit http://localhost:3000 and connect MultiversX wallet
2. **Configure Agents**: Go to Multi-Agent Dashboard → Configuration tab
3. **Set Trading Thresholds**: Configure risk parameters
4. **Start Trading**: Enable agents and monitor performance

## 📚 Full Documentation

- [Complete Docker Setup Guide](./DOCKER_SETUP.md)
- [Application Documentation](../README.md)
- [Demo Guide](../DEMO_GUIDE.md)

## 🆘 Getting Help

If you encounter issues:

1. Check logs: `make logs`
2. Review troubleshooting section above
3. Check [full Docker documentation](./DOCKER_SETUP.md)
4. Open an issue on GitHub

## ✅ Verification Checklist

- [ ] Docker Desktop installed and running
- [ ] `.env` file created with API keys
- [ ] Services started: `make up`
- [ ] All containers healthy: `docker-compose ps`
- [ ] Frontend accessible: http://localhost:3000
- [ ] Backend accessible: http://localhost:8000/docs
- [ ] Can view logs: `make logs`

---

**Time to deploy?** Check out the [Production Deployment Guide](./DOCKER_SETUP.md#production-deployment)
