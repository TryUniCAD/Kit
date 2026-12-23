import pathlib,sys,json,struct,hashlib
root=pathlib.Path('C:/Users/sshuser/AppData/Local/Temp/KitThinLoader20261204');sys.path[:0]=[str(root),str(root/'OpenSourcePackages')]
from Pemap import Sections
from Exports import RvaToFile
from capstone import Cs,CS_ARCH_X86,CS_MODE_64,CS_OP_REG,CS_OP_MEM,CS_OP_IMM
path=pathlib.Path('C:/Program Files/SOLIDWORKS Corp/SOLIDWORKS (3)/sldmodu.dll');raw=path.read_bytes()
if hashlib.sha256(raw).hexdigest()!='2201734ebe0106efde5a93e306067b4b5e2fdb0ba70bf38ce9a59242b283cb99':raise ValueError('DLL differs')
base,secs=Sections(raw);pe=struct.unpack_from('<I',raw,60)[0];dd=pe+24+112;imports={}
imp_rva,imp_size=struct.unpack_from('<II',raw,dd+8)
for off in range(RvaToFile(secs,imp_rva),RvaToFile(secs,imp_rva)+imp_size,20):
 orig,stamp,chain,namer,first=struct.unpack_from('<5I',raw,off)
 if not orig and not namer:break
 n=RvaToFile(secs,namer);dll=raw[n:raw.index(b'\0',n)].decode()
 for i in range(10000):
  val=struct.unpack_from('<Q',raw,RvaToFile(secs,orig or first)+i*8)[0]
  if not val:break
  if val>>63:name='ordinal'+str(val&0xffff)
  else:
   n=RvaToFile(secs,val)+2;name=raw[n:raw.index(b'\0',n)].decode()
  imports[first+i*8]=dll+'!'+name
pdata=next(s for s in secs if s[0]=='.pdata');functions=[struct.unpack_from('<III',raw,pdata[3]+i) for i in range(0,pdata[4]-11,12)]
exports=json.loads((root/'OffsetExports.private.json').read_text());names={v[1]:v[0] for v in exports}
md=Cs(CS_ARCH_X86,CS_MODE_64);md.detail=True

def canonical(n):
 if n is None:return ''
 aliases={'ecx':'rcx','edx':'rdx','eax':'rax','ebx':'rbx','edi':'rdi','esi':'rsi','ebp':'rbp','esp':'rsp'}
 return aliases.get(n,n[:-1] if n.startswith('r') and n.endswith(('d','w','b')) else n)

def expr(ins,op,state):
 if op.type==CS_OP_REG:return state.get(canonical(ins.reg_name(op.reg)),ins.reg_name(op.reg))
 if op.type==CS_OP_IMM:return hex(op.imm)
 if op.type==CS_OP_MEM:
  b=canonical(ins.reg_name(op.mem.base));index=ins.reg_name(op.mem.index);disp=op.mem.disp
  if b=='rip':return 'absolute:'+hex(ins.address+ins.size+disp-base)
  return 'memory:'+state.get(b,b)+'+'+hex(disp)+(('+'+index+'*'+str(op.mem.scale)) if index else '')
 return 'other'


from collections import deque

inventory=json.loads((root/'OffsetWrapperInventory.json').read_text())
if inventory['sha256']!=hashlib.sha256(raw).hexdigest():raise ValueError('Wrapper inventory binary differs')
targets={0x11a2460:'FacePlane.ConstraintType'}
found=set()
for item in inventory['classes']:
 if item['class'] not in ('moPlaneRef_w','moPlaneDataRef_w','moRefWrapper_c'):continue
 for descriptor in item['rtti']:
  for locator in descriptor['locators']:
   if locator['receiver_offset']!=0:continue
   for table in locator['tables']:
    targets.setdefault(int(table['serializer_slot5_rva'],16),item['class']+'.Serialize');found.add(item['class'])
if not {'moPlaneRef_w','moRefWrapper_c'}<=found:raise ValueError('Required wrapper RTTI not found')
output=root/'OffsetWrapperFieldFacts.json'
if output.exists():raise ValueError('Use unused field facts output')
results=[]
for start,name in targets.items():
 limit=start+0x3000;queue=deque([(start,{'rcx':'this','rdx':'archive'})]);visited=set();events=[];private=[];outside=[]
 while queue:
  pc,state=queue.popleft()
  while pc not in visited:
   if pc<start or pc>=limit:outside.append(hex(pc));break
   if len(visited)>2400:raise ValueError('Instruction budget exceeded')
   p=RvaToFile(secs,pc)
   if p is None:raise ValueError('Unmapped instruction')
   ins=next(md.disasm(raw[p:p+16],base+pc),None)
   if ins is None:raise ValueError('Decode failure')
   visited.add(pc);private.append(f'{pc:08x} {ins.mnemonic} {ins.op_str}');operands=[expr(ins,o,state) for o in ins.operands]
   for oi,op in enumerate(ins.operands):
    if op.type==CS_OP_MEM and op.mem.base and canonical(ins.reg_name(op.mem.base)) in state and 'this' in state[canonical(ins.reg_name(op.mem.base))]:
     events.append({'site_rva':hex(pc),'kind':'receiver_field','field_expression':operands[oi],'width':op.size,'access':'write' if oi==0 and ins.mnemonic.startswith(('mov','set')) else 'address' if ins.mnemonic=='lea' else 'read'})
   if ins.mnemonic.startswith('call'):
    if ins.operands[0].type==CS_OP_IMM:
     dest=ins.operands[0].imm-base;target=names.get(dest,hex(dest));q=RvaToFile(secs,dest)
     if q is not None and raw[q:q+2]==b'\xff\x25':iat=dest+6+struct.unpack_from('<i',raw,q+2)[0];target=imports.get(iat,target)
    elif ins.operands[0].type==CS_OP_MEM and canonical(ins.reg_name(ins.operands[0].mem.base))=='rip':iat=pc+ins.size+ins.operands[0].mem.disp;target=imports.get(iat,operands[0])
    else:target=operands[0]
    events.append({'site_rva':hex(pc),'kind':'call','target':target,'arguments':{v:state.get(v,'unknown') for v in ('rcx','rdx','r8','r9')}})
    for reg in ('rcx','rdx','r8','r9','r10','r11'):state.pop(reg,None)
    state['rax']='return:'+str(target)
   elif ins.mnemonic in ('cmp','test'):events.append({'site_rva':hex(pc),'kind':'comparison' if ins.mnemonic=='cmp' else 'bit_test','arguments':operands})
   elif ins.mnemonic in ('mov','movzx','movsxd','movsx','lea') and len(ins.operands)==2 and ins.operands[0].type==CS_OP_REG:state[canonical(ins.reg_name(ins.operands[0].reg))]=('address:' if ins.mnemonic=='lea' else '')+operands[1]
   elif ins.mnemonic=='xor' and len(ins.operands)==2 and ins.operands[0].type==CS_OP_REG and ins.operands[1].type==CS_OP_REG and ins.operands[0].reg==ins.operands[1].reg:state[canonical(ins.reg_name(ins.operands[0].reg))]='0x0'
   elif ins.operands and ins.operands[0].type==CS_OP_REG and ins.mnemonic not in ('push','pop'):state.pop(canonical(ins.reg_name(ins.operands[0].reg)),None)
   if ins.mnemonic.startswith('call') and target=='mfc140u.dll!ordinal2342':break
   if ins.mnemonic in ('int3','ud2'):break
   if ins.mnemonic.startswith('j'):
    if ins.operands[0].type!=CS_OP_IMM:outside.append('indirect:'+hex(pc));break
    dest=ins.operands[0].imm-base
    events.append({'site_rva':hex(pc),'kind':'branch_edge','conditional':ins.mnemonic!='jmp','destination_rva':hex(dest)})
    queue.append((dest,state.copy()))
    if ins.mnemonic=='jmp':break
   if ins.mnemonic.startswith('ret'):break
   pc+=ins.size
 listing=root/(name.replace('.','_')+'.wrapper.private.asm.txt')
 if listing.exists():raise ValueError('Use unused private listing')
 listing.write_text('\n'.join(private)+'\n')
 results.append({'name':name,'entry_rva':hex(start),'bounded_upper_rva':hex(limit),'instructions_visited':len(visited),'unresolved_external_branches':outside,'private_listing_sha256':hashlib.sha256(listing.read_bytes()).hexdigest(),'events':sorted(events,key=lambda v:int(v['site_rva'],16))})
report={'schema_version':1,'inspector_sha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),'binary_sha256':hashlib.sha256(raw).hexdigest(),'method':'bounded matching-PE static field/call facts; symbolic state and branch domains require correlation','capstone':'5.0.6','raw_listing_egress':False,'native_calls':0,'results':results}
output.write_text(json.dumps(report,indent=2));print(json.dumps(report))
