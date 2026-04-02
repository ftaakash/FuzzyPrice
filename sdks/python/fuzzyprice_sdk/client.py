import requests
import time
from typing import Dict, List, Optional
from .exceptions import FuzzyPriceError, AuthenticationError, RateLimitError


class FuzzyPriceClient:
    """FuzzyPrice API Client
    
    Args:
        api_key: Your FuzzyPrice API key
        base_url: API base URL (default: production URL)
        timeout: Request timeout in seconds (default: 10)
        max_retries: Maximum number of retry attempts (default: 3)
    """
    
    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.fuzzyprice.com",
        timeout: int = 10,
        max_retries: int = 3
    ):
        self.api_key = api_key
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.max_retries = max_retries
        self.session = requests.Session()
        self.session.headers.update({
            'X-API-Key': api_key,
            'Content-Type': 'application/json',
            'User-Agent': 'fuzzyprice-python/1.0.0'
        })
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> Dict:
        """Make HTTP request with retry logic"""
        url = f"{self.base_url}{endpoint}"
        
        for attempt in range(self.max_retries):
            try:
                response = self.session.request(
                    method,
                    url,
                    timeout=self.timeout,
                    **kwargs
                )
                
                if response.status_code == 401:
                    raise AuthenticationError("Invalid API key")
                elif response.status_code == 429:
                    raise RateLimitError("Rate limit exceeded")
                elif response.status_code >= 400:
                    error_msg = response.json().get('detail', 'Unknown error')
                    raise FuzzyPriceError(f"API error: {error_msg}")
                
                return response.json()
            
            except requests.exceptions.Timeout:
                if attempt == self.max_retries - 1:
                    raise FuzzyPriceError("Request timeout")
                time.sleep(2 ** attempt)  # Exponential backoff
            
            except requests.exceptions.RequestException as e:
                if attempt == self.max_retries - 1:
                    raise FuzzyPriceError(f"Request failed: {str(e)}")
                time.sleep(2 ** attempt)
        
        raise FuzzyPriceError("Max retries exceeded")
    
    def calculate_price(
        self,
        demand_level: float,
        weather_severity: float,
        driver_availability: float,
        distance_km: float,
        base_fee: float = 5.0,
        explain: bool = True
    ) -> Dict:
        """Calculate dynamic price for a single delivery
        
        Args:
            demand_level: Demand level 0-100%
            weather_severity: Weather severity 0-10
            driver_availability: Driver availability 0-100%
            distance_km: Distance in kilometers 0-25
            base_fee: Base delivery fee (default: 5.0)
            explain: Include explanation (default: True)
        
        Returns:
            Dict with price calculation results
        """
        data = {
            'demand_level': demand_level,
            'weather_severity': weather_severity,
            'driver_availability': driver_availability,
            'distance_km': distance_km,
            'base_fee': base_fee,
            'explain': explain
        }
        
        return self._make_request('POST', '/api/v1/price/calculate', json=data)
    
    def calculate_batch(
        self,
        scenarios: List[Dict]
    ) -> Dict:
        """Calculate prices for multiple scenarios
        
        Args:
            scenarios: List of scenario dictionaries
        
        Returns:
            Dict with batch calculation results
        """
        data = {'scenarios': scenarios}
        return self._make_request('POST', '/api/v1/price/batch', json=data)
    
    def get_explanation(self, request_id: str) -> Dict:
        """Get detailed explanation for a past request
        
        Args:
            request_id: The request ID from a previous calculation
        
        Returns:
            Dict with detailed explanation
        """
        return self._make_request('GET', f'/api/v1/price/explain/{request_id}')
    
    def get_analytics(self) -> Dict:
        """Get public analytics summary
        
        Returns:
            Dict with analytics data
        """
        # Analytics endpoint doesn't require auth
        response = requests.get(
            f"{self.base_url}/api/v1/analytics/summary",
            timeout=self.timeout
        )
        return response.json()
