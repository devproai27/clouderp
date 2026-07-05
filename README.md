# CloudERP

A **cloud-native ERP presentation demo** built with **Python (FastAPI)**, **React**, **MySQL**, and **Redis**. CloudERP demonstrates key cloud computing concepts in a runnable, full-stack application.

![Stack](https://img.shields.io/badge/Python-FastAPI-009688?style=flat-square)
![Stack](https://img.shields.io/badge/Frontend-React-61DAFB?style=flat-square)
![Stack](https://img.shields.io/badge/Database-MySQL-4479A1?style=flat-square)
![Stack](https://img.shields.io/badge/Cache-Redis-DC382D?style=flat-square)
![Stack](https://img.shields.io/badge/Orchestration-Docker-2496ED?style=flat-square)

## Quick Start

```bash
# Clone and start all services
docker compose up --build

# Open the app
# Frontend:  http://localhost:5173
# API Docs:  http://localhost:8000/docs
# Health:    http://localhost:8000/health
```

**Demo login:** `admin@clouderp.demo` / `demo1234`

## Architecture

```
┌─────────────┐     ┌──────────────────────────────────────────┐
│  React SPA  │────▶│           FastAPI API Gateway            │
│  (Vite)     │     │  Auth │ Products │ Orders │ Customers   │
│  Port 5173  │     │  Dashboard │ Jobs │ Health               │
└─────────────┘     └──────┬──────────────┬──────────────┬─────┘
                           │              │              │
                    ┌──────▼──────┐ ┌─────▼─────┐ ┌─────▼─────┐
                    │   MySQL 8   │ │  Redis 7  │ │  Storage  │
                    │  (Data)     │ │(Cache+Queue)│ │(Local/S3) │
                    └─────────────┘ └───────────┘ └───────────┘
```

## Cloud Concepts Demonstrated

| Concept | Implementation | File(s) |
|---------|---------------|---------|
| **Microservices** | Modular API routers per domain | `backend/app/api/` |
| **API Gateway** | Single FastAPI entry routing to services | `backend/app/main.py` |
| **12-Factor Config** | Environment-driven configuration | `backend/app/config.py` |
| **Containerization** | Docker + Docker Compose | `docker-compose.yml` |
| **JWT Auth** | Stateless token authentication | `backend/app/middleware/auth.py` |
| **Multi-Tenancy** | `tenant_id` on all data models | `backend/app/models/` |
| **Redis Caching** | TTL-based cache with invalidation | `backend/app/cache.py` |
| **Message Queue** | Async background job processing | `backend/app/queue.py` |
| **Cloud Storage** | Local / S3 abstraction layer | `backend/app/storage.py` |
| **Health Probes** | Liveness & readiness endpoints | `backend/app/api/health.py` |
| **Observability** | Structured request logging | `backend/app/middleware/logging.py` |
| **Connection Pooling** | SQLAlchemy pool for MySQL | `backend/app/database.py` |

## Project Structure

```
clouderp/
├── backend/                  # Python FastAPI backend
│   ├── app/
│   │   ├── api/              # Microservice route modules
│   │   ├── middleware/       # Auth & logging middleware
│   │   ├── models/           # SQLAlchemy ORM models
│   │   ├── schemas/          # Pydantic request/response schemas
│   │   ├── cache.py          # Redis caching layer
│   │   ├── queue.py          # Async job queue
│   │   ├── storage.py        # Cloud storage abstraction
│   │   ├── config.py         # 12-factor configuration
│   │   ├── database.py       # MySQL connection pooling
│   │   └── main.py           # API Gateway entry point
│   ├── seed.py               # Demo data seeder
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                 # React SPA
│   ├── src/
│   │   ├── pages/            # Dashboard, Products, Orders, etc.
│   │   ├── components/       # Layout, shared UI
│   │   └── services/         # API client
│   ├── package.json
│   └── Dockerfile
├── scripts/
│   └── init-db.sql           # MySQL initialization
├── docker-compose.yml        # Full stack orchestration
├── .env.example              # Environment template
└── README.md
```

## ERP Modules

- **Dashboard** — Real-time stats, service health, low-stock alerts
- **Products** — Inventory management with Redis-cached listings
- **Customers** — Customer relationship data
- **Orders** — Order lifecycle with async job triggers
- **Cloud Concepts** — Interactive reference of all patterns used

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/auth/login` | JWT authentication |
| `GET` | `/api/v1/dashboard/stats` | Dashboard analytics |
| `GET` | `/api/v1/products` | List products (cached) |
| `POST` | `/api/v1/orders` | Create order + enqueue jobs |
| `GET` | `/health` | System health check |
| `POST` | `/api/v1/jobs/process` | Process background job |

Full API documentation available at **http://localhost:8000/docs** when running.

## Local Development (without Docker)

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Requires MySQL and Redis running locally
cp ../.env.example ../.env
python seed.py
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Configuration

Copy `.env.example` to `.env` and customize:

```env
DATABASE_URL=mysql+pymysql://clouderp:clouderp_secret@localhost:3306/clouderp
REDIS_URL=redis://localhost:6379/0
JWT_SECRET_KEY=your-secret-key
STORAGE_BACKEND=local    # or "s3" for cloud storage
```

## Presentation Tips

1. Start with `docker compose up --build` to show one-command deployment
2. Open the **Cloud Concepts** page to walk through each pattern
3. Create an order to demonstrate the async job queue (check queue length on dashboard)
4. Show `/health` endpoint for cloud orchestration readiness probes
5. Open `/docs` for interactive API exploration
6. Point out `tenant_id` in database models for multi-tenancy discussion

## License

MIT — Free for educational and presentation use.
