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
args=parser.parse_args()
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
    archive=SldprtArchive.from_bytes(sample['raw'])
    data=archive.streams['Contents/Config-0-ResolvedFeatures']
    def parse(raw):
        model=DecodeNative(archive.streams['swXmlContents/KeyWords'],raw,Display=ParseDisplay(archive.get(KInformationStream)))
        sk,=[x for x in model.sketches if x.name=='RecipeProfile']
        return sk
    sk=parse(data)
    if not any(p.CheckedArc for p in sk.profiles):return
    dim,=[d for d in sk.dimensions if d.kind=='diameter']
    display=ParseDisplay(archive.get(KInformationStream))
    key=str(len(sk.markers))+'-'+display.UnitName
    if key in challenges:return
    center,seam=sk.markers[:2]
    arc=sk.markers[-1].offset
    op,=dim.operands
    repeated=data.index(struct.pack('<HHii',op.kind_code,0,-1,0),op.offset+12,sk.native_end)
    probes={
        'count':(center.offset-14,'i',1),
        'seam_owner':(seam.offset+105,'i',5),
        'seam_coord':(seam.offset+66,'d',.077),
        'arc_count':(arc-14,'i',2),
        'orientation':(arc+80,'i',-1),
        'center_slot':(arc+84,'H',1),
        'schema':(arc+138,'H',2),
        'scalar':(dim.native_offset,'d',dim.native_value+0.001),
        'handle_class':(op.offset,'H',op.kind_code+1),
        'handle_slot':(op.offset+2,'H',1),
        'second_reference':(repeated,'H',op.kind_code+1),
        'inactive_slot':(op.offset+31,'i',1),
    }
    for name,(offset,fmt,value) in probes.items():
        edited=bytearray(data)
        struct.pack_into('<'+fmt,edited,offset,value)
        candidate=parse(bytes(edited))
        if any(p.CheckedArc for p in candidate.profiles):raise ValueError((key,name))
    challenges[key]=dict(checkpoint=sample['checkpoint'],source=sample['source'],probes=list(probes))
    print(key,len(probes),flush=True)
challenges={}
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
    for r in rows:
        for sample in CaseEvidence(r)['samples']:verify(sample)
        if recipe=='hole-simple' and len(challenges)>=2:break
        if recipe=='extrude-up-to' and len(challenges)>=4:break
CheckFrozen(record)
if revision!=pin(root) or verifier!=pin(args.verifier) or set(challenges)!={'4-in','4-mm','5-in','5-mm'}:
    raise ValueError("changed pin or missing layout")
with args.output.open('x',encoding='utf-8') as f:json.dump(dict(revision=revision,challenges=challenges),f,indent=2)
