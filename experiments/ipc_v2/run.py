#!/usr/bin/env python3
"""Reproduce the archived IPC V2 ratio suite using the recorded case/solver flags.
New measurements are written only to work/results. Real inputs are external.
"""
import argparse, csv, hashlib, importlib.util, json, os, platform, re, shlex, subprocess, tempfile, time
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parent.parent
REF=ROOT/'reference_results'; WORK=ROOT/'work'; B=WORK/'bin'
def csvrows(p): return list(csv.DictReader(p.open()))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def independent(path,S,graph):
 with path.open() as f:
  h=list(map(int,f.readline().split()));n,m=h[:2]; vals=[list(map(int,f.readline().split())) for _ in range(n)]
  assert S and min(S)>=1 and max(S)<=n
  den=sum(vals[v-1][0] for v in S); assert den>0
  if graph:
   num=sum(vals[v-1][1] for v in S)
   for line in f:
    a,b,w=map(int,line.split());num+=w*(a in S and b in S)
   return F(num,den)
  mode,en,ed=h[3:];nonseed={v for v in S if not vals[v-1][1]}; num=0; penalty=Counter()
  for line in f:
   w,k,*E=map(int,line.split()); assert len(E)==k
   num+=w*all(v in S for v in E);penalty[2 if mode==5 else k]+=sum(v in nonseed for v in E)
  return (F(num)-F(en,ed)*sum(F(c,k) for k,c in penalty.items()))/den

def extract(out,key):
 m=re.search(key,out,re.M);return float(m[1]) if m else None

def run(path,expected,graph,dump,spec,trial,td,cache):
 name,exe,flags=spec; sel=td/'selected.txt'; sel.unlink(missing_ok=True);rss=td/'rss'; dumpopt='--dumpDensest' if graph else '--dumpVertices'; cmd=[str(B/exe),*flags]+([dumpopt,str(sel)] if dump else [])
 with path.open('rb') as f:
  start=time.perf_counter();p=subprocess.run(['/usr/bin/time','-f','%M','-o',str(rss),*cmd],stdin=f,capture_output=True,timeout=120);wall=time.perf_counter()-start
 if p.returncode:raise RuntimeError((cmd,p.returncode,p.stderr.decode(),p.stdout.decode()[-500:]))
 out=p.stdout.decode(); report=extract(out,r'(?:density\*\s*=|ADSH_RATIO|RESULT)\s*([-+\d.eE]+)'); assert report is not None,(cmd,out[-500:])
 # Baseline without a selection-output flag has only reported-objective verification.
 exact=None; sh=''; size=None
 if dump:
  sh=sha(sel); key=(str(path),sh)
  if key not in cache:
   S=set(map(int,sel.read_text().split()));cache[key]=(independent(path,S,graph),len(S))
  exact,size=cache[key];assert abs(float(exact)-expected)<1e-8,(path,name,exact,expected)
 elif name.startswith('IPC') and trial==-1:
  with path.open('rb') as f: v=subprocess.run([*cmd,dumpopt,str(sel)],stdin=f,capture_output=True,timeout=120,check=True)
  S=set(map(int,sel.read_text().split()));exact=independent(path,S,graph);size=len(S);sh=sha(sel);assert abs(float(exact)-expected)<1e-8,(path,name,exact,expected)
 if exact is None:assert abs(report-expected)<(1.1e-5 if graph else 1e-8),(path,name,report,expected)
 flow=extract(out,r'ipc_cpu_s=([\d.eE+-]+)' if name.startswith('IPC') else r'\bflow_s=([\d.eE+-]+)')
 return dict(solver=name,binary=exe,flags=' '.join(flags),dump_timed=dump,trial=trial,wall_s=wall,peak_rss_kib=int(rss.read_text()),flow_s=flow,flow_clock=('user CPU' if name.startswith('IPC') else 'elapsed wall') if flow is not None else '',reported=report,independent_ratio=str(exact) if exact is not None else '',selected_size=size,selection_sha256=sh,expected=expected,iterations=extract(out,r'\biterations=(\d+)'),status='pass')

def write(p,rows):
 with p.open('w',newline='') as f: w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument('group',choices=['qkp','anchored','hyper','seed','real','triv','all'])
 a.add_argument('--data-dir',type=Path,help='Directory with externally downloaded walmart-trips.zip and trivago-clicks.zip')
 a.add_argument('--start',type=int,default=0);a.add_argument('--end',type=int)
 a.add_argument('--verify-only',action='store_true',help='Verify all selected input hashes; do not execute solvers')
 args=a.parse_args(); os.environ.update(OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',LC_ALL='C')
 cpu=min(os.sched_getaffinity(0));os.sched_setaffinity(0,{cpu})
 WORK.mkdir(exist_ok=True); out=WORK/'results';out.mkdir(exist_ok=True)
 groups=['qkp','anchored','hyper','seed','real','triv'] if args.group=='all' else [args.group]
 prep_path=REPO/'experiments/real/preprocess_real.py'; spec=importlib.util.spec_from_file_location('prep',prep_path); prep=importlib.util.module_from_spec(spec);spec.loader.exec_module(prep)
 ready=set()
 for group in groups:
  ref=csvrows(REF/f'{group}_raw.csv'); cases=defaultdict(list)
  for r in ref: cases[r['case']].append(r)
  path=out/f'{group}_raw.csv'; raw=csvrows(path) if path.exists() else [];seen={(r['case'],r['solver'],int(r['trial'])) for r in raw}
  with tempfile.TemporaryDirectory() as td0:
   td=Path(td0);cache={}
   for name,records in list(cases.items())[args.start:args.end]:
    r=records[0]; filename=r['input_name']; graph=group in ('qkp','anchored');dump=r['dump_timed']=='True'
    if group in ('real','triv'):
     ds=name.split()[0] if group=='real' else 'trivago-clicks';w=WORK/'inputs'/ds
     if ds not in ready:
      if not args.data_dir: a.error('--data-dir required for real and triv groups')
      prep.process(args.data_dir/f'{ds}.zip',ds,w);ready.add(ds)
     mode,en,ed=map(int,re.fullmatch(r'mode(\d+)_eps(\d+)_(\d+)_seed200.txt',filename).groups())
     p=prep.make_instances(w,mode,en,ed,seeds=REPO/'experiments/real/real'/ds/'R_seed200.txt')
    else:
     folder={'qkp':'qkp','anchored':'anchored','hyper':'hypergraphs','seed':'seed_sweep'}[group];p=REPO/'experiments'/folder/'instances'/filename
    digest=sha(p);assert digest==r['input_sha256'],(name,digest,r['input_sha256'])
    print('Verified',group,name,flush=True)
    if args.verify_only:continue
    solvers=[(x['solver'],x['binary'],shlex.split(x['flags'])) for x in records if int(x['trial'])==-1]
    for t in [-1,0,1,2]:
     order=solvers if t==-1 else solvers[t%len(solvers):]+solvers[:t%len(solvers)]
     for sp in order:
      if (name,sp[0],t) in seen:continue
      row=run(p,float(r['expected']),graph,dump,sp,t,td,cache)
      raw.append(dict(case=name,input_name=filename,input_sha256=digest,n=int(r['n']),m=int(r['m']),**row)); tmp=path.with_suffix('.tmp');write(tmp,raw);tmp.replace(path); print(name,sp[0],t,row['wall_s'],row['peak_rss_kib'],flush=True)
if __name__=='__main__':main()
