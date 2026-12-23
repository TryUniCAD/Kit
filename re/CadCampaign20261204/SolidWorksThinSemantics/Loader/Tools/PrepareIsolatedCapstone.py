import json,pathlib,urllib.request,hashlib,zipfile,sys
root=pathlib.Path('C:/Users/sshuser/AppData/Local/Temp/KitThinLoader20261204');packages=root/'OpenSourcePackages';packages.mkdir(exist_ok=True)
request=urllib.request.Request('https://pypi.org/pypi/capstone/5.0.6/json',headers={'User-Agent':'Kit bounded offline analysis tooling'})
with urllib.request.urlopen(request,timeout=10) as response:meta=json.load(response)
item=next(v for v in meta['urls'] if v['filename']=='capstone-5.0.6-py3-none-win_amd64.whl');expected='761c3deae00b22ac697081cdae1383bb90659dd0d79387a09cf5bdbb22b17064'
if item['digests']['sha256']!=expected or not item['url'].startswith('https://files.pythonhosted.org/'):raise ValueError('Package source differs')
with urllib.request.urlopen(item['url'],timeout=15) as response:raw=response.read(2000000)
if hashlib.sha256(raw).hexdigest()!=expected:raise ValueError('Package digest differs')
wheel=root/item['filename'];wheel.write_bytes(raw)
with zipfile.ZipFile(wheel) as archive:
 for value in archive.infolist():
  target=(packages/value.filename).resolve()
  if not target.is_relative_to(packages.resolve()):raise ValueError('Unsafe package member')
 archive.extractall(packages)
sys.path.insert(0,str(packages));import capstone
inventory=json.loads((root/'Inventory.json').read_text());small={k:v for k,v in inventory.items() if k!='classes'};small['classes']=[v|{'exports':[e for e in v['exports'] if v['class']!='sgSketch' or '?Serialize@sgSketch@@' in e['name']]} for v in inventory['classes']];small['capstone']={'version':capstone.__version__,'wheel_sha256':expected,'isolated':True};(root/'Inventory.sanitized.json').write_text(json.dumps(small,indent=2));print(json.dumps({'capstone_version':capstone.__version__,'wheel_sha256':expected,'package_bytes':len(raw),'inventory_json_bytes':(root/'Inventory.sanitized.json').stat().st_size}))
