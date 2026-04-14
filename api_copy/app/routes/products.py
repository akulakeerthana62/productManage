from fastapi import APIRouter, Query, Depends, status
from typing import Optional
from app.models.product import ProductCreate, ProductUpdate, ProductStatus
from app.services.product_service import (
    list_products_service,
    create_product_service,
    update_product_service,
    delete_product_service,
)
from app.middleware.auth_middleware import get_current_user, require_role
from app.utils.loggers import get_logger   

logger = get_logger(__name__)

router = APIRouter(prefix="/products")


@router.get("")
async def list_products(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[ProductStatus] = None,
    category: Optional[str] = None,
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    in_stock: Optional[bool] = None,
    low_stock: Optional[bool] = None,
    search: Optional[str] = None,
    sort_by: str = Query("created_at", pattern="^(name|price|quantity|created_at)$"),
    sort_order: str = Query("desc", pattern="^(asc|desc)$"),
    current_user=Depends(get_current_user)
):
    logger.info(
        f"List products requested by user={current_user.get('id', 'unknown')} "
        f"page={page}, limit={limit}, filters={{status:{status}, category:{category}}}"
    )
    try:
        result = await list_products_service(
            page=page,
            limit=limit,
            status=status,
            category=category,
            min_price=min_price,
            max_price=max_price,
            in_stock=in_stock,
            low_stock=low_stock,
            search=search,
            sort_by=sort_by,
            sort_order=sort_order
        )
        logger.info("List products success")
        return result
    except Exception as e:
        logger.error(f"Error listing products: {str(e)}")
        raise


@router.post("")
async def create_product(
    data: ProductCreate,
    current_user=Depends(require_role(["admin"]))
):
    logger.info(f"Create product requested by admin={current_user.get('id', 'unknown')}")
    try:
        result = await create_product_service(data, current_user)
        logger.info("Product created successfully")
        return result
    except Exception as e:
        logger.error(f"Error creating product: {str(e)}")
        raise


@router.patch("/{product_id}")
async def update_product(
    product_id: str,
    data: ProductUpdate,
    current_user=Depends(require_role(["admin"]))
):
    logger.info(f"Update product requested for product_id={product_id} by admin={current_user.get('id', 'unknown')}")
    try:
        result = await update_product_service(product_id, data)
        logger.info(f"Product updated successfully: {product_id}")
        return result
    except Exception as e:
        logger.error(f"Error updating product {product_id}: {str(e)}")
        raise


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: str,
    current_user=Depends(require_role(["admin"]))
):
    logger.info(f"Delete product requested for product_id={product_id} by admin={current_user.get('id', 'unknown')}")
    try:
        await delete_product_service(product_id)
        logger.info(f"Product deleted successfully: {product_id}")
    except Exception as e:
        logger.error(f"Error deleting product {product_id}: {str(e)}")
        raise