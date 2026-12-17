"""Local training authentication. Replace the signing secret and use managed identity in Azure."""
import os, time, hmac, hashlib, base64, json, secrets
from fastapi import Header, HTTPException

SECRET = os.getenv("JWT_SECRET", "LOCAL-ONLY-CHANGE-ME-before-deployment").encode()
TOKEN_TTL = int(os.getenv("TOKEN_TTL_SECONDS", "3600"))
DEMO_USERS = {
    "admin": {"password": "Admin@123", "role": "Admin"},
    "doctor": {"password": "Doctor@123", "role": "Doctor"},
    "nurse": {"password": "Nurse@123", "role": "Nurse"},
    "patient": {"password": "Patient@123", "role": "Patient"},
    "pharmacist": {"password": "Pharmacist@123", "role": "Pharmacist"},
    "billing": {"password": "Billing@123", "role": "Billing"},
    "receptionist": {"password": "Receptionist@123", "role": "Receptionist"},
    "lab": {"password": "Lab@123", "role": "Lab"},
}

def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()

def issue_token(username: str, role: str) -> str:
    now = int(time.time())
    header = _b64(json.dumps({"alg":"HS256","typ":"JWT"}, separators=(",",":")).encode())
    payload = _b64(json.dumps({"sub":username,"role":role,"iat":now,"exp":now+TOKEN_TTL}, separators=(",",":")).encode())
    body = f"{header}.{payload}"
    signature = _b64(hmac.new(SECRET, body.encode(), hashlib.sha256).digest())
    return f"{body}.{signature}"

def verify_token(token: str) -> dict:
    try:
        header, payload, signature = token.split(".")
        body = f"{header}.{payload}"
        expected = _b64(hmac.new(SECRET, body.encode(), hashlib.sha256).digest())
        if not hmac.compare_digest(signature, expected):
            raise ValueError("signature")
        claims = json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))
        if int(claims["exp"]) < int(time.time()):
            raise ValueError("expired")
        return claims
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired bearer token")

def current_user(authorization: str | None = Header(default=None)):
    if authorization and authorization.startswith("Bearer "):
        return verify_token(authorization[7:])
    if os.getenv("AUTH_REQUIRED", "false").lower() != "true":
        return {"sub":"local-demo","role":"Admin"}
    raise HTTPException(status_code=401, detail="Bearer token required")

def require_roles(*roles):
    def dependency(user=__import__("fastapi").Depends(current_user)):
        if user["role"] not in roles and user["role"] != "Admin":
            raise HTTPException(status_code=403, detail="Role is not permitted to perform this action")
        return user
    return dependency

def hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 180_000)
    return _b64(salt) + "$" + _b64(digest)

def verify_password(password: str, encoded: str) -> bool:
    try:
        salt_s, digest_s = encoded.split("$")
        salt = base64.urlsafe_b64decode(salt_s + "=" * (-len(salt_s) % 4))
        expected = base64.urlsafe_b64decode(digest_s + "=" * (-len(digest_s) % 4))
        actual = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 180_000)
        return hmac.compare_digest(actual, expected)
    except Exception:
        return False
