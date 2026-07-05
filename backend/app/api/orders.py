"""Orders microservice with async job queue integration."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.middleware.auth import get_current_user
from app.models import User, Order, OrderItem, Product, Customer, OrderStatus
from app.queue import enqueue_job, JobType
from app.schemas import OrderCreate, OrderResponse, OrderItemResponse
from app.cache import cache_invalidate_pattern

router = APIRouter(prefix="/orders", tags=["Orders"])


def _build_order_response(order: Order) -> OrderResponse:
    items = []
    for item in order.items:
        items.append(
            OrderItemResponse(
                id=item.id,
                product_id=item.product_id,
                quantity=item.quantity,
                unit_price=item.unit_price,
                product_name=item.product.name if item.product else None,
            )
        )
    return OrderResponse(
        id=order.id,
        customer_id=order.customer_id,
        customer_name=order.customer.name if order.customer else None,
        status=order.status.value,
        total_amount=order.total_amount,
        notes=order.notes,
        items=items,
        created_at=order.created_at,
    )


@router.get("", response_model=list[OrderResponse])
def list_orders(
    status: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Order).filter(Order.tenant_id == current_user.tenant_id)
    if status:
        query = query.filter(Order.status == status)
    orders = query.order_by(Order.created_at.desc()).all()
    return [_build_order_response(o) for o in orders]


@router.post("", response_model=OrderResponse, status_code=201)
def create_order(
    data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    customer = (
        db.query(Customer)
        .filter(Customer.id == data.customer_id, Customer.tenant_id == current_user.tenant_id)
        .first()
    )
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    order = Order(
        customer_id=data.customer_id,
        tenant_id=current_user.tenant_id,
        notes=data.notes,
        status=OrderStatus.PENDING,
    )
    db.add(order)
    db.flush()

    total = 0.0
    for item_data in data.items:
        product = (
            db.query(Product)
            .filter(Product.id == item_data.product_id, Product.tenant_id == current_user.tenant_id)
            .first()
        )
        if not product:
            raise HTTPException(status_code=404, detail=f"Product {item_data.product_id} not found")
        if product.stock_quantity < item_data.quantity:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient stock for {product.name}",
            )

        item = OrderItem(
            order_id=order.id,
            product_id=product.id,
            quantity=item_data.quantity,
            unit_price=product.price,
        )
        product.stock_quantity -= item_data.quantity
        total += product.price * item_data.quantity
        db.add(item)

        if product.stock_quantity <= 5:
            enqueue_job(
                JobType.INVENTORY_ALERT,
                {"product_id": product.id, "stock": product.stock_quantity},
            )

    order.total_amount = total
    db.commit()
    db.refresh(order)

    enqueue_job(
        JobType.ORDER_CONFIRMATION,
        {"order_id": order.id, "customer_email": customer.email},
    )
    cache_invalidate_pattern(f"products:{current_user.tenant_id}:*")

    return _build_order_response(order)


@router.patch("/{order_id}/status")
def update_order_status(
    order_id: int,
    status: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order = (
        db.query(Order)
        .filter(Order.id == order_id, Order.tenant_id == current_user.tenant_id)
        .first()
    )
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    try:
        order.status = OrderStatus(status)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid status: {status}")

    db.commit()
    return {"id": order.id, "status": order.status.value}
