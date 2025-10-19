# Docker Troubleshooting Guide

## Common Issues and Solutions

### 1. Environment Variables Not Set

**Error:**
```
WARN[0000] The "OPENAI_API_KEY" variable is not set. Defaulting to a blank string.
```

**Solution:**
```bash
# Create .env file from template
cp .env.example .env

# Edit with your actual values
nano .env  # or use your editor

# Required minimum:
POSTGRES_PASSWORD=your_secure_password
REDIS_PASSWORD=your_secure_password
OPENAI_API_KEY=sk-your-actual-key
```

**Quick fix for testing (mock mode):**
```bash
# Use mock data instead of real APIs
echo "XEXCHANGE_DATA_SOURCE=mock" >> .env
echo "OPENAI_API_KEY=sk-test-key" >> .env
```

---

### 2. Package Lock File Issues

**Error:**
```
npm error The `npm ci` command can only install with an existing package-lock.json
```

**Cause:** The `.dockerignore` file was excluding `package-lock.json`

**Solution:**
Already fixed! The `.dockerignore` now includes `package-lock.json`.

If you still see this error:
```bash
# Ensure package-lock.json exists
ls frontend/package-lock.json

# If missing, generate it:
cd frontend
npm install
cd ..

# Then rebuild
docker-compose build frontend
```

---

### 3. Version Obsolete Warning

**Warning:**
```
the attribute `version` is obsolete, it will be ignored, please remove it
```

**Solution:**
Already fixed! The `version` field has been removed from docker-compose files.

---

### 4. Port Already in Use

**Error:**
```
Error starting userland proxy: listen tcp4 0.0.0.0:3000: bind: address already in use
```

**Solution:**
```bash
# Find what's using the port
lsof -i :3000  # or :8000, :5432, :6379

# Kill the process
kill -9 <PID>

# Or change ports in docker-compose.yml
ports:
  - "3001:3000"  # Use 3001 instead of 3000
```

---

### 5. Docker Daemon Not Running

**Error:**
```
Cannot connect to the Docker daemon
```

**Solution:**
```bash
# Start Docker Desktop (Mac/Windows)
open -a Docker

# Or start Docker service (Linux)
sudo systemctl start docker

# Verify Docker is running
docker info
```

---

### 6. Permission Denied Errors

**Error:**
```
Got permission denied while trying to connect to the Docker daemon socket
```

**Solution (Linux):**
```bash
# Add your user to docker group
sudo usermod -aG docker $USER

# Log out and back in, or run:
newgrp docker

# Verify
docker ps
```

---

### 7. Build Cache Issues

**Error:**
Build seems stuck or using old code

**Solution:**
```bash
# Clear build cache
docker builder prune -a

# Rebuild without cache
docker-compose build --no-cache

# Or for specific service
docker-compose build --no-cache backend
```

---

### 8. Network Already Exists

**Error:**
```
network hyperyield-network already exists
```

**Solution:**
```bash
# Stop and remove everything
docker-compose down

# Remove networks
docker network prune

# Start fresh
docker-compose up -d
```

---

### 9. Volume Mount Issues (Development)

**Error:**
Code changes not reflecting, or permission errors

**Solution:**
```bash
# Stop containers
docker-compose -f docker-compose.dev.yml down

# Remove volumes
docker volume prune

# Restart with fresh volumes
docker-compose -f docker-compose.dev.yml up -d

# Fix permissions (Linux)
sudo chown -R $USER:$USER ./backend ./frontend
```

---

### 10. Database Connection Failed

**Error:**
```
Connection to database failed
```

**Solution:**
```bash
# Check database is running and healthy
docker-compose ps postgres

# View database logs
docker-compose logs postgres

# Test connection manually
docker-compose exec postgres psql -U hyperyield -d hyperyield

# Restart database
docker-compose restart postgres

# If persistent, recreate database
docker-compose down
docker volume rm hyperyield_postgres_data
docker-compose up -d
```

---

### 11. Frontend Build Fails

**Error:**
```
Failed to compile
```

**Solution:**
```bash
# Check if package-lock.json exists
ls frontend/package-lock.json

# Ensure .dockerignore doesn't exclude it
cat frontend/.dockerignore | grep package-lock

# Try building frontend locally first
cd frontend
npm ci --legacy-peer-deps
npm run build
cd ..

# Then rebuild container
docker-compose build frontend
```

---

### 12. Backend Import Errors

**Error:**
```
ModuleNotFoundError: No module named 'src'
```

**Solution:**
```bash
# Ensure PYTHONPATH is set correctly
docker-compose exec backend env | grep PYTHON

# Or add to backend service in docker-compose.yml:
environment:
  PYTHONPATH: /app

# Rebuild
docker-compose up -d --build backend
```

---

### 13. Out of Disk Space

**Error:**
```
no space left on device
```

**Solution:**
```bash
# Check Docker disk usage
docker system df

# Clean up everything unused
docker system prune -a --volumes

# Remove specific old images
docker image prune -a

# Increase Docker Desktop disk limit
# Settings → Resources → Disk image size
```

---

### 14. Memory Issues

**Error:**
Container keeps restarting or OOM (Out of Memory)

**Solution:**
```bash
# Check memory usage
docker stats

# Increase Docker memory limit
# Docker Desktop → Settings → Resources → Memory: 8GB

# Or add resource limits in docker-compose.yml:
services:
  backend:
    deploy:
      resources:
        limits:
          memory: 2G
```

---

### 15. Health Check Failing

**Error:**
```
Unhealthy
```

**Solution:**
```bash
# Check health check logs
docker inspect --format='{{json .State.Health}}' hyperyield-backend | jq

# View container logs
docker-compose logs backend

# Test health endpoint manually
docker-compose exec backend curl http://localhost:8000/health

# Adjust health check timeout in docker-compose.yml
healthcheck:
  start_period: 60s  # Increase if slow startup
```

---

## Complete Reset Procedure

If nothing works, perform a complete reset:

```bash
# 1. Stop everything
docker-compose down -v

# 2. Remove all HyperYield containers
docker ps -a | grep hyperyield | awk '{print $1}' | xargs docker rm -f

# 3. Remove all HyperYield images
docker images | grep hyperyield | awk '{print $3}' | xargs docker rmi -f

# 4. Clean Docker system
docker system prune -a --volumes

# 5. Ensure .env exists
cp .env.example .env
nano .env  # Add your keys

# 6. Rebuild and start
docker-compose build --no-cache
docker-compose up -d

# 7. Check health
./scripts/health-check.sh
```

---

## Diagnostic Commands

### Check Everything
```bash
# Service status
docker-compose ps

# Resource usage
docker stats --no-stream

# Health checks
./scripts/health-check.sh

# All logs
docker-compose logs --tail=50

# Specific service logs
docker-compose logs -f backend
```

### Test Connectivity
```bash
# Backend health
curl http://localhost:8000/health

# Frontend
curl http://localhost:3000

# Database
docker-compose exec postgres pg_isready -U hyperyield

# Redis
docker-compose exec redis redis-cli ping
```

### Inspect Services
```bash
# Backend environment
docker-compose exec backend env

# Frontend environment
docker-compose exec frontend env

# Database tables
docker-compose exec postgres psql -U hyperyield -d hyperyield -c "\dt"

# Redis keys
docker-compose exec redis redis-cli keys "*"
```

---

## Getting Help

If you're still stuck:

1. **Collect diagnostic information:**
   ```bash
   # Save logs
   docker-compose logs > docker-logs.txt

   # System info
   docker info > docker-info.txt
   docker-compose ps > services.txt
   ```

2. **Check documentation:**
   - [DOCKER_QUICKSTART.md](./DOCKER_QUICKSTART.md)
   - [DOCKER_SETUP.md](./DOCKER_SETUP.md)

3. **Common issues:**
   - ✓ Is `.env` file created?
   - ✓ Are API keys set?
   - ✓ Is Docker running?
   - ✓ Are ports available?
   - ✓ Enough disk space?
   - ✓ Enough memory allocated?

4. **Report issue:**
   - Include `docker-compose logs`
   - Include `docker-compose ps` output
   - Mention your OS and Docker version
   - Steps to reproduce

---

## Prevention Tips

### Before Starting

```bash
# 1. Verify Docker is running
docker info

# 2. Check available resources
docker system df

# 3. Ensure .env exists
test -f .env || cp .env.example .env

# 4. Verify package-lock.json exists
test -f frontend/package-lock.json || echo "WARNING: package-lock.json missing"

# 5. Check ports are free
for port in 3000 8000 5432 6379; do
  lsof -i :$port || echo "Port $port is free"
done
```

### Regular Maintenance

```bash
# Weekly cleanup
docker system prune -f

# Monthly deep clean
docker system prune -a --volumes

# Check for updates
docker-compose pull
```

---

## Quick Fixes Checklist

- [ ] `.env` file exists with API keys
- [ ] Docker Desktop is running
- [ ] Ports 3000, 8000, 5432, 6379 are free
- [ ] At least 4GB RAM available
- [ ] At least 10GB disk space free
- [ ] `package-lock.json` exists in frontend/
- [ ] No version conflicts in docker-compose.yml

If all checked and still failing:
```bash
make clean
make up
```
