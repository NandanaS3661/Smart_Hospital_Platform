import os, sqlite3, json, time, logging
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from hospital_common.logging import configure_logging
from hospital_common.telemetry import REQUESTS, LATENCY, metrics_response
from hospital_common.outbox import ensure_outbox, enqueue
from hospital_common.messaging import envelope
from app.security import current_user
SERVICE=os.getenv("SERVICE_NAME","patient-service")
DB=os.getenv("SERVICE_DB_PATH",f"/data/{SERVICE}.db")
Path(DB).parent.mkdir(parents=True,exist_ok=True)
configure_logging(); log=logging.getLogger(SERVICE)
app=FastAPI(title=f"CityCare {SERVICE}",version="1.0.0")
app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_methods=["*"],allow_headers=["*"])
def conn():
 c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; c.execute("CREATE TABLE IF NOT EXISTS records(id INTEGER PRIMARY KEY AUTOINCREMENT,kind TEXT NOT NULL,payload TEXT NOT NULL,created_at REAL NOT NULL,updated_at REAL NOT NULL)"); ensure_outbox(c); return c
class Record(BaseModel): kind:str=Field(min_length=1,max_length=80); data:dict
@app.middleware("http")
async def metrics(request:Request,call_next):
 start=time.perf_counter(); response=await call_next(request); route=getattr(request.scope.get("route"),"path","unmatched"); REQUESTS.labels(SERVICE,request.method,route,str(response.status_code)).inc(); LATENCY.labels(SERVICE,route).observe(time.perf_counter()-start); return response
@app.get("/health")
def health(): return {"status":"healthy","service":SERVICE,"database":"sqlite-service-owned"}
@app.get("/metrics")
def metrics_endpoint():
 from fastapi.responses import Response
 body,ctype=metrics_response(); return Response(body,media_type=ctype)
@app.get("/api/v1/records")
def list_records(kind:str|None=None, user=Depends(current_user)):
 c=conn(); rows=c.execute("SELECT * FROM records WHERE (? IS NULL OR kind=?) ORDER BY id DESC",(kind,kind)).fetchall(); c.close(); return [{"id":r["id"],"kind":r["kind"],"data":json.loads(r["payload"]),"created_at":r["created_at"],"updated_at":r["updated_at"]} for r in rows]
@app.post("/api/v1/records",status_code=201)
def create_record(item:Record, user=Depends(current_user)):
 c=conn(); now=time.time(); cur=c.execute("INSERT INTO records(kind,payload,created_at,updated_at) VALUES(?,?,?,?)",(item.kind,json.dumps(item.data),now,now)); rid=cur.lastrowid; eid=enqueue(c,f"{SERVICE}.{item.kind}.created",{"record_id":rid,"data":item.data}); c.commit(); c.close(); return {"id":rid,"kind":item.kind,"data":item.data,"event_id":eid,"status":"created"}
@app.get("/api/v1/records/{record_id}")
def get_record(record_id:int, user=Depends(current_user)):
 c=conn(); r=c.execute("SELECT * FROM records WHERE id=?",(record_id,)).fetchone(); c.close()
 if not r: raise HTTPException(404,"Record not found")
 return {"id":r["id"],"kind":r["kind"],"data":json.loads(r["payload"]),"created_at":r["created_at"],"updated_at":r["updated_at"]}
@app.patch("/api/v1/records/{record_id}")
def update_record(record_id:int,patch:dict, user=Depends(current_user)):
 c=conn(); r=c.execute("SELECT * FROM records WHERE id=?",(record_id,)).fetchone()
 if not r: c.close(); raise HTTPException(404,"Record not found")
 data=json.loads(r["payload"]); data.update(patch); c.execute("UPDATE records SET payload=?,updated_at=? WHERE id=?",(json.dumps(data),time.time(),record_id)); eid=enqueue(c,f"{SERVICE}.{r['kind']}.updated",{"record_id":record_id,"data":data}); c.commit(); c.close(); return {"id":record_id,"kind":r["kind"],"data":data,"event_id":eid}
@app.get("/api/v1/outbox")
def get_outbox(user=Depends(current_user)):
 c=conn(); rows=c.execute("SELECT * FROM outbox ORDER BY created_at DESC LIMIT 200").fetchall(); c.close(); return [dict(r) for r in rows]
@app.get("/openapi.json")
def openapi(): return app.openapi()
