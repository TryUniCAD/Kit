import json,sys,os,time,base64,traceback
from convert.api import open_document
pick=json.load(open(sys.argv[1])); out=open(sys.argv[2],'a')
done=set()
if os.path.exists(sys.argv[2]):
    # downstream analysis discards error rows, so failed reads remain eligible on resume
    with open(sys.argv[2]) as previous:
        for line in previous:
            result = json.loads(line)
            if "error" not in result and isinstance(result.get("rows"), list):
                done.add(result["file"])
for f in pick:
    if f in done: continue
    t=time.time()
    try:
        doc=open_document(f,include_brep=False,include_tessellation=False)
        rows=[]
        for i,step in enumerate(doc.feature_timeline):
            d=step.definition
            od=getattr(d,'object_data',None)
            if od is None:
                rows.append(dict(i=i,name=step.name,type=type(d).__name__)); continue
            rd=od.get('record_data') or b''
            rows.append(dict(i=i,name=step.name,type=type(d).__name__,cls=od.get('native_class'),props=dict(od.get('properties') or {}),data=base64.b64encode(bytes(rd)).decode()))
        out.write(json.dumps(dict(file=f,seconds=round(time.time()-t,2),rows=rows))+'\n'); out.flush()
        done.add(f)
    except Exception as e:
        out.write(json.dumps(dict(file=f,error=repr(e)[:300]))+'\n'); out.flush()
