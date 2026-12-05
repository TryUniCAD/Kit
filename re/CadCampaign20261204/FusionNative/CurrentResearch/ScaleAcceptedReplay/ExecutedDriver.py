import concurrent.futures,hashlib,json,subprocess
from pathlib import Path
root=Path('/private/tmp/KitCadCampaign20261204-1144');output=Path('/private/tmp/KitFusionScaleAcceptedReplay20261204');assert not output.exists();output.mkdir()
revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()
paths=subprocess.check_output(['git','ls-tree','-r','--name-only',revision,'re/CadCampaign20261204/FusionNative/Inputs'],cwd=root,text=True).splitlines();paths=[p for p in paths if p.endswith('.f3d')];assert len(paths)==18
assets=[]
for p in paths:
 data=(root/p).read_bytes();blob=subprocess.check_output(['git','rev-parse',revision+':'+p],cwd=root,text=True).strip()
 assert subprocess.check_output(['git','cat-file','blob',blob],cwd=root)==data
 assets.append({'path':p,'git_blob':blob,'sha256':hashlib.sha256(data).hexdigest(),'size_bytes':len(data),'kind':'native','prefix_hex':data[:16].hex(),'format':'f3d','lineage':'CadCampaign20261204 native verified baseline or driving edit','split':'discovery'})
manifest={'manifest_version':1,'source_revision':revision,'scope':'18 existing native controls; strict results separate from partial research custody; no feature acceptance','assets':assets};manifest_path=output/'Corpus.json';manifest_path.write_text(json.dumps(manifest,indent=2)+'\n')
jobs=[(mode,i,paths[i::4]) for mode in ('strict','strict_then_partial')for i in range(4)]
def run(job):
 mode,i,names=job;destination=output/(mode+str(i));args=[str(root/'.venv/bin/python'),'-m','KitCli','research','--root',str(root),'--offline','fusion','--manifest',str(manifest_path)]
 for name in names:args+=['--asset',name]
 if mode=='strict_then_partial':args+=['--allow-partial']
 args+=['--output',str(destination)];completed=subprocess.run(args,cwd=root,capture_output=True,text=True,timeout=300);(output/(mode+str(i)+'.stdout')).write_text(completed.stdout);(output/(mode+str(i)+'.stderr')).write_text(completed.stderr)
 assert completed.returncode in (0,3),(mode,i,completed.returncode,completed.stderr)
 summary=json.loads((destination/'summary.json').read_text());assert summary['sdk_revision']==revision and summary['counts']['assets']==len(names)
 return {'mode':mode,'shard':i,'exit_code':completed.returncode,'counts':summary['counts'],'summary_sha256':hashlib.sha256((destination/'summary.json').read_bytes()).hexdigest(),'assets':summary['assets'],'sdk_sources_sha256':summary['sdk_sources_sha256'],'tool_sources':summary['tool_sources']}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:results=list(executor.map(run,jobs))
assert len({r['sdk_sources_sha256']for r in results})==1
report={'schema':1,'source_revision':revision,'manifest_sha256':hashlib.sha256(manifest_path.read_bytes()).hexdigest(),'driver_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'parallel_workers':4,'jobs':results,'completed_features':0,'native_acceptance':'not_established'};(output/'Report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'source_revision':revision,'report_sha256':hashlib.sha256((output/'Report.json').read_bytes()).hexdigest(),'jobs':[{'mode':r['mode'],'counts':r['counts'],'exit_code':r['exit_code']}for r in results]}))
