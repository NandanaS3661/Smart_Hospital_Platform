import hmac
from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
from fastapi.responses import Response
from hospital_common.telemetry import REQUESTS, LATENCY, metrics_response
from app.security import DEMO_USERS, issue_token, verify_token

app = FastAPI(title="CityCare Identity Service", version="1.0.0")

@app.middleware("http")
async def collect_metrics(request, call_next):
    import time
    start = time.perf_counter()
    response = await call_next(request)
    route = getattr(request.scope.get("route"), "path", "unmatched")
    REQUESTS.labels("identity-service", request.method, route, str(response.status_code)).inc()
    LATENCY.labels("identity-service", route).observe(time.perf_counter() - start)
    return response

@app.get("/metrics")
def metrics():
    body, content_type = metrics_response()
    return Response(body, media_type=content_type)

class Login(BaseModel):
    username: str
    password: str

@app.get("/health")
def health():
    return {"status": "healthy", "service": "identity-service"}

@app.post("/api/auth/login")
def login(x: Login):
    user = DEMO_USERS.get(x.username)
    if not user or not hmac.compare_digest(user["password"], x.password):
        raise HTTPException(401, "Invalid username or password")
    return {"access_token": issue_token(x.username, user["role"]), "token_type": "bearer", "role": user["role"]}

@app.get("/api/auth/me")
def me(authorization: str | None = Header(default=None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Bearer token required")
    claims = verify_token(authorization[7:])
    return {"username": claims["sub"], "role": claims["role"]}

@app.get("/api/auth/roles")
def roles():
    return {"roles": sorted({u["role"] for u in DEMO_USERS.values()})}
