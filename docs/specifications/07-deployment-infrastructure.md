# HyperYield - Deployment & Infrastructure

## Infrastructure Overview

```
┌─────────────────────────────────────────────────────────┐
│                      Users                              │
│              (Web Browser / Mobile App)                 │
└────────────────────┬────────────────────────────────────┘
                     │ HTTPS/WSS
┌────────────────────▼────────────────────────────────────┐
│                  Vercel CDN                             │
│              (Next.js Frontend)                         │
└────────────────────┬────────────────────────────────────┘
                     │ API Calls
┌────────────────────▼────────────────────────────────────┐
│               lttle.cloud                               │
│          (Multi-Agent Backend)                          │
│  ┌──────────────────────────────────────────────┐      │
│  │  LangGraph Workflow                          │      │
│  │  ├─ Market Analysis Agent                    │      │
│  │  ├─ Strategy Agent                           │      │
│  │  ├─ Risk Management Agent                    │      │
│  │  └─ Execution Agent                          │      │
│  └──────────────────────────────────────────────┘      │
└───┬────────────┬────────────┬────────────┬─────────────┘
    │            │            │            │
    │            │            │            │
┌───▼────┐  ┌───▼─────┐  ┌──▼──────┐  ┌──▼───────────┐
│MultiversX│ │PostgreSQL│ │  Redis  │  │  Pinecone    │
│Blockchain│ │ Database │ │  Cache  │  │  Vector DB   │
└──────────┘ └──────────┘ └─────────┘  └──────────────┘
```

## lttle.cloud Deployment

### Configuration
```yaml
# lttle-cloud.yaml
name: hyperyield-agents
runtime: python3.11

# Agent service
agents:
  - name: market-analysis
    handler: src/agents/market_analysis.py
    memory: 512MB
    timeout: 30s
    concurrency: 10
    env:
      - MULTIVERSX_API_URL
      - REDIS_URL
      - DATABASE_URL

  - name: strategy
    handler: src/agents/strategy.py
    memory: 512MB
    timeout: 30s
    concurrency: 10

  - name: risk-management
    handler: src/agents/risk_management.py
    memory: 512MB
    timeout: 30s
    concurrency: 10

  - name: execution
    handler: src/agents/execution.py
    memory: 1GB
    timeout: 60s
    concurrency: 5

# API Gateway
api:
  - path: /api/agent/start
    handler: src/api/agent.py:start_agent
    method: POST
    auth: jwt

  - path: /api/agent/stop
    handler: src/api/agent.py:stop_agent
    method: POST
    auth: jwt

  - path: /api/agent/status/{session_id}
    handler: src/api/agent.py:get_status
    method: GET
    auth: jwt

# WebSocket
websocket:
  - path: /ws/{session_id}
    handler: src/websocket/agent_status.py
    auth: jwt

# Scaling
scaling:
  min_instances: 2
  max_instances: 20
  target_cpu: 70
  target_memory: 80

# Cold start optimization
cold_start:
  keep_warm: true
  warm_instances: 2
```

## Database Infrastructure

### PostgreSQL with TimescaleDB
```yaml
# docker-compose.yml for local development
version: '3.8'

services:
  postgres:
    image: timescale/timescaledb:latest-pg15
    container_name: hyperyield-db
    environment:
      POSTGRES_DB: hyperyield
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: ${DB_PASSWORD}
      TIMESCALEDB_TELEMETRY: off
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./scripts/init.sql:/docker-entrypoint-initdb.d/init.sql
    command:
      - "postgres"
      - "-c"
      - "max_connections=200"
      - "-c"
      - "shared_buffers=2GB"
      - "-c"
      - "effective_cache_size=6GB"
      - "-c"
      - "work_mem=16MB"

  redis:
    image: redis:7-alpine
    container_name: hyperyield-redis
    ports:
      - "6379:6379"
    command: redis-server --maxmemory 1gb --maxmemory-policy allkeys-lru
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
```

### Production Database (AWS RDS)
```terraform
# terraform/database.tf
resource "aws_db_instance" "postgres" {
  identifier = "hyperyield-prod"
  engine     = "postgres"
  engine_version = "15.4"

  instance_class = "db.t3.medium"
  allocated_storage = 100
  storage_type = "gp3"
  storage_encrypted = true

  db_name  = "hyperyield"
  username = "hyperyield_admin"
  password = var.db_password

  vpc_security_group_ids = [aws_security_group.postgres.id]
  db_subnet_group_name   = aws_db_subnet_group.postgres.name

  backup_retention_period = 7
  backup_window          = "03:00-04:00"
  maintenance_window     = "mon:04:00-mon:05:00"

  enabled_cloudwatch_logs_exports = ["postgresql", "upgrade"]

  # Performance Insights
  performance_insights_enabled = true
  performance_insights_retention_period = 7

  # Multi-AZ for production
  multi_az = true

  tags = {
    Name = "hyperyield-production"
    Environment = "production"
  }
}

resource "aws_elasticache_cluster" "redis" {
  cluster_id           = "hyperyield-redis"
  engine               = "redis"
  engine_version       = "7.0"
  node_type            = "cache.t3.medium"
  num_cache_nodes      = 1
  parameter_group_name = "default.redis7"
  port                 = 6379

  subnet_group_name = aws_elasticache_subnet_group.redis.name
  security_group_ids = [aws_security_group.redis.id]

  snapshot_retention_limit = 5
  snapshot_window         = "03:00-05:00"

  tags = {
    Name = "hyperyield-redis"
    Environment = "production"
  }
}
```

## Frontend Deployment (Vercel)

### Configuration
```json
// vercel.json
{
  "buildCommand": "npm run build",
  "devCommand": "npm run dev",
  "installCommand": "npm install",
  "framework": "nextjs",
  "outputDirectory": ".next",

  "env": {
    "NEXT_PUBLIC_API_URL": "https://api.hyperyield.io",
    "NEXT_PUBLIC_WS_URL": "wss://api.hyperyield.io",
    "NEXT_PUBLIC_CIVIC_CLIENT_ID": "@civic_client_id"
  },

  "regions": ["iad1", "sfo1"],

  "headers": [
    {
      "source": "/api/(.*)",
      "headers": [
        { "key": "Access-Control-Allow-Credentials", "value": "true" },
        { "key": "Access-Control-Allow-Origin", "value": "*" },
        { "key": "Access-Control-Allow-Methods", "value": "GET,POST,PUT,DELETE,OPTIONS" },
        { "key": "Access-Control-Allow-Headers", "value": "X-CSRF-Token, X-Requested-With, Accept, Accept-Version, Content-Length, Content-MD5, Content-Type, Date, X-Api-Version, Authorization" }
      ]
    }
  ],

  "redirects": [
    {
      "source": "/",
      "destination": "/dashboard",
      "permanent": false
    }
  ]
}
```

## CI/CD Pipeline

### GitHub Actions
```yaml
# .github/workflows/deploy.yml
name: Deploy to Production

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

env:
  PYTHON_VERSION: '3.11'
  NODE_VERSION: '20'

jobs:
  test-backend:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: timescale/timescaledb:latest-pg15
        env:
          POSTGRES_DB: hyperyield_test
          POSTGRES_USER: postgres
          POSTGRES_PASSWORD: postgres
        ports:
          - 5432:5432
      redis:
        image: redis:7-alpine
        ports:
          - 6379:6379

    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: ${{ env.PYTHON_VERSION }}

      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-asyncio pytest-cov

      - name: Run tests
        env:
          DATABASE_URL: postgresql://postgres:postgres@localhost:5432/hyperyield_test
          REDIS_URL: redis://localhost:6379
        run: |
          pytest tests/ -v --cov=src --cov-report=xml

      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          files: ./coverage.xml

  test-frontend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Set up Node.js
        uses: actions/setup-node@v3
        with:
          node-version: ${{ env.NODE_VERSION }}

      - name: Install dependencies
        working-directory: ./frontend
        run: npm ci

      - name: Run tests
        working-directory: ./frontend
        run: npm test

      - name: Build
        working-directory: ./frontend
        run: npm run build

  deploy-backend:
    needs: [test-backend]
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Deploy to lttle.cloud
        env:
          LTTLE_CLOUD_API_KEY: ${{ secrets.LTTLE_CLOUD_API_KEY }}
        run: |
          pip install lttle-cloud-cli
          lttle-cloud deploy --config lttle-cloud.yaml --env production

  deploy-frontend:
    needs: [test-frontend]
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Deploy to Vercel
        uses: amondnet/vercel-action@v25
        with:
          vercel-token: ${{ secrets.VERCEL_TOKEN }}
          vercel-org-id: ${{ secrets.VERCEL_ORG_ID }}
          vercel-project-id: ${{ secrets.VERCEL_PROJECT_ID }}
          vercel-args: '--prod'
          working-directory: ./frontend
```

## Environment Variables

### Backend (.env)
```bash
# Database
DATABASE_URL=postgresql://user:password@host:5432/hyperyield
REDIS_URL=redis://host:6379

# MultiversX
MULTIVERSX_NETWORK=mainnet  # or devnet
MULTIVERSX_API_URL=https://api.multiversx.com
MULTIVERSX_GATEWAY_URL=https://gateway.multiversx.com

# Smart Contracts
AGENT_AUTH_CONTRACT=erd1qqqqqqqqqqqqqpgq...
XEXCHANGE_ROUTER=erd1qqqqqqqqqqqqqpgq...

# Civic Auth
CIVIC_API_KEY=your_civic_api_key
CIVIC_CLIENT_ID=your_civic_client_id

# LLM
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...

# Vector DB
PINECONE_API_KEY=your_pinecone_key
PINECONE_ENVIRONMENT=us-east-1

# Security
JWT_SECRET=your_jwt_secret_min_32_chars
JWT_ALGORITHM=HS256
JWT_EXPIRATION=3600

# Monitoring
SENTRY_DSN=https://...@sentry.io/...
LOG_LEVEL=INFO

# Feature Flags
ENABLE_ARBITRAGE=true
ENABLE_YIELD_OPTIMIZER=true
MAX_CONCURRENT_SESSIONS=10
```

### Frontend (.env.local)
```bash
NEXT_PUBLIC_API_URL=https://api.hyperyield.io
NEXT_PUBLIC_WS_URL=wss://api.hyperyield.io
NEXT_PUBLIC_CIVIC_CLIENT_ID=your_civic_client_id
NEXT_PUBLIC_MULTIVERSX_NETWORK=mainnet
NEXT_PUBLIC_WALLET_CONNECT_PROJECT_ID=your_project_id
```

## Monitoring & Observability

### Logging (Structured)
```python
import structlog
import logging

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

# Usage
logger.info(
    "trade_executed",
    user_id="usr_abc123",
    trade_id="trade_xyz789",
    from_token="USDC",
    to_token="EGLD",
    amount=100,
    pnl=2.5
)
```

### Metrics (Prometheus)
```python
from prometheus_client import Counter, Histogram, Gauge, start_http_server

# Define metrics
trades_total = Counter('trades_total', 'Total trades executed', ['status', 'strategy'])
trade_execution_time = Histogram('trade_execution_seconds', 'Trade execution time')
active_sessions = Gauge('active_sessions', 'Number of active agent sessions')
portfolio_value = Gauge('portfolio_value_usd', 'Total portfolio value', ['user_id'])

# Instrument code
with trade_execution_time.time():
    result = execute_trade(trade)

trades_total.labels(status='success', strategy='dca').inc()
active_sessions.set(get_active_session_count())

# Expose metrics endpoint
start_http_server(8000)  # /metrics endpoint
```

### Distributed Tracing (OpenTelemetry)
```python
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

# Configure tracing
trace.set_tracer_provider(TracerProvider())
tracer = trace.get_tracer(__name__)

otlp_exporter = OTLPSpanExporter(endpoint="http://tempo:4317")
span_processor = BatchSpanProcessor(otlp_exporter)
trace.get_tracer_provider().add_span_processor(span_processor)

# Instrument workflow
@tracer.start_as_current_span("execute_trading_workflow")
async def execute_workflow(state: AgentState):
    with tracer.start_as_current_span("market_analysis"):
        market_data = await analyze_market(state)

    with tracer.start_as_current_span("strategy_execution"):
        trades = await execute_strategy(state, market_data)

    with tracer.start_as_current_span("risk_validation"):
        approved = await validate_risk(trades)

    with tracer.start_as_current_span("blockchain_execution"):
        results = await execute_on_chain(approved)

    return results
```

## Disaster Recovery

### Backup Strategy
```bash
#!/bin/bash
# scripts/backup.sh

# Database backup
pg_dump $DATABASE_URL | gzip > /backups/db_$(date +%Y%m%d_%H%M%S).sql.gz

# Redis snapshot
redis-cli --rdb /backups/redis_$(date +%Y%m%d_%H%M%S).rdb

# Upload to S3
aws s3 cp /backups/ s3://hyperyield-backups/$(date +%Y%m%d)/ --recursive

# Cleanup old backups (keep 30 days)
find /backups -type f -mtime +30 -delete
```

### Recovery Plan
1. **Database**: Restore from latest RDS snapshot (< 5 min)
2. **Redis**: Rebuild cache (acceptable data loss)
3. **Agent State**: Restore from LangGraph PostgresSaver checkpoints
4. **Blockchain State**: Re-sync from MultiversX (read-only, no restoration needed)

## Security

### SSL/TLS Configuration
```nginx
# nginx.conf (if using)
server {
    listen 443 ssl http2;
    server_name api.hyperyield.io;

    ssl_certificate /etc/letsencrypt/live/hyperyield.io/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/hyperyield.io/privkey.pem;

    ssl_protocols TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    location / {
        proxy_pass http://lttle_cloud_backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### Secrets Management (AWS Secrets Manager)
```python
import boto3
import json

def get_secret(secret_name: str) -> dict:
    """Retrieve secret from AWS Secrets Manager"""
    client = boto3.client('secretsmanager', region_name='us-east-1')

    response = client.get_secret_value(SecretId=secret_name)

    if 'SecretString' in response:
        return json.loads(response['SecretString'])
    else:
        raise Exception("Secret not found")

# Usage
db_credentials = get_secret('hyperyield/production/database')
DATABASE_URL = db_credentials['url']
```

## Cost Optimization

### Estimated Monthly Costs

| Service | Configuration | Cost/Month |
|---------|--------------|------------|
| lttle.cloud | 2-20 instances, Python 3.11 | $200-500 |
| AWS RDS (PostgreSQL) | db.t3.medium, 100GB | $120 |
| AWS ElastiCache (Redis) | cache.t3.medium | $80 |
| Vercel (Frontend) | Pro plan | $20 |
| Pinecone | Starter plan | $70 |
| OpenAI API | ~1M tokens/day | $300 |
| CloudWatch Logs | ~50GB/month | $25 |
| S3 (Backups) | 500GB storage | $12 |
| **Total** | | **~$827-1,127/month** |

### Cost Reduction Strategies
1. Use spot instances for non-critical workloads
2. Implement aggressive caching (reduce LLM calls)
3. Use Claude Haiku for simple tasks (cheaper than GPT-4)
4. Compress TimescaleDB data older than 7 days
5. Reserved instances for predictable workloads
