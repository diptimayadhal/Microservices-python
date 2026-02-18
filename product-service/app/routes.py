from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.database import get_db
from app.models import Product
from app.schemas import ProductCreate, ProductResponse
from app.cache import set_cache, get_cache, delete_cache

router = APIRouter(prefix="/products", tags=["Products"])


@router.post("/", response_model=ProductResponse)
async def create_product(product: ProductCreate, db: AsyncSession = Depends(get_db)):
    new_product = Product(**product.dict())
    db.add(new_product)
    await db.commit()
    delete_cache("products:0:10")
    await db.refresh(new_product)
    return new_product


@router.get("/", response_model=list[ProductResponse])
async def get_products(
    skip: int = 0,
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    cache_key = f"products:{skip}:{limit}"
    cached_data = get_cache(cache_key)

    if cached_data:
        return cached_data

    result = await db.execute(
        select(Product).offset(skip).limit(limit)
    )
    products = result.scalars().all()

    set_cache(cache_key, [ProductResponse.from_orm(p).dict() for p in products])

    return products

@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: int,
    product: ProductCreate,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Product).where(Product.id == product_id))
    existing_product = result.scalars().first()

    if not existing_product:
        raise HTTPException(status_code=404, detail="Product not found")

    for key, value in product.dict().items():
        setattr(existing_product, key, value)

    await db.commit()
    delete_cache("products:0:10")
    await db.refresh(existing_product)

    return existing_product

@router.delete("/{product_id}")
async def delete_product(product_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalars().first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    await db.delete(product)
    await db.commit()
    delete_cache("products:0:10")

    return {"message": "Product deleted successfully"}

@router.get("/search/", response_model=list[ProductResponse])
async def search_products(
    keyword: str,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Product).where(Product.name.ilike(f"%{keyword}%"))
    )
    products = result.scalars().all()
    return products

