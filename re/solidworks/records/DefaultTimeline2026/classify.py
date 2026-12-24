import json,sys,base64,struct,datetime,os,collections,re
parts=[json.loads(l) for l in open(sys.argv[1])]; parts=[p for p in parts if 'error' not in p]
def family(f):
    b=re.sub(r'^P\d+-','',os.path.basename(f)); b=re.sub(r'\.SLDPRT$','',b,flags=re.I)
    return b
def ftime(b,o):
    hi,lo=struct.unpack_from('<II',b,o); v=(hi<<32)|lo
    try: return datetime.datetime(1601,1,1)+datetime.timedelta(microseconds=v//10)
    except Exception: return None
report={}
for idx in range(0,18):
    items=[(p['file'],family(p['file']),base64.b64decode(p['rows'][idx].get('data',''))) for p in parts if len(p['rows'])>idx]
    name=parts[0]['rows'][idx]['name']
    groups=collections.defaultdict(list)
    for it in items: groups[len(it[2])].append(it)
    out=[]
    for L,its in sorted(groups.items()):
        var=[p for p in range(L) if len({b[p] for _,_,b in its})>1]
        runs=[]
        for p in var:
            if runs and p<=runs[-1][1]+2: runs[-1][1]=p
            else: runs.append([p,p])
        for s,e in runs:
            kind=None
            for o in range(max(0,s-4),min(e+1,L-7)):
                ok=0
                for f,_,b in its[:60]:
                    t=ftime(b,o); m=datetime.datetime.fromtimestamp(os.path.getmtime(f),datetime.UTC).replace(tzinfo=None)
                    if t and 0<=(m-t).total_seconds()<300: ok+=1
                if ok>=55: kind=f'save_filetime@{o}'; break
            vals=collections.defaultdict(set)
            for f,fam,b in its: vals[fam].add(b[s:e+1])
            within=sum(1 for v in vals.values() if len(v)>1)
            distinct=len({b[s:e+1] for _,_,b in its})
            out.append(dict(length=L,parts=len(its),span=[s,e],kind=kind,distinct=distinct,families_varying_within=within,families=len(vals)))
    report[f'{idx}:{name}']=out
json.dump(report,open(sys.argv[2],'w'),indent=1)
for k,v in report.items():
    print(k)
    for r in v: print('   ',r)
