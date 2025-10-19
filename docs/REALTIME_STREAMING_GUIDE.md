# 📡 Real-Time Bot Action Streaming

## **See What The Bot Is Doing - Live**

Connect to WebSocket and watch the AI think, decide, and execute trades in real-time.

---

## 🚀 **Quick Start**

### **1. Start Monitoring**
```bash
curl -X POST http://localhost:8000/api/monitoring/start \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "alice",
    "wallet_address": "erd1...",
    "permission_id": "perm_123",
    "permissions": {...},
    "risk_level": "medium"
  }'
```

**Response**:
```json
{
  "session_id": "alice_1729336800",
  "websocket_url": "ws://localhost:8000/ws/monitoring/alice_1729336800"
}
```

### **2. Connect WebSocket**
```javascript
const ws = new WebSocket('ws://localhost:8000/ws/monitoring/alice_1729336800');

ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  console.log(`[${message.type}]`, message.data);
};
```

### **3. Watch The Bot Work**
```
[ai_thinking] 🧠 Analyzing with risk level: MEDIUM
[ai_thinking] 📊 Market: trending, volatility 22.3%
[strategy_selected] Selected: arbitrage (87% confidence)
[opportunity_detected] Found: EGLD/MEX 1.8% profit
[trade_executing] Buying EGLD with 850 USDC
[trade_completed] ✅ Profit: $15.30
```

---

## 📨 **Message Types**

### **1. ai_thinking** 🧠
AI's thought process in real-time

```json
{
  "type": "ai_thinking",
  "timestamp": "2025-10-19T10:23:45Z",
  "data": {
    "thought": "🧠 Analyzing with risk level: MEDIUM"
  }
}
```

**Use Case**: See how AI analyzes markets

---

### **2. strategy_selected** 🎯
AI selected a trading strategy

```json
{
  "type": "strategy_selected",
  "timestamp": "2025-10-19T10:23:46Z",
  "data": {
    "strategy": "arbitrage",
    "confidence": 0.87,
    "reasoning": "High volatility creates arbitrage opportunities",
    "risk_level": "medium",
    "market_snapshot": {
      "volatility": 22.3,
      "state": "trending"
    }
  }
}
```

**Use Case**: Understand why AI picked this strategy

---

### **3. market_analysis** 📊
Market conditions update

```json
{
  "type": "market_analysis",
  "timestamp": "2025-10-19T10:24:00Z",
  "data": {
    "volatility_index": 22.3,
    "market_state": "trending",
    "sentiment": "moderate",
    "tvl_usd": 2450000,
    "top_opportunities": [...]
  }
}
```

**Use Case**: Track market changes

---

### **4. opportunity_detected** 🔍
Bot found a trading opportunity

```json
{
  "type": "opportunity_detected",
  "timestamp": "2025-10-19T10:24:12Z",
  "data": {
    "type": "arbitrage",
    "profit_percent": 1.8,
    "pair": "EGLD/MEX",
    "buy_dex": "xExchange",
    "sell_dex": "JewelSwap",
    "estimated_profit": 15.30,
    "confidence": 0.92
  }
}
```

**Use Case**: See what opportunities AI finds

---

### **5. trade_proposed** 💡
AI proposes trades

```json
{
  "type": "trade_proposed",
  "timestamp": "2025-10-19T10:24:14Z",
  "data": {
    "count": 1,
    "trades": [
      {
        "action": "swap",
        "from_token": "USDC",
        "to_token": "EGLD",
        "amount": 850,
        "expected_output": 28.5,
        "dex": "xExchange"
      }
    ]
  }
}
```

**Use Case**: Review proposed trades before execution

---

### **6. trade_approved** ✅
Risk management approved trades

```json
{
  "type": "trade_approved",
  "timestamp": "2025-10-19T10:24:14.5Z",
  "data": {
    "approved_count": 1,
    "rejected_count": 0,
    "approved_trades": [...],
    "rejected_trades": []
  }
}
```

**Use Case**: See risk checks passed

---

### **7. trade_executing** ⚡
Trade is being executed on blockchain

```json
{
  "type": "trade_executing",
  "timestamp": "2025-10-19T10:24:15Z",
  "data": {
    "trade": {
      "action": "swap",
      "from_token": "USDC",
      "to_token": "EGLD",
      "amount": 850
    },
    "status": "executing"
  }
}
```

**Use Case**: Track execution in progress

---

### **8. trade_completed** 🎉
Trade finished successfully

```json
{
  "type": "trade_completed",
  "timestamp": "2025-10-19T10:24:21Z",
  "data": {
    "success": true,
    "trade": {...},
    "profit": 15.30,
    "tx_hash": "0xabc123...",
    "execution_time": 6.2,
    "status": "completed"
  }
}
```

**Use Case**: Confirm profit and transaction

---

### **9. strategy_switched** 🔄
AI changed strategy (continuous mode)

```json
{
  "type": "strategy_switched",
  "timestamp": "2025-10-19T14:30:00Z",
  "data": {
    "old_strategy": "yield_optimizer",
    "new_strategy": "arbitrage",
    "reason": "Market volatility increased to 38%, creating arbitrage opportunities"
  }
}
```

**Use Case**: Understand why strategy changed

---

### **10. error** ❌
Something went wrong

```json
{
  "type": "error",
  "timestamp": "2025-10-19T10:25:00Z",
  "data": {
    "error": "Insufficient liquidity",
    "context": {
      "trade": {...},
      "reason": "Pool liquidity dropped below threshold"
    }
  }
}
```

**Use Case**: Debug issues

---

## 💻 **Client Examples**

### **JavaScript (Browser)**
```javascript
const session_id = "alice_1729336800";
const ws = new WebSocket(`ws://localhost:8000/ws/monitoring/${session_id}`);

ws.onopen = () => {
  console.log('✅ Connected to bot stream');
};

ws.onmessage = (event) => {
  const msg = JSON.parse(event.data);

  switch (msg.type) {
    case 'ai_thinking':
      console.log('🧠', msg.data.thought);
      break;

    case 'strategy_selected':
      console.log(`🎯 Strategy: ${msg.data.strategy} (${msg.data.confidence}% confident)`);
      console.log(`💡 Reasoning: ${msg.data.reasoning}`);
      break;

    case 'opportunity_detected':
      console.log(`🔍 Found: ${msg.data.type} - ${msg.data.profit_percent}% profit`);
      break;

    case 'trade_executing':
      console.log(`⚡ Executing: ${msg.data.trade.action}`);
      break;

    case 'trade_completed':
      if (msg.data.success) {
        console.log(`✅ Profit: $${msg.data.profit}`);
      } else {
        console.log(`❌ Trade failed`);
      }
      break;

    case 'error':
      console.error(`❌ Error: ${msg.data.error}`);
      break;
  }
};

ws.onerror = (error) => {
  console.error('WebSocket error:', error);
};

ws.onclose = () => {
  console.log('Disconnected from bot stream');
};

// Send ping every 20 seconds to keep alive
setInterval(() => {
  if (ws.readyState === WebSocket.OPEN) {
    ws.send('ping');
  }
}, 20000);
```

---

### **Python**
```python
import websocket
import json

def on_message(ws, message):
    data = json.loads(message)
    msg_type = data['type']
    msg_data = data['data']

    if msg_type == 'ai_thinking':
        print(f"🧠 {msg_data['thought']}")

    elif msg_type == 'strategy_selected':
        print(f"🎯 Strategy: {msg_data['strategy']} ({msg_data['confidence']:.0%} confident)")
        print(f"💡 Reasoning: {msg_data['reasoning']}")

    elif msg_type == 'opportunity_detected':
        print(f"🔍 Found: {msg_data['type']} - {msg_data['profit_percent']}% profit")

    elif msg_type == 'trade_completed':
        if msg_data['success']:
            print(f"✅ Profit: ${msg_data['profit']:.2f}")
        else:
            print("❌ Trade failed")

def on_error(ws, error):
    print(f"Error: {error}")

def on_close(ws, close_status_code, close_msg):
    print("Disconnected")

def on_open(ws):
    print("✅ Connected to bot stream")

session_id = "alice_1729336800"
ws_url = f"ws://localhost:8000/ws/monitoring/{session_id}"

ws = websocket.WebSocketApp(
    ws_url,
    on_message=on_message,
    on_error=on_error,
    on_close=on_close,
    on_open=on_open
)

ws.run_forever()
```

---

### **React Component**
```tsx
import { useEffect, useState } from 'react';

function BotStream({ sessionId }) {
  const [messages, setMessages] = useState([]);
  const [ws, setWs] = useState(null);

  useEffect(() => {
    const websocket = new WebSocket(
      `ws://localhost:8000/ws/monitoring/${sessionId}`
    );

    websocket.onmessage = (event) => {
      const msg = JSON.parse(event.data);
      setMessages(prev => [...prev, msg]);
    };

    setWs(websocket);

    return () => websocket.close();
  }, [sessionId]);

  return (
    <div className="bot-stream">
      <h2>Bot Activity</h2>
      {messages.map((msg, i) => (
        <div key={i} className={`message ${msg.type}`}>
          <span className="timestamp">{new Date(msg.timestamp).toLocaleTimeString()}</span>
          <span className="type">[{msg.type}]</span>
          <span className="content">
            {msg.type === 'ai_thinking' && msg.data.thought}
            {msg.type === 'strategy_selected' && `Selected: ${msg.data.strategy} (${msg.data.confidence}% confident)`}
            {msg.type === 'trade_completed' && `✅ Profit: $${msg.data.profit}`}
          </span>
        </div>
      ))}
    </div>
  );
}
```

---

## 🎨 **UI Examples**

### **Console Output**
```
10:23:45 [ai_thinking] 🧠 Analyzing with risk level: MEDIUM
10:23:45 [ai_thinking] 📊 Market: trending, volatility 22.3%
10:23:46 [strategy_selected] 🎯 Selected: arbitrage (87% confident)
10:24:12 [opportunity_detected] 🔍 Found: EGLD/MEX 1.8% profit
10:24:15 [trade_executing] ⚡ Executing: swap USDC → EGLD
10:24:21 [trade_completed] ✅ Profit: $15.30
```

### **Dashboard Display**
```
┌─ AI Status ──────────────────────────────────────┐
│ Risk Level: MEDIUM                                │
│ Strategy: Arbitrage (87% confident)               │
│ Reasoning: High volatility creates opportunities  │
└───────────────────────────────────────────────────┘

┌─ Current Action ─────────────────────────────────┐
│ ⚡ Executing trade: USDC → EGLD                   │
│ Amount: 850 USDC                                  │
│ Expected profit: $15.30                           │
└───────────────────────────────────────────────────┘

┌─ Recent Trades ──────────────────────────────────┐
│ 10:24:21 ✅ +$15.30 (EGLD/MEX arbitrage)         │
│ 10:18:45 ✅ +$8.75 (UTK/USDC arbitrage)          │
│ 10:12:30 ✅ +$12.40 (MEX/WEGLD arbitrage)        │
└───────────────────────────────────────────────────┘
```

---

## 🔧 **Tips**

### **Reconnection**
```javascript
function connectWebSocket(sessionId, maxRetries = 5) {
  let retries = 0;

  function connect() {
    const ws = new WebSocket(`ws://localhost:8000/ws/monitoring/${sessionId}`);

    ws.onclose = () => {
      if (retries < maxRetries) {
        retries++;
        console.log(`Reconnecting... (${retries}/${maxRetries})`);
        setTimeout(connect, 2000);
      }
    };

    return ws;
  }

  return connect();
}
```

### **Message Filtering**
```javascript
// Only show important events
ws.onmessage = (event) => {
  const msg = JSON.parse(event.data);

  const important = ['strategy_selected', 'trade_completed', 'error'];

  if (important.includes(msg.type)) {
    console.log(msg);
  }
};
```

### **Performance**
- Messages are lightweight (<1KB each)
- Keepalive pings every 30s
- Auto-reconnect on disconnect
- No message buffering (real-time only)

---

## ✅ **Summary**

**Connect Once**: `ws://localhost:8000/ws/monitoring/{session_id}`

**See Everything**:
- AI thinking process
- Strategy selection
- Opportunity detection
- Trade execution
- Profits and losses

**Use Anywhere**: JavaScript, Python, React, Vue, any WebSocket client

**Result**: Full transparency into bot's decision-making and actions! 🤖✨
