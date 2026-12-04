import argparse
from hashlib import sha256
import importlib
import json
from pathlib import Path
import sys

P=argparse.ArgumentParser();P.add_argument('--root',type=Path,required=True);P.add_argument('--capture',type=Path,required=True);A=P.parse_args();sys.path.insert(0,str(A.root/'src'))
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from convert.adapters.solidworks.Core.TypedResolved.IndexFeatures import IndexFeatures
from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass

rows=[]
for name in ('A.SLDPRT','E.SLDPRT','B.SLDPRT'):
 path=A.capture/name;raw=path.read_bytes();archive=SldprtArchive.from_bytes(raw);link=ReadNativeLink(archive,0,ReadSource=True);plane=IndexFeatures(link)[36];geometry=plane.FieldsValue['f6f8'];target=geometry.FieldsValue['f90']['f58'];module=importlib.import_module('convert.adapters.solidworks.Archive.Resolved.ReadResolvedMut');original=module.ReadBodyMut;mutated=[];error_type='None';error_hash=None
 def wrong_parent(context,reader,node):
  original(context,reader,node)
  if node.IndexValue==target.IndexValue:mutated.append((node,node.ClassValue));node.ClassValue=RuntimeClass('moNodeName_c',1)
 try:
  module.ReadBodyMut=wrong_parent
  try:ReadNativeLink(archive,0,ReadSource=True)
  except Exception as error:
   error_type=type(error).__name__ if type(error).__name__ in ('BodyUnsupported','ValueError','TypeError','KeyError','IndexError') else 'other';error_hash=sha256(str(error).encode()).hexdigest()
 finally:
  module.ReadBodyMut=original
  for node,descriptor in mutated:node.ClassValue=descriptor
 if path.read_bytes()!=raw:raise ValueError('Original input changed')
 rows.append({'case_label':name,'mutation_count':len(mutated),'actual_guard_exception_type':error_type,'actual_guard_message_sha256':error_hash,'expected_message_sha256':sha256('plane wrapper requires its actual datum'.encode()).hexdigest(),'prefixed_expected_message_sha256':sha256('unsupported SOLIDWORKS native field path plane wrapper requires its actual datum'.encode()).hexdigest(),'object_indices':{'selected_plane':plane.IndexValue,'geometry':geometry.IndexValue,'target_reference':target.IndexValue}})
print(json.dumps({'schema_version':1,'native_calls':0,'raw_cad_egress':False,'full_document_json_egress':False,'samples':rows},sort_keys=True))
