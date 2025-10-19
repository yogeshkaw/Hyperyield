## 🤖 Autonomous Strategy Selection

### The Question: Should AI Pick the Strategy?

**Answer**: YES! With user control levels.

---

## 🎯 **Three Autonomy Levels**

### 1️⃣ **FULL_AUTO** (Recommended for Experienced Users)

**Behavior**:
- ✅ AI autonomously selects best strategy
- ✅ AI switches strategies as market changes
- ✅ No user approval needed
- ✅ User receives notifications of decisions

**Example**:
```python
POST /api/monitoring/start
{
  "autonomy_level": "full_auto",
  "user_preferences": {
    "risk_tolerance": "medium",
    "max_trade_size": 5000
  },
  # No strategy specified - AI decides!
}
```

**Output**:
```json
{
  "strategy_selected": "arbitrage",
  "ai_reasoning": "Market volatility (22.3%) creates arbitrage opportunities | High liquidity allows quick execution | ✅ Very high confidence in this strategy",
  "confidence": 0.87,
  "alternatives": [
    {"strategy": "grid", "confidence": 0.64},
    {"strategy": "yield_optimizer", "confidence": 0.53}
  ]
}
```

---

### 2️⃣ **SEMI_AUTO** (Recommended for Most Users)

**Behavior**:
- ✅ AI recommends strategy
- ⚠️ User approves initial strategy
- ⚠️ User approves major strategy switches
- ✅ AI auto-adjusts parameters within strategy

**Example**:
```python
POST /api/monitoring/start
{
  "autonomy_level": "semi_auto",
  "user_preferences": {
    "risk_tolerance": "low"
  }
}
```

**AI Response**:
```json
{
  "status": "awaiting_approval",
  "ai_recommendation": {
    "strategy": "dca",
    "confidence": 0.92,
    "reasoning": "Systematic buying reduces timing risk | Low risk matches your preference | ✅ Very high confidence",
    "estimated_apy": "12-18%",
    "risk_level": "low"
  },
  "user_action_required": "approve_or_select_alternative"
}
```

**User Approves**:
```python
POST /api/monitoring/approve-strategy
{
  "session_id": "...",
  "approved": true  # or false to pick alternative
}
```

---

### 3️⃣ **MANUAL** (Full User Control)

**Behavior**:
- ❌ AI does NOT select strategy
- ✅ User specifies strategy explicitly
- ✅ AI provides market analysis only
- ✅ AI warns if strategy is suboptimal

**Example**:
```python
POST /api/monitoring/start
{
  "autonomy_level": "manual",
  "strategy": "grid",  # User picks
  "strategy_params": {...}
}
```

**AI Feedback**:
```json
{
  "status": "running",
  "strategy": "grid",
  "ai_feedback": {
    "suitability": "moderate",
    "confidence": 0.58,
    "warning": "⚠️ Current market volatility (45%) is outside optimal range for grid trading (10-40%). Consider arbitrage instead.",
    "alternative_recommendation": "arbitrage"
  }
}
```

---

## 🧠 **How AI Selects Strategies**

### Strategy Scoring Algorithm

The AI scores each strategy (0-100 points) based on:

| Factor | Weight | Evaluation |
|--------|--------|------------|
| **Volatility Match** | 30% | Is current volatility in optimal range? |
| **Market State** | 25% | Does market state fit strategy? (ranging, trending, volatile) |
| **Risk Tolerance** | 20% | Does strategy risk match user preference? |
| **Liquidity** | 15% | Is liquidity sufficient for strategy? |
| **Historical Performance** | 10% | How has strategy performed recently? |

### Strategy Conditions Matrix

| Strategy | Volatility Range | Best Market State | Risk Level | Frequency |
|----------|-----------------|-------------------|------------|-----------|
| **Arbitrage** | 5-50% | Trending/Volatile | Medium | High |
| **DCA** | 0-100% (any) | Any | Low | Low |
| **Grid** | 10-40% | Ranging (sideways) | Medium | Medium |
| **Yield Optimizer** | 0-30% | Stable/Ranging | Medium | Low |

---

## 📊 **Real-World Example**

### Scenario: Market Goes from Stable → Volatile

**Initial State (Morning)**:
```json
{
  "market_conditions": {
    "volatility": 8%,
    "state": "ranging",
    "sentiment": "stable"
  },
  "ai_selection": {
    "strategy": "yield_optimizer",
    "reasoning": "Stable market favors yield farming | Low volatility (8%) ideal for LP positions",
    "confidence": 0.89
  }
}
```

**Market Changes (Afternoon)**:
```json
{
  "market_conditions": {
    "volatility": 38%,
    "state": "volatile",
    "sentiment": "highly_volatile"
  },
  "ai_detects_change": true,
  "ai_recommendation": {
    "should_switch": true,
    "from": "yield_optimizer",
    "to": "arbitrage",
    "reasoning": "Volatility increased to 38% | Arbitrage opportunities now abundant | Yield positions at risk of impermanent loss",
    "confidence": 0.91
  }
}
```

**User Notification (SEMI_AUTO mode)**:
```json
{
  "notification_type": "strategy_switch_required",
  "message": "⚠️ Market conditions changed significantly. AI recommends switching from Yield Optimizer to Arbitrage.",
  "urgency": "medium",
  "auto_execute_in_seconds": 300,  // 5 minutes to approve
  "action_required": "approve_or_reject"
}
```

**Auto-Switch (FULL_AUTO mode)**:
```json
{
  "notification_type": "strategy_switched",
  "message": "✅ AI switched strategy: Yield Optimizer → Arbitrage due to increased volatility",
  "previous_strategy": "yield_optimizer",
  "new_strategy": "arbitrage",
  "reasoning": "...",
  "executed_at": "2025-10-19T14:23:11Z"
}
```

---

## 🔄 **Strategy Switching Logic**

### When AI Switches Strategies

AI automatically switches (in FULL_AUTO mode) or recommends switch (SEMI_AUTO) when:

1. **Market Conditions Change**:
   - Volatility changes by >20%
   - Market state shifts (ranging → trending)
   - Liquidity drops significantly

2. **Performance Issues**:
   - Win rate < 40%
   - Consecutive losses > 3
   - Better alternative has >20% higher confidence

3. **Opportunity Detection**:
   - High-profit arbitrage opportunity (>2%)
   - New high-APY pool discovered (>30%)

### Switch Safety Rules

✅ **Switch allowed if**:
- No trades currently executing
- New strategy confidence > current + 15%
- VC permissions allow new strategy

❌ **Switch blocked if**:
- Active trades in progress
- User explicitly disabled switching
- New strategy outside VC allowed_protocols

---

## 🎨 **User Experience Flow**

### FULL_AUTO Flow
```
User Starts Monitoring
       ↓
AI: "Starting with DCA based on current stable market"
       ↓
[6 hours later - market becomes volatile]
       ↓
AI: "Switched to Arbitrage - detected 2.3% profit opportunity"
       ↓
User Notification: "✅ Strategy changed: DCA → Arbitrage"
       ↓
[Continues monitoring with new strategy]
```

### SEMI_AUTO Flow
```
User Starts Monitoring
       ↓
AI: "I recommend DCA strategy (92% confidence). Approve?"
       ↓
User: "Approve"
       ↓
[6 hours later - market becomes volatile]
       ↓
AI: "Market changed. Should I switch to Arbitrage? You have 5 minutes to decide."
       ↓
User: [No response - auto-approves after 5 min]
       ↓
AI: "✅ Switched to Arbitrage"
```

### MANUAL Flow
```
User: "Use Grid trading strategy"
       ↓
AI: "⚠️ Warning: Current volatility (45%) is outside optimal range for Grid (10-40%). Proceed anyway?"
       ↓
User: "Yes, proceed"
       ↓
AI: "Running Grid strategy as requested. Monitoring closely."
       ↓
[Market stabilizes]
       ↓
AI: "ℹ️ FYI: Market now suitable for Grid. Current conditions: volatility 22%"
```

---

## 📝 **API Examples**

### Start with AI Strategy Selection
```python
POST /api/monitoring/start
{
  "user_id": "user_123",
  "wallet_address": "erd1...",
  "permission_id": "perm_abc",
  "permissions": {...},

  # NEW: Autonomy level (replaces manual strategy selection)
  "autonomy_level": "full_auto",  # or "semi_auto" or "manual"

  # NEW: User preferences (AI uses these for decisions)
  "user_preferences": {
    "risk_tolerance": "medium",  # low, medium, high
    "preferred_strategies": ["arbitrage", "dca"],  # optional: limit AI choices
    "min_confidence_threshold": 0.7,  # only execute if AI >70% confident
    "notification_channels": ["email", "push"]
  },

  # OPTIONAL: Only needed in "manual" mode
  "strategy": "dca",
  "strategy_params": {...}
}
```

### Response with AI Decision
```json
{
  "status": "success",
  "session_id": "session_xyz",
  "ai_decision": {
    "strategy_selected": "arbitrage",
    "confidence": 0.87,
    "reasoning": "Market volatility (22.3%) creates arbitrage opportunities | High liquidity allows quick execution | ✅ Very high confidence",
    "alternatives": [
      {"strategy": "grid", "confidence": 0.64, "reasoning": "..."},
      {"strategy": "dca", "confidence": 0.52, "reasoning": "..."}
    ],
    "market_snapshot": {
      "volatility": 22.3,
      "state": "trending",
      "tvl": 2450000,
      "top_opportunity": "EGLD/MEX 1.8% profit"
    }
  },
  "execution_mode": "full_auto",
  "next_evaluation": "2025-10-19T15:00:00Z"
}
```

---

## ⚙️ **Configuration**

### User Profile Settings
```python
# Store in user preferences
{
  "autonomy_settings": {
    "default_level": "semi_auto",
    "allow_strategy_switching": true,
    "require_approval_for": ["new_strategy", "high_risk_trades"],
    "auto_approve_after_seconds": 300,
    "confidence_thresholds": {
      "execute_immediately": 0.85,
      "require_approval": 0.60,
      "reject_automatically": 0.40
    }
  },
  "risk_profile": {
    "tolerance": "medium",
    "max_single_trade": 5000,
    "max_daily_volume": 50000,
    "preferred_strategies": ["arbitrage", "dca", "yield_optimizer"]
  }
}
```

---

## 🎯 **Recommendation**

### For HyperYield Users:

| User Type | Recommended Level | Reason |
|-----------|------------------|--------|
| **Experienced Traders** | FULL_AUTO | Trust AI for optimal decisions, focus on monitoring |
| **Moderate Experience** | SEMI_AUTO | AI assists but user maintains control |
| **Beginners** | SEMI_AUTO | Learn from AI recommendations |
| **Manual Traders** | MANUAL | Full control with AI insights |

### Default Setting
**Recommended**: `SEMI_AUTO` (best balance of autonomy and control)

---

## ✅ **Implementation Status**

- [x] Strategy selector agent (`strategy_selector.py`)
- [x] Scoring algorithm (5-factor model)
- [x] Market condition matching
- [x] Strategy switching logic
- [x] Integration with market analysis agent
- [ ] User approval workflow (SEMI_AUTO)
- [ ] Notification system
- [ ] Performance tracking
- [ ] Historical learning

---

## 🚀 **Next Steps**

1. **Update AgentState** to include `autonomy_level`, `user_preferences`, `strategy_recommendation`
2. **Create approval API** for SEMI_AUTO mode
3. **Add notification system** for strategy changes
4. **Implement performance tracking** for AI learning
5. **Build user dashboard** to review AI decisions

---

**Key Insight**: The AI should be **intelligent** but **respectful of user control**. The autonomy level system gives users the flexibility to choose their comfort level while benefiting from AI optimization.
