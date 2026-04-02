"""
Metrics endpoint for Grafana/Prometheus scraping
"""

from fastapi import APIRouter
from core.monitoring import metrics
from core.cache import price_cache, analytics_cache

router = APIRouter(prefix="/metrics", tags=["Metrics"])


@router.get("/")
async def get_metrics():
    """
    Get current metrics for Grafana/Prometheus
    
    Returns metrics in Prometheus format
    """
    app_metrics = metrics.get_metrics()
    cache_stats = price_cache.get_stats()
    
    # Prometheus text format
    output = []
    
    # Request metrics
    output.append(f"# HELP http_requests_total Total HTTP requests")
    output.append(f"# TYPE http_requests_total counter")
    output.append(f"http_requests_total {app_metrics['total_requests']}")
    
    # Error metrics
    output.append(f"# HELP http_errors_total Total HTTP errors")
    output.append(f"# TYPE http_errors_total counter")
    output.append(f"http_errors_total {app_metrics['total_errors']}")
    
    # Error rate
    output.append(f"# HELP http_error_rate_percent HTTP error rate percentage")
    output.append(f"# TYPE http_error_rate_percent gauge")
    output.append(f"http_error_rate_percent {app_metrics['error_rate']}")
    
    # Latency percentiles
    output.append(f"# HELP http_request_duration_p50_ms Request duration P50 in milliseconds")
    output.append(f"# TYPE http_request_duration_p50_ms gauge")
    output.append(f"http_request_duration_p50_ms {app_metrics['latency_p50']}")
    
    output.append(f"# HELP http_request_duration_p95_ms Request duration P95 in milliseconds")
    output.append(f"# TYPE http_request_duration_p95_ms gauge")
    output.append(f"http_request_duration_p95_ms {app_metrics['latency_p95']}")
    
    output.append(f"# HELP http_request_duration_p99_ms Request duration P99 in milliseconds")
    output.append(f"# TYPE http_request_duration_p99_ms gauge")
    output.append(f"http_request_duration_p99_ms {app_metrics['latency_p99']}")
    
    # Cache metrics
    output.append(f"# HELP cache_hits_total Total cache hits")
    output.append(f"# TYPE cache_hits_total counter")
    output.append(f"cache_hits_total {cache_stats['hits']}")
    
    output.append(f"# HELP cache_misses_total Total cache misses")
    output.append(f"# TYPE cache_misses_total counter")
    output.append(f"cache_misses_total {cache_stats['misses']}")
    
    output.append(f"# HELP cache_hit_rate_percent Cache hit rate percentage")
    output.append(f"# TYPE cache_hit_rate_percent gauge")
    output.append(f"cache_hit_rate_percent {cache_stats['hit_rate']}")
    
    output.append(f"# HELP cache_entries_total Total cache entries")
    output.append(f"# TYPE cache_entries_total gauge")
    output.append(f"cache_entries_total {cache_stats['total_entries']}")
    
    return "\\n".join(output)


@router.get("/health")
async def health_check():
    """
    Health check endpoint for monitoring
    """
    app_metrics = metrics.get_metrics()
    
    return {
        "status": "healthy",
        "uptime": "ok",
        "metrics": {
            "total_requests": app_metrics['total_requests'],
            "error_rate": app_metrics['error_rate'],
            "latency_p99": app_metrics['latency_p99']
        }
    }
