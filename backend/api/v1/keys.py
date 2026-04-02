from fastapi import APIRouter, Depends, HTTPException
from motor.motor_asyncio import AsyncIOMotorDatabase
import os

from models.schemas import ApiKeyGenerate, ApiKeyResponse, ApiKey
from middleware.auth import generate_api_key, hash_api_key, TIER_LIMITS

router = APIRouter(prefix="/v1/keys", tags=["API Keys"])


def get_db():
    """Dependency to get database instance"""
    from motor.motor_asyncio import AsyncIOMotorClient
    mongo_url = os.environ['MONGO_URL']
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ['DB_NAME']]
    return db


@router.post("/generate", response_model=ApiKeyResponse)
async def generate_key(
    request: ApiKeyGenerate,
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Generate a new API key"""
    try:
        # Validate tier
        tier = request.tier.lower()
        if tier not in TIER_LIMITS:
            tier = "demo"
        
        # Check if email already has a key for this tier
        existing_key = await db.api_keys.find_one({
            "email": request.email,
            "tier": tier
        })
        
        if existing_key:
            raise HTTPException(
                status_code=400,
                detail=f"API key for {tier} tier already exists for this email"
            )
        
        # Generate new API key
        api_key = generate_api_key()
        key_hash = hash_api_key(api_key)
        
        # Create API key record
        api_key_record = ApiKey(
            key_hash=key_hash,
            email=request.email,
            tier=tier,
            daily_limit=TIER_LIMITS[tier],
            requests_today=0
        )
        
        # Save to database
        doc = api_key_record.model_dump()
        doc['created_at'] = doc['created_at'].isoformat()
        doc['last_reset'] = doc['last_reset'].isoformat()
        await db.api_keys.insert_one(doc)
        
        return ApiKeyResponse(
            api_key=api_key,
            tier=tier,
            daily_limit=TIER_LIMITS[tier],
            message=f"API key generated successfully for {tier} tier. Save this key - it won't be shown again!"
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating API key: {str(e)}")
