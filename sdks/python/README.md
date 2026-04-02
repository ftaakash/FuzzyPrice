# FuzzyPrice Python SDK

Official Python client library for the FuzzyPrice dynamic pricing API.

## Installation

```bash
pip install fuzzyprice-sdk
```

## Quick Start

```python
from fuzzyprice_sdk import FuzzyPriceClient

# Initialize client
client = FuzzyPriceClient(api_key="your_api_key_here")

# Calculate single price
result = client.calculate_price(
    demand_level=75,
    weather_severity=8,
    driver_availability=25,
    distance_km=15,
    base_fee=5.0
)

print(f"Price: ${result['final_fee']}")
print(f"Modifier: {result['modifier']}x")
print(f"Explanation: {result['explanation']}")
print(f"Driver bonus: {result['driver_bonus']}")
```

## Batch Calculation

```python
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
    }
]

results = client.calculate_batch(scenarios)
for result in results['results']:
    print(f"{result['scenario_name']}: ${result['final_fee']} ({result['modifier']}x)")
```

## Error Handling

```python
from fuzzyprice_sdk import FuzzyPriceClient, AuthenticationError, RateLimitError

try:
    result = client.calculate_price(...)
except AuthenticationError:
    print("Invalid API key")
except RateLimitError:
    print("Rate limit exceeded")
except Exception as e:
    print(f"Error: {e}")
```

## Configuration

```python
client = FuzzyPriceClient(
    api_key="your_key",
    base_url="https://api.fuzzyprice.com",  # Custom API URL
    timeout=10,  # Request timeout in seconds
    max_retries=3  # Maximum retry attempts
)
```

## License

MIT
