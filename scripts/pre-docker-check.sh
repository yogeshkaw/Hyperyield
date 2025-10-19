#!/bin/bash

# Pre-Docker Check Script
# Verifies all requirements before running docker-compose

set -e

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "=================================="
echo "HyperYield Pre-Docker Check"
echo "=================================="
echo ""

ERRORS=0
WARNINGS=0

# Check 1: Docker is running
echo -n "1. Checking Docker... "
if docker info > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Running${NC}"
else
    echo -e "${RED}✗ Not running${NC}"
    echo "   Solution: Start Docker Desktop or run 'sudo systemctl start docker'"
    ERRORS=$((ERRORS + 1))
fi

# Check 2: Docker Compose version
echo -n "2. Checking Docker Compose... "
if docker-compose version > /dev/null 2>&1; then
    VERSION=$(docker-compose version --short)
    echo -e "${GREEN}✓ Installed (v${VERSION})${NC}"
else
    echo -e "${RED}✗ Not found${NC}"
    echo "   Solution: Install Docker Compose"
    ERRORS=$((ERRORS + 1))
fi

# Check 3: .env file exists
echo -n "3. Checking .env file... "
if [ -f .env ]; then
    echo -e "${GREEN}✓ Found${NC}"

    # Check for required keys
    echo -n "   - POSTGRES_PASSWORD... "
    if grep -q "POSTGRES_PASSWORD=.*[a-zA-Z0-9]" .env; then
        echo -e "${GREEN}✓${NC}"
    else
        echo -e "${YELLOW}⚠ Not set${NC}"
        WARNINGS=$((WARNINGS + 1))
    fi

    echo -n "   - OPENAI_API_KEY... "
    if grep -q "OPENAI_API_KEY=sk-" .env; then
        echo -e "${GREEN}✓${NC}"
    elif grep -q "XEXCHANGE_DATA_SOURCE=mock" .env; then
        echo -e "${YELLOW}⚠ Using mock mode${NC}"
    else
        echo -e "${YELLOW}⚠ Not set${NC}"
        WARNINGS=$((WARNINGS + 1))
    fi
else
    echo -e "${RED}✗ Not found${NC}"
    echo "   Solution: Run 'cp .env.example .env' and edit it"
    ERRORS=$((ERRORS + 1))
fi

# Check 4: package-lock.json exists
echo -n "4. Checking package-lock.json... "
if [ -f frontend/package-lock.json ]; then
    echo -e "${GREEN}✓ Found${NC}"
else
    echo -e "${RED}✗ Not found${NC}"
    echo "   Solution: cd frontend && npm install && cd .."
    ERRORS=$((ERRORS + 1))
fi

# Check 5: .dockerignore is correct
echo -n "5. Checking .dockerignore... "
if grep -q "^# package-lock.json" frontend/.dockerignore; then
    echo -e "${GREEN}✓ Correct (package-lock.json included)${NC}"
else
    echo -e "${YELLOW}⚠ May exclude package-lock.json${NC}"
    WARNINGS=$((WARNINGS + 1))
fi

# Check 6: Ports availability
echo "6. Checking port availability..."
for port in 3000 8000 5432 6379; do
    echo -n "   - Port $port... "
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo -e "${YELLOW}⚠ In use${NC}"
        PROC=$(lsof -Pi :$port -sTCP:LISTEN | tail -n 1)
        echo "     $PROC"
        WARNINGS=$((WARNINGS + 1))
    else
        echo -e "${GREEN}✓ Free${NC}"
    fi
done

# Check 7: Disk space
echo -n "7. Checking disk space... "
AVAILABLE=$(df -h . | awk 'NR==2 {print $4}' | sed 's/G//')
if [ ${AVAILABLE%.*} -gt 10 ]; then
    echo -e "${GREEN}✓ ${AVAILABLE}GB available${NC}"
else
    echo -e "${YELLOW}⚠ Only ${AVAILABLE}GB available${NC}"
    echo "   Recommended: 10GB+ free space"
    WARNINGS=$((WARNINGS + 1))
fi

# Check 8: Memory (Docker Desktop)
echo -n "8. Checking Docker memory... "
if docker info 2>/dev/null | grep -q "Total Memory"; then
    MEMORY=$(docker info 2>/dev/null | grep "Total Memory" | awk '{print $3 $4}')
    echo -e "${GREEN}✓ ${MEMORY}${NC}"
else
    echo -e "${YELLOW}⚠ Cannot determine${NC}"
fi

# Check 9: Version field in docker-compose.yml
echo -n "9. Checking docker-compose.yml format... "
if grep -q "^version:" docker-compose.yml; then
    echo -e "${YELLOW}⚠ Contains deprecated 'version' field${NC}"
    echo "   Solution: Remove 'version: 3.9' line from docker-compose.yml"
    WARNINGS=$((WARNINGS + 1))
else
    echo -e "${GREEN}✓ Format correct${NC}"
fi

# Check 10: Docker BuildKit
echo -n "10. Checking BuildKit... "
if [ "$DOCKER_BUILDKIT" = "1" ]; then
    echo -e "${GREEN}✓ Enabled${NC}"
else
    echo -e "${YELLOW}⚠ Not enabled${NC}"
    echo "    Tip: export DOCKER_BUILDKIT=1 for faster builds"
fi

echo ""
echo "=================================="
echo "Summary"
echo "=================================="

if [ $ERRORS -eq 0 ] && [ $WARNINGS -eq 0 ]; then
    echo -e "${GREEN}✓ All checks passed!${NC}"
    echo ""
    echo "You can now run:"
    echo "  docker-compose up -d"
    echo ""
    exit 0
elif [ $ERRORS -eq 0 ]; then
    echo -e "${YELLOW}⚠ ${WARNINGS} warning(s) found${NC}"
    echo ""
    echo "You can proceed but may want to fix warnings."
    echo "Run: docker-compose up -d"
    echo ""
    exit 0
else
    echo -e "${RED}✗ ${ERRORS} error(s) and ${WARNINGS} warning(s) found${NC}"
    echo ""
    echo "Please fix errors before running docker-compose."
    echo ""
    echo "Quick fixes:"
    echo "  1. Ensure Docker is running"
    echo "  2. Create .env: cp .env.example .env"
    echo "  3. Edit .env with your API keys"
    echo "  4. Generate package-lock.json: cd frontend && npm install"
    echo ""
    exit 1
fi
