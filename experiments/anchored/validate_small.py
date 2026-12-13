#!/usr/bin/env python3
"""Small graph anchored fractional/ordinary volume tests vs exhaustive enumeration."""
import csv,itertools,random,subprocess,pathlib,re
from fractions import Fraction
ROOT=pathlib.Path(__file__).resolve().parent
IPC=ROOT/'bin/IPC-DSP'
INC=ROOT/'bin/inc_no_nest_compact_problem7'
rg=random.Random(120600)
checks=[]
for t in range(230):
 n=rg.randint(3,11);edges=[]
 for a in range(n):
  for b in range(a+1,n):
   if rg.random()<(0.13+0.39*rg.random()):edges.append((a,b,rg.randint(1,7)))
 eps=rg.choice([Fraction(0),Fraction(1,2),Fraction(1),Fraction(3,2),Fraction(2)])
 k=rg.randint(1,n);R=set(rg.sample(range(n),k));d=[0]*n
 for a,b,w in edges:d[a]+=w;d[b]+=w
 q=[rg.randint(1,4) if rg.random()<.5 else 1 for i in range(n)]
 scale=2*eps.denominator;rewards=[-eps.numerator*d[i] if i not in R else 0 for i in range(n)]
 data=f'{n} {len(edges)}\n'+''.join(f'{scale*q[i]} {rewards[i]}\n' for i in range(n))+''.join(f'{a+1} {b+1} {scale*w}\n' for a,b,w in edges)
 best=Fraction(-999999,1)
 for mask in range(1,1<<n):
  tot=sum(rewards[i] for i in range(n) if mask>>i&1)
  tot+=sum(scale*w for a,b,w in edges if mask>>a&1 and mask>>b&1)
  denom=sum(scale*q[i] for i in range(n) if mask>>i&1)
  best=max(best,Fraction(tot,denom))
 for method,cmd in [('IPC',[str(IPC),'--weightedEdges','--weightedNodes','--valuedNodes','--accuracy','5']),('INC',[str(INC)])]:
  p=subprocess.run(cmd,input=data,text=True,capture_output=True,timeout=5)
  if p.returncode:raise RuntimeError(f'{t} {method}: {p.stderr} {p.stdout[-500:]}')
  v=float(re.search(r'density\*\s*=\s*([-+0-9.eE]+)',p.stdout).group(1)) if method=='IPC' else float(re.search(r'RESULT\s+([-+0-9.eE]+)',p.stdout).group(1))
  err=abs(v-float(best))
  checks.append(dict(test=t,n=n,m=len(edges),epsilon=str(eps),seed_size=k,weighted_q=int(any(x!=1 for x in q)),method=method,computed=v,exact=float(best),abs_error=err))
  if err>2e-5:raise RuntimeError(f'wrong result test {t} {method}: {v} vs {best} err {err}')
with (ROOT/'results'/'exhaustive_validation.csv').open('w',newline='') as f:
 w=csv.DictWriter(f, list(checks[0]));w.writeheader();w.writerows(checks)
print('PASS',len(checks)//2,'small exact instances,',len(checks),'solver comparisons, maximum error',max(x['abs_error'] for x in checks))
