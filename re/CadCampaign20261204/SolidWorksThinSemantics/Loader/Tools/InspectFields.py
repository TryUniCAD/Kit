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
exports=json.loads((root/'Exports.private.json').read_text());names={v[1]:v[0] for v in exports}
targets={0x9e1f70:'ThinSpec.Serialize',0x9d0570:'ExtruThin.Serialize'}
for n,r,v in exports:
 if '@moThinSpec_c@@' in n and (n.startswith('?get') or n.startswith('?isCap') or n.startswith('?setDirection')):targets[r]=n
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

results=[]
for rva,name in targets.items():
 bounds=next(((s,e) for s,e,u in functions if s<=rva<e),None)
 if bounds is None:bounds=(rva,rva+128)
 start,end=bounds
 if end-rva>20000:raise ValueError('Unbounded function')
 data=raw[RvaToFile(secs,rva):RvaToFile(secs,rva)+(end-rva)];state={'rcx':'this','rdx':'archive'};events=[];private=[]
 for ins in md.disasm(data,base+rva):
  private.append(f'{ins.address-base:08x} {ins.mnemonic} {ins.op_str}')
  operands=[expr(ins,o,state) for o in ins.operands]
  for oi,op in enumerate(ins.operands):
   if op.type==CS_OP_MEM and op.mem.base and canonical(ins.reg_name(op.mem.base)) in state and 'this' in state[canonical(ins.reg_name(op.mem.base))]:events.append({'site_rva':hex(ins.address-base),'kind':'receiver_field_access','field_expression':operands[oi],'width':op.size,'operand_position':oi,'operation':ins.mnemonic})
  if ins.mnemonic=='jmp':events.append({'site_rva':hex(ins.address-base),'kind':'terminal_jump','arguments':operands})
  if ins.mnemonic.startswith('j') and ins.operands and ins.operands[0].type==CS_OP_IMM:events.append({'site_rva':hex(ins.address-base),'kind':'branch','condition':ins.mnemonic,'destination_rva':hex(ins.operands[0].imm-base)})
  if ins.mnemonic.startswith('call'):
   if ins.operands[0].type==CS_OP_IMM:
    dest=ins.operands[0].imm-base;target=names.get(dest,hex(dest))
    p=RvaToFile(secs,dest)
    if p is not None and raw[p:p+2]==b'\xff\x25':iat=dest+6+struct.unpack_from('<i',raw,p+2)[0];target=imports.get(iat,target)
   elif ins.operands[0].type==CS_OP_MEM and ins.operands[0].mem.base==41:
    iat=ins.address+ins.size+ins.operands[0].mem.disp-base;target=imports.get(iat,operands[0])
   else:target=operands[0]
   events.append({'site_rva':hex(ins.address-base),'kind':'call','target':target,'arguments':{v:state.get(v,'unknown') for v in ('rcx','rdx','r8','r9')}})
   for reg in ('rcx','rdx','r8','r9','r10','r11'):state.pop(reg,None)
   state['rax']='return:'+str(target)
  elif ins.mnemonic in ('cmp','test'):events.append({'site_rva':hex(ins.address-base),'kind':'condition','arguments':operands})
  elif ins.mnemonic in ('mov','movzx','movsxd','movsx','lea') and len(ins.operands)==2 and ins.operands[0].type==CS_OP_REG:
   state[canonical(ins.reg_name(ins.operands[0].reg))]=('address:' if ins.mnemonic=='lea' else '')+operands[1]
  elif ins.mnemonic=='xor' and len(ins.operands)==2 and ins.operands[0].type==CS_OP_REG and ins.operands[1].type==CS_OP_REG and ins.operands[0].reg==ins.operands[1].reg:state[canonical(ins.reg_name(ins.operands[0].reg))]='0x0'
  elif ins.operands and ins.operands[0].type==CS_OP_REG and ins.mnemonic not in ('push','pop'):
   state.pop(canonical(ins.reg_name(ins.operands[0].reg)),None)
  if ins.mnemonic in ('ret','jmp') and bounds[1]==rva+128:
   end=ins.address-base+ins.size;data=data[:end-rva];break
 out=root/(str(hex(rva))+'.private.asm.txt');out.write_text('\n'.join(private)+'\n')
 results.append({'name':name,'entry_rva':hex(rva),'unwind_start_rva':hex(start),'end_rva':hex(end),'function_sha256':hashlib.sha256(data).hexdigest(),'private_listing_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'events':events})
report={'schema_version':1,'binary_sha256':hashlib.sha256(raw).hexdigest(),'capstone':'5.0.6','method':'bounded original-PE static instruction facts, symbolic argument state is diagnostic and requires branch review','results':results}
(root/'ThinStaticFacts.json').write_text(json.dumps(report,indent=2));print(json.dumps(report|{'results':[v for v in results if v['name']!='ExtruThin.Serialize']}))
