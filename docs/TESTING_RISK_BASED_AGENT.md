# Testing Risk-Based AI Agent Feature

## Quick Start Guide

### Prerequisites

1. **Backend Running**:
   ```bash
   cd hyperyield/backend
   uvicorn src.main:app --reload --port 8000
   ```

2. **Frontend Running**:
   ```bash
   cd hyperyield/frontend
   npm run dev
   ```

## Testing Steps

### 1. Navigate to Agents Page

1. Open browser to `http://localhost:3000`
2. Go to Dashboard → Agents section
3. Click **"Configure"** button

### 2. Test Risk Selection

You should see three risk level cards:

#### Conservative (Low Risk)
- Green theme with Shield icon
- Expected: 5-15% APY
- AI may select: DCA, Yield Optimizer
- Characteristics: Smaller positions, established pools

#### Balanced (Medium Risk)
- Yellow theme with TrendingUp icon
- Expected: 15-35% APY
- AI may select: All 4 strategies
- Characteristics: Moderate positions, all strategies

#### Aggressive (High Risk)
- Orange theme with Flame icon
- Expected: 35-100%+ APY
- AI may select: Arbitrage, High-Yield, Grid
- Characteristics: Larger positions, all opportunities

### 3. Select a Risk Level

1. Click on any risk card (e.g., "Balanced")
2. Card should highlight with colored border
3. Checkmark appears in top-right
4. Info section appears at bottom explaining next steps
5. Big purple button appears: **"Let AI Choose Strategy"**

### 4. Let AI Choose Strategy

1. Click **"Let AI Choose Strategy"**
2. You'll see a loading screen:
   - Spinning loader
   - "AI is Analyzing Market..."
   - "Analyzing volatility, liquidity, and market conditions..."

### 5. Review AI Decision

After a few seconds, you'll see the AI Decision screen with multiple sections:

#### Main Decision Card (Purple gradient)
- Selected strategy (e.g., "GRID")
- Confidence percentage (e.g., "85% (Very High)")
- Summary reasoning
- Risk level selected

#### Market Analysis Card
Shows real-time market data:
- Volatility: X.X%
- Market State: trending/ranging/volatile
- Sentiment: bullish/bearish/neutral
- Total Liquidity: $XX.XM

#### AI Reasoning Process Card
Complete thought process:
```
🧠 Analyzing with risk level: MEDIUM
📊 Market: ranging, volatility 15.2%, sentiment neutral
🎯 Allowed strategies for medium risk: dca, grid, yield_optimizer, arbitrage

🔍 Evaluating GRID:
   Base weight: 1.3x → 65 points
   Market fit: +30 points
   Risk alignment: +20 points
   Final score: 95%

🔍 Evaluating YIELD_OPTIMIZER:
   ...

✅ DECISION: GRID
📈 Confidence: 85%
💡 Reasoning: Volatility (15.2%) perfect for grid trading | Sideways market perfect for grid trading | Good confidence in this strategy
```

#### Risk Management Rules Card (Blue background)
- Allowed Strategies: ✓ DCA, ✓ Grid, ✓ Yield Optimizer, ✓ Arbitrage
- Forbidden Strategies: (none for medium risk)
- Position Size Multiplier: 1.0x (Balanced)

#### Alternative Options Card
Shows other strategies AI considered:
- Strategy name
- Confidence score
- Reasoning for each

### 6. Start or Change Decision

Two buttons at bottom:
1. **"Choose Different Risk Level"** - Go back to risk selection
2. **"Start AI Agent"** (Green gradient) - Start the agent

### 7. Start the Agent

1. Click **"Start AI Agent"**
2. Toast notification appears: "Agent Started"
3. Redirected to Dashboard view
4. See your active agent with AI-selected strategy

## Test Cases

### Test Case 1: Low Risk Selection

**Steps**:
1. Select "Conservative" risk
2. Click "Let AI Choose Strategy"
3. Verify AI selects DCA or Yield Optimizer (never Arbitrage)
4. Check confidence level
5. Verify position multiplier is 0.5x

**Expected Result**:
- Strategy: DCA or Yield Optimizer
- Forbidden: Arbitrage
- Position size: 50% of max

### Test Case 2: Medium Risk Selection

**Steps**:
1. Select "Balanced" risk
2. Click "Let AI Choose Strategy"
3. Verify AI can select any strategy
4. Check market conditions influence selection

**Expected Result**:
- Any strategy possible
- No forbidden strategies
- Position size: 100% of max

### Test Case 3: High Risk Selection

**Steps**:
1. Select "Aggressive" risk
2. Click "Let AI Choose Strategy"
3. Verify AI prefers Arbitrage if market is volatile
4. Check DCA is forbidden

**Expected Result**:
- Strategy: Arbitrage, Grid, or Yield Optimizer
- Forbidden: DCA
- Position size: 150% of max

### Test Case 4: Market Condition Adaptation

**Test Different Market Scenarios**:

**Volatile Market** (volatility > 20%):
- Low Risk: Should select DCA
- Medium Risk: Should prefer Grid or Arbitrage
- High Risk: Should strongly prefer Arbitrage

**Stable Market** (volatility < 10%):
- Low Risk: Should prefer Yield Optimizer
- Medium Risk: Should prefer Yield Optimizer or DCA
- High Risk: Should prefer Yield Optimizer (high-yield pools)

**Ranging Market**:
- All risks should favor Grid Trading if allowed

## API Testing

### Test API Directly

```bash
curl -X POST http://localhost:8000/api/demo/agents/create-risk-based \
  -H "Content-Type: application/json" \
  -d '{
    "credential_id": "test_123",
    "agent_purpose": "Test AI Agent",
    "risk_level": "medium",
    "config": {}
  }'
```

**Expected Response**:
```json
{
  "credential_id": "test_123",
  "agent_purpose": "Test AI Agent (AI-Selected: GRID)",
  "strategy": "grid",
  "config": {...},
  "status": "created",
  "ai_decision": {
    "selected_strategy": "grid",
    "confidence": 0.85,
    "risk_level": "medium",
    "reasoning": "Volatility (15.2%) perfect for grid trading | ...",
    "thought_process": ["🧠 Analyzing...", "..."],
    "market_snapshot": {
      "volatility": 15.2,
      "state": "ranging",
      "sentiment": "neutral",
      "tvl_usd": 45000000
    },
    "risk_constraints": {
      "allowed_strategies": ["dca", "grid", "yield_optimizer", "arbitrage"],
      "forbidden_strategies": [],
      "max_trade_size_multiplier": 1.0
    },
    "alternative_strategies": [...]
  }
}
```

### Test Invalid Risk Level

```bash
curl -X POST http://localhost:8000/api/demo/agents/create-risk-based \
  -H "Content-Type: application/json" \
  -d '{
    "credential_id": "test_invalid",
    "agent_purpose": "Test",
    "risk_level": "invalid",
    "config": {}
  }'
```

**Expected**: 400 error with message about invalid risk level

## Verification Checklist

### Frontend
- [ ] Risk selector displays 3 cards correctly
- [ ] Cards highlight on selection
- [ ] "Let AI Choose Strategy" button appears
- [ ] Loading screen shows during analysis
- [ ] AI decision screen displays all sections
- [ ] Main decision card shows strategy and confidence
- [ ] Market analysis shows real data
- [ ] AI thought process is readable and formatted
- [ ] Risk constraints display correctly
- [ ] Alternative strategies shown
- [ ] Can go back to risk selection
- [ ] Can start agent from decision screen
- [ ] Agent appears in dashboard after starting

### Backend
- [ ] `/create-risk-based` endpoint responds
- [ ] Market analysis runs successfully
- [ ] AI selects strategy based on risk level
- [ ] Risk constraints are enforced
- [ ] Confidence score is calculated
- [ ] Thought process is generated
- [ ] Alternative strategies are returned
- [ ] Agent is created with selected strategy
- [ ] Agent can be started successfully

### AI Decision Logic
- [ ] Low risk never selects Arbitrage
- [ ] High risk never selects DCA
- [ ] Volatile markets favor Arbitrage (high risk)
- [ ] Ranging markets favor Grid Trading
- [ ] Stable markets favor Yield Optimizer
- [ ] Confidence scores are reasonable (0.5-1.0)
- [ ] Alternative strategies have lower scores

## Common Issues

### Issue: Backend not running
**Symptom**: Network errors, "Failed to create agent"
**Solution**: Start backend: `uvicorn src.main:app --reload --port 8000`

### Issue: Market analysis fails
**Symptom**: AI returns fallback strategy with error
**Solution**: Check xExchange GraphQL API is accessible

### Issue: No alternative strategies
**Symptom**: Alternatives section is empty
**Solution**: This is normal if only one strategy is allowed for the risk level

### Issue: Confidence always 50%
**Symptom**: All decisions show 50% confidence
**Solution**: Check if error is occurring in strategy selection logic

## Success Criteria

✅ User can select risk level easily
✅ AI analyzes market in <5 seconds
✅ AI decision is clear and transparent
✅ Reasoning is understandable to non-technical users
✅ Market data is real and current
✅ Agent starts successfully with AI-selected strategy
✅ User can change their mind before starting
✅ System adapts to different market conditions

## Next Steps After Testing

1. Monitor agent performance with AI-selected strategies
2. Collect user feedback on AI decisions
3. Track which risk levels are most popular
4. Analyze if AI decisions lead to better outcomes
5. Iterate on scoring algorithm based on results

---

**Note**: The AI's strategy selection will vary based on real-time market conditions. The examples above are illustrative - actual selections will depend on current volatility, liquidity, and market state.
