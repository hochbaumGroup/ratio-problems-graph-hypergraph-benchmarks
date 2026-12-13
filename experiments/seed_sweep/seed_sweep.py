#!/usr/bin/env python3
"""Fixed hypergraph, nested shrinking anchor sets, same global input for every solver.
Reconstructs HGV 2024 Algorithm 2 locally; local benchmark restricted to b=q=1, eps>=1.
"""
from pathlib import Path
import sys,random,subprocess,time,csv,re,statistics,json,platform,math
ROOT=Path(__file__).resolve().parent
BASE=ROOT/'bin'
SOLVERS={'IPC':[str(BASE/'IPC-Hypergraph'),'--accuracy','8'],
         'GLOBAL':[str(BASE/'INC-NO-NEST-Hypergraph')],
         'LOCAL':[str(BASE/'INC-LOCAL-Hypergraph')]}

def sample_edges(rng,n,m,community,insidefrac):
    allset=set();edge_list=[]
    weights=(2,2,2,3,3,4,4,5,6)
    while len(edge_list)<m:
        k=rng.choice(weights)
        universe=community if rng.random()<insidefrac else range(n)
        members=tuple(sorted(rng.sample(universe,k)))
        if members in allset:continue
        allset.add(members);edge_list.append(members)
    return edge_list

def serialize(n,edgelist,seed,mode,eps):
    epsnum,epsden=eps
    inc=sum(len(e) for e in edgelist)
    s=[f'{n} {len(edgelist)} {inc} {mode} {epsnum} {epsden}']
    s.extend(f'1 {int(v in seed)}' for v in range(n))
    s.extend(f'1 {len(e)} '+ ' '.join(str(v+1) for v in e) for e in edgelist)
    return '\n'.join(s)+'\n'

def execute(command,stdin_file):
    t=time.perf_counter()
    with stdin_file.open() as f:p=subprocess.run(command,stdin=f,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=120)
    dt=time.perf_counter()-t
    if p.returncode: raise RuntimeError(f'{command} on {stdin_file}: {p.stderr} {p.stdout}')
    mt=re.search(r'(?:s ADSH_RATIO|RESULT)\s+([-0-9.eE+]+)',p.stdout)
    if not mt:raise RuntimeError('No density: '+p.stdout)
    def get(k):
        match=re.search(r'\b'+k+r'=([0-9.eE+-]+)',p.stdout)
        return float(match.group(1)) if match else float('nan')
    return {'wall_ms':dt*1000,'density':float(mt.group(1)),
            'iterations':get('iterations'),'local_cuts':get('local_cuts'),
            'max_local_vertices':get('max_local_vertices'),
            'max_local_arcs':get('max_local_arcs'),
            'reported_total_ms':get('total_s')*1000,'stdout':p.stdout}

def validate():
    rng=random.Random(18237); rows=[]
    p=ROOT/'validate_input.txt'
    for trial in range(75):
        n=rng.randrange(5,11);m=rng.randrange(4,19)
        hyper=[]
        for _ in range(m):
            k=rng.randint(2,min(5,n));hyper.append(tuple(sorted(rng.sample(range(n),k))))
        seeds=set(rng.sample(range(n),rng.randint(1,n)))
        eps=rng.choice([(1,1),(3,2),(2,1)])
        for mode in [5,6]:
            p.write_text(serialize(n,hyper,seeds,mode,eps))
            results={s:execute(cmd,p) for s,cmd in SOLVERS.items()}
            vals=[r['density'] for r in results.values()]
            if max(vals)-min(vals)>1e-6:raise AssertionError((trial,mode,eps,vals,seeds,hyper))
            # enumeration objective with unweighted benefits and denominators
            deg=[0]*n;fdeg=[0.]*n
            for e in hyper:
                for v in e:deg[v]+=1;fdeg[v]+=1/len(e)
            optimum=0.
            for mask in range(1,1<<n):
                nv=mask.bit_count();val=sum(all(mask>>v&1 for v in e) for e in hyper)
                penalty=sum((deg[v]/2 if mode==5 else fdeg[v]) for v in range(n) if mask>>v&1 and v not in seeds)
                val=(val-eps[0]/eps[1]*penalty)/nv
                if val>optimum:optimum=val
            if abs(vals[0]-optimum)>1e-6:raise AssertionError((trial,mode,vals,optimum))
            rows.append({'trial':trial,'mode':mode,'n':n,'m':m,'seed_size':len(seeds),
                         'epsilon':f'{eps[0]}/{eps[1]}','enumerated_density':optimum,
                         'ipc_density':vals[0],'global_density':vals[1],'local_density':vals[2]})
    with (ROOT/'validation.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
    p.unlink()
    print('VALIDATION PASS',len(rows),'small cases vs enumeration (IPC, GLOBAL, LOCAL)',flush=True)

def sweep(trials):
    n=6000;m=30000;region=list(range(800));rng=random.Random(20261018)
    hyper=sample_edges(rng,n,m,region,0.60)
    sampleorder=random.Random(83303).sample(region,len(region))
    sizes=[12,24,48,96,192,384,768]
    d=ROOT/'instances';d.mkdir(exist_ok=True)
    (ROOT/'hypergraph_edges.tsv').write_text('\n'.join(' '.join(str(v+1) for v in e) for e in hyper)+'\n')
    (ROOT/'seed_order.txt').write_text('\n'.join(str(v+1) for v in sampleorder)+'\n')
    raw=[]; summary=[]
    for mode in [5,6]:
      for eps in [(1,1),(3,2)]:
        for ss in sizes:
            inp=d/f'mode{mode}_eps{eps[0]}_{eps[1]}_seed{ss}.txt'
            inp.write_text(serialize(n,hyper,set(sampleorder[:ss]),mode,eps))
            record={}
            for t in range(trials):
                ordering=['IPC','GLOBAL','LOCAL']
                if t%3==1:ordering=['LOCAL','IPC','GLOBAL']
                if t%3==2:ordering=['GLOBAL','LOCAL','IPC']
                for label in ordering:
                    res=execute(SOLVERS[label],inp)
                    if t==0: record[label]=res
                    raw.append({'mode':mode,'eps':f'{eps[0]}/{eps[1]}','seed_size':ss,'seed_pct':100*ss/n,
                                'n':n,'m':m,'incidences':sum(map(len,hyper)),'trial':t,
                                'algorithm':label,**{k:v for k,v in res.items() if k!='stdout'}})
            val=[record[s]['density'] for s in ['IPC','GLOBAL','LOCAL']]
            if max(val)-min(val)>1e-6:raise AssertionError((mode,eps,ss,val))
            rr=[r for r in raw if r['mode']==mode and r['eps']==f'{eps[0]}/{eps[1]}' and r['seed_size']==ss]
            mids={label:statistics.median(r['wall_ms'] for r in rr if r['algorithm']==label) for label in SOLVERS}
            row={'mode':mode,'epsilon':f'{eps[0]}/{eps[1]}','seed_size':ss,'seed_pct':100*ss/n,
                 'density':val[0],**{label.lower()+'_ms':mid for label,mid in mids.items()},
                 'global_over_ipc':mids['GLOBAL']/mids['IPC'], 'local_over_ipc':mids['LOCAL']/mids['IPC'],
                 'local_over_global':mids['LOCAL']/mids['GLOBAL'],
                 'local_subcuts':record['LOCAL']['local_cuts'],
                 'max_local_vertices':record['LOCAL']['max_local_vertices'],
                 'max_local_arcs':record['LOCAL']['max_local_arcs'],
                 'ipc_iterations':record['IPC']['iterations'],
                 'global_iterations':record['GLOBAL']['iterations']}
            summary.append(row)
            with (ROOT/'checkpoint_summary.csv').open('w',newline='') as cf:
                cw=csv.DictWriter(cf,fieldnames=list(summary[0]));cw.writeheader();cw.writerows(summary)
            with (ROOT/'checkpoint_trials.csv').open('w',newline='') as cf:
                cw=csv.DictWriter(cf,fieldnames=list(raw[0]));cw.writeheader();cw.writerows(raw)
            print('mode',mode,'eps',eps,'R',ss,'rho',round(val[0],6),'IPC',round(mids['IPC'],1),
                'GLOBAL',round(mids['GLOBAL'],1),'LOCAL',round(mids['LOCAL'],1),
                'local nodes',int(row['max_local_vertices']),flush=True)
    for name,rows in [('trials.csv',raw),('summary.csv',summary)]:
        with (ROOT/name).open('w',newline='') as f:
            w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
    (ROOT/'metadata.json').write_text(json.dumps({'n':n,'m':m,'unique_hyperedges':len(hyper),
         'incidences':sum(map(len,hyper)), 'planted_cluster_size':len(region),
         'hyperedge_inside_cluster_probability':0.6,'seed_order_rng':83303,
         'hyperedge_rng':20261018,'repetitions':trials,
         'machine':platform.platform(),'comparison': 'IPC global vs repeated global vs independently reconstructed HGV Algorithm 2 (local); wall-clock includes complete input file load',
         'graph_fixed_across_all_sweeps':True},indent=2))
    print('DONE',len(summary),'configurations',len(raw),'executions',flush=True)

if __name__=='__main__':
 if '--validate' in sys.argv:validate()
 else:
    reps=3
    if len(sys.argv)>1:reps=int(sys.argv[1])
    sweep(reps)
