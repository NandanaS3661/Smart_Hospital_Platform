import json, sqlite3, time, uuid
def ensure_outbox(conn): conn.execute("CREATE TABLE IF NOT EXISTS outbox(event_id TEXT PRIMARY KEY,event_type TEXT NOT NULL,payload TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'Pending',created_at REAL NOT NULL)")
def enqueue(conn,event_type,payload):
 ensure_outbox(conn); eid=str(uuid.uuid4()); conn.execute("INSERT INTO outbox VALUES(?,?,?,?,?)",(eid,event_type,json.dumps(payload),"Pending",time.time())); return eid
