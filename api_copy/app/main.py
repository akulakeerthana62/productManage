from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import auth, products, orders, analytics
from app.config import settings
from app.database import connect_db, close_db, get_client
from app.utils.loggers import get_logger   

logger = get_logger(__name__)

app = FastAPI(title="E-Commerce Admin API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(products.router)
app.include_router(orders.router)
app.include_router(analytics.router)


@app.get("/")
async def root():
    logger.info("Root endpoint accessed")
    return {"message": "API running"}


@app.get("/health")
async def health():
    try:
        client = get_client()
        await client.admin.command("ping")
        logger.info("Health check successful - DB connected")
        db_status = "ok"
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        db_status = "error"

    return {
        "status": "ok",
        "database": db_status
    }


@app.on_event("startup")
async def startup():
    logger.info("Application startup initiated")
    await connect_db()
    logger.info("Application startup completed")


@app.on_event("shutdown")
async def shutdown():
    logger.info("Application shutdown initiated")
    await close_db()
    logger.info("Application shutdown completed")
