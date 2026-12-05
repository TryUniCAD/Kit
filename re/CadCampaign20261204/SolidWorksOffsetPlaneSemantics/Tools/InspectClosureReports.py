import json
from hashlib import sha256
from pathlib import Path
import sys

ROOT=Path('C:/Users/jdhar/.kit/campaigns/CadCampaign20261204/Sdk-d38d3609-Reference1938')
CAPTURE=Path('C:/Users/jdhar/.kit/campaigns/CadCampaign20261204/ReferencePilot1919/Capture/plane-offset-discovery-0')
sys.path[:0]=[str(ROOT/'src'),str(Path(__file__).resolve().parent)]
from convert.adapters.solidworks.Container.Container import SldprtArchive
from convert.adapters.solidworks.Core.TypedResolved.ReadNativeLink import ReadNativeLink
from ReadOffsetGraph import ReadOffsetGraph


def reports(value):
 return {'completed':value['completed'],'missing_schemas':list(value['missing_schemas']),'provisional_schemas':list(value['provisional_schemas']),'schema_calls':dict(value['schema_calls']),'field_call_count':sum(value['field_calls'].values()),'native_byte_field_count':len(value['native_byte_fields']),'native_byte_fields':[{k:v for k,v in field.items() if k!='typed_values'} for field in value['native_byte_fields']],'semantic_opaque_counter':'not provided by typed body report; grammar completion is not portable semantic completion'}

results=[]
for name in ('A.SLDPRT','E.SLDPRT','B.SLDPRT'):
 path=CAPTURE/name;raw=path.read_bytes();archive=SldprtArchive.from_bytes(raw);link=ReadOffsetGraph(archive)
 try:ReadNativeLink(archive,0,ReadSource=False)
 except ValueError as error:cold={'refused':True,'exception_type':type(error).__name__,'message_sha256':sha256(str(error).encode()).hexdigest()}
 else:cold={'refused':False}
 results.append({'file':name,'source_sha256':sha256(raw).hexdigest(),'config':reports(link.ConfigValue.ReportValue),'resolved':reports(link.ResolvedValue.ReportValue),'root_count':len(link.ResolvedValue.RootsValue),'map_counter':link.ResolvedValue.MapValue.CounterValue,'inherited_map_counter':link.ResolvedValue.MapBase,'resolved_bytes':len(archive.require(link.StreamName)),'eof_verified_by_successful_guarded_reader':True,'cold':cold,'source_after_sha256':sha256(path.read_bytes()).hexdigest()})
print(json.dumps({'schema_version':1,'inspector_sha256':sha256(Path(__file__).read_bytes()).hexdigest(),'research_grammar_sha256':sha256((Path(__file__).resolve().parent/'ReadOffsetGraph.py').read_bytes()).hexdigest(),'sdk_revision':'d38d36090b265ea81e23c3f978336241485cecbd','raw_cad_egress':False,'full_document_json_egress':False,'native_calls':0,'fully_decoded_features':0,'samples':results},sort_keys=True,allow_nan=False))
