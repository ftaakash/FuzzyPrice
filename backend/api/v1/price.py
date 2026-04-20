from fastapi import APIRouter, Depends, HTTPException, Header
from motor.motor_asyncio import AsyncIOMotorDatabase
import logging
from core.database import get_db, is_mock
from typing import List, Optional
import time
import os
from datetime import datetime

logger = logging.getLogger(__name__)

from models.schemas import (
    PriceCalculateRequest,
    PriceCalculateResponse,
    BatchCalculateRequest,
    BatchCalculateResponse,
    ScenarioResult,
    ExplainResponse,
    PricingRequest
)
from core.fuzzy_engine import FuzzyPriceEngine
from core.cache import price_cache
from middleware.auth import validate_api_key

router = APIRouter(prefix="/v1/price", tags=["Pricing"])

# Initialize fuzzy engine (singleton)
fuzzy_engine = FuzzyPriceEngine()


# get_db is now imported from core.database


@router.post("/calculate", response_model=PriceCalculateResponse)
async def calculate_price(
    request: PriceCalculateRequest,
    x_api_key: Optional[str] = Header(None, alias="X-API-Key"),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Calculate dynamic price using fuzzy inference"""
    try:
        # Validate API key
        api_key_info = await validate_api_key(api_key=x_api_key, db=db)
        
        # Check cache first
        cache_data = {
            'demand_level': request.demand_level,
            'weather_severity': request.weather_severity,
            'driver_availability': request.driver_availability,
            'distance_km': request.distance_km,
            'base_fee': request.base_fee
        }
        
        def compute_price():
            return fuzzy_engine.calculate_price(
                demand_level=request.demand_level,
                weather_severity=request.weather_severity,
                driver_availability=request.driver_availability,
                distance_km=request.distance_km,
                base_fee=request.base_fee
            )
        
        result, from_cache = price_cache.get_or_compute(cache_data, compute_price, ttl=60)
        
        # Create pricing request record (only if not from cache)
        if not from_cache:
            pricing_request = PricingRequest(
                api_key_hash=api_key_info["key_hash"],
                demand_level=request.demand_level,
                weather_severity=request.weather_severity,
                driver_availability=request.driver_availability,
                distance_km=request.distance_km,
                base_fee=request.base_fee,
                modifier=result['modifier'],
                final_fee=result['final_fee'],
                driver_bonus=result['driver_bonus'],
                explanation=result['explanation'],
                rules_fired=result['rules_fired'],
                membership_values=result.get('membership_values', {}),
                inference_ms=result['inference_ms']
            )
            
            # Save to database (skip in mock mode)
            if not is_mock():
                doc = pricing_request.model_dump()
                doc['created_at'] = doc['created_at'].isoformat()
                await db.pricing_requests.insert_one(doc)
            else:
                logger.debug("Skipping database save in mock mode")
            request_id = pricing_request.request_id
        else:
            # For cached responses, we don't have a request_id, generate one
            import uuid
            request_id = str(uuid.uuid4())
        
        # Return response
        return PriceCalculateResponse(
            request_id=request_id,
            modifier=result['modifier'],
            final_fee=result['final_fee'],
            driver_bonus=result['driver_bonus'],
            explanation=result['explanation'],
            rules_fired=result['rules_fired'],
            inference_ms=result['inference_ms'],
            cached=from_cache
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error calculating price: {str(e)}")


@router.post("/batch", response_model=BatchCalculateResponse)
async def calculate_batch(
    request: BatchCalculateRequest,
    x_api_key: Optional[str] = Header(None, alias="X-API-Key"),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Calculate prices for multiple scenarios"""
    start_time = time.time()
    results = []
    
    try:
        # Validate API key
        api_key_info = await validate_api_key(api_key=x_api_key, db=db)
        
        for scenario in request.scenarios:
            # Calculate price
            result = fuzzy_engine.calculate_price(
                demand_level=scenario.demand_level,
                weather_severity=scenario.weather_severity,
                driver_availability=scenario.driver_availability,
                distance_km=scenario.distance_km,
                base_fee=scenario.base_fee
            )
            
            results.append(ScenarioResult(
                scenario_name=scenario.scenario_name,
                inputs=scenario,
                modifier=result['modifier'],
                final_fee=result['final_fee'],
                driver_bonus=result['driver_bonus'],
                explanation=result['explanation']
            ))
        
        total_ms = (time.time() - start_time) * 1000
        
        return BatchCalculateResponse(
            results=results,
            total_scenarios=len(results),
            total_ms=round(total_ms, 2)
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error in batch calculation: {str(e)}")


@router.get("/explain/{request_id}", response_model=ExplainResponse)
async def explain_request(
    request_id: str,
    x_api_key: Optional[str] = Header(None, alias="X-API-Key"),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Get detailed explanation for a past pricing request"""
    try:
        # Validate API key
        api_key_info = await validate_api_key(api_key=x_api_key, db=db)
        
        # Find the request in database
        pricing_req = await db.pricing_requests.find_one(
            {"request_id": request_id},
            {"_id": 0}
        )
        
        if not pricing_req:
            raise HTTPException(status_code=404, detail="Request not found")
        
        # Parse datetime
        if isinstance(pricing_req['created_at'], str):
            pricing_req['created_at'] = datetime.fromisoformat(pricing_req['created_at'])
        
        return ExplainResponse(
            request_id=pricing_req['request_id'],
            inputs={
                'demand_level': pricing_req['demand_level'],
                'weather_severity': pricing_req['weather_severity'],
                'driver_availability': pricing_req['driver_availability'],
                'distance_km': pricing_req['distance_km'],
                'base_fee': pricing_req['base_fee']
            },
            membership_values=pricing_req['membership_values'],
            rules_fired=pricing_req['rules_fired'],
            modifier=pricing_req['modifier'],
            final_fee=pricing_req['final_fee'],
            driver_bonus=pricing_req['driver_bonus'],
            explanation=pricing_req['explanation'],
            inference_ms=pricing_req['inference_ms'],
            created_at=pricing_req['created_at']
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving explanation: {str(e)}")
