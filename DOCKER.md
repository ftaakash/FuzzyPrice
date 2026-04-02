# Docker Deployment Guide

## Quick Start with Docker Compose

### Prerequisites
- Docker 20.10+
- Docker Compose 2.0+

### Build and Run

```bash
# Build all services
docker-compose build

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down
```

### Access the Application

- Frontend: http://localhost:3000
- Backend API: http://localhost:8001
- MongoDB: mongodb://localhost:27017

## Individual Container Builds

### Backend

```bash
# Build
docker build -f Dockerfile.backend -t fuzzyprice-backend .

# Run
docker run -p 8001:8001 \
  -e MONGO_URL=mongodb://host.docker.internal:27017 \
  -e DB_NAME=fuzzyprice \
  fuzzyprice-backend
```

### Frontend

```bash
# Build
docker build -f Dockerfile.frontend -t fuzzyprice-frontend .

# Run
docker run -p 3000:80 fuzzyprice-frontend
```

## Production Deployment

### Environment Variables

Create a `.env` file:

```env
# Backend
MONGO_URL=mongodb://mongodb:27017
DB_NAME=fuzzyprice_prod
CORS_ORIGINS=https://yourdomain.com

# Frontend
REACT_APP_BACKEND_URL=https://api.yourdomain.com
```

### Using Docker Compose with .env

```bash
docker-compose --env-file .env up -d
```

### Health Checks

```bash
# Check backend health
curl http://localhost:8001/api/

# Check frontend
curl http://localhost:3000

# Check MongoDB
docker exec fuzzyprice-mongodb mongosh --eval "db.adminCommand('ping')"
```

## Scaling

```bash
# Scale backend to 3 instances
docker-compose up -d --scale backend=3
```

## Backup MongoDB

```bash
# Backup
docker exec fuzzyprice-mongodb mongodump --out /data/backup

# Restore
docker exec fuzzyprice-mongodb mongorestore /data/backup
```

## Troubleshooting

### View container logs
```bash
docker-compose logs backend
docker-compose logs frontend
docker-compose logs mongodb
```

### Restart a service
```bash
docker-compose restart backend
```

### Rebuild after code changes
```bash
docker-compose build --no-cache
docker-compose up -d
```
