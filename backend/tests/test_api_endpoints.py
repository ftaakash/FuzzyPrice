"""
Comprehensive API endpoint tests for FuzzyPrice Platform
Tests: API key generation, price calculation, batch processing, analytics, metrics
"""

import pytest
import requests
import os
import time

# Get backend URL from environment
BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')
API_URL = f"{BASE_URL}/api"


class TestHealthAndRoot:
    """Test basic health and root endpoints"""
    
    def test_root_endpoint(self):
        """Test API root returns healthy status"""
        response = requests.get(f"{API_URL}/")
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'healthy'
        assert data['version'] == '1.0.0'
        assert 'FuzzyPrice' in data['message']
    
    def test_metrics_health_endpoint(self):
        """Test metrics health endpoint"""
        response = requests.get(f"{API_URL}/metrics/health")
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'healthy'
        assert 'metrics' in data


class TestApiKeyGeneration:
    """Test API key generation endpoint"""
    
    def test_generate_api_key_free_tier(self):
        """Test generating a free tier API key"""
        email = f"test_free_{int(time.time())}@example.com"
        response = requests.post(f"{API_URL}/v1/keys/generate", json={
            "email": email,
            "tier": "free"
        })
        assert response.status_code == 200
        data = response.json()
        assert 'api_key' in data
        assert data['api_key'].startswith('fp_')
        assert data['tier'] == 'free'
        assert data['daily_limit'] == 1000
    
    def test_generate_api_key_demo_tier(self):
        """Test generating a demo tier API key"""
        email = f"test_demo_{int(time.time())}@example.com"
        response = requests.post(f"{API_URL}/v1/keys/generate", json={
            "email": email,
            "tier": "demo"
        })
        assert response.status_code == 200
        data = response.json()
        assert data['tier'] == 'demo'
        assert data['daily_limit'] == 100
    
    def test_duplicate_key_rejected(self):
        """Test that duplicate keys for same email/tier are rejected"""
        email = f"test_dup_{int(time.time())}@example.com"
        # First request should succeed
        response1 = requests.post(f"{API_URL}/v1/keys/generate", json={
            "email": email,
            "tier": "free"
        })
        assert response1.status_code == 200
        
        # Second request should fail
        response2 = requests.post(f"{API_URL}/v1/keys/generate", json={
            "email": email,
            "tier": "free"
        })
        assert response2.status_code == 400


class TestPriceCalculation:
    """Test price calculation endpoints"""
    
    @pytest.fixture(scope="class")
    def api_key(self):
        """Generate API key for testing"""
        email = f"test_price_{int(time.time())}@example.com"
        response = requests.post(f"{API_URL}/v1/keys/generate", json={
            "email": email,
            "tier": "free"
        })
        return response.json()['api_key']
    
    def test_calculate_price_success(self, api_key):
        """Test successful price calculation"""
        response = requests.post(
            f"{API_URL}/v1/price/calculate",
            json={
                "demand_level": 75,
                "weather_severity": 8,
                "driver_availability": 25,
                "distance_km": 15,
                "base_fee": 5.0
            },
            headers={"X-API-Key": api_key}
        )
        assert response.status_code == 200
        data = response.json()
        
        # Validate response structure
        assert 'modifier' in data
        assert 'final_fee' in data
        assert 'driver_bonus' in data
        assert 'explanation' in data
        assert 'rules_fired' in data
        assert 'inference_ms' in data
        assert 'request_id' in data
        
        # Validate data types and ranges
        assert 0.8 <= data['modifier'] <= 2.5
        assert data['final_fee'] > 0
        assert isinstance(data['driver_bonus'], bool)
        assert len(data['explanation']) > 0
        assert isinstance(data['rules_fired'], list)
        assert data['inference_ms'] >= 0
    
    def test_calculate_price_low_demand_discount(self, api_key):
        """Test that low demand gives discount"""
        response = requests.post(
            f"{API_URL}/v1/price/calculate",
            json={
                "demand_level": 20,
                "weather_severity": 2,
                "driver_availability": 85,
                "distance_km": 5,
                "base_fee": 5.0
            },
            headers={"X-API-Key": api_key}
        )
        assert response.status_code == 200
        data = response.json()
        assert data['modifier'] < 1.0, "Low demand should give discount"
    
    def test_calculate_price_high_surge(self, api_key):
        """Test that extreme conditions give high surge"""
        response = requests.post(
            f"{API_URL}/v1/price/calculate",
            json={
                "demand_level": 90,
                "weather_severity": 9,
                "driver_availability": 15,
                "distance_km": 20,
                "base_fee": 5.0
            },
            headers={"X-API-Key": api_key}
        )
        assert response.status_code == 200
        data = response.json()
        assert data['modifier'] >= 2.0, "Extreme conditions should give high surge"
        assert data['driver_bonus'] == True, "High surge should activate driver bonus"
    
    def test_calculate_price_without_api_key(self):
        """Test that request without API key fails"""
        response = requests.post(
            f"{API_URL}/v1/price/calculate",
            json={
                "demand_level": 50,
                "weather_severity": 5,
                "driver_availability": 50,
                "distance_km": 10,
                "base_fee": 5.0
            }
        )
        assert response.status_code == 401
    
    def test_calculate_price_invalid_api_key(self):
        """Test that invalid API key fails"""
        response = requests.post(
            f"{API_URL}/v1/price/calculate",
            json={
                "demand_level": 50,
                "weather_severity": 5,
                "driver_availability": 50,
                "distance_km": 10,
                "base_fee": 5.0
            },
            headers={"X-API-Key": "fp_invalid_key_12345"}
        )
        assert response.status_code == 401


class TestBatchCalculation:
    """Test batch price calculation endpoint"""
    
    @pytest.fixture(scope="class")
    def api_key(self):
        """Generate API key for testing"""
        email = f"test_batch_{int(time.time())}@example.com"
        response = requests.post(f"{API_URL}/v1/keys/generate", json={
            "email": email,
            "tier": "free"
        })
        return response.json()['api_key']
    
    def test_batch_calculation_success(self, api_key):
        """Test successful batch calculation"""
        scenarios = [
            {
                "scenario_name": "Peak Hour",
                "demand_level": 85,
                "weather_severity": 3,
                "driver_availability": 30,
                "distance_km": 10,
                "base_fee": 5.0
            },
            {
                "scenario_name": "Late Night",
                "demand_level": 40,
                "weather_severity": 2,
                "driver_availability": 60,
                "distance_km": 12,
                "base_fee": 5.0
            },
            {
                "scenario_name": "Rainy Day",
                "demand_level": 70,
                "weather_severity": 8,
                "driver_availability": 40,
                "distance_km": 8,
                "base_fee": 5.0
            }
        ]
        
        response = requests.post(
            f"{API_URL}/v1/price/batch",
            json={"scenarios": scenarios},
            headers={"X-API-Key": api_key}
        )
        assert response.status_code == 200
        data = response.json()
        
        # Validate response structure
        assert 'results' in data
        assert 'total_scenarios' in data
        assert 'total_ms' in data
        
        # Validate results
        assert data['total_scenarios'] == 3
        assert len(data['results']) == 3
        
        # Validate each result
        for result in data['results']:
            assert 'scenario_name' in result
            assert 'modifier' in result
            assert 'final_fee' in result
            assert 'driver_bonus' in result
            assert 'explanation' in result


class TestAnalytics:
    """Test analytics endpoint"""
    
    def test_analytics_summary(self):
        """Test analytics summary endpoint (no auth required)"""
        response = requests.get(f"{API_URL}/v1/analytics/summary")
        assert response.status_code == 200
        data = response.json()
        
        # Validate response structure
        assert 'total_requests' in data
        assert 'modifier_avg' in data
        assert 'modifier_p95' in data
        assert 'modifier_min' in data
        assert 'modifier_max' in data
        assert 'rule_activation_counts' in data
        assert 'last_updated' in data
        
        # Validate data types
        assert isinstance(data['total_requests'], int)
        assert isinstance(data['modifier_avg'], (int, float))
        assert isinstance(data['rule_activation_counts'], dict)


class TestMetrics:
    """Test metrics endpoints"""
    
    def test_prometheus_metrics(self):
        """Test Prometheus metrics endpoint"""
        response = requests.get(f"{API_URL}/metrics/")
        assert response.status_code == 200
        data = response.text
        
        # Validate Prometheus format
        assert 'http_requests_total' in data
        assert 'http_errors_total' in data
        assert 'cache_hits_total' in data
    
    def test_metrics_health(self):
        """Test metrics health endpoint"""
        response = requests.get(f"{API_URL}/metrics/health")
        assert response.status_code == 200
        data = response.json()
        
        assert data['status'] == 'healthy'
        assert 'metrics' in data
        assert 'total_requests' in data['metrics']
        assert 'error_rate' in data['metrics']


class TestCaching:
    """Test caching behavior"""
    
    @pytest.fixture(scope="class")
    def api_key(self):
        """Generate API key for testing"""
        email = f"test_cache_{int(time.time())}@example.com"
        response = requests.post(f"{API_URL}/v1/keys/generate", json={
            "email": email,
            "tier": "free"
        })
        return response.json()['api_key']
    
    def test_cache_hit_on_duplicate_request(self, api_key):
        """Test that duplicate requests hit cache"""
        payload = {
            "demand_level": 60,
            "weather_severity": 6,
            "driver_availability": 45,
            "distance_km": 12,
            "base_fee": 5.0
        }
        
        # First request
        response1 = requests.post(
            f"{API_URL}/v1/price/calculate",
            json=payload,
            headers={"X-API-Key": api_key}
        )
        assert response1.status_code == 200
        data1 = response1.json()
        
        # Second identical request should be cached
        response2 = requests.post(
            f"{API_URL}/v1/price/calculate",
            json=payload,
            headers={"X-API-Key": api_key}
        )
        assert response2.status_code == 200
        data2 = response2.json()
        
        # Results should be identical
        assert data1['modifier'] == data2['modifier']
        assert data1['final_fee'] == data2['final_fee']
        
        # Second request should be cached
        assert data2['cached'] == True


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
