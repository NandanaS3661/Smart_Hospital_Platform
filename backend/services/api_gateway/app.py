
import os
import time

import httpx
from fastapi import FastAPI, Request, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware

from hospital_common.telemetry import (
    REQUESTS,
    LATENCY,
    metrics_response,
)


app = FastAPI(
    title="CityCare API Gateway",
    version="1.0.0",
    description="API Gateway for the Smart Hospital Platform",
)


# ---------------------------------------------------------
# CORS CONFIGURATION
# ---------------------------------------------------------

cors_origins = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173,http://localhost:5174"
)

allowed_origins = [
    origin.strip()
    for origin in cors_origins.split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------
# SERVICE ROUTING
# ---------------------------------------------------------

ROUTES = {
    "patients": "patient-service:8000",
    "doctors": "doctor-service:8000",
    "appointments": "appointment-service:8000",
    "emr": "emr-service:8000",
    "labs": "lab-service:8000",
    "pharmacy": "pharmacy-service:8000",
    "billing": "billing-service:8000",
    "beds": "bed-ward-service:8000",
    "notifications": "notification-service:8000",
}


# ---------------------------------------------------------
# REQUEST METRICS
# ---------------------------------------------------------

@app.middleware("http")
async def collect_metrics(request: Request, call_next):

    start_time = time.perf_counter()

    try:
        response = await call_next(request)

    except Exception:
        route = getattr(
            request.scope.get("route"),
            "path",
            "unmatched",
        )

        REQUESTS.labels(
            "api-gateway",
            request.method,
            route,
            "500",
        ).inc()

        LATENCY.labels(
            "api-gateway",
            route,
        ).observe(time.perf_counter() - start_time)

        raise

    route = getattr(
        request.scope.get("route"),
        "path",
        "unmatched",
    )

    REQUESTS.labels(
        "api-gateway",
        request.method,
        route,
        str(response.status_code),
    ).inc()

    LATENCY.labels(
        "api-gateway",
        route,
    ).observe(time.perf_counter() - start_time)

    return response


# ---------------------------------------------------------
# PROMETHEUS METRICS
# ---------------------------------------------------------

@app.get("/metrics", include_in_schema=False)
def metrics():

    body, content_type = metrics_response()

    return Response(
        content=body,
        media_type=content_type,
    )


# ---------------------------------------------------------
# HEALTH CHECK
# ---------------------------------------------------------

@app.get("/health")
def health():

    return {
        "status": "healthy",
        "service": "api-gateway",
        "routes": list(ROUTES.keys()),
    }


# ---------------------------------------------------------
# AVAILABLE ROUTES
# ---------------------------------------------------------

@app.get("/api/routes")
def routes():

    return {
        "routes": ROUTES,
        "core_api": "backend:8000",
    }


# ---------------------------------------------------------
# COMMON SERVICE REQUEST FORWARDER
# ---------------------------------------------------------

async def forward(
    request: Request,
    url: str,
):

    headers = {
        key: value
        for key, value in request.headers.items()
        if key.lower() in (
            "content-type",
            "authorization",
            "accept",
        )
    }

    try:

        async with httpx.AsyncClient(
            timeout=httpx.Timeout(15.0)
        ) as client:

            upstream = await client.request(
                method=request.method,
                url=url,
                params=request.query_params,
                content=await request.body(),
                headers=headers,
            )

        return Response(
            content=upstream.content,
            status_code=upstream.status_code,
            headers={
                key: value
                for key, value in upstream.headers.items()
                if key.lower() in (
                    "content-type",
                    "cache-control",
                )
            },
        )

    except httpx.TimeoutException:

        raise HTTPException(
            status_code=504,
            detail="Downstream service request timed out",
        )

    except httpx.RequestError:

        raise HTTPException(
            status_code=502,
            detail="Unable to connect to downstream service",
        )


# ---------------------------------------------------------
# CORE API ROUTES
# ---------------------------------------------------------

@app.api_route(
    "/api/{path:path}",
    methods=[
        "GET",
        "POST",
        "PATCH",
        "PUT",
        "DELETE",
    ],
    include_in_schema=False,
)
async def core_api(
    path: str,
    request: Request,
):

    if path.startswith("auth/"):
        upstream = "identity-service:8000"
    else:
        upstream = "backend:8000"

    return await forward(
        request,
        f"http://{upstream}/api/{path}",
    )


# ---------------------------------------------------------
# BUSINESS MICROSERVICE ROUTES
# ---------------------------------------------------------

@app.api_route(
    "/svc/{service}/{path:path}",
    methods=[
        "GET",
        "POST",
        "PATCH",
        "PUT",
        "DELETE",
    ],
    include_in_schema=False,
)
async def service_api(
    service: str,
    path: str,
    request: Request,
):

    host = ROUTES.get(service)

    if not host:

        raise HTTPException(
            status_code=404,
            detail=f"Unknown service: {service}",
        )

    return await forward(
        request,
        f"http://{host}/api/v1/{path}",
    )
