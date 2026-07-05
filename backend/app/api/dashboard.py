"""Dashboard & analytics microservice."""

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.middleware.auth import get_current_user
from app.models import User, Product, Customer, Order, OrderStatus
from app.queue import get_queue_length
from app.schemas import DashboardStats

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tenant = current_user.tenant_id

    total_products = db.query(func.count(Product.id)).filter(Product.tenant_id == tenant).scalar()
    total_customers = db.query(func.count(Customer.id)).filter(Customer.tenant_id == tenant).scalar()
    total_orders = db.query(func.count(Order.id)).filter(Order.tenant_id == tenant).scalar()
    revenue = (
        db.query(func.coalesce(func.sum(Order.total_amount), 0.0))
        .filter(Order.tenant_id == tenant, Order.status != OrderStatus.CANCELLED)
        .scalar()
    )
    pending_orders = (
        db.query(func.count(Order.id))
        .filter(Order.tenant_id == tenant, Order.status == OrderStatus.PENDING)
        .scalar()
    )
    low_stock = (
        db.query(func.count(Product.id))
        .filter(Product.tenant_id == tenant, Product.stock_quantity <= 5)
        .scalar()
    )

    return DashboardStats(
        total_products=total_products or 0,
        total_customers=total_customers or 0,
        total_orders=total_orders or 0,
        revenue=float(revenue or 0),
        pending_orders=pending_orders or 0,
        low_stock_products=low_stock or 0,
        queue_length=get_queue_length(),
    )
