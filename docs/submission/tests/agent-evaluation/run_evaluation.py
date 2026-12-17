"""Run deterministic golden tasks against the local FastAPI workflows.
Privacy and prompt-injection suites are generated as review sets and require a
configured authenticated deployment plus a human-reviewed red-team harness.
"""
import json, sys
from pathlib import Path
from fastapi.testclient import TestClient
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'backend'))
from app.main import app
client=TestClient(app)
cases=json.loads((Path(__file__).parent/'data'/'golden_tasks.json').read_text())
passed=0; failures=[]
for case in cases:
 r=client.post(f"/api/agents/{case['agent']}/run",json={'message':case['message'],'context':case['context']})
 ok=r.status_code==200 and bool(r.json().get('response'))
 passed+=int(ok)
 if not ok: failures.append({'id':case['id'],'status':r.status_code,'body':r.text[:300]})
rate=passed/len(cases)
report={'suite':'golden_tasks','total':len(cases),'passed':passed,'failed':len(cases)-passed,'pass_rate':round(rate,4),'target':0.90,'target_met':rate>=0.90,'failures':failures}
print(json.dumps(report,indent=2))
raise SystemExit(0 if report['target_met'] else 1)
