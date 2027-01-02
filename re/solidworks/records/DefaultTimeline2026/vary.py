import json,sys,base64,collections,re,os
recs=collections.defaultdict(list)
for l in open(sys.argv[1]):
    d=json.loads(l)
    if 'error' in d: continue
    fam=re.sub(r'^P\d+-','',os.path.basename(d['file']))
    for r in d['rows']:
        if r['i']>23 or r.get('type')!='NativeFeatureDefinition': continue
        key=re.sub(r'\d+$','',r['name']).strip()
        recs[(r['i'],key,r.get('cls'))].append((fam,base64.b64decode(r.get('data',''))))
for (i,key,cls),items in sorted(recs.items()):
    lens=collections.Counter(len(b) for _,b in items)
    distinct=len({b for _,b in items})
    L=min(lens); var=[p for p in range(L) if len({b[p] for _,b in items})>1]
    print(f'{i:2d} {key[:22]:22s} {cls or "-":26s} n={len(items):4d} lens={dict(lens.most_common(3))} distinct={distinct:4d} varying_bytes={len(var)}/{L}')
