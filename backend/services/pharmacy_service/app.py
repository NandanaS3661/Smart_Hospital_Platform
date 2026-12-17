import os,sys
sys.path.insert(0,"/app")
os.environ["SERVICE_NAME"]="pharmacy-service"
from service_runtime import app
