from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import Optional, List, Dict
from datetime import datetime
import uuid


class PriceCalculateRequest(BaseModel):
    """Request model for single price calculation"""
    demand_level: float = Field(..., ge=0, le=100, description="Demand level 0-100%")
    weather_severity: float = Field(..., ge=0, le=10, description="Weather severity 0-10")
    driver_availability: float = Field(..., ge=0, le=100, description="Driver availability 0-100%")
    distance_km: float = Field(..., ge=0, le=25, description="Distance in km 0-25")
    base_fee: Optional[float] = Field(default=5.0, ge=0, description="Base delivery fee")
    explain: Optional[bool] = Field(default=True, description="Include explanation")


class PriceCalculateResponse(BaseModel):
    """Response model for price calculation"""
    request_id: str
    modifier: float
    final_fee: float
    driver_bonus: bool
    explanation: str
    rules_fired: List[Dict]
    inference_ms: float
    cached: bool = False


class ScenarioInput(BaseModel):
    """Single scenario for batch testing"""
    scenario_name: Optional[str] = None
    demand_level: float = Field(..., ge=0, le=100)
    weather_severity: float = Field(..., ge=0, le=10)
    driver_availability: float = Field(..., ge=0, le=100)
    distance_km: float = Field(..., ge=0, le=25)
    base_fee: Optional[float] = 5.0


class BatchCalculateRequest(BaseModel):
    """Request model for batch price calculation"""
    scenarios: List[ScenarioInput] = Field(..., max_items=100, description="Max 100 scenarios")


class ScenarioResult(BaseModel):
    """Result for a single scenario"""
    scenario_name: Optional[str]
    inputs: ScenarioInput
    modifier: float
    final_fee: float
    driver_bonus: bool
    explanation: str


class BatchCalculateResponse(BaseModel):
    """Response model for batch calculation"""
    results: List[ScenarioResult]
    total_scenarios: int
    total_ms: float


class ExplainResponse(BaseModel):
    """Detailed explanation for a request"""
    request_id: str
    inputs: Dict
    membership_values: Dict
    rules_fired: List[Dict]
    modifier: float
    final_fee: float
    driver_bonus: bool
    explanation: str
    inference_ms: float
    created_at: datetime


class AnalyticsSummary(BaseModel):
    """Public analytics summary"""
    total_requests: int
    modifier_avg: float
    modifier_p95: float
    modifier_min: float
    modifier_max: float
    rule_activation_counts: Dict[str, int]
    last_updated: datetime


class ApiKeyGenerate(BaseModel):
    """Request to generate new API key"""
    email: EmailStr
    tier: Optional[str] = Field(default="demo", description="Tier: demo, free, pro, enterprise")


class ApiKeyResponse(BaseModel):
    """Response with generated API key"""
    api_key: str
    tier: str
    daily_limit: int
    message: str


class ApiKey(BaseModel):
    """API Key model for database"""
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    key_hash: str
    email: str
    tier: str  # demo, free, pro, enterprise
    daily_limit: int
    requests_today: int = 0
    last_reset: datetime = Field(default_factory=datetime.utcnow)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class PricingRequest(BaseModel):
    """Pricing request model for database"""
    model_config = ConfigDict(extra="ignore")
    
    request_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    api_key_hash: str
    demand_level: float
    weather_severity: float
    driver_availability: float
    distance_km: float
    base_fee: float
    modifier: float
    final_fee: float
    driver_bonus: bool
    explanation: str
    rules_fired: List[Dict]
    membership_values: Dict
    inference_ms: float
    created_at: datetime = Field(default_factory=datetime.utcnow)
