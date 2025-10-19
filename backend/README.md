# HyperYield Backend

FastAPI-based backend for HyperYield autonomous DeFi agent.

## Quick Start

### 1. Set up environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env
# Edit .env with your configuration
```

### 2. Start database services

```bash
# Start PostgreSQL and Redis
docker-compose up -d

# Wait for services to be ready
docker-compose ps
```

### 3. Initialize database

```bash
# Create database tables
python -c "from src.services.database import init_db; import asyncio; asyncio.run(init_db())"
```

### 4. Run the application

```bash
# Development mode (with auto-reload)
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Or using python directly
python -m src.main
```

### 5. Access the API

- **API Documentation**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## Project Structure

```
backend/
├── src/
│   ├── api/              # API endpoints
│   │   ├── auth.py       # Authentication
│   │   ├── users.py      # User management
│   │   ├── permissions.py # Agent permissions
│   │   ├── agents.py     # Agent operations
│   │   ├── portfolio.py  # Portfolio data
│   │   ├── market.py     # Market data
│   │   └── transactions.py # Transaction history
│   ├── agents/           # LangGraph multi-agent system
│   ├── models/           # Database models
│   │   ├── user.py
│   │   ├── permission.py
│   │   ├── session.py
│   │   └── trade.py
│   ├── services/         # Business logic services
│   │   ├── database.py   # Database connection
│   │   ├── cache.py      # Redis caching
│   │   └── auth.py       # Authentication
│   ├── utils/            # Utilities
│   │   └── dependencies.py # FastAPI dependencies
│   ├── config/           # Configuration
│   │   └── settings.py   # Settings
│   └── main.py           # FastAPI app
├── tests/                # Tests
├── docker-compose.yml    # Local development services
├── requirements.txt      # Python dependencies
└── .env.example          # Environment variables template
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `POST /api/auth/refresh` - Refresh access token

### Users
- `GET /api/users/me` - Get current user
- `PUT /api/users/settings` - Update user settings

### Permissions (Coming Soon)
- `GET /api/permissions` - List permissions
- `POST /api/permissions/grant` - Grant permission
- `DELETE /api/permissions/{id}/revoke` - Revoke permission

### Agents (Coming Soon)
- `POST /api/agent/start` - Start agent
- `POST /api/agent/stop` - Stop agent
- `GET /api/agent/status/{id}` - Get agent status

## Development

### Run tests

```bash
pytest tests/ -v --cov=src
```

### Code formatting

```bash
black src/
```

### Type checking

```bash
mypy src/
```

## Configuration

Key environment variables:

- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `JWT_SECRET` - JWT signing secret (min 32 chars)
- `OPENAI_API_KEY` - OpenAI API key for agents
- `MULTIVERSX_NETWORK` - MultiversX network (mainnet/devnet)

See `.env.example` for full list.

## Next Steps

1. Implement LangGraph multi-agent system
2. Add MultiversX blockchain integration
3. Implement Civic identity verification
4. Create smart contract for permissions
5. Build DEX integration (xExchange, JewelSwap)

## License

MIT
