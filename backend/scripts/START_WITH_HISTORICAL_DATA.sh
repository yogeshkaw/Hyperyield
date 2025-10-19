#!/bin/bash
# Start backend with 30 days of historical data automatically loaded

echo "🚀 Starting HyperYield backend with historical data..."
echo ""

# Kill any existing backend
lsof -ti:8000 | xargs kill -9 2>/dev/null || true
sleep 2

# Start backend in background
echo "📡 Starting backend server..."
python3 -m uvicorn src.main:app --host 0.0.0.0 --port 8000 > /tmp/backend.log 2>&1 &
BACKEND_PID=$!
echo "   Backend PID: $BACKEND_PID"
sleep 5

# Wait for backend to be ready
echo "⏳ Waiting for backend to be ready..."
for i in {1..10}; do
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo "✅ Backend is ready!"
        break
    fi
    sleep 2
done

# Load historical data
echo ""
echo "📊 Loading 30 days of historical data from CoinGecko..."
echo ""
python3 scripts/backfill_coingecko.py 30

echo ""
echo "✅ COMPLETE! Backend is running with historical data."
echo ""
echo "🔗 API Endpoints:"
echo "   Health:     http://localhost:8000/health"
echo "   API Docs:   http://localhost:8000/docs"
echo "   Price Data: http://localhost:8000/api/xexchange/history/EGLD-000000?interval=1h&limit=720"
echo ""
echo "📝 To stop the backend:"
echo "   lsof -ti:8000 | xargs kill -9"
echo ""
