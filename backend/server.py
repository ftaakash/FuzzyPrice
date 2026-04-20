from fastapi import FastAPI, APIRouter
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
# from motor.motor_asyncio import AsyncIOMotorClient  # Removed direct import
import os
import logging
from pathlib import Path

# Import API routers
from api.v1.price import router as price_router
from api.v1.analytics import router as analytics_router
from api.v1.keys import router as keys_router
from api.v1.metrics import router as metrics_router
from core.database import db_instance

# Import monitoring
from core.monitoring import init_sentry, metrics_middleware
from core.alerting import monitor

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# Initialize Sentry
init_sentry()

# MongoDB connection handled via db_instance
db_instance.connect()

# Create the main app
app = FastAPI(
    title="FuzzyPrice API",
    description="Fuzzy Logic-Based Dynamic Pricing for Food Delivery",
    version="1.0.0"
)

# Add monitoring middleware
app.middleware("http")(metrics_middleware)

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Health check endpoint
@api_router.get("/")
async def root():
    return {
        "message": "FuzzyPrice API is running",
        "version": "1.0.0",
        "status": "healthy"
    }

# Include all v1 routers
api_router.include_router(price_router)
api_router.include_router(analytics_router)
api_router.include_router(keys_router)
api_router.include_router(metrics_router)

# Include the main router in the app
app.include_router(api_router)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    db_instance.close()

# Log startup
@app.on_event("startup")
async def startup_event():
    logger.info("FuzzyPrice API started successfully")
    if db_instance.is_mock:
        logger.info("Running in LOCAL MOCK MODE (No Database)")
    else:
        logger.info(f"Connected to MongoDB: {os.environ.get('DB_NAME')}")
    
    # Start uptime monitor in background (optional)
    # Uncomment to enable Slack alerts
    # import asyncio
    # asyncio.create_task(monitor.monitor())
