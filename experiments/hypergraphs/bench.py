#!/usr/bin/env python3
"""Deterministic anchored hypergraph experiments. Local-process wall times include parsing/build and solve."""
from pathlib import Path
import random,subprocess,time,csv,re,json,sys,statistics,platform,os
ROOT=Path(__file__).resolve().parent
IPC=ROOT/'bin/IPC-Hypergraph'; BASE=ROOT/'bin/INC-NO-NEST-Hypergraph'
def generate(n,m,mode,eps,seed_pct,local_fraction,rmin,rmax,weighted,k):
 rng=random.Random(67884+k); nv=max(2,int(n*seed_pct));seed=set(rng.sample(range(n),nv)); seed_list=sorted(seed)
 q=[rng.randint(1,5) if weighted else 1 for _ in range(n)]
 edge_lines=[];inc=0
 for ei in range(m):
  rank=rng.randint(rmin,rmax)
  if local_fraction and rng.random()<local_fraction and rank<=nv:
   vs=sorted(rng.sample(seed_list,rank))
  else:vs=sorted(rng.sample(range(n),rank))
  b=rng.randint(1,5) if weighted else 1
  edge_lines.append(f'{b} {rank} '+' '.join(str(v+1) for v in vs));inc+=rank
 s=f'{n} {m} {inc} {mode} {eps[0]} {eps[1]}\n'
 s+=''.join(f'{q[v]} {int(v in seed)}\n' for v in range(n))
 s+='\n'.join(edge_lines)+'\n'
 return s,inc
CONFIGS=[
 # name,n,m,mode,epsilon,seedfraction,seed-pure-edge fraction,minrank,maxrank,weighted
 ('uniform5_n300',300,900,5,(0,1),.25,0,2,5,False),
 ('uniform6_n300',300,900,6,(0,1),.25,0,2,5,False),
 ('anchored5_n300',300,1200,5,(1,1),.30,.35,3,6,False),
 ('anchored6_n300',300,1200,6,(1,1),.30,.35,3,6,False),
 ('anchored5_n1000',1000,4000,5,(1,2),.20,.30,3,7,False),
 ('anchored6_n1000',1000,4000,6,(1,2),.20,.30,3,7,False),
 ('weighted5_n1000',1000,4000,5,(1,1),.25,.25,3,6,True),
 ('weighted6_n1000',1000,4000,6,(1,1),.25,.25,3,6,True),
 ('anchored5_n3000',3000,12000,5,(1,1),.10,.35,3,6,False),
 ('anchored6_n3000',3000,12000,6,(1,1),.10,.35,3,6,False),
 ('weighted5_n3000',3000,12000,5,(2,1),.12,.40,3,6,True),
 ('weighted6_n3000',3000,12000,6,(2,1),.12,.40,3,6,True),
 ('anchored5_n7000',7000,28000,5,(1,1),.12,.40,3,6,False),
 ('anchored6_n7000',7000,28000,6,(1,1),.12,.40,3,6,False),
]
def execute(prog,inp,output_name,flags=[]):
 start=time.perf_counter()
 with inp.open('r') as f:
  p=subprocess.run([str(prog),*flags],stdin=f,text=True,capture_output=True,timeout=180)
 elapsed=time.perf_counter()-start
 output_name.write_text(p.stdout+'\n--- STDERR ---\n'+p.stderr)
 if p.returncode:raise RuntimeError(f'FAIL {inp} {prog} {p.returncode} {p.stderr[:400]} {p.stdout[-300:]}')
 x=re.search(r'^s ADSH_RATIO ([\d.eE+-]+)',p.stdout,re.M) if prog==IPC else re.search(r'^RESULT ([\d.eE+-]+)',p.stdout,re.M)
 if not x:raise RuntimeError('missing result '+p.stdout[-300:])
 it=re.search(r'iterations=(\d+)',p.stdout)
 return elapsed,float(x.group(1)),int(it.group(1)) if it else 0

def main():
 runs=int(sys.argv[1]) if len(sys.argv)>1 else 3
 rows=[];outdir=ROOT/'results';outdir.mkdir(exist_ok=True); (outdir/'logs').mkdir(exist_ok=True);(ROOT/'instances').mkdir(exist_ok=True)
 for j,cfg in enumerate(CONFIGS):
  name,n,m,mode,eps,seedpct,lf,rankl,rankh,w=cfg
  inp=ROOT/'instances'/f'{name}.txt'
  inpdata,inc=generate(n,m,mode,eps,seedpct,lf,rankl,rankh,w,j)
  inp.write_text(inpdata)
  a=[];b=[]
  for r in range(runs):
   # Alternate invocation order to limit systematic cache effects.
   ordering=[('ipc',IPC,['--accuracy','8']),('repeated',BASE,[])]
   if r%2:ordering.reverse()
   sample={}
   for label,prog,args in ordering:
    secs,val,its=execute(prog,inp,outdir/'logs'/f'{name}_{label}_{r}.log',args)
    sample[label]=(secs,val,its)
   ta,va,ia=sample['ipc'];tb,vb,ib=sample['repeated']
   if abs(va-vb)>max(1e-7,1e-8*max(abs(va),abs(vb))):
     raise AssertionError((name,va,vb))
   rows.append({'instance':name,'mode':mode,'n':n,'m':m,'incidences':inc,'eps':f'{eps[0]}/{eps[1]}','weighted':w,
     'trial':r,'ipc_wall_s':ta,'repeated_wall_s':tb,'ipc_density':va,'repeated_density':vb,
     'ipc_iterations':ia,'repeated_iterations':ib,'slowdown':tb/ta})
   a.append(ta);b.append(tb)
  print(f'{name:24} n={n:6} m={m:7} IPC={statistics.median(a)*1000:8.2f}ms repeated={statistics.median(b)*1000:8.2f}ms ratio={statistics.median(b)/statistics.median(a):6.2f}x',flush=True)
 with (outdir/'raw_trials.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 grouped=[]
 for cfg in CONFIGS:
  key=cfg[0]; rr=[row for row in rows if row['instance']==key]
  ai=statistics.median(x['ipc_wall_s'] for x in rr);bi=statistics.median(x['repeated_wall_s'] for x in rr)
  grouped.append({'instance':key,'mode':rr[0]['mode'],'vertices':rr[0]['n'],'hyperedges':rr[0]['m'],'incidences':rr[0]['incidences'],
    'epsilon':rr[0]['eps'],'weighted':rr[0]['weighted'],'ipc_wall_median_s':ai,'repeated_wall_median_s':bi,'slowdown':bi/ai,
    'density':rr[0]['ipc_density'],'ipc_iterations':rr[0]['ipc_iterations'],'repeated_iterations':rr[0]['repeated_iterations']})
 with (outdir/'summary.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(grouped[0]));w.writeheader();w.writerows(grouped)
 meta={'date_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'platform':platform.platform(),
 'python':sys.version.split()[0],'compiler':'g++ -O3 -DNDEBUG; gcc -O3',
 'runs':runs,'timing':'subprocess wall clock for both, includes input loading, solver build and stdout'}
 (outdir/'metadata.json').write_text(json.dumps(meta,indent=2))
 print('OVERALL',len(grouped),'median slowdown',statistics.median(x['slowdown'] for x in grouped),flush=True)
if __name__=='__main__':main()
