import hashlib
import secrets
from datetime import datetime, timedelta
from fastapi import HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import Optional, Dict
from core.database import is_mock

# In-memory rate limiting (resets on server restart - acceptable for MVP)
rate_limit_storage: Dict[str, Dict] = {}

TIER_LIMITS = {
    "demo": 100,
    "free": 1000,
    "pro": 50000,
    "enterprise": 999999
}


def hash_api_key(api_key: str) -> str:
    """Hash API key using SHA-256"""
    return hashlib.sha256(api_key.encode()).hexdigest()


def generate_api_key() -> str:
    """Generate a secure random API key"""
    return f"fp_{secrets.token_urlsafe(32)}"


async def validate_api_key(
    api_key: Optional[str],
    db: AsyncIOMotorDatabase
) -> Dict:
    """Validate API key and check rate limits"""
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key required. Generate one at /api/v1/keys/generate"
        )
    
    # Hash the provided key
    key_hash = hash_api_key(api_key)
    
    # Look up key in database
    api_key_doc = None
    if not is_mock():
        api_key_doc = await db.api_keys.find_one({"key_hash": key_hash})
    else:
        # In mock mode, treat any key as a valid "demo" key
        api_key_doc = {"tier": "demo", "key_hash": key_hash}
    
    if not api_key_doc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )
    
    # Check rate limit
    tier = api_key_doc["tier"]
    daily_limit = TIER_LIMITS.get(tier, 100)
    
    # Get or initialize rate limit counter
    today = datetime.utcnow().date().isoformat()
    
    if key_hash not in rate_limit_storage:
        rate_limit_storage[key_hash] = {"count": 0, "date": today}
    
    # Reset counter if new day
    if rate_limit_storage[key_hash]["date"] != today:
        rate_limit_storage[key_hash] = {"count": 0, "date": today}
    
    # Check limit
    if rate_limit_storage[key_hash]["count"] >= daily_limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded. Limit: {daily_limit} requests/day for {tier} tier"
        )
    
    # Increment counter
    rate_limit_storage[key_hash]["count"] += 1
    
    return {
        "key_hash": key_hash,
        "tier": tier,
        "requests_today": rate_limit_storage[key_hash]["count"],
        "daily_limit": daily_limit
    }
