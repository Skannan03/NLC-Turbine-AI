import json,os,tempfile
from datetime import datetime,timezone
from pathlib import Path
STORE=Path(__file__).resolve().parents[1]/'data/maintenance_records.json'
def list_records(turbine_id=None):
    records=json.loads(STORE.read_text(encoding='utf-8')) if STORE.exists() else []
    return [r for r in records if turbine_id is None or r['turbine_id']==turbine_id]
def add_record(turbine_id,note,status='Open'):
    if status not in ('Open','Investigating','Closed') or not note.strip():raise ValueError('Invalid record')
    records=list_records();records.append({'turbine_id':str(turbine_id),'note':note.strip(),'status':status,'created_at':datetime.now(timezone.utc).isoformat()})
    STORE.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(dir=STORE.parent)
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as f:json.dump(records,f,indent=2)
        os.replace(tmp,STORE)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
