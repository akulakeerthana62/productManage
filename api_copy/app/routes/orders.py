from fastapi import APIRouter, Depends, status
from app.models.order import OrderCreate, OrderResponse
from app.services.order_service import (
    create_order_service,
    list_orders_service,
    get_order_service
)
from app.middleware.auth_middleware import get_current_user, require_role
from app.utils.loggers import get_logger   

logger = get_logger(__name__)

router = APIRouter(prefix="/orders")


@router.post("", response_model=OrderResponse)
async def create_order(
    data: OrderCreate,
    user=Depends(get_current_user)
):
    logger.info(f"Create order requested by user={user.get('id', 'unknown')}")
    try:
        result = await create_order_service(data, user)
        logger.info("Order created successfully")
        return result
    except Exception as e:
        logger.error(f"Error creating order: {str(e)}")
        raise


@router.get("")
async def list_orders(
    current_user=Depends(require_role(["admin", "manager"]))
):
    logger.info(f"List orders requested by user={current_user.get('id', 'unknown')}")
    try:
        result = await list_orders_service()
        logger.info("List orders success")
        return result
    except Exception as e:
        logger.error(f"Error listing orders: {str(e)}")
        raise


@router.get("/{order_id}")
async def get_order(
    order_id: str,
    current_user=Depends(get_current_user)
):
    logger.info(f"Get order requested for order_id={order_id} by user={current_user.get('id', 'unknown')}")
    try:
        result = await get_order_service(order_id)
        logger.info(f"Order fetched successfully: {order_id}")
        return result
    except Exception as e:
        logger.error(f"Error fetching order {order_id}: {str(e)}")
        raise