# SPDX-License-Identifier: MIT
"""Compare typed construction lines against registered native reopen observations."""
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
from convert.adapters.solidworks.Core.Adapter import SketchMarkers

def pin(work):
    revision=Pin(work)
    Clean(work,revision)
    if subprocess.check_output(["git","-C",work,"status","--porcelain","--","src"]):
        raise ValueError("dirty reader")
    return revision

def verify(sample):
    archive=SldprtArchive.from_bytes(sample["raw"])
    model=DecodeNative(archive.streams["swXmlContents/KeyWords"],archive.streams["Contents/Config-0-ResolvedFeatures"])
    sk,=model.sketches
    obs,=sample["native"]["sketches"]
    native,=[e for e in obs["entities"] if e["construction"]]
    marker,=[a for a in sk.markers if a.CountedConstruction]
    entity,=[e for e in SketchMarkers(sk,set(),{})[0] if e.attributes.get("line_mode")==2]
    if not (native["type"]==0 and marker.object_index==native["id"][0] and entity.construction and entity.kind.value=="line"):
        raise ValueError("construction owner mismatch")
    transform=obs["model_to_sketch_transform"]
    for end,pt in (("start",entity.geometry.start),("end",entity.geometry.end)):
        point=native[end+"_world_mm"]
        expected=tuple(sum(point[r]*transform[r*3+c] for r in range(3))*transform[12]+transform[9+c]*1000 for c in range(3))
        if not math.dist((pt.x,pt.y,0),expected)<1e-8:
            raise ValueError("endpoint mismatch")
    length=math.dist((entity.geometry.start.x,entity.geometry.start.y),(entity.geometry.end.x,entity.geometry.end.y))
    if not abs(length-native["length_mm"])<1e-8:
        raise ValueError("length mismatch")
    return dict(source=sample["source"],checkpoint=sample["checkpoint"],geometry=hashlib.sha256(json.dumps(native,sort_keys=True).encode()).hexdigest())

revision=pin(root)
verifier=pin(args.verifier)
with closing(sqlite3.connect(args.store.resolve(strict=True).as_uri()+"?mode=ro",uri=True)) as db:
    record=json.loads(db.execute("SELECT payload FROM frozen WHERE identity=?",(args.baseline,)).fetchone()[0])
if digest(record)!=args.baseline:
    raise ValueError("changed baseline")
CheckFrozen(record)
groups,_,_=Candidates(json.loads(ReadBytes(Path(record["supervisor"]).parent/"Status.json")),None)
results={}
for recipe in ("revolve-two-direction","revolve-midplane"):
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
