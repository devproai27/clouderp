"""Products / Inventory microservice with Redis caching."""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.cache import cache_get, cache_set, cache_invalidate_pattern
from app.database import get_db
from app.middleware.auth import get_current_user
from app.models import User, Product
from app.schemas import ProductCreate, ProductUpdate, ProductResponse
from app.storage import get_storage

router = APIRouter(prefix="/products", tags=["Products & Inventory"])


def _tenant_filter(query, user: User):
    return query.filter(Product.tenant_id == user.tenant_id)


@router.get("", response_model=list[ProductResponse])
def list_products(
    category: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    cache_key = f"products:{current_user.tenant_id}:{category or 'all'}"
    cached = cache_get(cache_key)
    if cached:
        return cached

    query = _tenant_filter(db.query(Product), current_user)
    if category:
        query = query.filter(Product.category == category)
    products = query.order_by(Product.name).all()
    result = [ProductResponse.model_validate(p) for p in products]
    cache_set(cache_key, [r.model_dump(mode="json") for r in result])
    return result


@router.post("", response_model=ProductResponse, status_code=201)
def create_product(
    data: ProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    existing = db.query(Product).filter(
        Product.sku == data.sku, Product.tenant_id == current_user.tenant_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="SKU already exists")

    product = Product(**data.model_dump(), tenant_id=current_user.tenant_id)
    db.add(product)
    db.commit()
    db.refresh(product)
    cache_invalidate_pattern(f"products:{current_user.tenant_id}:*")
    return ProductResponse.model_validate(product)


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    product = _tenant_filter(
        db.query(Product).filter(Product.id == product_id), current_user
    ).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return ProductResponse.model_validate(product)


@router.put("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    data: ProductUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    product = _tenant_filter(
        db.query(Product).filter(Product.id == product_id), current_user
    ).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(product, field, value)
    db.commit()
    db.refresh(product)
    cache_invalidate_pattern(f"products:{current_user.tenant_id}:*")
    return ProductResponse.model_validate(product)


@router.delete("/{product_id}", status_code=204)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    product = _tenant_filter(
        db.query(Product).filter(Product.id == product_id), current_user
    ).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    db.delete(product)
    db.commit()
    cache_invalidate_pattern(f"products:{current_user.tenant_id}:*")


@router.post("/{product_id}/upload-image")
async def upload_product_image(
    product_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    product = _tenant_filter(
        db.query(Product).filter(Product.id == product_id), current_user
    ).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    content = await file.read()
    storage = get_storage()
    key = storage.upload(file.filename, content, file.content_type or "image/jpeg")
    product.image_key = key
    db.commit()
    return {"image_key": key, "url": storage.get_url(key)}
