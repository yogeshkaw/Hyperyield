#!/bin/bash

# Health Check Script for HyperYield Docker Services
# Usage: ./scripts/health-check.sh

set -e

echo "=================================="
echo "HyperYield Health Check"
echo "=================================="
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

check_service() {
    local service=$1
    local url=$2

    echo -n "Checking $service... "

    if curl -sf "$url" > /dev/null 2>&1; then
        echo -e "${GREEN}✓ OK${NC}"
        return 0
    else
        echo -e "${RED}✗ FAILED${NC}"
        return 1
    fi
}

check_container() {
    local container=$1

    echo -n "Checking container $container... "

    if docker ps --filter "name=$container" --filter "status=running" | grep -q "$container"; then
        # Check health status
        health=$(docker inspect --format='{{.State.Health.Status}}' "$container" 2>/dev/null || echo "unknown")

        if [ "$health" = "healthy" ]; then
            echo -e "${GREEN}✓ Healthy${NC}"
            return 0
        elif [ "$health" = "unknown" ]; then
            echo -e "${YELLOW}⚠ Running (no healthcheck)${NC}"
            return 0
        else
            echo -e "${YELLOW}⚠ Running but unhealthy${NC}"
            return 1
        fi
    else
        echo -e "${RED}✗ Not running${NC}"
        return 1
    fi
}

# Check if Docker is running
echo "1. Docker Engine"
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}✗ Docker is not running${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Docker is running${NC}"
echo ""

# Check containers
echo "2. Containers"
check_container "hyperyield-postgres" || true
check_container "hyperyield-redis" || true
check_container "hyperyield-backend" || true
check_container "hyperyield-frontend" || true
echo ""

# Check HTTP endpoints
echo "3. HTTP Endpoints"
check_service "Backend Health" "http://localhost:8000/health" || true
check_service "Backend API Docs" "http://localhost:8000/docs" || true
check_service "Frontend" "http://localhost:3000" || true
echo ""

# Check database connection
echo "4. Database"
if docker exec hyperyield-postgres pg_isready -U hyperyield > /dev/null 2>&1; then
    echo -e "${GREEN}✓ PostgreSQL is ready${NC}"
else
    echo -e "${RED}✗ PostgreSQL is not ready${NC}"
fi
echo ""

# Check Redis connection
echo "5. Redis"
if docker exec hyperyield-redis redis-cli ping > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Redis is responding${NC}"
else
    echo -e "${RED}✗ Redis is not responding${NC}"
fi
echo ""

# Resource usage
echo "6. Resource Usage"
echo ""
docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}" \
    hyperyield-frontend hyperyield-backend hyperyield-postgres hyperyield-redis 2>/dev/null || echo "No containers running"
echo ""

# Summary
echo "=================================="
echo "Health Check Complete"
echo "=================================="

# Check if all critical services are healthy
if check_container "hyperyield-backend" > /dev/null 2>&1 && \
   check_container "hyperyield-frontend" > /dev/null 2>&1 && \
   check_service "Backend" "http://localhost:8000/health" > /dev/null 2>&1; then
    echo -e "${GREEN}All critical services are healthy!${NC}"
    exit 0
else
    echo -e "${YELLOW}Some services may need attention${NC}"
    echo "Run 'make logs' to view detailed logs"
    exit 1
fi
