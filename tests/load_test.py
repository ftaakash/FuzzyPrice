"""
Locust load testing for FuzzyPrice API

Target:
- 100 concurrent users
- 500 req/second sustained for 5 minutes
- P99 < 50ms
- Zero 500 errors
"""

from locust import HttpUser, task, between, events
import random
import time
import json

# Test API key (generate before running test)
API_KEY = "fp_test_key_replace_with_real_key"

# Track metrics
latencies_p99 = []
error_count = 0
total_requests = 0


class FuzzyPriceUser(HttpUser):
    """Simulate a user making pricing requests"""
    
    # Wait time between requests (0.01-0.02s = 50-100 req/sec per user)
    wait_time = between(0.01, 0.02)
    
    def on_start(self):
        """Called when a user starts"""
        self.headers = {
            'X-API-Key': API_KEY,
            'Content-Type': 'application/json'
        }
    
    @task(10)  # Weight: 10 (most common)
    def calculate_price(self):
        """Test single price calculation endpoint"""
        payload = {
            'demand_level': random.uniform(20, 90),
            'weather_severity': random.uniform(0, 10),
            'driver_availability': random.uniform(20, 90),
            'distance_km': random.uniform(1, 25),
            'base_fee': 5.0
        }
        
        with self.client.post(
            '/api/v1/price/calculate',
            json=payload,
            headers=self.headers,
            catch_response=True
        ) as response:
            if response.status_code == 200:
                data = response.json()
                # Verify response structure
                if 'modifier' in data and 'final_fee' in data:
                    response.success()
                else:
                    response.failure("Invalid response structure")
            else:
                response.failure(f"Got status code {response.status_code}")
    
    @task(3)  # Weight: 3
    def calculate_batch(self):
        """Test batch calculation endpoint"""
        scenarios = [
            {
                'scenario_name': f'Scenario {i}',
                'demand_level': random.uniform(20, 90),
                'weather_severity': random.uniform(0, 10),
                'driver_availability': random.uniform(20, 90),
                'distance_km': random.uniform(1, 25),
                'base_fee': 5.0
            }
            for i in range(random.randint(3, 10))
        ]
        
        with self.client.post(
            '/api/v1/price/batch',
            json={'scenarios': scenarios},
            headers=self.headers,
            catch_response=True
        ) as response:
            if response.status_code == 200:
                data = response.json()
                if 'results' in data and len(data['results']) == len(scenarios):
                    response.success()
                else:
                    response.failure("Invalid batch response")
            else:
                response.failure(f"Got status code {response.status_code}")
    
    @task(1)  # Weight: 1
    def get_analytics(self):
        """Test analytics endpoint (no auth required)"""
        with self.client.get(
            '/api/v1/analytics/summary',
            catch_response=True
        ) as response:
            if response.status_code == 200:
                data = response.json()
                if 'total_requests' in data:
                    response.success()
                else:
                    response.failure("Invalid analytics response")
            else:
                response.failure(f"Got status code {response.status_code}")


@events.request.add_listener
def on_request(request_type, name, response_time, response_length, exception, **kwargs):
    """Track request metrics"""
    global latencies_p99, error_count, total_requests
    
    total_requests += 1
    latencies_p99.append(response_time)
    
    # Keep only last 10000 for memory
    if len(latencies_p99) > 10000:
        latencies_p99 = latencies_p99[-10000:]
    
    if exception:
        error_count += 1


@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    """Report final metrics"""
    if latencies_p99:
        sorted_latencies = sorted(latencies_p99)
        p99_index = int(len(sorted_latencies) * 0.99)
        p99 = sorted_latencies[p99_index]
        p95_index = int(len(sorted_latencies) * 0.95)
        p95 = sorted_latencies[p95_index]
        p50_index = int(len(sorted_latencies) * 0.50)
        p50 = sorted_latencies[p50_index]
        
        print("\n" + "="*60)
        print("LOAD TEST RESULTS")
        print("="*60)
        print(f"Total Requests: {total_requests}")
        print(f"Total Errors: {error_count}")
        print(f"Error Rate: {(error_count/total_requests*100):.2f}%")
        print(f"\nLatency Percentiles:")
        print(f"  P50: {p50:.2f}ms")
        print(f"  P95: {p95:.2f}ms")
        print(f"  P99: {p99:.2f}ms")
        print(f"\nTarget Validation:")
        print(f"  P99 < 50ms: {'✅ PASS' if p99 < 50 else '❌ FAIL'}")
        print(f"  Zero 500 errors: {'✅ PASS' if error_count == 0 else '❌ FAIL'}")
        print("="*60)
