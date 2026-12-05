import pathlib,sys,json,hashlib
r=pathlib.Path('C:/Users/sshuser/AppData/Local/Temp/KitThinLoader20261204');sys.path[:0]=[str(r),str(r/'OpenSourcePackages')]
from Pemap import Sections
from Exports import RvaToFile
from capstone import Cs,CS_ARCH_X86,CS_MODE_64,CS_OP_REG,CS_OP_MEM,CS_OP_IMM
b=pathlib.Path('C:/Program Files/SOLIDWORKS Corp/SOLIDWORKS (3)/sldmodu.dll').read_bytes();assert hashlib.sha256(b).hexdigest()=='2201734ebe0106efde5a93e306067b4b5e2fdb0ba70bf38ce9a59242b283cb99';base,sections=Sections(b);md=Cs(CS_ARCH_X86,CS_MODE_64);md.detail=True;out=[]
for addr,name in [(0x16df7d0,'setDriven'),(0x16df800,'setDriving'),(0x14d780,'isDriven')]:
 p=RvaToFile(sections,addr);state={};facts=[]
 for ins in md.disasm(b[p:p+64],base+addr):
  ops=ins.operands
  def reg(o):
   n=ins.reg_name(o.reg);return {'ax':'rax','eax':'rax','al':'rax','cx':'rcx','ecx':'rcx'}.get(n,n)
  if ins.mnemonic=='mov' and len(ops)==2 and ops[0].type==CS_OP_REG:state[reg(ops[0])]=ops[1].imm if ops[1].type==CS_OP_IMM else state.get(reg(ops[1])) if ops[1].type==CS_OP_REG else None
  elif ins.mnemonic=='xor' and len(ops)==2 and ops[0].type==ops[1].type==CS_OP_REG and ops[0].reg==ops[1].reg:state[reg(ops[0])]=0
  if ins.mnemonic in ('cmp','mov') and len(ops)==2 and ops[0].type==CS_OP_MEM and ops[0].mem.disp==0x68:
   value=ops[1].imm if ops[1].type==CS_OP_IMM else state.get(reg(ops[1])) if ops[1].type==CS_OP_REG else None;facts.append({'site_rva':hex(ins.address-base),'member':'f68','width':ops[0].size,'role':'comparison' if ins.mnemonic=='cmp' else 'assignment','constant':value})
  if ins.mnemonic in ('ret','jmp','call'):break
 out.append({'method':name,'entry_rva':hex(addr),'field_facts':facts})
print(json.dumps({'binary_sha256':hashlib.sha256(b).hexdigest(),'bounded_methods':out}))
