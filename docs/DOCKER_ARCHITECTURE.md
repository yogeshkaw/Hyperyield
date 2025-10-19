# Docker Architecture Diagram

## Production Architecture

```
┌────────────────────────────────────────────────────────────────────┐
│                         Host Machine                               │
├────────────────────────────────────────────────────────────────────┤
│                                                                    │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │            Docker Bridge Network (hyperyield-network)        │ │
│  │                                                              │ │
│  │  ┌────────────────┐         ┌────────────────┐            │ │
│  │  │   Frontend     │         │    Backend     │            │ │
│  │  │   Container    │◄───────►│   Container    │            │ │
│  │  │                │         │                │            │ │
│  │  │  Next.js 15    │         │  FastAPI       │            │ │
│  │  │  Node 20       │         │  Python 3.11   │            │ │
│  │  │  User: nextjs  │         │  User: appuser │            │ │
│  │  │  Port: 3000    │         │  Port: 8000    │            │ │
│  │  │                │         │  Workers: 4    │            │ │
│  │  │  Health: ✓     │         │  Health: ✓     │            │ │
│  │  └────────────────┘         └────────────────┘            │ │
│  │         ▲                            │                     │ │
│  │         │                            │                     │ │
│  │         │                            ▼                     │ │
│  │         │                   ┌────────────────┐            │ │
│  │         │                   │   PostgreSQL   │            │ │
│  │         │                   │   Container    │            │ │
│  │         │                   │                │            │ │
│  │         │                   │  Postgres 16   │            │ │
│  │         │                   │  Port: 5432    │            │ │
│  │         │                   │  Health: ✓     │            │ │
│  │         │                   │                │            │ │
│  │         │                   │  Volume:       │            │ │
│  │         │                   │  postgres_data │            │ │
│  │         │                   └────────────────┘            │ │
│  │         │                            │                     │ │
│  │         │                            │                     │ │
│  │         │                            ▼                     │ │
│  │         │                   ┌────────────────┐            │ │
│  │         └──────────────────►│     Redis      │            │ │
│  │                             │   Container    │            │ │
│  │                             │                │            │ │
│  │                             │   Redis 7      │            │ │
│  │                             │   Port: 6379   │            │ │
│  │                             │   Health: ✓    │            │ │
│  │                             │                │            │ │
│  │                             │   Volume:      │            │ │
│  │                             │   redis_data   │            │ │
│  │                             └────────────────┘            │ │
│  │                                                            │ │
│  └──────────────────────────────────────────────────────────┘ │
│                                                                  │
│  Port Mappings:                                                 │
│  ├─ 3000:3000  (Frontend)                                       │
│  ├─ 8000:8000  (Backend API)                                    │
│  ├─ 5432:5432  (PostgreSQL)                                     │
│  └─ 6379:6379  (Redis)                                          │
│                                                                  │
└────────────────────────────────────────────────────────────────────┘
                            ▲
                            │
                            │  HTTP/WebSocket
                            │
                    ┌───────────────┐
                    │   Browser     │
                    │               │
                    │  localhost:3000│
                    └───────────────┘
```

## Development Architecture

```
┌────────────────────────────────────────────────────────────────────┐
│                         Host Machine                               │
├────────────────────────────────────────────────────────────────────┤
│                                                                    │
│  ┌──────────────────────────────────────────────────────────────┐ │
│  │         Docker Bridge Network (hyperyield-dev-network)       │ │
│  │                                                              │ │
│  │  ┌────────────────┐         ┌────────────────┐            │ │
│  │  │   Frontend     │         │    Backend     │            │ │
│  │  │   Container    │◄───────►│   Container    │            │ │
│  │  │  (Dev Mode)    │         │   (Dev Mode)   │            │ │
│  │  │                │         │                │            │ │
│  │  │  Hot-reload ⚡ │         │  Hot-reload ⚡ │            │ │
│  │  │  Port: 3000    │         │  Port: 8000    │            │ │
│  │  │                │         │                │            │ │
│  │  │  Volume Mount: │         │  Volume Mount: │            │ │
│  │  │  ./frontend:/app│        │  ./backend:/app│            │ │
│  │  └────────────────┘         └────────────────┘            │ │
│  │         │                            │                     │ │
│  │         │                            ▼                     │ │
│  │         │                   ┌────────────────┐            │ │
│  │         │                   │   PostgreSQL   │            │ │
│  │         │                   │   (Dev DB)     │            │ │
│  │         │                   │  Port: 5433    │            │ │
│  │         │                   └────────────────┘            │ │
│  │         │                            │                     │ │
│  │         │                            ▼                     │ │
│  │         │                   ┌────────────────┐            │ │
│  │         └──────────────────►│     Redis      │            │ │
│  │                             │    (Dev)       │            │ │
│  │                             │  Port: 6380    │            │ │
│  │                             └────────────────┘            │ │
│  │                                                            │ │
│  │  ┌────────────────┐         ┌────────────────┐            │ │
│  │  │   pgAdmin      │         │ Redis Commander│            │ │
│  │  │   Container    │         │   Container    │            │ │
│  │  │                │         │                │            │ │
│  │  │  Port: 5050    │         │  Port: 8081    │            │ │
│  │  │                │         │                │            │ │
│  │  │  DB Management │         │ Cache Inspector│            │ │
│  │  └────────────────┘         └────────────────┘            │ │
│  │                                                            │ │
│  └──────────────────────────────────────────────────────────┘ │
│                                                                  │
│  Port Mappings:                                                 │
│  ├─ 3000:3000  (Frontend - Hot Reload)                          │
│  ├─ 8000:8000  (Backend - Hot Reload)                           │
│  ├─ 5433:5432  (PostgreSQL Dev)                                 │
│  ├─ 6380:6379  (Redis Dev)                                      │
│  ├─ 5050:80    (pgAdmin)                                        │
│  └─ 8081:8081  (Redis Commander)                                │
│                                                                  │
└────────────────────────────────────────────────────────────────────┘
```

## Container Lifecycle

```
┌─────────────────────────────────────────────────────────────┐
│                    Container Lifecycle                       │
└─────────────────────────────────────────────────────────────┘

1. Build Phase
   ┌──────────────┐
   │ docker build │
   └──────┬───────┘
          │
          ▼
   ┌──────────────────────────────────┐
   │  Multi-Stage Build               │
   │  ├─ Stage 1: Builder             │
   │  │  └─ Install dependencies      │
   │  ├─ Stage 2: Build               │
   │  │  └─ Compile application       │
   │  └─ Stage 3: Runtime             │
   │     └─ Copy only necessary files │
   └──────┬───────────────────────────┘
          │
          ▼
   ┌──────────────┐
   │ Docker Image │
   └──────┬───────┘
          │
          │
2. Start Phase
          │
          ▼
   ┌──────────────────┐
   │ docker-compose up│
   └──────┬───────────┘
          │
          ▼
   ┌──────────────────────────────────┐
   │  Container Initialization        │
   │  ├─ Create network               │
   │  ├─ Create volumes               │
   │  ├─ Start dependencies (DB first)│
   │  └─ Wait for health checks       │
   └──────┬───────────────────────────┘
          │
          ▼
   ┌──────────────────┐
   │ Container Running│
   └──────┬───────────┘
          │
          │
3. Runtime Phase
          │
          ▼
   ┌────────────────────────────────┐
   │  Health Monitoring             │
   │  ├─ Periodic health checks     │
   │  ├─ Automatic restart on fail  │
   │  └─ Resource monitoring        │
   └──────┬─────────────────────────┘
          │
          ▼
   ┌────────────────────────────────┐
   │  Service Ready                 │
   │  └─ Accepting connections      │
   └──────┬─────────────────────────┘
          │
          │
4. Shutdown Phase
          │
          ▼
   ┌──────────────────────┐
   │ docker-compose down  │
   └──────┬───────────────┘
          │
          ▼
   ┌────────────────────────────────┐
   │  Graceful Shutdown             │
   │  ├─ Stop accepting connections │
   │  ├─ Finish pending requests    │
   │  ├─ Save state                 │
   │  └─ Stop container             │
   └────────────────────────────────┘
```

## Data Flow

```
┌─────────────────────────────────────────────────────────────┐
│                      Request Flow                            │
└─────────────────────────────────────────────────────────────┘

Browser
  │
  │ HTTP Request
  │
  ▼
┌──────────────────┐
│  Frontend:3000   │
│  (Next.js)       │
└────────┬─────────┘
         │
         │ API Call
         │
         ▼
┌──────────────────┐
│  Backend:8000    │
│  (FastAPI)       │
└────────┬─────────┘
         │
         ├──────────────────┬──────────────────┐
         │                  │                  │
         ▼                  ▼                  ▼
┌─────────────────┐  ┌─────────────┐  ┌──────────────┐
│ PostgreSQL:5432 │  │ Redis:6379  │  │ External API │
│ (Persistent)    │  │ (Cache)     │  │ (xExchange)  │
└─────────────────┘  └─────────────┘  └──────────────┘
```

## Volume Structure

```
Docker Volumes
│
├── postgres_data
│   ├── /var/lib/postgresql/data
│   │   ├── base/          (database files)
│   │   ├── global/        (cluster-wide data)
│   │   └── pg_wal/        (write-ahead logs)
│   └── (Persistent between restarts)
│
└── redis_data
    ├── /data
    │   ├── appendonly.aof (append-only file)
    │   └── dump.rdb       (snapshot)
    └── (Persistent between restarts)

Host Volumes (Development only)
│
├── ./backend  →  /app  (Backend container)
│   └── (Hot-reload enabled)
│
└── ./frontend →  /app  (Frontend container)
    └── (Hot-reload enabled)
```

## Network Communication

```
┌─────────────────────────────────────────────────────────────┐
│              Internal Docker Network                         │
│                 (hyperyield-network)                         │
└─────────────────────────────────────────────────────────────┘

Service Discovery (by container name):
├── frontend      → backend:8000
├── backend       → postgres:5432
├── backend       → redis:6379
└── frontend      → backend:8000/ws (WebSocket)

External Access (from host):
├── localhost:3000  → frontend:3000
├── localhost:8000  → backend:8000
├── localhost:5432  → postgres:5432
└── localhost:6379  → redis:6379

Internal Only (no external access in production):
├── postgres:5432  (within network only)
└── redis:6379     (within network only)
```

## Security Layers

```
┌─────────────────────────────────────────────────────────────┐
│                    Security Architecture                     │
└─────────────────────────────────────────────────────────────┘

Layer 1: Host Firewall
  └─ Only exposed ports accessible

Layer 2: Docker Network Isolation
  └─ Services communicate via internal network

Layer 3: Container User Isolation
  ├─ frontend → runs as nextjs (UID 1001)
  └─ backend  → runs as appuser (UID 1000)

Layer 4: Environment Variables
  └─ Secrets managed via .env (not in image)

Layer 5: Health Checks
  └─ Automatic detection and restart

Layer 6: Resource Limits
  └─ CPU and memory constraints
```

## Deployment Flow

```
┌─────────────────────────────────────────────────────────────┐
│                    CI/CD Pipeline                            │
└─────────────────────────────────────────────────────────────┘

1. Code Push
   │
   ├─ Git Push to main/develop
   │
   ▼
2. GitHub Actions Trigger
   │
   ├─ Run Tests
   │  ├─ Unit Tests
   │  └─ Integration Tests
   │
   ▼
3. Build Images
   │
   ├─ Build Backend Image
   ├─ Build Frontend Image
   └─ Tag with version
   │
   ▼
4. Push to Registry
   │
   └─ GitHub Container Registry
   │
   ▼
5. Deploy
   │
   ├─ Pull images on server
   ├─ docker-compose up -d
   └─ Health check verification
   │
   ▼
6. Monitor
   │
   └─ Check logs and metrics
```

## Resource Allocation

```
┌─────────────────────────────────────────────────────────────┐
│                  Recommended Resources                       │
└─────────────────────────────────────────────────────────────┘

Minimum (Development):
├── CPU: 2 cores
├── RAM: 4 GB
└── Disk: 10 GB

Recommended (Production):
├── CPU: 4 cores
├── RAM: 8 GB
└── Disk: 50 GB (with backups)

Container Limits:
├── frontend:  1 CPU, 512 MB RAM
├── backend:   2 CPU, 2 GB RAM
├── postgres:  1 CPU, 1 GB RAM
└── redis:     0.5 CPU, 512 MB RAM
```

---

This architecture provides:
- ✅ Scalability
- ✅ Reliability
- ✅ Security
- ✅ Performance
- ✅ Easy maintenance
