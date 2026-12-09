import argparse
import functools
import importlib.util
from pathlib import Path
import runpy
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--native-root',required=True,type=Path)
    parser.add_argument('--admission',required=True,type=Path)
    parser.add_argument('--admission-sha256',required=True)
    options, arguments = parser.parse_known_args()
    sys.path[:0]=[str(ROOT/'re/automation'),str(ROOT/'src')]
    from Investigator.Storage import read,digest,git
    raw=options.admission.read_bytes()
    if digest(raw)!=options.admission_sha256:raise ValueError('supervisor admission changed before dispatch')
    receipt=read(options.admission)
    folder=options.admission.parent/'ControllerAdmissions'/receipt['admission_sha256']
    authority_path=folder/'Authority.json'
    authority=read(authority_path)
    overlay=receipt['supervisor_overlay']
    if (digest(authority_path.read_bytes())!=receipt['admission_sha256'] or authority.get('supervisor_overlay')!=overlay
        or read(folder/'Receipt.json')!=receipt or overlay['root']!=str(ROOT)
        or git(ROOT,'rev-parse','HEAD')!=overlay['revision']
        or git(ROOT,'status','--porcelain','--untracked-files=no','--','re/automation','src','tools')
        or str(options.native_root)!=authority['native_root']
        or git(options.native_root,'rev-parse','HEAD')!=overlay['native_worker_revision']):
        raise ValueError('supervisor overlay lacks exact source and native custody authority')
    if git(options.native_root,'status','--porcelain','--untracked-files=no','--','re/automation','src','tools'):
        raise ValueError('original native executor has modified pinned bytes')
    sys.path[:0]=[str(options.native_root/'re/automation'),str(options.native_root/'src')]
    from InferenceGrid import CatalogueBatch
    spec=importlib.util.spec_from_file_location('AdmittedCatalogueBatch',ROOT/'re/automation/InferenceGrid/CatalogueBatch.py')
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    CatalogueBatch.RunSupervisor=functools.partial(module.RunSupervisor,SupervisorRoot=ROOT,OverlayAdmission=receipt)
    script=options.native_root/'re/automation/InferenceGrid/RunFeatureCatalogue.py'
    sys.argv=[str(script),*(arguments[1:] if arguments[:1]==['--'] else arguments)]
    runpy.run_path(str(script),run_name='__main__')


if __name__=='__main__':
    main()
