import os,sys
sys.path.insert(0,"/app")
os.environ["SERVICE_NAME"]="patient-service"
from service_runtime import app
