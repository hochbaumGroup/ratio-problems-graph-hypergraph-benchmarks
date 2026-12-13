#!/usr/bin/env python3
"""Independently reconstructed Huang-style INC-NO-NEST-COMPACT vs original IPC.
Both start from full graph density and process identical files. No Julia execution.
"""
import csv,hashlib,json,os,pathlib,random,re,resource,statistics,subprocess,time
ROOT=pathlib.Path(__file__).resolve().parent
SRC=ROOT/'instances'
OUT=ROOT/'results';OUT.mkdir(exist_ok=True)
INST=ROOT/'instances';INST.mkdir(exist_ok=True)
IPC=ROOT/'Incremental-parametric-hpf-for-densest-subgraph-main/bin/IPC-DSP'
INC=ROOT/'inc_no_nest_compact_problem7'
IPCCMD=[str(IPC),'--weightedEdges','--weightedNodes','--valuedNodes','--accuracy','5']
INCCMD=[str(INC)]

def make(name,n,m,seed,kind,qvar,rvar):
    rng=random.Random(seed)
    pairs=set()
    if kind=='planted':
        k=min(120,max(20,n//30))
        for i in range(k):
            for j in range(i+1,k):
                if rng.random() < 0.25: pairs.add((i,j))
    while len(pairs)<m:
        a=rng.randrange(n); b=rng.randrange(n)
        if a==b:continue
        if a>b:a,b=b,a
        pairs.add((a,b))
    edges=sorted(pairs)
    path=INST/(name+'.txt')
    with path.open('w') as f:
        f.write(f'{n} {m}\n')
        for i in range(n):
            q=rng.randint(1,4) if qvar else 1
            r=rng.randint(-5,8) if rvar else rng.randint(0,7)
            f.write(f'{q} {r}\n')
        for a,b in edges:
            w=rng.randint(1,7)
            f.write(f'{a+1} {b+1} {w}\n')
    return path

def run(cmd,path):
    # Processes are timed from exec to exit, including graph parsing/allocation/cleanup.
    # Only solver internals in INC are separately measured. MaxRSS via wait4 on Linux.
    env=os.environ.copy();env.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
    st=time.perf_counter()
    with path.open('rb') as src:
        p=subprocess.Popen(cmd,stdin=src,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env)
        outs,errs=p.communicate()
    sec=time.perf_counter()-st
    if p.returncode:raise RuntimeError(f'FAIL {path.name}: {cmd}: {errs.decode()[-2000:]}')
    out=outs.decode(errors='replace')
    if cmd[0]==str(IPC):
        m=re.search(r'density\*\s*=\s*([-+\d.]+)',out)
        if not m:raise RuntimeError('IPC parse failed '+out)
        density=float(m.group(1)); calls=out.count('c Computing mincut')+out.count('c Updating capacities')
    else:
        m=re.search(r'RESULT\s+([-+\d.]+)\s+iterations=(\d+)',out)
        if not m:raise RuntimeError('INC parse failed '+out)
        density=float(m.group(1));calls=int(m.group(2))
    return dict(seconds=sec,density=density,calls=calls,raw=out)

files=sorted(list(SRC.glob('p7_*.txt'))+list(SRC.glob('obs2_*.txt'))+list(SRC.glob('extended_*.txt')))
files.extend([
make('problem7_global_5000',5000,32000,7771,'random',False,False),
make('problem7_signed_8000',8000,45000,7772,'random',False,True),
make('problem7_weighted_q_8000',8000,45000,7773,'random',True,True),
make('problem7_planted_12000',12000,75000,7774,'planted',True,True),
make('problem7_signed_20000',20000,115000,7775,'random',False,True),
])
logs=[];results=[]
for i,path in enumerate(files):
    bytesize=path.stat().st_size
    dig=hashlib.sha256(path.read_bytes()).hexdigest()
    firstline=path.open().readline().split(); n,m=map(int,firstline)
    trials=5 if n<=8000 else 3
    # warmups not recorded: per-input warmup for both solvers avoids asymmetric first-use costs.
    for cmd in (IPCCMD,INCCMD):run(cmd,path)
    xs={'IPC':[],'INC-NO-NEST-COMPACT':[]}
    for t in range(trials):
        # alternate method order by repetition
        for name,cmd in ([('IPC',IPCCMD),('INC-NO-NEST-COMPACT',INCCMD)] if t%2==0 else [('INC-NO-NEST-COMPACT',INCCMD),('IPC',IPCCMD)]):
            r=run(cmd,path); xs[name].append(r)
            logs.append(dict(dataset=path.stem,method=name,trial=t,elapsed_s=r['seconds'],density=r['density'],mincut_calls=r['calls']))
    ia=statistics.median(x['seconds'] for x in xs['IPC']); ib=statistics.median(x['seconds'] for x in xs['INC-NO-NEST-COMPACT'])
    densA=xs['IPC'][0]['density'];densB=xs['INC-NO-NEST-COMPACT'][0]['density']
    diff=abs(densA-densB)
    if diff>2.0e-5:raise RuntimeError(f'OPTIMUM MISMATCH {path.name}: {densA} vs {densB}')
    rows=dict(dataset=path.stem,n=n,m=m,sha256=dig,size_bytes=bytesize,ipc_density=densA,inc_density=densB,abs_density_error=diff,
              ipc_median_s=ia,inc_median_s=ib,slowdown=ib/ia,inc_min_cut_calls=xs['INC-NO-NEST-COMPACT'][0]['calls'],ipc_mincut_stages=xs['IPC'][0]['calls'],trials=trials)
    results.append(rows)
    print(f'{path.stem:29} n={n:6} m={m:7} IPC={ia*1000:8.3f}ms INC={ib*1000:9.3f}ms slowdown={ib/ia:6.2f}x calls={rows["inc_min_cut_calls"]}',flush=True)
with (OUT/'summary.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(results[0]));w.writeheader();w.writerows(results)
with (OUT/'raw_trials.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(logs[0]));w.writeheader();w.writerows(logs)
(OUT/'metadata.json').write_text(json.dumps(dict(machine=os.uname().sysname+' '+os.uname().machine,compiler='g++ -O3 -std=c++17, gcc -O4 -DFAST_IO',runtime='subprocess wall clock including graph reading; same input file; warmups before measurements',baseline='independent C++ interpretation of Huang Algorithm 1 on compact symmetric graph with Boost push-relabel; NO original Julia execution',precision='baseline exact rational integer for graph weights; IPC fixed-point 5 decimals',results=results),indent=2))
