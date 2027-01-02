import argparse
import json
from hashlib import sha256
from pathlib import Path
import sys
from time import perf_counter

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'re/automation'))

from AffectedReplay.BuildCaseIndex import BuildCaseIndex
from AffectedReplay.SelectRules import SelectRules
from AffectedReplay.IndexCustody import IndexCustody
from AffectedReplay.SubmitSelected import SubmitSelected
from InferenceGrid.Authoring.ReplayRetained import Pin
from NativeAcceptance.Records import ReadBytes


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('snapshot',type=Path)
    parser.add_argument('--rules',required=True,type=Path)
    parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--submit',action='store_true')
    args=parser.parse_args()
    if args.output.exists() or args.output.is_symlink():
        parser.error('select an unused output path')
    started=perf_counter()
    revision=Pin(ROOT,'re/automation')
    snapshot=ReadBytes(args.snapshot)
    rules=ReadBytes(args.rules)
    index=BuildCaseIndex(json.loads(snapshot))
    indexed=perf_counter()
    selection=SelectRules(index,json.loads(rules))
    selected=perf_counter()
    if ReadBytes(args.snapshot)!=snapshot or ReadBytes(args.rules)!=rules or Pin(ROOT,'re/automation')!=revision:
        raise ValueError('selection inputs or implementation changed')
    drifted=IndexCustody(index)
    index["parked"].extend(drifted)
    held={item["run"] for item in drifted}
    selection=[item for item in selection if item["case"]["run"] not in held]
    submission=SubmitSelected(selection,revision) if args.submit else None
    result=dict(index=index,selection=selection,submission=submission,execution_revision=revision,
                index_sha256=sha256(json.dumps(index,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest(),timings=dict(index_seconds=indexed-started,selection_seconds=selected-indexed,
                total_seconds=perf_counter()-started),native_acceptance='not_established')
    with args.output.open('x',encoding='utf-8') as stream:
        json.dump(result,stream,indent=2,allow_nan=False)
    return 3 if index['parked'] or submission and submission['parked'] else 0


if __name__=='__main__':
    sys.exit(main())
