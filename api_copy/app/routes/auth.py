from fastapi import APIRouter, Depends, status
from app.models.user import UserCreate, UserLogin, UserResponse, TokenResponse
from app.services.auth_service import (
    register_user_service,
    login_user_service
)
from app.middleware.auth_middleware import get_current_user
from app.schemas.auth_schema import user_schema
from app.utils.loggers import get_logger   

logger = get_logger(__name__)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse)
async def register(user_data: UserCreate):
    logger.info(f"Register request received for email={user_data.email}")
    try:
        result = await register_user_service(user_data)
        logger.info(f"User registered successfully: email={user_data.email}")
        return result
    except Exception as e:
        logger.error(f"Error during registration for email={user_data.email}: {str(e)}")
        raise


@router.post("/login", response_model=TokenResponse)
async def login(credentials: UserLogin):
    logger.info(f"Login attempt for email={credentials.email}")
    try:
        result = await login_user_service(credentials)
        logger.info(f"Login successful for email={credentials.email}")
        return result
    except Exception as e:
        logger.error(f"Login failed for email={credentials.email}: {str(e)}")
        raise


@router.get("/me", response_model=UserResponse)
async def get_me(current_user=Depends(get_current_user)):
    logger.info(f"/me accessed by user={current_user.get('id', 'unknown')}")
    try:
        return user_schema(current_user)
    except Exception as e:
        logger.error(f"Error fetching current user: {str(e)}")
        raise