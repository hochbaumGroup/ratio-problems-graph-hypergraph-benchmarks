#!/usr/bin/env python3
"""Regenerate synthetic inputs in memory or temporary folders, without launching a solver.

Source-function extraction is intentional: benchmark modules auto-run timing loops on
import. Execute only the trusted, bundled scripts, and keep generated data in temp dirs.
"""
from pathlib import Path
import tempfile, csv, hashlib, json, random, statistics, subprocess, sys
import os
root=Path(__file__).resolve().parent.parent
inputs={r['relative_path']:r['sha256'] for r in csv.DictReader((root/'manifests/input_sha256.csv').open())}
def want(experiment,name):
 return inputs[f'experiments/{experiment}/instances/{name}.txt']
def h(b):return hashlib.sha256(b).hexdigest()
def execute_prefix(script,marker,localpath):
 s=script.read_text(); ns={'__file__':str(localpath),'__name__':'benchmark_generator_only'}
 if marker not in s:raise ValueError('missing marker '+marker)
 exec(compile(s[:s.index(marker)],str(script),'exec'),ns,ns)
 return ns
fail=[];tested=0
with tempfile.TemporaryDirectory(prefix='ratio_graph_verify_') as d:
 d=Path(d)
 src=root/'experiments/anchored/run_benchmark.py';work=d/'anchored';work.mkdir()
 ns=execute_prefix(src,'rows=[];trials=[]',work/'run_benchmark.py')
 for n,m,kind,eps,sratio,q,seed in ns['specs']:
  name,p,_=ns['instance'](n,m,kind,eps,sratio,q,seed)
  tested+=1
  if h(p.read_bytes())!=want('anchored',name):fail.append('anchored/'+name)
 src=root/'experiments/qkp/run_comparison.py';work=d/'qkp';work.mkdir()
 ns=execute_prefix(src,'files=sorted(',work/'run_comparison.py')
 specs=[('problem7_global_5000',5000,32000,7771,'random',False,False),('problem7_signed_8000',8000,45000,7772,'random',False,True),('problem7_weighted_q_8000',8000,45000,7773,'random',True,True),('problem7_planted_12000',12000,75000,7774,'planted',True,True),('problem7_signed_20000',20000,115000,7775,'random',False,True)]
 for name,n,m,seed,kind,qv,rv in specs:
  p=ns['make'](name,n,m,seed,kind,qv,rv)
  tested+=1
  if h(p.read_bytes())!=want('qkp',name):fail.append('qkp/'+name)
 src=root/'experiments/hypergraphs/bench.py'
 ns=execute_prefix(src,'def execute(',src)
 for j,cfg in enumerate(ns['CONFIGS']):
  name,n,m,mode,eps,seedpct,lf,rmin,rmax,weighted=cfg
  value,_=ns['generate'](n,m,mode,eps,seedpct,lf,rmin,rmax,weighted,j)
  tested+=1
  if h(value.encode())!=want('hypergraphs',name):fail.append('hypergraphs/'+name)
 src=root/'experiments/seed_sweep/seed_sweep.py'
 ns=execute_prefix(src,'def execute(',src)
 n=6000;m=30000;region=list(range(800));rng=random.Random(20261018)
 edges=ns['sample_edges'](rng,n,m,region,.60)
 sampleorder=random.Random(83303).sample(region,len(region))
 for mode in [5,6]:
  for eps in [(1,1),(3,2)]:
   for ss in (12,24,48,96,192,384,768):
    name=f'mode{mode}_eps{eps[0]}_{eps[1]}_seed{ss}'
    blob=ns['serialize'](n,edges,set(sampleorder[:ss]),mode,eps).encode()
    tested+=1
    if h(blob)!=want('seed_sweep',name):fail.append('seed_sweep/'+name)
print(f'Regenerated {tested} deterministic instances. Discrepancies: {len(fail)}')
for name in fail:print('MISMATCH:',name)
if fail:sys.exit(1)
