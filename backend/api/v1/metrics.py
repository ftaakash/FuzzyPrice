"""
Metrics endpoint for Grafana/Prometheus scraping
"""

from fastapi import APIRouter
from core.monitoring import metrics
from core.cache import price_cache, analytics_cache

router = APIRouter(prefix="/metrics", tags=["Metrics"])


def _format_prometheus_metric(name: str, help_text: str, metric_type: str, value: float) -> list:
    """Helper to format a single Prometheus metric"""
    return [
        f"# HELP {name} {help_text}",
        f"# TYPE {name} {metric_type}",
        f"{name} {value}"
    ]


@router.get("/")
async def get_metrics():
    """
    Get current metrics for Grafana/Prometheus
    
    Returns metrics in Prometheus format
    """
    app_metrics = metrics.get_metrics()
    cache_stats = price_cache.get_stats()
    
    # Build Prometheus text format
    output = []
    
    # Request metrics
    output.extend(_format_prometheus_metric(
        "http_requests_total",
        "Total HTTP requests",
        "counter",
        app_metrics['total_requests']
    ))
    
    # Error metrics
    output.extend(_format_prometheus_metric(
        "http_errors_total",
        "Total HTTP errors",
        "counter",
        app_metrics['total_errors']
    ))
    
    output.extend(_format_prometheus_metric(
        "http_error_rate_percent",
        "HTTP error rate percentage",
        "gauge",
        app_metrics['error_rate']
    ))
    
    # Latency percentiles
    output.extend(_format_prometheus_metric(
        "http_request_duration_p50_ms",
        "Request duration P50 in milliseconds",
        "gauge",
        app_metrics['latency_p50']
    ))
    
    output.extend(_format_prometheus_metric(
        "http_request_duration_p95_ms",
        "Request duration P95 in milliseconds",
        "gauge",
        app_metrics['latency_p95']
    ))
    
    output.extend(_format_prometheus_metric(
        "http_request_duration_p99_ms",
        "Request duration P99 in milliseconds",
        "gauge",
        app_metrics['latency_p99']
    ))
    
    # Cache metrics
    output.extend(_format_prometheus_metric(
        "cache_hits_total",
        "Total cache hits",
        "counter",
        cache_stats['hits']
    ))
    
    output.extend(_format_prometheus_metric(
        "cache_misses_total",
        "Total cache misses",
        "counter",
        cache_stats['misses']
    ))
    
    output.extend(_format_prometheus_metric(
        "cache_hit_rate_percent",
        "Cache hit rate percentage",
        "gauge",
        cache_stats['hit_rate']
    ))
    
    output.extend(_format_prometheus_metric(
        "cache_entries_total",
        "Total cache entries",
        "gauge",
        cache_stats['total_entries']
    ))
    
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
