import random,subprocess,re,csv,math
from pathlib import Path
P=Path(__file__).parent
IPC=P/'bin/IPC-Hypergraph'; BASE=P/'bin/INC-NO-NEST-Hypergraph'
def instance(n,m,mode,seed,eps=(1,1),rk=(2,5),weighted=False,rng=None):
 r=rng or random.Random(3);qs=[r.randrange(1,5) if weighted else 1 for _ in range(n)];R=set(r.sample(range(n),max(1,round(n*seed))))
 edges=[];low,hi=rk
 for _ in range(m):
  rank=r.randint(low,min(hi,n));verts=tuple(sorted(r.sample(range(n),rank)));benefit=r.randint(1,6) if weighted else 1
  edges.append((benefit,verts))
 inc=sum(len(v) for _,v in edges)
 s=f'{n} {m} {inc} {mode} {eps[0]} {eps[1]}\n'
 s+=''.join(f'{q} {int(v in R)}\n' for v,q in enumerate(qs))
 s+=''.join(f'{b} {len(verts)} '+' '.join(str(v+1) for v in verts)+'\n' for b,verts in edges)
 return s,(qs,R,edges)
def enumer(data,mode,eps):
 qs,R,edges=data;n=len(qs)
 degree=[0.]*n
 for b,verts in edges:
  for v in verts: degree[v]+= 1/(2 if mode==5 else len(verts))
 best=-1e200
 for mask in range(1,1<<n):
  cost=sum(qs[v] for v in range(n) if mask>>v&1)
  val=sum(b for b,verts in edges if all(mask>>v&1 for v in verts))
  val-=(eps[0]/eps[1])*sum(degree[v] for v in range(n) if v not in R and mask>>v&1)
  best=max(best,val/cost)
 return best
def run(prog,s,args=[]):
 p=subprocess.run([str(prog),*args],input=s,text=True,capture_output=True,timeout=10)
 if p.returncode:raise RuntimeError(f'{prog} err: {p.stderr}\n{p.stdout[:400]}')
 m=re.search(r'^s ADSH_RATIO ([+-]?\S+)',p.stdout,re.M) if prog==IPC else re.search(r'^RESULT ([+-]?\S+)',p.stdout,re.M)
 if not m:raise RuntimeError(f'No ratio: {prog}: {p.stdout[:400]}')
 return float(m.group(1))
def main():
 r=random.Random(2134);rows=[]
 for k in range(260):
  n=r.randint(3,10); m=r.randint(1,24);mode=5+k%2
  eps=r.choice([(0,1),(1,2),(1,1),(2,1),(3,2),(3,1)])
  inp,dat=instance(n,m,mode,seed=r.choice([.2,.4,.8]),eps=eps,rk=(2,min(6,n)),weighted=bool(k%3),rng=r)
  truth=enumer(dat,mode,eps)
  vi=run(IPC,inp,['--accuracy','8']);vb=run(BASE,inp)
  if abs(vi-truth)>1e-6 or abs(vb-truth)>1e-8:
   file=P/'instances/FAILED.txt';file.write_text(inp)
   raise AssertionError((k,mode,eps,truth,vi,vb,str(file)))
  rows.append({'id':k,'mode':mode,'n':n,'m':m,'eps':str(eps),'true_ratio':truth,'ipc_ratio':vi,'inc_ratio':vb,'ipc_error':vi-truth,'inc_error':vb-truth})
 with (P/'results/exhaustive_validation.csv').open('w') as f:
  wr=csv.DictWriter(f,fieldnames=rows[0]);wr.writeheader();wr.writerows(rows)
 print('PASS',len(rows),'max IPC error',max(abs(x['ipc_error']) for x in rows),'max baseline error',max(abs(x['inc_error']) for x in rows))
if __name__=='__main__':main()
