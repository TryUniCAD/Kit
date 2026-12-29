# SPDX-License-Identifier: MIT
"""Compare typed circle projection and single-operand diameters against registered native reopen observations."""
from argparse import ArgumentParser
from pathlib import Path
import hashlib,struct
from collections import Counter
import json
import math
import sqlite3
import subprocess
import sys
from contextlib import closing

parser = ArgumentParser(allow_abbrev=False)
parser.add_argument("--verifier",type=Path,required=True)
parser.add_argument("--store",type=Path,required=True)
parser.add_argument("--baseline",required=True)
parser.add_argument("--output",type=Path,required=True)
parser.add_argument("--validation",type=Path)
parser.add_argument("--validation-sha256")
args=parser.parse_args()
if (args.validation is None)!=(args.validation_sha256 is None):
    parser.error("validation and hash must be supplied together")
if args.validation and hashlib.sha256(args.validation.read_bytes()).hexdigest()!=args.validation_sha256:
    parser.error("changed validation")
root=Path.cwd()
here=args.verifier.resolve(strict=True)/"re/automation/InferenceGrid/Authoring/Independent"
sys.path[:0]=[str(here),str(here.parent),str(here.parents[2]),str(root/"src")]
from QualifiedRead import Candidates, CaseEvidence, CheckFrozen, Clean, Pin, ReadBytes, digest
from convert.adapters.solidworks import SldprtArchive
from convert.adapters.solidworks.Core.Native import DecodeNative
from convert.adapters.solidworks.Core.Adapter import ParseDisplay,KInformationStream,ReadSldprt

def pin(work):
    revision=Pin(work)
    Clean(work,revision)
    if subprocess.check_output(["git","-C",work,"status","--porcelain","--","src"]):
        raise ValueError("dirty reader")
    return revision

def verify(sample):
    archive=SldprtArchive.from_bytes(sample["raw"])
    model=DecodeNative(archive.streams["swXmlContents/KeyWords"],archive.streams["Contents/Config-0-ResolvedFeatures"],Display=ParseDisplay(archive.get(KInformationStream)))
    sk,=[x for x in model.sketches if x.name=="RecipeProfile"]
    obs,=[x for x in sample["native"]["sketches"] if x["name"]==sk.name]
    entity,=obs["entities"]
    point,=[m for m in sk.markers if m.PointSlot is not None]
    if point.PointSlot!=0 or entity["type"]!=1:
        raise ValueError("unexpected point or circle owner")
    diameter,=[x for x in sk.dimensions if x.kind=="diameter"]
    profile,=[x for x in sk.profiles if x.kind=="circle"]
    if len(diameter.operands)!=1 or diameter.native_role!="driving" or diameter.native_value is None or profile.parameter_name!=diameter.name:
        raise ValueError("unbound diameter")
    radius=entity["radius_mm"]
    for measured in (diameter.native_value*500,diameter.value_mm/2,profile.coordinates[2]):
        if not math.isclose(radius,measured,rel_tol=1e-12):
            raise ValueError("radius mismatch")
    transform=obs["model_to_sketch_transform"]
    world=entity["center_world_mm"]
    expected=tuple(sum(world[r]*transform[r*3+c] for r in range(3))*transform[12]+transform[9+c]*1000 for c in range(3))
    if not math.dist((*point.coordinates_mm,0),expected)<1e-8:
        raise ValueError("center mismatch")
    doc=ReadSldprt(sample["raw"])
    out,=[s for s in doc.sketches if s.id==f"sldprt:sketch:{sk.object_id}"]
    loop,=out.closed_profile_entity_ids
    key,=loop
    circle,=[e for e in out.entities if e.id==key]
    rule,=[c for c in out.constraints if c.kind=="diameter"]
    param,=[p for p in doc.parameters if p.id==rule.parameter_id]
    if len(rule.references)!=1 or rule.references[0].entity_id!=key or not math.isclose(circle.geometry.radius,radius,rel_tol=1e-12) or not math.isclose(param.value.value,radius*2,rel_tol=1e-12) or math.dist((circle.geometry.center.x,circle.geometry.center.y),expected[:2])>1e-8:
        raise ValueError("document circle or parameter mismatch")
    if profile.CheckedArc:
        wanted=[(m.offset-10,n) for m,n in zip((sk.markers[0],sk.markers[1],sk.markers[-1]),(142,167,112))]
        if [(s.offset,s.length) for s in circle.provenance.spans]!=wanted:
            raise ValueError("wrong circle spans")
    return dict(checked_arc=profile.CheckedArc,source=sample["source"],checkpoint=sample["checkpoint"],radius=radius,center=point.coordinates_mm,locus=point.locus)

revision=pin(root)
verifier=pin(args.verifier)
with closing(sqlite3.connect(args.store.resolve(strict=True).as_uri()+"?mode=ro",uri=True)) as db:
    record=json.loads(db.execute("SELECT payload FROM frozen WHERE identity=?",(args.baseline,)).fetchone()[0])
if digest(record)!=args.baseline:
    raise ValueError("changed baseline")
CheckFrozen(record)
groups,_,_=Candidates(json.loads(ReadBytes(Path(record["supervisor"]).parent/"Status.json")),None)
results={}
used=set()
extra={}
for recipe in ("hole-simple","extrude-up-to"):
    rows=[r for g in groups.values() for r in g if r[2]["case"]["recipe"]==recipe]
    if not rows:
        raise ValueError("missing retained cases")
    results[recipe]={}
    for r in rows:
        case=CaseEvidence(r)
        used.update(case["tokens"])
        if r[1] in results[recipe]:raise ValueError("duplicate discovery key")
        results[recipe][r[1]]=[verify(s) for s in case["samples"]]
    print(recipe,Counter(x['checked_arc'] for group in results[recipe].values() for x in group),flush=True)
if args.validation:
    from IndependentCircle import Independent
    with closing(sqlite3.connect(args.store.resolve(strict=True).as_uri()+"?mode=ro",uri=True,isolation_level=None)) as db:
        extra["independent"]=Independent(args,db,record,used,verify)
CheckFrozen(record)
if revision!=pin(root) or verifier!=pin(args.verifier):
    raise ValueError("changed reader")
with args.output.open("x", encoding="utf-8") as f:
    json.dump(dict(revision=revision,verifier=verifier,baseline=args.baseline,results=results,native_acceptance="not_established",**extra),f,sort_keys=True)
