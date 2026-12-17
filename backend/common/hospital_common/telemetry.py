from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
REQUESTS=Counter("hospital_service_requests_total","HTTP requests",["service","method","path","status"])
LATENCY=Histogram("hospital_service_request_duration_seconds","HTTP request duration",["service","path"])
def metrics_response(): return generate_latest(), CONTENT_TYPE_LATEST
