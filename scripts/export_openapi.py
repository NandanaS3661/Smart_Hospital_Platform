"""Export OpenAPI contracts for the core API, identity, gateway and business services."""
import json, os, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BACKEND=ROOT/'backend'
sys.path.insert(0,str(BACKEND)); sys.path.insert(0,str(BACKEND/'common'))
os.environ.setdefault('SERVICE_NAME','openapi-export')
from app.main import app as core
out=ROOT/'docs'/'openapi'/'services'; out.mkdir(parents=True,exist_ok=True)
def save(name, application):
 application.openapi_schema=None
 schema=application.openapi()
 (out/f'{name}.openapi.json').write_text(json.dumps(schema,indent=2))
 save_name=name
 print(save_name, len(schema.get('paths',{})), 'paths')
save('core-api',core)
from services.identity_service.app import app as identity
from services.api_gateway.app import app as gateway
save('identity-service',identity); save('api-gateway',gateway)
import importlib
for name in ['patient-service','doctor-service','appointment-service','emr-service','lab-service','pharmacy-service','billing-service','bed-ward-service','notification-service']:
 module=importlib.import_module('services.'+name.replace('-','_')+'.app')
 service=module.app
 service.title='CityCare '+name
 save(name,service)
