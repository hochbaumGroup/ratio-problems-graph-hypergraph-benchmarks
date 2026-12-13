#!/usr/bin/env python3
"""Rebuild consolidated independent real-data results from the user's Cornell ZIPs.
These results do not execute Julia. Reconstructed authors' algorithm is Boost PR.
"""
import csv, math, re, subprocess, time, statistics
from pathlib import Path
import verify_and_benchmark as vb

ROOT=Path(__file__).resolve().parent
ROOT_RESULTS=ROOT/'real'
TRIALS=[]
for p in ROOT_RESULTS.rglob('*.csv'):
    if not p.name.startswith(('mode5','mode6')): continue
    if p.name in ('vertex_map.csv',):continue
    with p.open() as f:
        for row in csv.DictReader(f):
            if not ('algorithm' in row and 'time_s' in row):continue
            if row['algorithm']=='JULIA_GADGET_CPP':row['algorithm']='Huang_GADGET_CPP_Boost'
            TRIALS.append(row)

def data_path(dataset, mode, eps):
    num,den=eps
    return ROOT_RESULTS/dataset/'instances'/f'mode{mode}_eps{num}_{den}_seed200.txt'

def rerun_one(dataset,mode,eps,command,algorithm,trial):
    inp=data_path(dataset,mode,eps)
    vertices=inp.parent/f'.repro_{algorithm}_{mode}_{eps[0]}_{eps[1]}.vertices'
    dat=vb.parse_instance(inp)
    elapsed,reported,S,raw=vb.run([str(x) for x in command],inp,vertices,timeout=80)
    val=vb.objective(dat,S)
    assert abs(reported-val['objective'])<2e-8,(algorithm,reported,val)
    vertices.unlink()
    TRIALS.append({'instance':str(inp.relative_to(ROOT)),'mode':mode,'epsilon':eps[0]/eps[1],
      'n':dat[0],'m':dat[1],'seed_size':sum(v[1] for v in dat[4]),'rank_scale':'',
      'algorithm':algorithm,'trial':trial,'time_s':elapsed,
      'reported_objective':reported,'independent_objective':val['objective'],
      'unpenalized_density':val['raw_density'],'selected_vertices':val['selected_vertices'],
      'selected_hyperedges':val['selected_hyperedges'],'penalty':val['penalty']})
    return val

for eps in [(0,1),(1,10),(1,4),(1,2),(1,1),(3,2)]:
    rerun_one('walmart-trips',6,eps,[ROOT/'bin/IPC-Hypergraph-wideLCM','--accuracy','0'],
             'IPC_wideLCM_accuracy0',0)
for alg,cmd in [('Huang_GADGET_CPP_Boost',ROOT/'bin/INC-JULIA-GADGET'),('Direct_CLOSURE_CPP_Boost',ROOT/'bin/INC-DIRECT-CLOSURE-FLOAT')]:
    rerun_one('trivago-clicks',6,(1,2),[cmd],alg,0)

# Independently verify that all methods on the same input have the same optimal value.
values={}
for r in TRIALS:
    key=(Path(r['instance']).parts[-3],int(r['mode']),float(r['epsilon']))
    v=float(r['independent_objective'])
    if key in values and abs(v-values[key])>2e-8:raise RuntimeError(('Different solution values',key,v,values[key]))
    values[key]=v
    if abs(float(r['reported_objective'])-v)>2e-8:raise RuntimeError(('self-consistency failure',r))

trials_cols=['dataset','mode','epsilon','algorithm','trial','time_s','independent_objective',
  'reported_objective','selected_vertices','selected_hyperedges','penalty',
  'unpenalized_density','seed_size','n','m','instance']
out=ROOT_RESULTS/'all_real_data_trials.csv'
with out.open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=trials_cols);w.writeheader()
    for r in sorted(TRIALS,key=lambda x:(x['instance'],x['algorithm'],str(x['trial']))):
        row={k:r.get(k,'') for k in trials_cols}
        row['dataset']=Path(r['instance']).parts[-3]
        w.writerow(row)

groups={}
for r in TRIALS:
    key=(Path(r['instance']).parts[-3],int(r['mode']),float(r['epsilon']),r['algorithm'])
    groups.setdefault(key,[]).append(r)
summary=[]
for (dataset,mode,eps,alg),rows in sorted(groups.items()):
    summary.append({'dataset':dataset,'mode':mode,'epsilon':eps,'algorithm':alg,
      'trials':len(rows),'median_wall_s':statistics.median(float(x['time_s']) for x in rows),
      'optimum':float(rows[0]['independent_objective']),'selected_vertices':rows[0]['selected_vertices'],
      'selected_hyperedges':rows[0]['selected_hyperedges'],'penalty':float(rows[0]['penalty']),
      'unpenalized_density':float(rows[0]['unpenalized_density'])})
with (ROOT_RESULTS/'real_data_summary.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=summary[0]);w.writeheader();w.writerows(summary)

for dataset in ['walmart-trips','trivago-clicks']:
   dat=vb.parse_instance(data_path(dataset,5,(0,1)))
   p=ROOT_RESULTS/dataset/'table2_unanchored_selected.txt'
   vs=list(map(int,p.read_text().split()))
   print('TABLE2',dataset,vb.objective(dat,vs))
for r in summary:
 if r['epsilon'] in (0,0.1,0.25,0.5,1):
  print(r['dataset'],r['mode'],r['epsilon'],r['algorithm'],f"{r['median_wall_s']:.3f}",f"{r['optimum']:.10f}")
print('Validated',len(TRIALS),'independent solution evaluations across',len(groups),'dataset/objective/parameter/method groups')
