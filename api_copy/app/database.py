from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings
from app.utils.loggers import get_logger   

logger = get_logger(__name__)

client: AsyncIOMotorClient = None

async def connect_db():
    global client
    try:
        client = AsyncIOMotorClient(settings.MONGO_URL)
        
        await client.admin.command("ping")
        logger.info("MongoDB Connected")
    except Exception as e:
        logger.error(f"MongoDB connection failed: {str(e)}")
        raise

async def close_db():
    global client
    if client:
        client.close()
        logger.info("MongoDB Disconnected")
    else:
        logger.warning("Close DB called but client was not initialized")


def get_database():
    if client is None:
        logger.error("Database not connected")
        raise Exception("Database not connected")
    return client[settings.DATABASE_NAME]


def get_client():
    if client is None:
        logger.error("MongoDB client not initialized")
        raise Exception("MongoDB client not initialized")
    return client