import glob,random,re,sys,json,os
random.seed(7)
files=[]
for run in ['Run13','Run17','Run19','Run20','Run21','Run22']:
    files+=[f for f in glob.glob(f'D:/Cg27A/{run}/NativeAttempts/*/Capture/*/*/*.SLDPRT') if not os.path.basename(f).startswith('~$')]
fam={}
for f in files:
    k=re.sub(r'^P\d+-','',os.path.basename(f)); fam.setdefault(k,[]).append(f)
pick=[]
for k,v in sorted(fam.items()):
    pick+=random.sample(v,min(2,len(v)))
random.shuffle(pick)
json.dump(pick[:int(sys.argv[1])],open(sys.argv[2],'w'))
print(len(files),'files',len(fam),'families',min(len(pick),int(sys.argv[1])),'picked')
