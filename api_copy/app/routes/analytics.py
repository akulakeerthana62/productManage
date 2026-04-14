from fastapi import APIRouter, Depends
from app.services.analytics_service import (
    get_dashboard_stats_service,
    get_sales_analytics_service
)
from app.middleware.auth_middleware import require_role
from app.utils.loggers import get_logger   

logger = get_logger(__name__)

router = APIRouter(prefix="/analytics")

@router.get("/dashboard")
async def get_dashboard_stats(
    current_user=Depends(require_role(["admin", "manager"]))
):
    logger.info(f"Dashboard stats requested by user={current_user.get('id', 'unknown')}")
    try:
        result = await get_dashboard_stats_service()
        logger.info("Dashboard stats fetched successfully")
        return result
    except Exception as e:
        logger.error(f"Error fetching dashboard stats: {str(e)}")
        raise


@router.get("/sales")
async def get_sales_analytics(
    days: int = 30,
    current_user=Depends(require_role(["admin", "manager"]))
):
    logger.info(
        f"Sales analytics requested by user={current_user.get('id', 'unknown')} for days={days}"
    )
    try:
        result = await get_sales_analytics_service(days)
        logger.info("Sales analytics fetched successfully")
        return result
    except Exception as e:
        logger.error(f"Error fetching sales analytics: {str(e)}")
        raise