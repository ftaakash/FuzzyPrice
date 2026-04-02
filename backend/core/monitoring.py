"""
Monitoring and observability setup with Sentry
"""

import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.asyncio import AsyncioIntegration
import os
import time
from typing import Callable
from fastapi import Request, Response
import logging

logger = logging.getLogger(__name__)

# Metrics storage for Grafana
class MetricsCollector:
    """Collect metrics for Grafana dashboards"""
    
    def __init__(self):
        self.request_count = 0
        self.error_count = 0
        self.latencies = []
        self.endpoint_metrics = {}
    
    def record_request(self, endpoint: str, latency_ms: float, status_code: int):
        """Record a request metric"""
        self.request_count += 1
        self.latencies.append(latency_ms)
        
        # Keep only last 10000 latencies for memory efficiency
        if len(self.latencies) > 10000:
            self.latencies = self.latencies[-10000:]
        
        if status_code >= 500:
            self.error_count += 1
        
        # Track per-endpoint metrics
        if endpoint not in self.endpoint_metrics:
            self.endpoint_metrics[endpoint] = {
                'count': 0,
                'errors': 0,
                'latencies': []
            }
        
        self.endpoint_metrics[endpoint]['count'] += 1
        self.endpoint_metrics[endpoint]['latencies'].append(latency_ms)
        
        if status_code >= 500:
            self.endpoint_metrics[endpoint]['errors'] += 1
    
    def get_percentile(self, percentile: int) -> float:
        """Calculate latency percentile"""
        if not self.latencies:
            return 0.0
        
        sorted_latencies = sorted(self.latencies)
        index = int(len(sorted_latencies) * percentile / 100)
        return sorted_latencies[min(index, len(sorted_latencies) - 1)]
    
    def get_metrics(self) -> dict:
        """Get current metrics for Grafana"""
        return {
            'total_requests': self.request_count,
            'total_errors': self.error_count,
            'error_rate': (self.error_count / self.request_count * 100) if self.request_count > 0 else 0,
            'latency_p50': round(self.get_percentile(50), 2),
            'latency_p95': round(self.get_percentile(95), 2),
            'latency_p99': round(self.get_percentile(99), 2),
            'endpoint_metrics': self.endpoint_metrics
        }

# Global metrics collector
metrics = MetricsCollector()


def init_sentry():
    """Initialize Sentry for error tracking"""
    sentry_dsn = os.environ.get('SENTRY_DSN')
    
    if sentry_dsn:
        sentry_sdk.init(
            dsn=sentry_dsn,
            integrations=[
                FastApiIntegration(),
                AsyncioIntegration(),
            ],
            traces_sample_rate=1.0,
            profiles_sample_rate=1.0,
            environment=os.environ.get('ENVIRONMENT', 'production'),
            release=os.environ.get('RELEASE_VERSION', 'v1.0.0')
        )
        logger.info("Sentry initialized successfully")
    else:
        logger.warning("SENTRY_DSN not set, error tracking disabled")


async def metrics_middleware(request: Request, call_next: Callable) -> Response:
    """Middleware to collect metrics for all requests"""
    start_time = time.time()
    
    try:
        response = await call_next(request)
        latency_ms = (time.time() - start_time) * 1000
        
        # Record metrics
        metrics.record_request(
            endpoint=request.url.path,
            latency_ms=latency_ms,
            status_code=response.status_code
        )
        
        # Add latency header
        response.headers['X-Response-Time'] = f"{latency_ms:.2f}ms"
        
        return response
    
    except Exception as e:
        latency_ms = (time.time() - start_time) * 1000
        metrics.record_request(
            endpoint=request.url.path,
            latency_ms=latency_ms,
            status_code=500
        )
        raise
