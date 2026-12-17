"""Smoke-test the full local Compose topology after `docker compose up --build -d`."""
import json, sys, time, urllib.request, urllib.error

BASE='http://localhost'
def get(url, headers=None):
    req=urllib.request.Request(url,headers=headers or {})
    with urllib.request.urlopen(req,timeout=5) as r: return r.status, r.read().decode('utf-8','replace')
def post(url, payload, headers=None):
    h={'Content-Type':'application/json',**(headers or {})}
    req=urllib.request.Request(url,data=json.dumps(payload).encode(),headers=h,method='POST')
    with urllib.request.urlopen(req,timeout=8) as r: return r.status, r.read().decode('utf-8','replace')

checks=[('API Gateway',8011),('Identity',8010),('Patient',8012),('Doctor',8013),('Appointment',8014),('EMR',8015),('Lab',8016),('Pharmacy',8017),('Billing',8018),('Bed/Ward',8019),('Notification',8020)]
errors=[]
for label,port in checks:
    try:
        status,body=get(f'{BASE}:{port}/health')
        print(f'PASS {label}: {status} {body[:120]}')
    except Exception as e:
        errors.append(f'{label}: {e}'); print(f'FAIL {label}: {e}')
try:
    status,body=get(f'{BASE}:8011/api/dashboard')
    print('PASS gateway -> core API dashboard:',status)
except Exception as e:
    errors.append(f'gateway proxy: {e}')
try:
    status,body=post(f'{BASE}:8011/api/auth/login',{'username':'admin','password':'Admin@123'})
    token=json.loads(body)['access_token']
    status,me=get(f'{BASE}:8011/api/auth/me',{'Authorization':f'Bearer {token}'})
    print('PASS gateway -> identity login/me:',status,me[:100])
except Exception as e:
    errors.append(f'identity proxy: {e}')
try:
    status,body=get(f'{BASE}:5173/')
    print('PASS frontend served:',status)
except Exception as e:
    errors.append(f'frontend: {e}')
if errors:
    print('\nFAILED CHECKS:\n- '+'\n- '.join(errors)); sys.exit(1)
print('\nAll local smoke checks passed. This does not prove Azure, Service Bus or live AI integrations.')
