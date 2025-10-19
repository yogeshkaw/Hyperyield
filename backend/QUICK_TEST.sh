#!/bin/bash

echo "=================================================="
echo "  CIVIC AUTH SDK - QUICK TEST"
echo "=================================================="
echo ""

# Check if civic-auth is installed
echo "1. Checking civic-auth package..."
source .venv/bin/activate
python -c "import civic_auth; print('✅ civic-auth installed')" 2>&1 || echo "❌ civic-auth not installed"
echo ""

# Check configuration
echo "2. Checking configuration..."
if grep -q "CIVIC_CLIENT_ID=6b0740e8" .env.example; then
    echo "✅ .env.example configured"
else
    echo "⚠️  .env.example needs update"
fi
echo ""

# Check main.py integration
echo "3. Checking main.py..."
if grep -q "create_auth_router" src/main.py; then
    echo "✅ Civic Auth SDK integrated in main.py"
else
    echo "❌ main.py needs integration"
fi
echo ""

# Check protected examples
echo "4. Checking protected examples..."
if [ -f "src/api/protected_examples.py" ]; then
    echo "✅ Protected examples created"
else
    echo "❌ Protected examples missing"
fi
echo ""

# Check documentation
echo "5. Checking documentation..."
doc_count=$(ls docs/CIVIC_*.md 2>/dev/null | wc -l)
echo "✅ $doc_count documentation files found"
echo ""

echo "=================================================="
echo "  TEST COMPLETE"
echo "=================================================="
echo ""
echo "To start server:"
echo "  uvicorn src.main:app --reload"
echo ""
echo "To test auth:"
echo "  open http://localhost:8000/auth/login"
echo ""
echo "Documentation:"
echo "  cat START_HERE.md"
echo ""
