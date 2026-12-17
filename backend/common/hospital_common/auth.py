import base64, hashlib, hmac, json, time
def issue_token(subject, roles, secret, ttl=3600):
 payload={"sub":subject,"roles":roles,"exp":int(time.time())+ttl}; raw=json.dumps(payload,separators=(",",":" )).encode(); sig=hmac.new(secret.encode(),raw,hashlib.sha256).digest(); return base64.urlsafe_b64encode(raw).decode().rstrip("=")+"."+base64.urlsafe_b64encode(sig).decode().rstrip("=")
def verify_token(token, secret):
 try:
  a,b=token.split("."); raw=base64.urlsafe_b64decode(a+"="*(-len(a)%4)); sig=base64.urlsafe_b64decode(b+"="*(-len(b)%4)); expected=hmac.new(secret.encode(),raw,hashlib.sha256).digest()
  if not hmac.compare_digest(sig,expected): return None
  payload=json.loads(raw); return payload if payload.get("exp",0)>time.time() else None
 except Exception: return None
