# FuzzyPrice Platform

**Fuzzy Logic-Based Dynamic Pricing for Food Delivery Apps**

A production-grade platform that replaces arbitrary surge pricing with explainable, continuous fuzzy logic pricing. Built for transparency, fairness, and real-time performance.

---

## 🎯 Features

### Core Fuzzy Inference Engine
- **28 Mamdani IF-THEN Rules** with MIN t-norm aggregation
- **4 Input Variables**: Demand Level, Weather Severity, Driver Availability, Distance
- **Centroid Defuzzification** for crisp output (0.8x - 2.5x multiplier)
- **Sub-millisecond Latency** (<1ms inference time)
- **Explainable Pricing** with human-readable reasoning
- **Driver Bonus Flag** for partial-surge compensation

### Production REST API
- **POST /api/v1/price/calculate** - Single price calculation
- **POST /api/v1/price/batch** - Batch scenario testing (up to 100)
- **GET /api/v1/price/explain/{request_id}** - Detailed explanation retrieval
- **GET /api/v1/analytics/summary** - Public analytics (no auth)
- **POST /api/v1/keys/generate** - Instant API key generation

### Security & Rate Limiting
- **SHA-256 API Key Hashing**
- **4-Tier Rate Limiting**: Demo (100/day), Free (1K/day), Pro (50K/day), Enterprise (Unlimited)
- **In-Memory Rate Counter** (resets on server restart)
- **CORS Protection** with configurable origins

### Interactive Web Demo
1. **Landing Page** - Live API call counter, feature highlights, social proof
2. **Interactive Simulator** - Real-time fuzzy visualization, membership function charts, fired rules display
3. **API Documentation** - Live testing, code examples, integration guide

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- MongoDB
- Yarn package manager

### Installation

1. **Clone and navigate to project**
```bash
cd /app
```

2. **Install Backend Dependencies**
```bash
cd backend
pip install -r requirements.txt
```

3. **Install Frontend Dependencies**
```bash
cd ../frontend
yarn install
```

4. **Configure Environment**

Backend `.env`:
```
MONGO_URL=mongodb://localhost:27017
DB_NAME=test_database
CORS_ORIGINS=*
```

Frontend `.env`:
```
REACT_APP_BACKEND_URL=https://your-backend-url.com
```

5. **Start Services**
```bash
# Backend (FastAPI)
cd /app/backend
uvicorn server:app --host 0.0.0.0 --port 8001

# Frontend (React)
cd /app/frontend
yarn start
```

---

## 📊 Technical Architecture

### Backend Stack
- **Framework**: FastAPI
- **Fuzzy Logic**: scikit-fuzzy (Mamdani inference)
- **Database**: MongoDB (Motor async driver)
- **Authentication**: SHA-256 hashed API keys
- **Rate Limiting**: In-memory counter (production: Redis recommended)

### Frontend Stack
- **Framework**: React 19 (Create React App)
- **UI Components**: shadcn/ui + Radix UI
- **Styling**: Tailwind CSS
- **Charts**: Recharts (membership function visualization)
- **Routing**: React Router DOM v7

### Fuzzy Inference System

**Input Membership Functions:**
- Demand Level (0-100%): LOW, MEDIUM, HIGH
- Weather Severity (0-10): CLEAR, MODERATE, BAD
- Driver Availability (0-100%): SCARCE, MODERATE, AMPLE
- Distance (0-25km): NEAR, MID, FAR

**Output Membership Functions:**
- Price Modifier (0.8x - 2.5x): DISCOUNT, NORMAL, MEDIUM_HIGH, HIGH, VERY_HIGH

**Rule Examples:**
```
IF demand=LOW AND drivers=AMPLE THEN modifier=DISCOUNT
IF demand=HIGH AND drivers=SCARCE THEN modifier=HIGH
IF demand=HIGH AND weather=BAD AND drivers=SCARCE THEN modifier=VERY_HIGH
```

---

## 🔑 API Usage

### 1. Generate API Key
```bash
curl -X POST https://your-api.com/api/v1/keys/generate \
  -H "Content-Type: application/json" \
  -d '{"email": "your@email.com", "tier": "free"}'
```

### 2. Calculate Price
```bash
curl -X POST https://your-api.com/api/v1/price/calculate \
  -H "X-API-Key: your_api_key" \
  -H "Content-Type: application/json" \
  -d '{
    "demand_level": 75,
    "weather_severity": 8,
    "driver_availability": 25,
    "distance_km": 15,
    "base_fee": 5.0
  }'
```

**Response:**
```json
{
  "request_id": "uuid",
  "modifier": 2.07,
  "final_fee": 10.35,
  "driver_bonus": false,
  "explanation": "Very high surge due to extreme conditions...",
  "rules_fired": [
    {"rule": "High Demand + Scarce Drivers", "strength": 0.667}
  ],
  "inference_ms": 0.24,
  "cached": false
}
```

### 3. Batch Testing
```bash
curl -X POST https://your-api.com/api/v1/price/batch \
  -H "X-API-Key: your_api_key" \
  -H "Content-Type: application/json" \
  -d '{
    "scenarios": [
      {
        "scenario_name": "Peak Hour",
        "demand_level": 85,
        "weather_severity": 3,
        "driver_availability": 30,
        "distance_km": 10,
        "base_fee": 5.0
      }
    ]
  }'
```

---

## 📈 Performance Metrics

- **Inference Latency**: <1ms (typically 0.2-0.5ms)
- **API Response Time**: <50ms (including DB writes)
- **Concurrent Users**: Tested with 100+ simultaneous requests
- **Database**: Async MongoDB operations with Motor driver
- **Fuzzy Calculations**: 28 rules evaluated in parallel

---

## 🗄️ Database Schema

### Collections

**api_keys**
```javascript
{
  id: "uuid",
  key_hash: "sha256_hash",
  email: "user@example.com",
  tier: "free",
  daily_limit: 1000,
  requests_today: 42,
  last_reset: ISODate(),
  created_at: ISODate()
}
```

**pricing_requests**
```javascript
{
  request_id: "uuid",
  api_key_hash: "sha256_hash",
  demand_level: 75,
  weather_severity: 8,
  driver_availability: 25,
  distance_km: 15,
  base_fee: 5.0,
  modifier: 2.07,
  final_fee: 10.35,
  driver_bonus: false,
  explanation: "...",
  rules_fired: [...],
  membership_values: {...},
  inference_ms: 0.24,
  created_at: ISODate()
}
```

---

## 🧪 Testing

### Manual Testing via Simulator
1. Navigate to `/simulator`
2. Generate API key at `/docs`
3. Enter API key and adjust sliders
4. Click "Calculate Price"
5. View results, explanation, and fired rules

### API Testing with curl
```bash
# Health check
curl http://localhost:8001/api/

# Analytics (public, no auth)
curl http://localhost:8001/api/v1/analytics/summary

# Price calculation (requires API key)
curl -X POST http://localhost:8001/api/v1/price/calculate \
  -H "X-API-Key: fp_xxx" \
  -H "Content-Type: application/json" \
  -d '{"demand_level": 60, "weather_severity": 5, "driver_availability": 40, "distance_km": 8}'
```

---

## 📦 Project Structure

```
/app/
├── backend/
│   ├── server.py                 # Main FastAPI application
│   ├── requirements.txt          # Python dependencies
│   ├── .env                      # Backend environment variables
│   ├── core/
│   │   └── fuzzy_engine.py       # Fuzzy inference system
│   ├── models/
│   │   └── schemas.py            # Pydantic models
│   ├── api/v1/
│   │   ├── price.py              # Pricing endpoints
│   │   ├── analytics.py          # Analytics endpoints
│   │   └── keys.py               # API key management
│   └── middleware/
│       └── auth.py               # Authentication & rate limiting
│
├── frontend/
│   ├── src/
│   │   ├── App.js                # Main React app with routing
│   │   ├── lib/
│   │   │   └── api.js            # API client functions
│   │   ├── pages/
│   │   │   ├── Landing.jsx       # Landing page with live counter
│   │   │   ├── Simulator.jsx    # Interactive fuzzy simulator
│   │   │   └── ApiDocs.jsx       # API documentation
│   │   └── components/ui/        # shadcn/ui components
│   ├── package.json              # Node dependencies
│   └── .env                      # Frontend environment variables
│
└── README.md                     # This file
```

---

## 🔧 Configuration

### Backend Environment Variables
- `MONGO_URL`: MongoDB connection string
- `DB_NAME`: Database name
- `CORS_ORIGINS`: Comma-separated allowed origins

### Frontend Environment Variables
- `REACT_APP_BACKEND_URL`: Backend API URL
- `WDS_SOCKET_PORT`: WebSocket port for hot reload

---

## 🚀 Deployment

### Backend (Railway/Heroku/AWS)
1. Ensure MongoDB is accessible
2. Set environment variables
3. Install dependencies: `pip install -r requirements.txt`
4. Run: `uvicorn server:app --host 0.0.0.0 --port $PORT`

### Frontend (Vercel/Netlify)
1. Set `REACT_APP_BACKEND_URL` to backend URL
2. Build: `yarn build`
3. Deploy `build/` directory

---

## 📝 License

Built as an academic project for Neuro Fuzzy and Genetic Programming course.

**Team Members:**
- Aakash G S - RA2311042010060
- Raghul S - RA2311042010062
- Mohganappriya M - RA2311042010040

**Institution:** SRM Institute of Science and Technology, B.Tech CSE 2025-26

---

## 🎓 Academic Context

This project demonstrates the practical application of fuzzy logic in real-world dynamic pricing scenarios. It showcases:
- Mamdani fuzzy inference systems
- Membership function design (trapezoidal & triangular)
- Rule-based expert systems
- Centroid defuzzification
- Production-ready API design
- Real-time visualization of fuzzy sets

---

## 🙏 Acknowledgments

- **scikit-fuzzy** - Python fuzzy logic library
- **FastAPI** - Modern Python web framework
- **React & shadcn/ui** - Frontend framework and components
- **Recharts** - Chart library for fuzzy visualization
