from pathlib import Path
import subprocess,re,time,csv,statistics,hashlib
r=Path(__file__).parent;inp=r/'instances/mode6_eps1_2_seed200.txt';data=inp.read_bytes();rows=[]
for rep in range(3):
 order=[('IPC','Hybrid'),('IPC','Gadget'),('INC','Hybrid'),('INC','Gadget')]
 if rep%2:order.reverse()
 for alg,net in order:
  out=r/'logs'/f'S_P6_{alg}_{net}_r{rep}.txt';log=r/'logs'/f'P6_{alg}_{net}_r{rep}.log'
  cmd=[str(r/'IPC-Hybrid-P6-Approx' if net=='Hybrid' else r/'IPC-Gadget-Approx'),'--accuracy','2','--dumpVertices',str(out)] if alg=='IPC' else [str(r/'INC-Compare'),'--network',net.lower(),'--dumpVertices',str(out)]
  t=time.perf_counter();p=subprocess.run(cmd,input=data,capture_output=True,timeout=120);wall=time.perf_counter()-t
  txt=p.stdout.decode(errors='replace');log.write_text(txt+'\nSTDERR\n'+p.stderr.decode(errors='replace'))
  if p.returncode:raise RuntimeError(p.stderr.decode()[-1000:])
  if alg=='IPC':
   val=float(re.search(r'^s ADSH_RATIO ([\d.eE+\-]+)',txt,re.M).group(1));a=re.search(r'init_cpu_s=([\d.]+) ipc_cpu_s=([\d.]+) total_cpu_s=([\d.]+)',txt);flow=float(a.group(2));iterations=int(re.search(r'iterations=(\d+)',txt).group(1))
  else:
   a=re.search(r'RESULT ([\d.eE+\-]+) iterations=(\d+).*?flow_s=([\d.]+)',txt);val=float(a.group(1));iterations=int(a.group(2));flow=float(a.group(3))
  rows.append(dict(problem=6,epsilon='1/2',rep=rep,solver=alg,network=net,wall_s=wall,flow_cpu_s=flow,reported_scaled_objective=val,iterations=iterations,selection_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),log=str(log.relative_to(r))))
  print('P6',rep,alg,net,'wall',round(wall,3),'flow',round(flow,3),'reported',val,flush=True)
 group=rows[-4:]
 assert len({a['selection_sha256'] for a in group})==1,'Mismatch in selected sets'
 print('CHECK pass P6',rep,'same selected vertices, true objective must be evaluated independently',flush=True)
 with (r/'p6_raw_trials.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
S=[]
for alg in ['IPC','INC']:
 for net in ['Hybrid','Gadget']:
  rr=[a for a in rows if a['solver']==alg and a['network']==net]
  S.append(dict(problem=6,epsilon='1/2',solver=alg,network=net,median_wall_s=statistics.median(x['wall_s'] for x in rr),median_flow_cpu_s=statistics.median(x['flow_cpu_s'] for x in rr),n_trials=3))
with (r/'p6_summary.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=S[0]);w.writeheader();w.writerows(S)
for a in S:print('P6 SUMMARY',a,flush=True)
