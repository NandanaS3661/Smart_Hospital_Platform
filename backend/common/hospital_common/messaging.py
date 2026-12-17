"""Local durable event envelope; Azure Service Bus adapter can implement publish()."""
import uuid, datetime
def envelope(event_type, payload, correlation_id=None): return {"id":str(uuid.uuid4()),"type":event_type,"version":"1.0","time":datetime.datetime.now(datetime.timezone.utc).isoformat(),"correlation_id":correlation_id,"data":payload}
class LocalPublisher:
 def publish(self, event): return {"accepted":True,"transport":"local-outbox","event":event}
