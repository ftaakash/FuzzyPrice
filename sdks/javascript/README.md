# FuzzyPrice JavaScript SDK

Official JavaScript/Node.js client library for the FuzzyPrice dynamic pricing API.

## Installation

```bash
npm install fuzzyprice-sdk
# or
yarn add fuzzyprice-sdk
```

## Quick Start

```javascript
const { FuzzyPriceClient } = require('fuzzyprice-sdk');

// Initialize client
const client = new FuzzyPriceClient({
  apiKey: 'your_api_key_here'
});

// Calculate single price
const result = await client.calculatePrice({
  demandLevel: 75,
  weatherSeverity: 8,
  driverAvailability: 25,
  distanceKm: 15,
  baseFee: 5.0
});

console.log(`Price: $${result.final_fee}`);
console.log(`Modifier: ${result.modifier}x`);
console.log(`Explanation: ${result.explanation}`);
console.log(`Driver bonus: ${result.driver_bonus}`);
```

## Batch Calculation

```javascript
const scenarios = [
  {
    scenario_name: 'Peak Hour',
    demand_level: 85,
    weather_severity: 3,
    driver_availability: 30,
    distance_km: 10,
    base_fee: 5.0
  },
  {
    scenario_name: 'Late Night',
    demand_level: 40,
    weather_severity: 2,
    driver_availability: 60,
    distance_km: 12,
    base_fee: 5.0
  }
];

const results = await client.calculateBatch(scenarios);
results.results.forEach(result => {
  console.log(`${result.scenario_name}: $${result.final_fee} (${result.modifier}x)`);
});
```

## Error Handling

```javascript
const { FuzzyPriceClient, AuthenticationError, RateLimitError } = require('fuzzyprice-sdk');

try {
  const result = await client.calculatePrice({...});
} catch (error) {
  if (error instanceof AuthenticationError) {
    console.error('Invalid API key');
  } else if (error instanceof RateLimitError) {
    console.error('Rate limit exceeded');
  } else {
    console.error(`Error: ${error.message}`);
  }
}
```

## React/React Native Usage

```javascript
import { FuzzyPriceClient } from 'fuzzyprice-sdk';

const client = new FuzzyPriceClient({ apiKey: process.env.REACT_APP_FUZZYPRICE_KEY });

function PriceCalculator() {
  const [price, setPrice] = useState(null);

  const calculatePrice = async () => {
    const result = await client.calculatePrice({
      demandLevel: 60,
      weatherSeverity: 5,
      driverAvailability: 40,
      distanceKm: 8
    });
    setPrice(result);
  };

  return (
    <div>
      <button onClick={calculatePrice}>Calculate</button>
      {price && <p>Price: ${price.final_fee}</p>}
    </div>
  );
}
```

## Configuration

```javascript
const client = new FuzzyPriceClient({
  apiKey: 'your_key',
  baseUrl: 'https://api.fuzzyprice.com',  // Custom API URL
  timeout: 10000,  // Request timeout in milliseconds
  maxRetries: 3  // Maximum retry attempts
});
```

## License

MIT
