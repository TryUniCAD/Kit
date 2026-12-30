"""Audit incoming retained results and the paired supervisor receipts against the preceding reader."""
from collections import Counter
import hashlib,json,sys
from pathlib import Path

before,after,probes,prior,now,output=map(Path,sys.argv[1:])
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def require(value):
    if not value:raise ValueError("inconsistent circle verification input")
base=read(Path("re/automation/Acceptance/PolylineProjection/Final.json"))
a,b,c=map(read,(before,after,probes))
require(sha(before)==base["after_native_sha256"])
require(a["revision"]==base["reader"] and b["revision"]==c["revision"])
require(a["baseline"]==b["baseline"] and a["verifier"]==b["verifier"])
require(a["results"].keys()==b["results"].keys())
roster={}
sources=set()
for recipe,cases in a['results'].items():
    latest=b['results'][recipe]
    require(cases.keys()==latest.keys())
    changes=Counter()
    for case,rows in cases.items():
        for old,new in zip(rows,latest[case],strict=True):
            require(old['source']==new['source'] and old['checkpoint']==new['checkpoint'])
            require(new['source'] not in sources and new['checked_arc']==('held' in old))
            sources.add(new['source'])
            changes[old.get('held','already matched')]+=1
            if 'held' not in old:
                require(all(new[k]==v for k,v in old.items()))
    roster[recipe]=dict(cases=len(cases),saves=sum(changes.values()),prior=changes)
require(len(sources)==428)
require(set(c['challenges'])=={'4-in','4-mm','5-in','5-mm'})
for item in c['challenges'].values():
    require(item['source'] in sources and len(set(item['probes']))==12)
require(sha(prior/'Parts.json')==base['outputs']['Parts.json'])
oldrows=read(prior/'Parts.json')['entries']
newrows=read(now/'Parts.json')['entries']
require(oldrows.keys()==newrows.keys() and len(newrows)==58)
for key,row in oldrows.items():
    require(row['result']['document']==newrows[key]['result']['document'])
config=read(now/'Config.json')
require(config['revision']==base['supervisor'] and config['part_reads']['revision']==config['assembly_reads']['revision']==b['revision'])
summary=read(now/'Supervisor.json')
workers=summary['workers']
require(summary['status']=='settled' and workers['component_checks']['summary'].startswith('65/65'))
assemblies=Counter(w['state'] for k,w in workers.items() if k.startswith('assembly_read'))
require(assemblies=={'research':5,'held':1})
record=dict(previous=a['revision'],reader=b['revision'],verifier=b['verifier'],baseline=b['baseline'],supervisor=config['revision'],retained=roster,source_count=len(sources),before_sha256=sha(before),after_sha256=sha(after),challenge_sha256=sha(probes),challenges=c['challenges'],part_matches=len(newrows),assemblies=assemblies,components=workers['component_checks']['summary'],held='Missing ENSAMBLAJE TURBO.SLDASM',outputs={n:sha(now/n) for n in ('Parts.json','ComponentChecks.json','Supervisor.json')},native_acceptance='not_established')
with output.open('x',encoding='utf-8',newline='\n') as f:json.dump(record,f,indent=2);f.write('\n')
print(roster)
