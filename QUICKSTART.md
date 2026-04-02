# FuzzyPrice Quick Start - 30 Minute Integration

## 🚀 Go from Zero to Live in Under 30 Minutes

This guide will help you integrate FuzzyPrice dynamic pricing into your food delivery app quickly.

---

## Step 1: Get API Key (2 minutes)

### Option A: Web Interface
1. Visit https://fuzzyprice.com/docs
2. Enter your email
3. Click "Generate Free API Key"
4. Copy your key (starts with `fp_`)

### Option B: curl Command
```bash
curl -X POST https://api.fuzzyprice.com/api/v1/keys/generate \
  -H "Content-Type: application/json" \
  -d '{"email": "your@email.com", "tier": "free"}'
```

**Save your API key securely!**

---

## Step 2: Install SDK (1 minute)

### Python
```bash
pip install fuzzyprice-sdk
```

### Node.js
```bash
npm install fuzzyprice-sdk
# or
yarn add fuzzyprice-sdk
```

---

## Step 3: Basic Integration (10 minutes)

### Python Example

```python
from fuzzyprice_sdk import FuzzyPriceClient
import os

# Initialize client
client = FuzzyPriceClient(api_key=os.environ['FUZZYPRICE_API_KEY'])

def calculate_delivery_price(order_data):
    """
    Calculate dynamic delivery price
    
    Args:
        order_data: dict with 'distance', 'demand_level', etc.
    """
    try:
        # Get current conditions from your system
        demand = get_current_demand_level()  # 0-100%
        weather = get_weather_severity()      # 0-10
        drivers = get_driver_availability()   # 0-100%
        distance = order_data['distance_km'] # kilometers
        
        # Calculate price
        result = client.calculate_price(
            demand_level=demand,
            weather_severity=weather,
            driver_availability=drivers,
            distance_km=distance,
            base_fee=5.0
        )
        
        return {
            'delivery_fee': result['final_fee'],
            'surge_multiplier': result['modifier'],
            'explanation': result['explanation'],
            'driver_bonus': result['driver_bonus']
        }
    
    except Exception as e:
        # Fallback to base fee on error
        return {
            'delivery_fee': 5.0,
            'surge_multiplier': 1.0,
            'explanation': 'Standard delivery fee',
            'driver_bonus': False
        }


# Helper functions (implement based on your system)
def get_current_demand_level():
    """Calculate demand: (active_orders / max_capacity) * 100"""
    active_orders = get_active_order_count()
    max_capacity = get_restaurant_capacity()
    return (active_orders / max_capacity) * 100

def get_weather_severity():
    """Get weather from API: 0=clear, 5=rain, 10=storm"""
    weather = fetch_weather_api()
    severity_map = {
        'clear': 0,
        'cloudy': 2,
        'light_rain': 4,
        'rain': 6,
        'heavy_rain': 8,
        'storm': 10
    }
    return severity_map.get(weather['condition'], 5)

def get_driver_availability():
    """Calculate: (online_drivers / total_drivers) * 100"""
    online = get_online_driver_count()
    total = get_total_driver_count()
    return (online / total) * 100 if total > 0 else 50
```

### JavaScript/Node.js Example

```javascript
const { FuzzyPriceClient } = require('fuzzyprice-sdk');

// Initialize client
const client = new FuzzyPriceClient({
  apiKey: process.env.FUZZYPRICE_API_KEY
});

async function calculateDeliveryPrice(orderData) {
  try {
    // Get current conditions from your system
    const demand = await getCurrentDemandLevel();  // 0-100%
    const weather = await getWeatherSeverity();    // 0-10
    const drivers = await getDriverAvailability(); // 0-100%
    const distance = orderData.distance_km;
    
    // Calculate price
    const result = await client.calculatePrice({
      demandLevel: demand,
      weatherSeverity: weather,
      driverAvailability: drivers,
      distanceKm: distance,
      baseFee: 5.0
    });
    
    return {
      deliveryFee: result.final_fee,
      surgeMultiplier: result.modifier,
      explanation: result.explanation,
      driverBonus: result.driver_bonus
    };
  } catch (error) {
    // Fallback to base fee on error
    return {
      deliveryFee: 5.0,
      surgeMultiplier: 1.0,
      explanation: 'Standard delivery fee',
      driverBonus: false
    };
  }
}

// Helper functions
async function getCurrentDemandLevel() {
  const activeOrders = await getActiveOrderCount();
  const maxCapacity = await getRestaurantCapacity();
  return (activeOrders / maxCapacity) * 100;
}

async function getWeatherSeverity() {
  const weather = await fetchWeatherAPI();
  const severityMap = {
    'clear': 0,
    'cloudy': 2,
    'light_rain': 4,
    'rain': 6,
    'heavy_rain': 8,
    'storm': 10
  };
  return severityMap[weather.condition] || 5;
}

async function getDriverAvailability() {
  const online = await getOnlineDriverCount();
  const total = await getTotalDriverCount();
  return total > 0 ? (online / total) * 100 : 50;
}
```

---

## Step 4: Display to Users (5 minutes)

### Show Transparent Pricing

```python
# In your order confirmation endpoint
@app.post("/api/orders/calculate")
async def calculate_order_price(order: Order):
    pricing = calculate_delivery_price(order)
    
    return {
        "subtotal": order.subtotal,
        "delivery_fee": pricing['delivery_fee'],
        "total": order.subtotal + pricing['delivery_fee'],
        "pricing_explanation": pricing['explanation'],
        "surge_active": pricing['surge_multiplier'] > 1.2
    }
```

### Frontend Display

```javascript
// React Component
function OrderSummary({ order, pricing }) {
  return (
    <div className="order-summary">
      <div className="line-item">
        <span>Subtotal</span>
        <span>${order.subtotal}</span>
      </div>
      <div className="line-item">
        <span>Delivery Fee</span>
        <span>
          ${pricing.deliveryFee}
          {pricing.surgeMultiplier > 1.0 && (
            <Badge>{pricing.surgeMultiplier}x</Badge>
          )}
        </span>
      </div>
      <div className="pricing-explanation">
        <InfoIcon /> {pricing.explanation}
      </div>
      <div className="total">
        <span>Total</span>
        <span>${order.subtotal + pricing.deliveryFee}</span>
      </div>
    </div>
  );
}
```

---

## Step 5: Test in Production (5 minutes)

### Test with Real Scenarios

```python
# Test different conditions
test_scenarios = [
    {"name": "Off-Peak", "demand": 30, "weather": 2, "drivers": 80, "distance": 5},
    {"name": "Peak Hour", "demand": 85, "weather": 3, "drivers": 40, "distance": 8},
    {"name": "Bad Weather", "demand": 60, "weather": 9, "drivers": 30, "distance": 12},
]

for scenario in test_scenarios:
    result = client.calculate_price(
        demand_level=scenario['demand'],
        weather_severity=scenario['weather'],
        driver_availability=scenario['drivers'],
        distance_km=scenario['distance']
    )
    print(f"{scenario['name']}: ${result['final_fee']} ({result['modifier']}x)")
    print(f"  → {result['explanation']}\n")
```

---

## Step 6: Monitor & Optimize (Ongoing)

### Track Key Metrics

```python
# Log pricing decisions for analytics
import logging

logger = logging.getLogger('fuzzyprice')

def log_pricing_decision(order_id, result):
    logger.info(
        f"Order {order_id}: "
        f"modifier={result['modifier']}, "
        f"fee=${result['final_fee']}, "
        f"driver_bonus={result['driver_bonus']}"
    )

# Track in your analytics platform
analytics.track('pricing_calculated', {
    'order_id': order.id,
    'modifier': result['modifier'],
    'delivery_fee': result['final_fee'],
    'explanation': result['explanation']
})
```

---

## Best Practices

### 1. Always Use Fallback
```python
try:
    pricing = client.calculate_price(...)
except Exception:
    pricing = {'final_fee': 5.0, 'modifier': 1.0}  # Safe default
```

### 2. Cache Results
```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def get_cached_price(demand, weather, drivers, distance):
    return client.calculate_price(
        demand_level=demand,
        weather_severity=weather,
        driver_availability=drivers,
        distance_km=distance
    )
```

### 3. Show Driver Bonus to Drivers
```python
if result['driver_bonus']:
    notify_driver(driver_id, "🎉 Bonus delivery! Accept to earn extra")
```

### 4. A/B Test Pricing
```python
# Gradually roll out to users
if user.id % 10 < 3:  # 30% of users
    use_fuzzy_pricing = True
else:
    use_fuzzy_pricing = False
```

---

## Common Issues & Solutions

### Issue: High Latency
**Solution:** Use batch endpoint for multiple calculations
```python
results = client.calculate_batch([
    {"demand_level": 60, "weather_severity": 5, ...},
    {"demand_level": 70, "weather_severity": 3, ...}
])
```

### Issue: Rate Limit Errors
**Solution:** Upgrade tier or implement request queuing
```python
from time import sleep

def calculate_with_retry(params, max_retries=3):
    for attempt in range(max_retries):
        try:
            return client.calculate_price(**params)
        except RateLimitError:
            if attempt < max_retries - 1:
                sleep(2 ** attempt)  # Exponential backoff
            else:
                raise
```

### Issue: Unexpected Prices
**Solution:** Use explanation endpoint for debugging
```python
explanation = client.get_explanation(request_id)
print(f"Fired rules: {explanation['rules_fired']}")
print(f"Membership values: {explanation['membership_values']}")
```

---

## Production Checklist

- [ ] API key stored in environment variables (not hardcoded)
- [ ] Fallback logic implemented for API failures
- [ ] Pricing explanations displayed to users
- [ ] Driver bonus notifications implemented
- [ ] Analytics tracking set up
- [ ] Rate limiting handled gracefully
- [ ] Caching implemented for common requests
- [ ] A/B testing framework ready
- [ ] Monitoring alerts configured
- [ ] Team trained on fuzzy pricing concepts

---

## Support

- **Documentation:** https://fuzzyprice.com/docs
- **API Status:** https://status.fuzzyprice.com
- **Support:** support@fuzzyprice.com
- **Community:** https://community.fuzzyprice.com

---

## What's Next?

1. **Customize Rules:** Contact us for enterprise tier to override default rules
2. **Batch Processing:** Use batch endpoint for analytics and forecasting
3. **Advanced Analytics:** Track modifier trends over time
4. **Multi-Region:** Deploy in multiple regions for lower latency

**Total Integration Time: ~25 minutes** ⏱️

Welcome to transparent, explainable dynamic pricing! 🎉
