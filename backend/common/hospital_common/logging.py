import json, logging, os, time
class JsonFormatter(logging.Formatter):
 def format(self, record):
  return json.dumps({"timestamp":time.time(),"level":record.levelname,"service":os.getenv("SERVICE_NAME","smart-hospital"),"message":record.getMessage()})
def configure_logging():
 h=logging.StreamHandler(); h.setFormatter(JsonFormatter()); root=logging.getLogger(); root.handlers=[h]; root.setLevel(os.getenv("LOG_LEVEL","INFO"))
