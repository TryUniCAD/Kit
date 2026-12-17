from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json

from QualifiedRead import LoadProof, CheckOwners, CompareCase, Candidates, CaseEvidence, SourceKey, digest, ReadBytes, Require


def Independent(args,db,record,used,verify):
    slot='hole-simple'
    raw=ReadBytes(args.validation)
    Require(sha256(raw).hexdigest()==args.validation_sha256,'changed validation')
    report=json.loads(raw)
    Require(report['baseline']==args.baseline and slot not in report['held'],'wrong or held rule')
    item=record['registry']['rules'][slot]
    proof=report['qualified'][slot]
    Require(proof==dict(item,evidence=proof['evidence']) and len(proof['evidence'])>=2,'incomplete proof')
    snapshot=Path(report['snapshot'])
    saved=ReadBytes(snapshot)
    Require(sha256(saved).hexdigest()==report['snapshot_sha256'],'snapshot changed')
    groups,_,pins=Candidates(json.loads(saved),None)
    Require(pins==report['source_pins'],'capture results changed')
    rows=[r for group in groups.values() for r in group if r[2]['case']['recipe']==slot]
    roster={tuple(SourceKey(r)):r for r in rows}
    Require(len(roster)==len(rows)==len(proof['evidence']),'partial or duplicate roster')
    owners=[]
    cases={}
    builds=set()
    def check():
        Require(LoadProof(db,args.baseline,slot)==record,'withdrawn proof')
        CheckOwners(db,item['worker'],owners)
    for evidence in proof['evidence']:
        case=CaseEvidence(roster[tuple(evidence['source'])])
        Require(used.isdisjoint(case['tokens']),'overlapping evidence')
        used.update(case['tokens'])
        owner=digest(dict(baseline=args.baseline,slot=slot,source=case['source']))
        owners.append((owner,case['tokens']))
        check()
        with TemporaryDirectory() as work:
            Require(CompareCase(record,slot,case,Path(work))==evidence,'native evidence changed')
        results=[verify(s) for s in case['samples']]
        Require(any(r['checked_arc'] for r in results),'no counted circle in case')
        builds.update(s['build'] for s in case['samples'])
        cases[evidence['case']]=results
    Require(len(builds)==1 and len(cases)==len(rows),'mixed builds or repeated cases')
    Require(ReadBytes(args.validation)==raw and ReadBytes(snapshot)==saved and
            Candidates(json.loads(saved),None)[2]==pins,'changed validation inputs')
    check()
    return dict(slot=slot,rule=item['rule'],build=builds.pop(),validation_sha256=args.validation_sha256,
                snapshot_sha256=report['snapshot_sha256'],cases=cases,portable_complete=False)
