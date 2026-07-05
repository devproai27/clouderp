const CONCEPTS = [
  {
    title: 'Microservices Architecture',
    description: 'Backend is split into independent service modules (Auth, Products, Orders, Customers, Dashboard, Jobs). Each can be deployed, scaled, and updated independently.',
    tech: 'FastAPI routers in app/api/',
  },
  {
    title: 'API Gateway Pattern',
    description: 'A single FastAPI entry point routes requests to the appropriate microservice module, providing a unified API surface for the React frontend.',
    tech: 'app/main.py',
  },
  {
    title: '12-Factor App Configuration',
    description: 'All configuration is driven by environment variables — database URLs, secrets, storage backends. No config files baked into containers.',
    tech: 'app/config.py + .env',
  },
  {
    title: 'Containerization (Docker)',
    description: 'Every service runs in its own container. Docker Compose orchestrates MySQL, Redis, the Python API, and the React frontend with health checks and dependency ordering.',
    tech: 'docker-compose.yml',
  },
  {
    title: 'JWT Authentication',
    description: 'Stateless token-based auth allows horizontal scaling without session affinity. Tokens carry tenant context for multi-tenancy.',
    tech: 'app/middleware/auth.py',
  },
  {
    title: 'Multi-Tenancy',
    description: 'Every database record is scoped by tenant_id. A single deployment serves multiple organizations with data isolation at the query level.',
    tech: 'tenant_id on all models',
  },
  {
    title: 'Redis Caching',
    description: 'Frequently accessed data (product lists) is cached in Redis with TTL-based expiration. Cache is invalidated on writes for consistency.',
    tech: 'app/cache.py',
  },
  {
    title: 'Async Message Queue',
    description: 'Background jobs (order confirmations, inventory alerts) are enqueued in Redis and processed asynchronously, decoupling heavy work from API responses.',
    tech: 'app/queue.py',
  },
  {
    title: 'Cloud Storage Abstraction',
    description: 'File uploads use a storage interface that swaps between local filesystem and S3-compatible cloud storage via environment config — no code changes needed.',
    tech: 'app/storage.py',
  },
  {
    title: 'Health & Readiness Probes',
    description: '/health and /ready endpoints check MySQL, Redis, and storage connectivity. Used by Docker, Kubernetes, and load balancers for traffic routing.',
    tech: 'app/api/health.py',
  },
  {
    title: 'Structured Logging & Observability',
    description: 'Every HTTP request is logged with request ID, method, path, status, and duration. Request IDs are returned in response headers for distributed tracing.',
    tech: 'app/middleware/logging.py',
  },
  {
    title: 'Connection Pooling',
    description: 'SQLAlchemy connection pool with pre-ping, recycle, and overflow settings ensures efficient database usage under load in cloud environments.',
    tech: 'app/database.py',
  },
];

export default function CloudConcepts() {
  return (
    <div>
      <div className="page-header">
        <h2>Cloud Concepts Demonstrated</h2>
      </div>

      <p style={{ color: 'var(--text-secondary)', marginBottom: '1.5rem', maxWidth: '700px' }}>
        CloudERP is a presentation-ready sample project that demonstrates key cloud-native
        patterns using Python (FastAPI), React, MySQL, and Redis — all orchestrated with Docker.
      </p>

      <div className="concepts-grid">
        {CONCEPTS.map((c) => (
          <div key={c.title} className="concept-card">
            <h4>{c.title}</h4>
            <p>{c.description}</p>
            <code style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '0.5rem', display: 'block' }}>
              {c.tech}
            </code>
          </div>
        ))}
      </div>

      <div className="card" style={{ marginTop: '2rem' }}>
        <h3 style={{ marginBottom: '1rem' }}>Architecture Overview</h3>
        <pre style={{
          background: 'var(--bg-primary)', padding: '1.5rem', borderRadius: '8px',
          fontSize: '0.8rem', color: 'var(--text-secondary)', overflow: 'auto', lineHeight: '1.8',
        }}>
{`┌─────────────┐     ┌──────────────────────────────────────────┐
│  React SPA  │────▶│           FastAPI API Gateway            │
│  (Vite)     │     │  ┌────────┐ ┌─────────┐ ┌────────────┐  │
│  Port 5173  │     │  │  Auth  │ │ Products│ │   Orders   │  │
└─────────────┘     │  └────────┘ └─────────┘ └────────────┘  │
                    │  ┌──────────┐ ┌───────────┐ ┌─────────┐ │
                    │  │Customers │ │ Dashboard │ │  Jobs   │ │
                    │  └──────────┘ └───────────┘ └─────────┘ │
                    └──────┬──────────────┬──────────────┬─────┘
                           │              │              │
                    ┌──────▼──────┐ ┌─────▼─────┐ ┌─────▼─────┐
                    │   MySQL 8   │ │  Redis 7  │ │  Storage  │
                    │  (Data)     │ │(Cache+Queue)│ │(Local/S3) │
                    └─────────────┘ └───────────┘ └───────────┘`}
        </pre>
      </div>
    </div>
  );
}
