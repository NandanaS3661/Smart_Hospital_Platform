import os,sys
sys.path.insert(0,"/app")
os.environ["SERVICE_NAME"]="bed-ward-service"
from service_runtime import app
