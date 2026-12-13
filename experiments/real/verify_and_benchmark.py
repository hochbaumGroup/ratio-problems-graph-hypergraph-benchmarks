#!/usr/bin/env python3
"""Benchmark IPC vs faithful HGV-global C++ gadget on IDENTICAL input files.
Independent objective evaluation from selected sets. Julia itself not executed.
"""
import argparse,csv,json,math,random,re,statistics,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
IPC=ROOT/'bin/IPC-Hypergraph'
GADGET=ROOT/'bin/INC-JULIA-GADGET'


def parse_instance(p):
    with open(p) as f:
        n,m,L,mode,en,ed=map(int,f.readline().split())
        vertices=[list(map(int,f.readline().split())) for _ in range(n)]
        edges=[]
        for _ in range(m):
            line=list(map(int,f.readline().split()));benefit,k,*v=line
            if len(v)!=k or benefit!=1:raise ValueError('wrong benefit/rank')
            edges.append(v)
    if sum(map(len,edges))!=L:raise ValueError('bad incidences')
    return n,m,mode,en/ed,vertices,edges

def objective(dat,selected):
    n,m,mode,eps,vertices,edges=dat
    S=set(selected)
    q=sum(vertices[v-1][0] for v in S)
    if q==0:return {'objective':float('-inf'),'raw_density':float('nan'),'selected_vertices':0}
    inR={i+1 for i,(_,r) in enumerate(vertices) if r}
    degree=[0]*(n+1);fractional=[0.]*(n+1)
    selected_edges=0
    for e in edges:
        for v in e:degree[v]+=1;fractional[v]+=1/len(e)
        if all(v in S for v in e):selected_edges+=1
    penalty=sum((degree[v]/2 if mode==5 else fractional[v])*eps for v in S if v not in inR)
    return {'objective':(selected_edges-penalty)/q,'raw_density':selected_edges/len(S),'selected_vertices':len(S),'selected_hyperedges':selected_edges,'penalty':penalty}

def run(cmd,input,vertices,timeout=900):
    t0=time.perf_counter()
    with open(input) as f:
        p=subprocess.run(cmd+['--dumpVertices',str(vertices)],stdin=f,text=True,capture_output=True,timeout=timeout)
    elapsed=time.perf_counter()-t0
    if p.returncode:raise RuntimeError(f'{cmd[0].name}: {p.stderr[-1500:]} {p.stdout[-500:]}')
    selected=[int(s) for s in vertices.read_text().split()]
    mt=re.search(r'(?:s ADSH_RATIO|RESULT)\s+([\d.eE+-]+)',p.stdout)
    if not mt:raise RuntimeError(f'No objective printed: {p.stdout}')
    return elapsed,float(mt.group(1)),selected,p.stdout.strip().splitlines()[-1]

def rank_lcm_ok(edges,den=1):
    L=2*den
    for e in edges:
        L=math.lcm(L,len(e)*den)
        if L>1000000:return False,L
    return True,L

def benchmark(inputs,repeat=3,timeout=900,output=None):
    out=[]
    for inp in inputs:
        inp=Path(inp);dat=parse_instance(inp)
        ok,scale=rank_lcm_ok(dat[-1]) if dat[2]==6 else (True,2)
        cmds={'JULIA_GADGET_CPP':[str(GADGET)]}
        if ok:cmds['IPC']=[str(IPC),'--accuracy','8']
        for trial in range(repeat):
            vals={}
            for key,cmd in cmds.items():
                p=inp.parent/f'.{inp.stem}_{key}.vertices.tmp'
                sec,reported,S,raw=run(cmd,inp,p,timeout); val=objective(dat,S)
                vals[key]=val['objective']
                if abs(reported-val['objective'])>1e-6:
                    raise AssertionError(f'{key} objective mismatch reported={reported} evaluated={val}')
                out.append({'instance':str(inp),'mode':dat[2],'epsilon':dat[3], 'n':dat[0],'m':dat[1],
                 'seed_size':sum(v[1] for v in dat[4]), 'rank_scale':scale,
                 'algorithm':key,'trial':trial,'time_s':sec,'reported_objective':reported,
                 'independent_objective':val['objective'],'unpenalized_density':val['raw_density'],
                 'selected_vertices':val['selected_vertices'],'selected_hyperedges':val['selected_hyperedges'],
                 'penalty':val['penalty']})
                p.unlink()
            if len(vals)>1 and max(vals.values())-min(vals.values())>1e-6:
                raise AssertionError(f'DIFFERENT OBJECTIVES: {inp} {vals}')
        print(inp.name, 'PASS; objective=',vals, 'IPC precision supported=',ok,flush=True)
    with Path(output or ROOT/'comparison_results.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,out[0]);w.writeheader();w.writerows(out)
    return out

def validate(count=60):
    rng=random.Random(20261019);temp=ROOT/'small_random_instance.txt';records=[]
    for i in range(count):
        n=rng.randrange(5,10);m=rng.randrange(5,19);edges=[]
        for _ in range(m):
            k=rng.randint(2,min(5,n));edges.append(sorted(rng.sample(range(1,n+1),k)))
        R=set(rng.sample(range(1,n+1),rng.randint(2,n)))
        eps=rng.choice([(1,1),(3,2),(2,1)])
        for mode in [5,6]:
            with temp.open('w') as f:
                f.write(f'{n} {m} {sum(map(len,edges))} {mode} {eps[0]} {eps[1]}\n')
                for v in range(1,n+1):f.write(f'1 {int(v in R)}\n')
                for e in edges:f.write(f'1 {len(e)} '+ ' '.join(map(str,e))+'\n')
            dat=parse_instance(temp);computed={}
            for name,cmd in [('IPC',[str(IPC),'--accuracy','8']),('GADGET',[str(GADGET)])]:
                sel=ROOT/'small_selected.tmp'
                _,_,S,_=run(cmd,temp,sel,timeout=30)
                computed[name]=objective(dat,S)['objective']
            optimum=0.0
            for mask in range(1,1<<n):
                sel=[v+1 for v in range(n) if (mask>>v)&1]
                optimum=max(optimum,objective(dat,sel)['objective'])
            if any(abs(v-optimum)>1e-6 for v in computed.values()):
                raise AssertionError((i,mode,computed,optimum,edges,R,eps))
            records.append({'index':i,'mode':mode,'n':n,'m':m,'eps':f'{eps[0]}/{eps[1]}',
              'optimum':optimum,'IPC':computed['IPC'],'JULIA_GADGET_CPP':computed['GADGET']})
    with (ROOT/'small_validation.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,records[0]);w.writeheader();w.writerows(records)
    temp.unlink();(ROOT/'small_selected.tmp').unlink()
    print(f'PASS {len(records)} exhaustive cases (IPC, faithful Julia gadget C++), with matched anchored objectives')

def main():
    a=argparse.ArgumentParser();a.add_argument('--validate',action='store_true');a.add_argument('--inputs',nargs='*');a.add_argument('--repeat',type=int,default=3);a.add_argument('--timeout',type=int,default=900);a.add_argument('--output',default=None)
    x=a.parse_args()
    if x.validate:validate()
    if x.inputs:benchmark(x.inputs,x.repeat,x.timeout,x.output)
    if not x.inputs and not x.validate:a.error('specify --inputs and/or --validate')
if __name__=='__main__':main()
