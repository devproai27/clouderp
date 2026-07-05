"""Seed the database with demo data."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.database import SessionLocal, engine, Base
from app.models import User, Customer, Product
from app.middleware.auth import hash_password
from app.config import get_settings

settings = get_settings()


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    if db.query(User).filter(User.email == "admin@clouderp.demo").first():
        print("Database already seeded.")
        db.close()
        return

    admin = User(
        email="admin@clouderp.demo",
        hashed_password=hash_password("demo1234"),
        full_name="Cloud Admin",
        tenant_id=settings.default_tenant_id,
        role="admin",
    )
    db.add(admin)

    customers = [
        Customer(tenant_id=settings.default_tenant_id, name="Acme Corp", email="contact@acme.com", company="Acme Corp", phone="+1-555-0100"),
        Customer(tenant_id=settings.default_tenant_id, name="Globex Inc", email="info@globex.com", company="Globex Inc", phone="+1-555-0200"),
        Customer(tenant_id=settings.default_tenant_id, name="Initech LLC", email="sales@initech.com", company="Initech LLC", phone="+1-555-0300"),
    ]
    db.add_all(customers)

    products = [
        Product(tenant_id=settings.default_tenant_id, sku="CLD-001", name="Cloud Server Pro", description="High-performance cloud compute instance", price=299.99, stock_quantity=50, category="Compute"),
        Product(tenant_id=settings.default_tenant_id, sku="CLD-002", name="Storage Block 1TB", description="SSD block storage volume", price=49.99, stock_quantity=200, category="Storage"),
        Product(tenant_id=settings.default_tenant_id, sku="CLD-003", name="Load Balancer", description="Managed load balancing service", price=79.99, stock_quantity=30, category="Networking"),
        Product(tenant_id=settings.default_tenant_id, sku="CLD-004", name="CDN Edge Node", description="Content delivery network edge node", price=129.99, stock_quantity=15, category="Networking"),
        Product(tenant_id=settings.default_tenant_id, sku="CLD-005", name="Database Cluster", description="Managed MySQL database cluster", price=199.99, stock_quantity=3, category="Database"),
        Product(tenant_id=settings.default_tenant_id, sku="CLD-006", name="Kubernetes Pod", description="Container orchestration unit", price=39.99, stock_quantity=100, category="Compute"),
        Product(tenant_id=settings.default_tenant_id, sku="CLD-007", name="API Gateway", description="Managed API gateway service", price=59.99, stock_quantity=25, category="Networking"),
        Product(tenant_id=settings.default_tenant_id, sku="CLD-008", name="Monitoring Suite", description="Cloud observability platform", price=89.99, stock_quantity=40, category="DevOps"),
    ]
    db.add_all(products)

    db.commit()
    db.close()
    print("Database seeded successfully!")
    print("  Login: admin@clouderp.demo / demo1234")


if __name__ == "__main__":
    seed()
