# SPDX-License-Identifier: MIT
"""Compare single-operand diameters against registered native reopen observations."""
from argparse import ArgumentParser
from pathlib import Path
import hashlib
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
args=parser.parse_args()
root=Path.cwd()
here=args.verifier.resolve(strict=True)/"re/automation/InferenceGrid/Authoring/Independent"
sys.path[:0]=[str(here),str(here.parent),str(here.parents[2]),str(root/"src")]
from QualifiedRead import Candidates, CaseEvidence, CheckFrozen, Clean, Pin, ReadBytes, digest
from convert.adapters.solidworks import SldprtArchive
from convert.adapters.solidworks.Core.Native import DecodeNative
from convert.adapters.solidworks.Core.Adapter import ParseDisplay,KInformationStream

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
    if not sk.profiles and diameter.native_value is None and diameter.inch_display_value is not None:
        return dict(source=sample["source"],checkpoint=sample["checkpoint"],held="unresolved inch diameter")
    if not any(x.kind=="circle" for x in sk.profiles):
        return dict(source=sample["source"],checkpoint=sample["checkpoint"],held="no circle profile",diameter=diameter.value_mm)
    profile,=[x for x in sk.profiles if x.kind=="circle"]
    if len(diameter.operands)!=1 or diameter.native_role!="driving" or diameter.native_value is None or profile.parameter_name!=diameter.name:
        return dict(source=sample["source"],checkpoint=sample["checkpoint"],held="unbound diameter")
    radius=entity["radius_mm"]
    for measured in (diameter.native_value*500,diameter.value_mm/2,profile.coordinates[2]):
        if not math.isclose(radius,measured,rel_tol=1e-12):
            raise ValueError("radius mismatch")
    transform=obs["model_to_sketch_transform"]
    world=entity["center_world_mm"]
    expected=tuple(sum(world[r]*transform[r*3+c] for r in range(3))*transform[12]+transform[9+c]*1000 for c in range(3))
    if not math.dist((*point.coordinates_mm,0),expected)<1e-8:
        raise ValueError("center mismatch")
    return dict(source=sample["source"],checkpoint=sample["checkpoint"],radius=radius,center=point.coordinates_mm,locus=point.locus)

revision=pin(root)
verifier=pin(args.verifier)
with closing(sqlite3.connect(args.store.resolve(strict=True).as_uri()+"?mode=ro",uri=True)) as db:
    record=json.loads(db.execute("SELECT payload FROM frozen WHERE identity=?",(args.baseline,)).fetchone()[0])
if digest(record)!=args.baseline:
    raise ValueError("changed baseline")
CheckFrozen(record)
groups,_,_=Candidates(json.loads(ReadBytes(Path(record["supervisor"]).parent/"Status.json")),None)
results={}
for recipe in ("hole-simple","extrude-up-to"):
    rows=[r for g in groups.values() for r in g if r[2]["case"]["recipe"]==recipe]
    if not rows:
        raise ValueError("missing retained cases")
    results[recipe]={r[1]:[verify(s) for s in CaseEvidence(r)["samples"]] for r in rows}
    print(recipe,len(rows),flush=True)
CheckFrozen(record)
if revision!=pin(root) or verifier!=pin(args.verifier):
    raise ValueError("changed reader")
with args.output.open("x", encoding="utf-8") as f:
    json.dump(dict(revision=revision,verifier=verifier,baseline=args.baseline,results=results,native_acceptance="not_established"),f,sort_keys=True)
