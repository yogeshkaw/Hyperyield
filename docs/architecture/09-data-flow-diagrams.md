# Data Flow Diagrams

## Overview

This document provides detailed data flow diagrams for all major workflows in the HyperYield multi-agent trading system. These diagrams show how data moves through the system, from user input through agent processing to blockchain execution.

## 1. Normal Trading Workflow Data Flow

### High-Level Overview

```
External Data Sources → Data Ingestion → Agent Processing → Execution → Blockchain
         │                    │                 │               │            │
         ▼                    ▼                 ▼               ▼            ▼
    ┌─────────┐         ┌─────────┐       ┌─────────┐    ┌─────────┐  ┌─────────┐
    │ Market  │────────>│ Market  │──────>│Strategy │───>│  Risk   │─>│ Execute │
    │ Data    │         │ Monitor │       │ Agent   │    │ Agent   │  │ on Chain│
    │ APIs    │         │ Service │       │         │    │         │  │         │
    └─────────┘         └─────────┘       └─────────┘    └─────────┘  └─────────┘
         │                    │                 │               │            │
         ▼                    ▼                 ▼               ▼            ▼
    [Cache Layer]       [Event Bus]       [State Store]  [Database]  [Block Explorer]
```

### Detailed Data Flow

```
Step 1: Market Data Collection
───────────────────────────────
┌─────────────┐
│ xExchange   │────┐
│ API         │    │
└─────────────┘    │
                   │     ┌──────────────┐      ┌──────────────┐
┌─────────────┐    ├────>│ Market       │─────>│ Redis Cache  │
│ JewelSwap   │────┤     │ Monitor      │      │ (30s TTL)    │
│ API         │    │     │ Service      │      └──────────────┘
└─────────────┘    │     └──────────────┘              │
                   │            │                       │
┌─────────────┐    │            │                       │
│ Autoscale   │────┘            ▼                       ▼
│ API         │          ┌──────────────┐      ┌──────────────┐
└─────────────┘          │ Market Pulse │      │ Price Feeds  │
                         │ Aggregation  │      │ Storage      │
                         └──────────────┘      └──────────────┘


Step 2: Market Analysis Agent
──────────────────────────────
┌──────────────┐
│ Market Pulse │
│ Data         │
└──────┬───────┘
       │
       ▼
┌──────────────────────┐
│ Market Analysis      │
│ Agent                │
│                      │
│ Input:               │
│  - price_feeds       │
│  - liquidity_data    │
│  - volume_24h        │
│  - volatility        │
│                      │
│ Processing:          │
│  - Calculate metrics │
│  - Identify trends   │
│  - Find opportunities│
│  - Score confidence  │
│                      │
│ Output:              │
│  - market_analysis   │
│  - opportunities[]   │
│  - sentiment         │
└──────┬───────────────┘
       │
       ├─────────────────────────────┐
       │                             │
       ▼                             ▼
┌──────────────┐            ┌──────────────┐
│ Agent State  │            │ Event Bus    │
│ Update       │            │ Publish      │
│              │            │              │
│ state[       │            │ {            │
│  "market_    │            │  type:       │
│   analysis"  │            │  "agent_     │
│ ] = result   │            │   thought",  │
│              │            │  content:    │
│              │            │  "Analyzed..." │
│              │            │ }            │
└──────────────┘            └──────────────┘


Step 3: Strategy Agent
──────────────────────
┌──────────────┐
│ Agent State  │
│              │
│ {            │
│  market_     │
│   analysis,  │
│  strategy,   │
│  params      │
│ }            │
└──────┬───────┘
       │
       ▼
┌──────────────────────┐
│ Strategy Agent       │
│                      │
│ Input:               │
│  - market_analysis   │
│  - opportunities     │
│  - strategy params   │
│                      │
│ Processing:          │
│  - Evaluate strategy │
│  - Check conditions  │
│  - Calculate sizes   │
│  - Build trades      │
│                      │
│ Output:              │
│  - proposed_trades[] │
└──────┬───────────────┘
       │
       ├─────────────────────────────┐
       │                             │
       ▼                             ▼
┌──────────────┐            ┌──────────────┐
│ Agent State  │            │ Event Bus    │
│ Update       │            │ Publish      │
│              │            │              │
│ state[       │            │ {            │
│  "proposed_  │            │  type:       │
│   trades"    │            │  "agent_     │
│ ] = [...]    │            │   decision", │
│              │            │  action:     │
│              │            │  "trade_     │
│              │            │   proposed"  │
│              │            │ }            │
└──────────────┘            └──────────────┘


Step 4: Risk Management Agent
──────────────────────────────
┌──────────────┐
│ Agent State  │
│              │
│ {            │
│  proposed_   │
│   trades,    │
│  permissions,│
│  portfolio   │
│ }            │
└──────┬───────┘
       │
       ▼
┌──────────────────────┐
│ Risk Management      │
│ Agent                │
│                      │
│ Input:               │
│  - proposed_trades   │
│  - user_permissions  │
│  - portfolio_state   │
│                      │
│ Processing:          │
│  - Validate limits   │
│  - Calculate risks   │
│  - Check slippage    │
│  - Assess portfolio  │
│                      │
│ Output:              │
│  - approved_trades[] │
│  - rejected_trades[] │
│  - risk_scores       │
└──────┬───────────────┘
       │
       ├─────────────────────────────┐
       │                             │
       ▼                             ▼
┌──────────────┐            ┌──────────────┐
│ Agent State  │            │ Event Bus    │
│ Update       │            │ Publish      │
│              │            │              │
│ state[       │            │ {            │
│  "approved_  │            │  type:       │
│   trades",   │            │  "agent_     │
│  "rejected_  │            │   decision", │
│   trades"    │            │  action:     │
│ ] = [...]    │            │  "approved"  │
│              │            │ }            │
└──────────────┘            └──────────────┘


Step 5: Execution Agent
────────────────────────
┌──────────────┐
│ Agent State  │
│              │
│ {            │
│  approved_   │
│   trades,    │
│  wallet_     │
│   address    │
│ }            │
└──────┬───────┘
       │
       ▼
┌──────────────────────┐
│ Execution Agent      │
│                      │
│ Input:               │
│  - approved_trades   │
│  - wallet_address    │
│                      │
│ Processing:          │
│  - Build transaction │
│  - Estimate gas      │
│  - Sign transaction  │
│  - Submit to chain   │
│  - Monitor confirm   │
│                      │
│ Output:              │
│  - executed_trades[] │
│  - tx_hashes         │
│  - results           │
└──────┬───────────────┘
       │
       ├───────────────────────┐
       │                       │
       ▼                       ▼
┌──────────────┐      ┌──────────────┐
│ MultiversX   │      │ Event Bus    │
│ Blockchain   │      │ Publish      │
│              │      │              │
│ Transaction  │      │ {            │
│ Submitted    │      │  type:       │
│              │      │  "trade_     │
│ TX: 0xabc... │      │   execution" │
│              │      │  status:     │
│              │      │  "success"   │
│              │      │ }            │
└──────┬───────┘      └──────┬───────┘
       │                     │
       ▼                     ▼
┌──────────────┐      ┌──────────────┐
│ PostgreSQL   │      │ WebSocket    │
│ Database     │      │ Broadcast    │
│              │      │              │
│ Store Trade  │      │ Notify User  │
│ Record       │      │              │
└──────────────┘      └──────────────┘
```

## 2. Strategy Switching Data Flow

```
Continuous Monitoring Loop
──────────────────────────

┌──────────────────────┐
│ Market Monitor       │◄─────────────┐
│ (Every 30 seconds)   │              │
└──────────┬───────────┘              │
           │                          │
           ▼                          │
┌──────────────────────┐              │
│ Market Conditions    │              │
│ Snapshot             │              │
│                      │              │
│ {                    │              │
│  volatility: 28.5,   │              │
│  liquidity: 2.5M,    │              │
│  trend: 0.2,         │              │
│  sentiment: "mod"    │              │
│ }                    │              │
└──────────┬───────────┘              │
           │                          │
           ▼                          │
┌──────────────────────┐              │
│ Strategy Evaluator   │              │
│                      │              │
│ For each strategy:   │              │
│  - Calculate score   │              │
│  - Apply constraints │              │
│  - Adjust for perf   │              │
│                      │              │
│ Scores: {            │              │
│  dca: 0.62,          │              │
│  grid: 0.85,         │              │
│  yield: 0.54,        │              │
│  arb: 0.48           │              │
│ }                    │              │
└──────────┬───────────┘              │
           │                          │
           ▼                          │
┌──────────────────────┐              │
│ Switch Decision      │              │
│ Logic                │              │
│                      │              │
│ IF best != current   │              │
│  AND improvement     │              │
│      > threshold     │              │
│  AND min_duration OK │              │
│ THEN switch          │              │
└──────────┬───────────┘              │
           │                          │
           ├──────────────────────┐   │
           │                      │   │
      (No Switch)          (Yes Switch)
           │                      │   │
           │                      ▼   │
           │              ┌──────────────────┐
           │              │ Execute Switch   │
           │              │                  │
           │              │ 1. Close         │
           │              │    positions     │
           │              │ 2. Update state  │
           │              │ 3. Initialize    │
           │              │    new strategy  │
           │              │ 4. Emit event    │
           │              └────────┬─────────┘
           │                       │
           │                       ▼
           │              ┌──────────────────┐
           │              │ Event Bus        │
           │              │                  │
           │              │ {                │
           │              │  type:           │
           │              │   "strategy_     │
           │              │    change",      │
           │              │  previous: "dca",│
           │              │  current: "grid" │
           │              │ }                │
           │              └────────┬─────────┘
           │                       │
           │                       ▼
           │              ┌──────────────────┐
           │              │ WebSocket        │
           │              │ Broadcast        │
           │              │                  │
           │              │ Notify user of   │
           │              │ strategy change  │
           │              └────────┬─────────┘
           │                       │
           └───────────────────────┴─────────┘
                         │
                         │ (Wait 30s)
                         │
                         └───────────────────►
```

## 3. Force Trade Data Flow

```
User-Initiated Trade
────────────────────

┌──────────────┐
│ User clicks  │
│ "Force Trade"│
│ button       │
└──────┬───────┘
       │
       ▼
┌──────────────────────┐
│ Force Trade Form     │
│                      │
│ User Input:          │
│  - action: swap      │
│  - from: USDC        │
│  - to: EGLD          │
│  - amount: 100       │
│  - dex: xExchange    │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Client-side          │
│ Validation           │
│                      │
│ Check:               │
│  - Required fields   │
│  - Amount format     │
│  - Token validity    │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ POST /api/v1/        │
│ force-trade          │
│                      │
│ Send trade request   │
│ to backend           │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Backend Pre-flight   │
│ Validation           │
│                      │
│ Run async checks:    │
│  - Permissions       │
│  - Amount limits     │
│  - Balance           │
│  - Liquidity         │
│  - Rate limiting     │
└──────┬───────────────┘
       │
       ├────────────────────────┐
       │                        │
   (Invalid)               (Valid)
       │                        │
       ▼                        ▼
┌──────────────┐      ┌──────────────────┐
│ Return Error │      │ Calculate        │
│              │      │ Estimated Output │
│ {            │      │                  │
│  success:    │      │ - Get price      │
│   false,     │      │ - Calc impact    │
│  error: ...  │      │ - Estimate gas   │
│ }            │      └────────┬─────────┘
└──────────────┘               │
                               ▼
                      ┌──────────────────┐
                      │ Generate         │
                      │ Confirmation ID  │
                      │                  │
                      │ Store pending    │
                      │ trade in memory  │
                      └────────┬─────────┘
                               │
                               ▼
                      ┌──────────────────┐
                      │ WebSocket        │
                      │ Send             │
                      │                  │
                      │ {                │
                      │  type:           │
                      │   "force_trade_  │
                      │    confirmation_ │
                      │    required",    │
                      │  estimated_      │
                      │   details: {...} │
                      │ }                │
                      └────────┬─────────┘
                               │
                               ▼
                      ┌──────────────────┐
                      │ User Confirmation│
                      │ Dialog           │
                      │                  │
                      │ Show:            │
                      │  - Trade details │
                      │  - Estimated out │
                      │  - Warnings      │
                      │                  │
                      │ [Cancel] [Confirm]
                      └────────┬─────────┘
                               │
                    ┌──────────┴──────────┐
                    │                     │
               (Cancel)              (Confirm)
                    │                     │
                    ▼                     ▼
          ┌──────────────┐     ┌──────────────────┐
          │ Discard      │     │ POST /api/v1/    │
          │ Pending      │     │ force-trade/     │
          │ Trade        │     │ confirm          │
          └──────────────┘     │                  │
                               │ {                │
                               │  confirmation_id │
                               │  confirmed: true │
                               │ }                │
                               └────────┬─────────┘
                                        │
                                        ▼
                               ┌──────────────────┐
                               │ Create Approved  │
                               │ Trade            │
                               │                  │
                               │ {                │
                               │  trade_id,       │
                               │  source:         │
                               │   "force_trade", │
                               │  approved: true, │
                               │  ...             │
                               │ }                │
                               └────────┬─────────┘
                                        │
                                        ▼
                               ┌──────────────────┐
                               │ Inject into      │
                               │ Agent Workflow   │
                               │                  │
                               │ state[           │
                               │  "approved_      │
                               │   trades"        │
                               │ ] = [trade]      │
                               └────────┬─────────┘
                                        │
                                        ▼
                               ┌──────────────────┐
                               │ Risk Agent       │
                               │ (Lightweight)    │
                               │                  │
                               │ Validate safety  │
                               │ checks           │
                               └────────┬─────────┘
                                        │
                                        ▼
                               ┌──────────────────┐
                               │ Execution Agent  │
                               │                  │
                               │ 1. Build TX      │
                               │ 2. Sign TX       │
                               │ 3. Submit TX     │
                               │ 4. Monitor       │
                               └────────┬─────────┘
                                        │
                              ┌─────────┴─────────┐
                              │                   │
                         (Success)           (Failed)
                              │                   │
                              ▼                   ▼
                    ┌──────────────┐    ┌──────────────┐
                    │ Update DB    │    │ Update DB    │
                    │              │    │              │
                    │ Store        │    │ Store failed │
                    │ executed     │    │ trade record │
                    │ trade        │    └──────┬───────┘
                    └──────┬───────┘           │
                           │                   │
                           ▼                   ▼
                    ┌──────────────────────────┐
                    │ WebSocket Broadcast      │
                    │                          │
                    │ {                        │
                    │  type: "trade_execution",│
                    │  status: "success|failed"│
                    │  tx_hash: ...,           │
                    │  ...                     │
                    │ }                        │
                    └────────┬─────────────────┘
                             │
                             ▼
                    ┌──────────────┐
                    │ Update UI    │
                    │              │
                    │ Show result  │
                    │ to user      │
                    └──────────────┘
```

## 4. Real-time Event Broadcasting Data Flow

```
Event Generation → Event Bus → WebSocket Manager → Client Update
        │              │               │                  │
        ▼              ▼               ▼                  ▼

┌────────────────┐
│ Agent emits    │
│ state change   │
│                │
│ await          │
│  event_bus.    │
│   publish(     │
│    "agent_     │
│     state_     │
│     change",   │
│    {...}       │
│   )            │
└───────┬────────┘
        │
        ▼
┌────────────────────────┐
│ Event Bus              │
│                        │
│ 1. Validate event      │
│ 2. Add metadata        │
│    - event_id          │
│    - timestamp         │
│    - trace_id          │
│ 3. Store in history    │
│ 4. Notify subscribers  │
└───────┬────────────────┘
        │
        ├───────────────────────┐
        │                       │
        ▼                       ▼
┌────────────────┐    ┌────────────────┐
│ WebSocket      │    │ Database       │
│ Subscriber     │    │ Subscriber     │
│                │    │                │
│ Filter by:     │    │ Store event    │
│  - user_id     │    │ for audit      │
│  - event_type  │    │                │
└───────┬────────┘    └────────────────┘
        │
        ▼
┌────────────────────────┐
│ WebSocket Manager      │
│                        │
│ 1. Find connections    │
│    for user_id         │
│ 2. Serialize event     │
│    to JSON             │
│ 3. Compress if large   │
│ 4. Send to all         │
│    user connections    │
└───────┬────────────────┘
        │
        ├────────────────┬────────────────┐
        │                │                │
        ▼                ▼                ▼
┌────────────┐  ┌────────────┐  ┌────────────┐
│ WebSocket  │  │ WebSocket  │  │ WebSocket  │
│ Connection │  │ Connection │  │ Connection │
│ #1         │  │ #2         │  │ #3         │
│            │  │            │  │            │
│ Browser    │  │ Mobile     │  │ Desktop    │
│ Tab 1      │  │ App        │  │ App        │
└─────┬──────┘  └─────┬──────┘  └─────┬──────┘
      │               │               │
      ▼               ▼               ▼
┌────────────────────────────────────────┐
│ Client Applications                    │
│                                        │
│ 1. Receive WebSocket message           │
│ 2. Parse JSON                          │
│ 3. Validate event schema               │
│ 4. Update local state                  │
│    - Redux/Zustand store               │
│    - React component state             │
│ 5. Trigger UI update                   │
│    - Re-render components              │
│    - Show notifications                │
│    - Update visualizations             │
└────────────────────────────────────────┘
```

## 5. Database Write Data Flow

```
Agent Execution → State Update → Database Write → Cache Invalidation
       │                │               │                  │
       ▼                ▼               ▼                  ▼

┌────────────────┐
│ Agent          │
│ completes      │
│ execution      │
│                │
│ state[         │
│  "executed_    │
│   trades"      │
│ ] = [...]      │
└───────┬────────┘
        │
        ▼
┌────────────────────────┐
│ Database Service       │
│                        │
│ Build database models: │
│  - Trade              │
│  - Portfolio          │
│  - Performance        │
└───────┬────────────────┘
        │
        ▼
┌────────────────────────┐
│ PostgreSQL             │
│ Transaction            │
│                        │
│ BEGIN                  │
│                        │
│ INSERT INTO trades(...)│
│ UPDATE portfolio ...   │
│ INSERT INTO perf ...   │
│                        │
│ COMMIT                 │
└───────┬────────────────┘
        │
        ├────────────────┐
        │                │
        ▼                ▼
┌────────────┐  ┌────────────────┐
│ Redis      │  │ Event Trigger  │
│ Cache      │  │                │
│ Invalidate │  │ Emit:          │
│            │  │  "trade_       │
│ DEL cache: │  │   recorded"    │
│  portfolio │  │                │
│  metrics   │  │ Notify         │
│            │  │ analytics      │
└────────────┘  └────────────────┘
```

## 6. Portfolio State Management Data Flow

```
Multiple Sources → Aggregation → Cache → API Response
        │              │          │            │
        ▼              ▼          ▼            ▼

┌────────────────┐
│ Data Sources   │
├────────────────┤
│                │
│ 1. Database    │────┐
│    - Trades    │    │
│    - Positions │    │
│                │    │
│ 2. Blockchain  │────┤
│    - Balances  │    │
│    - LP tokens │    │
│                │    │
│ 3. DEX APIs    │────┤
│    - Pool data │    │
│    - APYs      │    │
└────────────────┘    │
                      │
                      ▼
           ┌────────────────────┐
           │ Portfolio          │
           │ Aggregator         │
           │                    │
           │ Combine:           │
           │  - Wallet balances │
           │  - LP positions    │
           │  - Pending trades  │
           │  - Staked assets   │
           │                    │
           │ Calculate:         │
           │  - Total value USD │
           │  - P&L             │
           │  - Allocation %    │
           └──────────┬─────────┘
                      │
                      ▼
           ┌────────────────────┐
           │ Redis Cache        │
           │                    │
           │ SET portfolio:     │
           │  user_123          │
           │  {...}             │
           │  EX 60             │
           │                    │
           │ (60 second TTL)    │
           └──────────┬─────────┘
                      │
                      ▼
           ┌────────────────────┐
           │ API Response       │
           │                    │
           │ {                  │
           │  total_value: ...  │
           │  positions: [...]  │
           │  pnl: ...          │
           │  allocation: {...} │
           │ }                  │
           └────────────────────┘
```

## 7. Error Handling and Retry Data Flow

```
Operation → Error → Classification → Recovery Strategy → Retry/Escalate
    │         │            │                 │                │
    ▼         ▼            ▼                 ▼                ▼

┌────────────────┐
│ Agent          │
│ Operation      │
│                │
│ try:           │
│   result =     │
│    execute()   │
│ except Error:  │
│   handle()     │
└───────┬────────┘
        │
        │ (Error)
        ▼
┌────────────────────────┐
│ Error Handler          │
│                        │
│ Classify error:        │
│                        │
│ 1. Transient          │
│    - Network timeout   │
│    - API rate limit    │
│    → Recoverable       │
│                        │
│ 2. User error         │
│    - Invalid input     │
│    - Insufficient bal  │
│    → Non-recoverable   │
│                        │
│ 3. System error       │
│    - Database down     │
│    - Service crash     │
│    → Escalate          │
└───────┬────────────────┘
        │
        ├──────────────────────────┐
        │                          │
   (Transient)                (Critical)
        │                          │
        ▼                          ▼
┌────────────────┐      ┌────────────────────┐
│ Retry Logic    │      │ Escalation         │
│                │      │                    │
│ retry_count++  │      │ 1. Log error       │
│                │      │ 2. Alert team      │
│ IF retry_count │      │ 3. Notify user     │
│  < MAX_RETRIES │      │ 4. Fail gracefully │
│ THEN           │      │                    │
│   wait(        │      │ Send WebSocket:    │
│    2^retry_cnt │      │  {                 │
│   )            │      │   type: "error",   │
│   retry()      │      │   critical: true   │
│ ELSE           │      │  }                 │
│   escalate()   │      │                    │
└────────┬───────┘      └────────────────────┘
         │
         ▼
┌────────────────┐
│ Success or     │
│ Max Retries    │
│                │
│ Update state:  │
│  - Record      │
│    attempt     │
│  - Log result  │
│  - Emit event  │
└────────────────┘
```

## Summary

These data flow diagrams illustrate:

1. **Normal Trading Flow**: End-to-end data movement from market data to blockchain execution
2. **Strategy Switching**: Continuous monitoring and dynamic strategy changes
3. **Force Trade**: User-initiated manual trade execution with confirmations
4. **Event Broadcasting**: Real-time updates via WebSocket to multiple clients
5. **Database Operations**: Transaction management and cache invalidation
6. **Portfolio Management**: Multi-source data aggregation and caching
7. **Error Handling**: Classification, recovery, and escalation strategies

All flows are designed to be:
- **Asynchronous**: Non-blocking operations
- **Event-driven**: Loose coupling via event bus
- **Resilient**: Error handling and retries
- **Observable**: Events emitted at each step
- **Scalable**: Caching and parallel processing
