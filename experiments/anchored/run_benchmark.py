#!/usr/bin/env python3
"""Graph specialization of Huang Problems 5 and 6 (identical for 2-uniform hypergraphs).
Uses EXACT existing C++ reconstruction of INC-NO-NEST-COMPACT vs original IPC C solver.
All parameters rational and encoded as integer edge weights, rewards and q_i.
Not Huang's original Julia implementation; not general hypergraph experiments.
"""
import csv,hashlib,json,os,pathlib,random,re,statistics,subprocess,time,itertools,math
from fractions import Fraction
ROOT=pathlib.Path(__file__).resolve().parent
IPC=ROOT/'bin/IPC-DSP'
INC=ROOT/'bin/inc_no_nest_compact_problem7'
INST=ROOT/'instances'; RES=ROOT/'results';INST.mkdir(exist_ok=True);RES.mkdir(exist_ok=True)

def generate_graph(n,m,kind,seed):
    rg=random.Random(seed); edges=set()
    if kind=='planted':
        k=max(12,min(110,n//12))
        for a in range(k):
            for b in range(a+1,k):
                if rg.random()<.48: edges.add((a,b))
    while len(edges)<m:
        a,b=rg.randrange(n),rg.randrange(n)
        if a==b:continue
        if a>b:a,b=b,a
        edges.add((a,b))
    return sorted((a,b,rg.randint(1,4)) for a,b in edges)

def instance(n,m,kind,eps,seed_ratio,weighted_q,seed):
    eps=Fraction(str(eps)); edges=generate_graph(n,m,kind,seed)
    rg=random.Random(seed+9991)
    if kind=='planted':
        # Include some planted nodes in the anchor; other anchors scattered.
        k=max(12,min(110,n//12));R=set(range(min(5,k)))
        while len(R)<max(5,int(n*seed_ratio)):R.add(rg.randrange(n))
    else:
        R=set(rg.sample(range(n),max(1,int(n*seed_ratio))))
    q=[rg.randint(1,4) if weighted_q else 1 for _ in range(n)]
    d=[0]*n
    for a,b,w in edges:d[a]+=w;d[b]+=w
    # Each input scalar is multiplied by L=2*denominator(epsilon):
    # Edge reward L*w, penalty -(eps/2)*L*d_i = -eps_num*d_i
    # Denominator L*q_i; objective unchanged exactly.
    scale=2*eps.denominator
    node_r=[-eps.numerator*d[i] if i not in R else 0 for i in range(n)]
    label=f'{kind}_n{n}_eps{str(eps).replace("/","of")}_seed{int(seed_ratio*100)}_q{int(weighted_q)}'
    path=INST/(label+'.txt')
    with path.open('w') as f:
        f.write(f'{n} {len(edges)}\n')
        for qi,ri in zip(q,node_r):f.write(f'{scale*qi} {ri}\n')
        for a,b,w in edges:f.write(f'{a+1} {b+1} {scale*w}\n')
    return label,path,dict(n=n,m=len(edges),kind=kind,epsilon=str(eps),anchor_size=len(R),weighted_denominator=weighted_q,scale=scale,seed=seed)

def run(cmd,path,trace=False):
    start=time.perf_counter()
    with open(path,'rb') as data:
        cp=subprocess.run(cmd+(['--trace'] if trace and cmd[0]==str(INC) else []),stdin=data,capture_output=True,timeout=90)
    seconds=time.perf_counter()-start
    out=cp.stdout.decode(errors='replace');err=cp.stderr.decode(errors='replace')
    if cp.returncode:
        raise RuntimeError(f'FAILED {path.name} {cmd}\n{out[-1000:]}\n{err[-1000:]}')
    if cmd[0]==str(INC):
        ma=re.search(r'RESULT\s+([-+0-9.eE]+)\s+iterations=(\d+)',out)
        if ma is None:raise ValueError(out[-1000:])
        return float(ma.group(1)),seconds,int(ma.group(2)),out
    ma=re.search(r'density\*\s*=\s*([-+0-9.eE]+)',out)
    if not ma:raise ValueError(out[-1000:])
    return float(ma.group(1)),seconds,0,out

CMDIPC=[str(IPC),'--weightedEdges','--weightedNodes','--valuedNodes','--accuracy','5']
CMDINC=[str(INC)]
# Params chosen to cover dense/sparse seed, varying epsilon, positive weighted q.
specs=[
(80,350,'random',0,0.25,False,91),
(80,350,'random',1,0.25,False,92),
(80,350,'planted',2,0.15,True,93),
(350,2000,'random',0.5,0.15,False,94),
(350,2000,'random',1,0.15,True,95),
(350,2000,'planted',2,0.08,False,96),
(1500,9000,'random',0.5,0.20,False,97),
(1500,9000,'planted',1,0.08,False,98),
(1500,9000,'planted',2,0.05,True,99),
(4000,24000,'random',1,0.20,True,100),
(4000,24000,'planted',0.5,0.10,False,101),
(4000,24000,'planted',2,0.03,True,102),
(10000,60000,'random',0.5,0.20,False,103),
(10000,60000,'planted',1,0.05,True,104),
(10000,60000,'planted',2,0.03,False,105),
]
rows=[];trials=[]
for n,m,kind,eps,sratio,qvar,seed in specs:
    name,path,attrs=instance(n,m,kind,eps,sratio,qvar,seed)
    # warm up each method, and detect any unsupported negative starting density
    for cmd in (CMDIPC,CMDINC): run(cmd,path)
    times={'IPC':[],'INC-NO-NEST-COMPACT':[]}; density={}; calls={}; log={}
    repeats=5 if n<4000 else 4
    for t in range(repeats):
        seq=[('IPC',CMDIPC),('INC-NO-NEST-COMPACT',CMDINC)]
        if t%2:seq.reverse()
        for method,cmd in seq:
            d,secs,k,out=run(cmd,path,trace=(t==0));times[method].append(secs);density[method]=d;calls[method]=k
            if t==0:log[method]=out
            trials.append(dict(instance=name,method=method,trial=t,seconds=secs,density=d,mincut_calls=k))
    for method,out in log.items():
        (RES/(name+'__'+method+'.log')).write_text(out)
    da=density['IPC'];db=density['INC-NO-NEST-COMPACT'];err=abs(da-db)
    if err>2.5e-5:raise RuntimeError(f'MISMATCH {name}: {da} vs {db}')
    medipc=statistics.median(times['IPC']);medinc=statistics.median(times['INC-NO-NEST-COMPACT'])
    row=dict(instance=name,**attrs,ipc_density=da,inc_density=db,absolute_difference=err,ipc_median_s=medipc,inc_median_s=medinc,slowdown=medinc/medipc,inc_calls=calls['INC-NO-NEST-COMPACT'],ntrials=repeats,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    rows.append(row)
    print(f'{name:42} IPC {medipc*1000:8.2f}ms INC {medinc*1000:9.2f}ms {medinc/medipc:6.2f}x optimum {da:.5f} ({calls["INC-NO-NEST-COMPACT"]} cuts)',flush=True)
for filename,data in [('summary.csv',rows),('raw_trials.csv',trials)]:
    with (RES/filename).open('w',newline='') as f:
        w=csv.DictWriter(f,list(data[0]));w.writeheader();w.writerows(data)
(RES/'metadata.json').write_text(json.dumps(dict(comparison='IPC original C vs independently implemented C++ INC-NO-NEST-COMPACT baseline',not_original_julia=True,graph_specialization_only=True,problem5_and_problem6_same_when_rank2=True,software={"ipc":str(IPC),"inc":str(INC)},source_algorithm='Huang et al. density improvement oracle per iteration, Boost push-relabel, compact symmetric network; no contraction/continuation',timing='subprocess end-to-end timing includes file input, execution, cleanup; process warmups prior to benchmark',scale='epsilon rational by numerator/denominator scaling as in run_benchmark.py',median_slowdown=statistics.median(r['slowdown'] for r in rows),number_tested=len(rows),matches=sum(r['absolute_difference']<=2.5e-5 for r in rows)),indent=2))
print('DONE median slowdown',statistics.median(r['slowdown'] for r in rows),flush=True)
