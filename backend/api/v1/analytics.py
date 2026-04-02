from fastapi import APIRouter, Depends, HTTPException
from motor.motor_asyncio import AsyncIOMotorDatabase
from datetime import datetime
import os
import numpy as np

from models.schemas import AnalyticsSummary

router = APIRouter(prefix="/v1/analytics", tags=["Analytics"])


def get_db():
    """Dependency to get database instance"""
    from motor.motor_asyncio import AsyncIOMotorClient
    mongo_url = os.environ['MONGO_URL']
    client = AsyncIOMotorClient(mongo_url)
    db = client[os.environ['DB_NAME']]
    return db


@router.get("/summary", response_model=AnalyticsSummary)
async def get_analytics_summary(
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Get public analytics summary (no auth required)"""
    try:
        # Get recent pricing requests with projection (limit to 1000 most recent)
        # Only fetch required fields: modifier and rules_fired
        requests = await db.pricing_requests.find(
            {},
            {"_id": 0, "modifier": 1, "rules_fired": 1}
        ).sort("created_at", -1).limit(1000).to_list(1000)
        
        if not requests:
            return AnalyticsSummary(
                total_requests=0,
                modifier_avg=1.0,
                modifier_p95=1.0,
                modifier_min=1.0,
                modifier_max=1.0,
                rule_activation_counts={},
                last_updated=datetime.utcnow()
            )
        
        # Calculate statistics
        modifiers = [req['modifier'] for req in requests]
        total_requests = len(modifiers)
        modifier_avg = float(np.mean(modifiers))
        modifier_p95 = float(np.percentile(modifiers, 95))
        modifier_min = float(min(modifiers))
        modifier_max = float(max(modifiers))
        
        # Count rule activations
        rule_counts = {}
        for req in requests:
            for rule in req.get('rules_fired', []):
                rule_name = rule['rule']
                if rule_name not in rule_counts:
                    rule_counts[rule_name] = 0
                rule_counts[rule_name] += 1
        
        return AnalyticsSummary(
            total_requests=total_requests,
            modifier_avg=round(modifier_avg, 2),
            modifier_p95=round(modifier_p95, 2),
            modifier_min=round(modifier_min, 2),
            modifier_max=round(modifier_max, 2),
            rule_activation_counts=rule_counts,
            last_updated=datetime.utcnow()
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching analytics: {str(e)}")
