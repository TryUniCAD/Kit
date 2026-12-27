# SPDX-License-Identifier: MIT
"""Expand a pinned supervised field roster over its complete retained training set."""
import argparse,base64,json,os,sqlite3,subprocess,sys,tempfile
from contextlib import closing,ExitStack
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from QualifiedRead import Candidates,CaseEvidence,CheckFrozen,CheckOwners,Clean,LoadProof,ReadBytes,Require,ROOT,SourceKey,digest
from CaseEvidence import CompareNative,CaseToken
from SelectQualified import Shape,Training
from VerifyRules import OBSERVATION_VERSION,CheckQualification,ProjectCase

STREAM_WORKERS = ("collision", "learning", "diameter")

def pinned(path,expected):
    raw=ReadBytes(path)
    Require(sha256(raw).hexdigest()==expected,"changed "+str(path))
    return json.loads(raw)

def output_path(output,path):
    output=output.parent.resolve(strict=True)/output.name
    name=output.name
    if os.name=="nt":
        name=name.split(":",1)[0].rstrip(" .")
    reserved={os.path.normcase(path.name+suffix) for suffix in ("","-journal","-wal","-shm")}
    Require(not (os.path.normcase(name) in reserved and output.parent.samefile(path.parent)),
            "output is reserved for the exposure store")
    Require(not os.path.lexists(output),"occupied output")
    return output

def stop(p):
    p.stdin.close()
    try:
        p.wait(timeout=15)
    except subprocess.TimeoutExpired:
        p.kill()
        p.wait()
    p.stdout.close()
    Require(p.returncode==0,"worker failed")

def projectors(stack,root,sdk,worker,rule):
    processes=[]
    for _ in range(2):
        child=subprocess.Popen([sys.executable,"-I","-B",Path(__file__).with_name("FieldStream.py").resolve(),sdk,worker],
            cwd=root,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,encoding="utf-8")
        stack.callback(stop,child)
        child.stdin.write(json.dumps(rule)+"\n")
        processes.append(child)
    def project(s):
        line=json.dumps([s["source"],s["build"],base64.b64encode(s["raw"]).decode()])+"\n"
        for p in processes:
            p.stdin.write(line)
            p.stdin.flush()
        a,b=[json.loads(p.stdout.readline()) for p in processes]
        Require(a==b and a["source"]==s["source"],"unstable projection")
        Require("fields" in a,a.get("held","unknown projection"))
        return a["fields"]
    return project

def registered_projector(stack,record,slot):
    directory=Path(stack.enter_context(TemporaryDirectory()))
    def project(sample):
        Require(sha256(sample["raw"]).hexdigest()==sample["source"],"changed source")
        return ProjectCase(record,slot,sample,directory)
    return project

def run(args,db):
    coverage=pinned(args.coverage,args.coverage_sha256)
    validation=pinned(args.validation,coverage["validation_sha256"])
    Require(type(validation.get("observation_version")) is int and
            validation["observation_version"]==OBSERVATION_VERSION==1,"unsupported observation report")
    baseline=coverage["baseline"]
    slots=sorted(validation["qualified"])
    seeds={x["slot"]:x for x in coverage["matched"]}
    Require(not coverage["held"] and coverage["requested"]==len(coverage["matched"])==len(slots)
            and sorted(seeds)==slots and slots and validation["baseline"]==baseline
            and sorted(validation["held"])==coverage["unqualified"],"incomplete supervised seeds")
    for slot in slots:
        CheckQualification(db,validation,slot)
    record=LoadProof(db,baseline,slots[0])
    Require(set(slots).isdisjoint(validation["held"]) and
            set(slots)|set(validation["held"])==set(record["registry"]["rules"]),"partial registry")
    settings=CheckFrozen(record)
    sdk=Path(record["reader"])
    sys.path.insert(0,str(sdk/"src"))
    guard=Path(record["supervisor"]).parent/"Status.json"
    frozen=ReadBytes(guard)
    groups,_,pins=Candidates(json.loads(frozen),None)
    snapshot=Path(validation["snapshot"])
    saved=pinned(snapshot,validation["snapshot_sha256"])
    checks,_,proofpins=Candidates(saved,None)
    Require(proofpins==validation["source_pins"],"changed validation sources")
    controls={tuple(SourceKey(r)):r for g in checks.values() for r in g}
    receipts={sha256(ReadBytes(p)).hexdigest():p for p in args.coverage.parent.glob("Field-*.json")}
    builds={s["build"] for s in seeds.values()}
    Require(len(builds)==1,"mixed builds")
    build=builds.pop()
    shapes={slot:Training(db,record,groups,slot,build)[0] for slot in slots}
    owners=[]
    results=[]
    held=[]
    seen=set()
    for slot in slots:
        Require(LoadProof(db,baseline,slot)==record,"changed registry")
        CheckQualification(db,validation,slot)
        item=record["registry"]["rules"][slot]
        worker=item["worker"]
        spec=settings["tangent"] if worker=="tangent" else settings["workers"][worker]
        root=Path(spec["root"])
        Clean(root,item["revision"])
        seed=seeds[slot]
        anchor=pinned(receipts[seed["receipt"]],seed["receipt"])
        proof=validation["qualified"][slot]
        Require(proof==dict(item,evidence=proof["evidence"]) and len(proof["evidence"])>=2 and
                anchor["slot"]==slot and anchor["validation_sha256"]==coverage["validation_sha256"]
                and anchor["rule"]==item["rule"] and anchor["revision"]==coverage["revision"]
                and anchor["baseline"]==baseline and anchor["source"]==seed["source"],"wrong supervised proof")
        used=set()
        found=False
        with ExitStack() as stack:
            if worker in STREAM_WORKERS:
                rule=json.loads(ReadBytes(Path(spec["receipts"])/"Enabled.json"))[slot]["rule"]
                Require(digest(rule)==item["rule"],"wrong rule")
                project=projectors(stack,root,sdk,worker,rule)
            else:
                project=registered_projector(stack,record,slot)
            for evidence in proof["evidence"]:
                case=CaseEvidence(controls[tuple(evidence["source"])],provenance=True)
                Require(used.isdisjoint(case["tokens"]) and CaseToken(case["case"])==evidence["case"]
                    and case["case"]["recipe"]==slot.removeprefix("switch/"),"overlapping validation")
                used.update(case["tokens"])
                owner=digest(dict(baseline=baseline,slot=slot,source=case["source"]))
                CheckOwners(db,worker,[(owner,case["tokens"])])
                owners.append((worker,owner,case["tokens"]))
                for sample,file in zip(case["samples"],evidence["files"],strict=True):
                    fields=project(sample)
                    measured=CompareNative(worker,fields,sample["native"],observations=True)
                    Require(sample["build"]==build and sorted(fields)==record["fields"][slot] and
                        file==dict(source=sample["source"],checkpoint=sample["checkpoint"],
                            native=digest(sample["native"]),fields=fields,measurement=sample["measurement"],
                            bundle=sample["bundle"],measured=measured,build=sample["build"]),
                        "independent replay changed")
                    CompareNative(worker,fields,sample["native"])
            for group in groups.values():
                for row in group:
                    if row[2]["case"]["recipe"]!=slot.removeprefix("switch/"):continue
                    case=CaseEvidence(row)
                    Require(used.isdisjoint(case["tokens"]),"validation leakage")
                    CheckOwners(db,worker,[("training",case["tokens"])])
                    owners.append((worker,"training",case["tokens"]))
                    for sample in case["samples"]:
                        source=sample["source"]
                        Require(source not in seen and sample["build"]==build,"duplicate archive or changed build")
                        seen.add(source)
                        try:
                            signature=Shape(sample["raw"])
                            Require([k for k in slots if signature in shapes[k]]==[slot],"ambiguous or unknown shape")
                            fields=project(sample)
                            Require(sorted(fields)==record["fields"][slot],"partial projection")
                            values=CompareNative(worker,fields,sample["native"])
                        except (ValueError,KeyError,TypeError) as error:
                            held.append(dict(slot=slot,source=source,reason=str(error)[:200]))
                            continue
                        if source==seed["source"]:
                            Require(fields==anchor["fields"] and values==seed["fields"],"changed anchor")
                            found=True
                        results.append(dict(slot=slot,source=source,checkpoint=sample["checkpoint"],
                            fields=fields,native=digest(sample["native"])))
        Require(found,"missing supervised anchor")
        Clean(root,item["revision"])
        print(slot,len(results),len(held),flush=True)
    CheckFrozen(record)
    Clean(ROOT,args.revision)
    summary=dict(revision=args.revision,coverage_sha256=args.coverage_sha256,baseline=baseline,build=build,
        matched=results,held=held,unqualified=coverage["unqualified"],portable_complete=False,native_acceptance="not_established")
    with tempfile.TemporaryDirectory(prefix=".field-batch-",dir=args.output.parent) as directory:
        staged=Path(directory)/"report.partial"
        with staged.open("x",encoding="utf-8") as f:json.dump(summary,f,sort_keys=True,allow_nan=False)
        Require(ReadBytes(guard)==frozen and Candidates(json.loads(frozen),None)[2]==pins
                and Candidates(pinned(snapshot,validation["snapshot_sha256"]),None)[2]==proofpins
                and pinned(args.coverage,args.coverage_sha256)==coverage
                and pinned(args.validation,coverage["validation_sha256"])==validation,"changed evidence")
        # Recheck under a WAL snapshot so the owner scans do not reserve the writer.
        version=db.execute("PRAGMA data_version").fetchone()
        db.execute("BEGIN")
        try:
            for slot in slots:
                Require(LoadProof(db,baseline,slot)==record,"withdrawn qualification")
                CheckQualification(db,validation,slot)
            for worker,owner,tokens in owners:CheckOwners(db,worker,[(owner,tokens)])
        finally:
            db.execute("ROLLBACK")
        # A writer cannot commit between confirming the snapshot and publishing the closed file.
        db.execute("BEGIN IMMEDIATE")
        try:
            Require(db.execute("PRAGMA data_version").fetchone()==version,"exposure store changed during publication")
            os.link(staged,args.output)
        finally:
            db.execute("ROLLBACK")
    return 3 if held or coverage["unqualified"] else 0

if __name__=="__main__":
    parser=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("coverage","store","validation","output"):parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--coverage-sha256",required=True)
    parser.add_argument("--revision",required=True)
    args=parser.parse_args()
    Clean(ROOT,args.revision)
    path=args.store.resolve(strict=True)/"Exposure.sqlite3"
    Require(path.resolve(strict=True)==path,"invalid store")
    args.output=output_path(args.output,path)
    with closing(sqlite3.connect(path.as_uri()+"?mode=rw",uri=True,isolation_level=None)) as db:
        sys.exit(run(args,db))
