# SPDX-License-Identifier: MIT
"""Inventory assembly dependencies against the pinned sibling set."""
import json,sys,tempfile,unicodedata
from pathlib import Path,PureWindowsPath
from hashlib import sha256
root=Path.cwd()
sys.path[:0]=[str(root/"src"),str(root/"re/automation")]
from SolidworksReader import load_manifest,read_tree,pinned_asset,read_pinned_blob,open_blob_batch,assembly_sources,reader_state
from convert.adapters.base import ReadOptions
from convert.adapters.solidworks.Core.Adapter import SldprtArchive,DecodeNativeAsm,ComponentFile,ResolvedPath
def require(value):
    if not value:raise ValueError("unexpected assembly resolution")
manifest,raw=load_manifest(root/"re/automation/Corpus.json")
entries=read_tree(root,manifest["source_revision"])
before=reader_state(root)
report={}
with open_blob_batch(root) as process:
    for item in manifest["assets"]:
        if item.get("format")!="sldasm":continue
        asset=pinned_asset(manifest,entries,item["path"])
        model=DecodeNativeAsm(SldprtArchive.from_bytes(read_pinned_blob(process,asset)),include_tessellation=False)
        recovered=[]
        missing=[]
        exact=0
        with tempfile.TemporaryDirectory() as work:
            folder=Path(work).resolve()
            (_,labels,pins),_=assembly_sources(manifest,entries,process,asset,folder)
            opts=ReadOptions(values={"component_search_root":str(folder)})
            index=ComponentFile("",opts)
            for d in model.definitions:
                if d.object_id==model.root_definition_id:continue
                name=PureWindowsPath(d.source_path).name
                target=ResolvedPath(d.source_path,index)
                if target is None:
                    missing.append(dict(id=d.object_id,name=name,kind=d.document_type))
                    continue
                logical=labels[target]
                require(sha256(target.read_bytes()).hexdigest()==pins[logical]["sha256"])
                if name.casefold()==target.name.casefold():
                    exact+=1
                else:
                    require(unicodedata.normalize("NFC",name.casefold())==unicodedata.normalize("NFC",target.name.casefold()))
                    recovered.append(dict(id=d.object_id,reference=name,source=logical,sha256=pins[logical]["sha256"]))
            if recovered:
                one=recovered[0]
                name=one["reference"]
                candidate=ResolvedPath(name,index)
                # A second directory supplies an equally good basename until the native path distinguishes them.
                other=folder/"second"
                other.mkdir()
                alt=other/name
                alt.write_bytes(candidate.read_bytes())
                changed=ComponentFile("",opts)
                require(ResolvedPath(name,changed) is None)
                require(ResolvedPath("second/"+name,changed)==alt.resolve())
        report[asset["path"]]=dict(exact=exact,recovered=recovered,missing=missing)
        print(len(report),exact,len(recovered),len(missing),flush=True)
require(before==reader_state(root) and raw==(root/"re/automation/Corpus.json").read_bytes() and report)
with Path(sys.argv[1]).open("x",encoding="utf-8") as f:
    json.dump(dict(revision=before[2],manifest=sha256(raw).hexdigest(),assemblies=report),f,indent=2,sort_keys=True)
