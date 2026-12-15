#!/usr/bin/env python3
from pathlib import Path
import argparse,hashlib,json
P=argparse.ArgumentParser();P.add_argument('input');P.add_argument('vertices');A=P.parse_args()
f=Path(A.input);it=iter(map(int,f.read_text().split()));n=next(it);m=next(it);L=next(it);mode=next(it);en=next(it);ed=next(it)
q=[];seed=[]
for i in range(n):q.append(next(it));seed.append(next(it))
selected={int(x)-1 for x in Path(A.vertices).read_text().split()}
assert all(0<=v<n for v in selected)
induced=0;benefit=0;deg=[0]*n;fdeg=[0.]*n;count2=0;count3=0;incidences=0
for _ in range(m):
 b=next(it);k=next(it);e=[next(it)-1 for j in range(k)];incidences+=k
 if k==2:count2+=1
 else:count3+=1
 if all(v in selected for v in e):induced+=1;benefit+=b
 for v in e:deg[v]+=1;fdeg[v]+=1/k
assert incidences==L
selected_denominator=sum(q[v] for v in selected)
penalized=sum((deg[v]/2 if mode==5 else fdeg[v]) for v in selected if not seed[v])*en/ed
value=(benefit-penalized)/selected_denominator
print(json.dumps(dict(dataset=f.name,mode=mode,epsilon=f'{en}/{ed}',n=n,m=m,incidences=L,rank2=count2,rank3plus=count3,selected_vertices=len(selected),induced_hyperedges=induced,unpenalized_numerator=benefit,penalty=penalized,denominator=selected_denominator,exact_objective_value_evaluated=value),indent=2))
