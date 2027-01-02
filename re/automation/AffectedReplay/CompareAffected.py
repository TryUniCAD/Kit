import argparse
import json
from pathlib import Path
import sys
import sqlite3

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'re/automation'))

from AffectedReplay.AcceptedJob import AcceptedJob
from AffectedReplay.AttachComparison import AttachComparison
from InferenceGrid.Authoring.ReplayRetained import Pin
from NativeAcceptance.Records import ReadBytes


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('selection',type=Path)
    parser.add_argument('--comparisons',required=True,type=Path)
    parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args()
    if args.output.exists() or args.output.is_symlink():
        parser.error('select an unused output path')
    revision=Pin(ROOT,'re/automation')
    selection=json.loads(ReadBytes(args.selection))
    if selection['submission'] is None:
        parser.error('comparison replay requires submitted decoder jobs')
    submitted=[]
    seen=set()
    parked=[]
    for previous in json.loads(ReadBytes(args.comparisons)):
        try:
            store=Path(previous['store']).resolve(strict=True)
            replacements={row['source_decoder']:row['job']['id'] for row in selection['submission']['submitted']
                          if (Path(row['run'])/'Store').resolve()==store}
            _,spec,_=AcceptedJob(store,previous['job'])
            parents={v['dependency'] for k,v in spec['inputs'].items()
                     if k in {'first','second'} and isinstance(v,dict)}
            if not (parents & replacements.keys()):
                continue
            job=AttachComparison(store,previous['job'],replacements,revision)
            if (str(store),job['id']) not in seen:
                submitted.append(dict(store=str(store),job=job,previous=previous['job']['id']))
                seen.add((str(store),job['id']))
        except (ValueError,OSError,KeyError,TypeError,sqlite3.Error) as error:
            parked.append(dict(previous=previous,reason=str(error)))
    with args.output.open('x',encoding='utf-8') as stream:
        json.dump(dict(submitted=submitted,parked=parked,execution_revision=revision,native_acceptance='not_established'),stream,indent=2)
    return 3 if parked else 0


if __name__=='__main__':
    sys.exit(main())
