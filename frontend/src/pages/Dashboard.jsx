import { useEffect, useState } from 'react';
import { Package, Users, ShoppingCart, DollarSign, AlertTriangle, Layers } from 'lucide-react';
import { api } from '../services/api';

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [health, setHealth] = useState(null);

  useEffect(() => {
    api.getStats().then(setStats).catch(console.error);
    api.getHealth().then(setHealth).catch(console.error);
  }, []);

  if (!stats) return <div style={{ padding: '2rem' }}>Loading dashboard...</div>;

  const cards = [
    { label: 'Products', value: stats.total_products, icon: Package, color: '#3b82f6' },
    { label: 'Customers', value: stats.total_customers, icon: Users, color: '#8b5cf6' },
    { label: 'Orders', value: stats.total_orders, icon: ShoppingCart, color: '#22c55e' },
    { label: 'Revenue', value: `$${stats.revenue.toLocaleString()}`, icon: DollarSign, color: '#f59e0b' },
    { label: 'Pending Orders', value: stats.pending_orders, icon: AlertTriangle, color: '#ef4444' },
    { label: 'Job Queue', value: stats.queue_length, icon: Layers, color: '#06b6d4' },
  ];

  return (
    <div>
      <div className="page-header">
        <h2>Dashboard</h2>
        {health && (
          <span className={`badge badge-${health.status === 'healthy' ? 'delivered' : 'pending'}`}>
            System: {health.status}
          </span>
        )}
      </div>

      <div className="stat-grid">
        {cards.map(({ label, value, icon: Icon, color }) => (
          <div key={label} className="stat-card">
            <Icon size={20} className="icon" style={{ color }} />
            <div className="label">{label}</div>
            <div className="value">{value}</div>
          </div>
        ))}
      </div>

      {stats.low_stock_products > 0 && (
        <div className="card" style={{ borderColor: 'var(--warning)', marginBottom: '1.5rem' }}>
          <strong style={{ color: 'var(--warning)' }}>
            Low Stock Alert: {stats.low_stock_products} product(s) have 5 or fewer units remaining.
          </strong>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', marginTop: '0.5rem' }}>
            Background jobs have been enqueued to send inventory alerts via the async message queue.
          </p>
        </div>
      )}

      <div className="card">
        <h3 style={{ marginBottom: '1rem' }}>Service Health</h3>
        {health ? (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: '1rem' }}>
            {[
              { name: 'API', status: health.status },
              { name: 'MySQL', status: health.database },
              { name: 'Redis', status: health.redis },
              { name: 'Storage', status: health.storage },
            ].map((s) => (
              <div key={s.name} style={{ textAlign: 'center', padding: '1rem', background: 'var(--bg-primary)', borderRadius: '8px' }}>
                <div style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{s.name}</div>
                <div className={`badge badge-${s.status === 'healthy' || s.status === 'local' ? 'delivered' : 'pending'}`}
                  style={{ marginTop: '0.5rem' }}>
                  {s.status}
                </div>
              </div>
            ))}
          </div>
        ) : (
          <p style={{ color: 'var(--text-muted)' }}>Checking health...</p>
        )}
      </div>
    </div>
  );
}
