from pathlib import Path
import subprocess,re,hashlib,time,csv,statistics
root=Path(__file__).resolve().parent
inputs=root/'instances'
rows=[]
for en,ed in [(1,4),(1,1),(1,10)]:
 f=inputs/f'mode5_eps{en}_{ed}_seed200.txt';data=f.read_bytes();eps=f'{en}/{ed}';dh=hashlib.sha256(data).hexdigest()
 for rep in range(3):
  order=[('IPC','Hybrid'),('IPC','Gadget'),('INC','Hybrid'),('INC','Gadget')]
  if rep%2:order.reverse()
  for alg,net in order:
   out=root/'logs'/f'S_{alg}_{net}_{en}_{ed}_{rep}.txt'; log=root/'logs'/f'{alg}_{net}_{en}_{ed}_{rep}.log'
   cmd=[str(root/'IPC-Hybrid' if net=='Hybrid' else root/'IPC-Gadget-Approx'),'--accuracy','6' if net=='Hybrid' else '2','--dumpVertices',str(out)] if alg=='IPC' else [str(root/'INC-Compare'),'--network',net.lower(),'--dumpVertices',str(out)]
   t=time.perf_counter();r=subprocess.run(cmd,input=data,capture_output=True,timeout=120);wall=time.perf_counter()-t
   txt=r.stdout.decode(errors='replace');err=r.stderr.decode(errors='replace');log.write_text(txt+'\nSTDERR\n'+err)
   if r.returncode:raise RuntimeError(f'{alg} {net} {eps}: {err[-1200:]}')
   def m(p):
    x=re.search(p,txt,re.M)
    if not x:raise RuntimeError(f'{p} not found in {log}')
    return x
   if alg=='IPC':
    val=float(m(r'^s ADSH_RATIO ([\d.eE+\-]+)').group(1));a=m(r'^c selected_hyperedges=(\d+) selected_vertices=(\d+) iterations=(\d+)');ind=int(a.group(1));nv=int(a.group(2));iters=int(a.group(3));a=m(r'init_cpu_s=([\d.]+) ipc_cpu_s=([\d.]+) total_cpu_s=([\d.]+)');flow=float(a.group(2));init=float(a.group(1));build=-1
   else:
    a=m(r'^NETWORK \w+ RESULT ([\d.eE+\-]+) iterations=(\d+) init_seed_density=\S+ init_cuts=\d+ build_s=([\d.eE+\-]+) flow_s=([\d.eE+\-]+) total_s=([\d.eE+\-]+) selected_vertices=(\d+)');val=float(a.group(1));iters=int(a.group(2));build=float(a.group(3));flow=float(a.group(4));nv=int(a.group(6));init=-1;ind=-1
   row=dict(epsilon=eps,rep=rep,solver=alg,network=net,wall_s=wall,flow_cpu_s=flow,initial_cpu_s=init,build_s=build,objective=val,selected_vertices=nv,selected_hyperedges=ind,iterations=iters,input_sha256=dh,selection_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),log=str(log.relative_to(root)))
   rows.append(row)
   print(eps,'rep',rep,alg,net,'wall',round(wall,3),'flow',round(flow,3),'ratio',round(val,10),'vertices',nv,flush=True)
  group=rows[-4:]
  if len({a['selection_sha256'] for a in group})!=1 or max(a['objective'] for a in group)-min(a['objective'] for a in group)>1e-8:raise RuntimeError(f'Mismatch {eps} {rep}: {group}')
  print('CHECK pass',eps,'rep',rep,flush=True)
  with (root/'raw_trials.csv').open('w',newline='') as fd:
   w=csv.DictWriter(fd,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
summary=[]
for eps in ['1/10','1/4','1/1']:
 for alg in ['IPC','INC']:
  for net in ['Hybrid','Gadget']:
   rr=[a for a in rows if a['epsilon']==eps and a['solver']==alg and a['network']==net]
   summary.append(dict(epsilon=eps,solver=alg,network=net,median_wall_s=statistics.median(r['wall_s'] for r in rr),median_flow_cpu_s=statistics.median(r['flow_cpu_s'] for r in rr),median_build_s=statistics.median(r['build_s'] for r in rr),objective=rr[0]['objective'],selected_vertices=rr[0]['selected_vertices'],iterations=rr[0]['iterations'],n_trials=len(rr)))
with (root/'summary.csv').open('w',newline='') as fd:
 w=csv.DictWriter(fd,fieldnames=summary[0]);w.writeheader();w.writerows(summary)
for eps in ['1/10','1/4','1/1']:
 print('SUMMARY',eps,flush=True)
 for alg in ['IPC','INC']:
  h=next(x for x in summary if x['epsilon']==eps and x['solver']==alg and x['network']=='Hybrid')
  g=next(x for x in summary if x['epsilon']==eps and x['solver']==alg and x['network']=='Gadget')
  print(alg,'hybrid_wall',round(h['median_wall_s'],3),'gadget_wall',round(g['median_wall_s'],3),'hybrid_advantage',round(g['median_wall_s']/h['median_wall_s'],3),'flow_advantage',round(g['median_flow_cpu_s']/h['median_flow_cpu_s'],3),flush=True)
