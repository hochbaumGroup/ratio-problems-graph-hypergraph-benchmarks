from pathlib import Path
import csv,statistics as s
from collections import defaultdict
import sys
R=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parent/'work/results'
def read(p):return list(csv.DictReader(p.open()))
def write(p,r):
 if not r:return
 with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(r[0]));w.writeheader();w.writerows(r)
complete=[];comparison=[];unfinished=[]
for p in sorted(R.glob('*_raw.csv')):
 if p.name=='fixed_cut_raw.csv':continue
 rs=read(p);group=p.stem.removesuffix('_raw');cases=defaultdict(list)
 for r in rs:cases[r['case']].append(r)
 for case,rows in cases.items():
  solvers=['IPC1','IPC2','IMC']+(['LMC'] if group=='seed' else []);d={}
  for solver in solvers:
   a=[r for r in rows if r['solver']==solver and int(r['trial'])>=0]; ids=sorted(int(r['trial']) for r in a)
   if ids!=[0,1,2]:continue
   f=[float(r['flow_s']) for r in a if r['flow_s']];d[solver]=dict(group=group,case=case,solver=solver,median_wall_s=s.median(float(r['wall_s']) for r in a),min_wall_s=min(float(r['wall_s']) for r in a),max_wall_s=max(float(r['wall_s']) for r in a),median_peak_rss_mib=s.median(float(r['peak_rss_kib']) for r in a)/1024,median_flow_s=s.median(f) if f else '',flow_clock=a[0]['flow_clock'],trials=len(a),expected=a[0]['expected'],input_sha256=a[0]['input_sha256'])
  if len(d)!=len(solvers):unfinished.append(dict(group=group,case=case,completed_solvers=';'.join(d),status='incomplete'));continue
  complete.extend(d.values()); a,b,c=d['IPC1'],d['IPC2'],d['IMC'];comparison.append(dict(group=group,case=case,ipc1_wall_s=a['median_wall_s'],ipc2_wall_s=b['median_wall_s'],imc_wall_s=c['median_wall_s'],lmc_wall_s=d['LMC']['median_wall_s'] if 'LMC' in d else '',ipc1_over_ipc2=a['median_wall_s']/b['median_wall_s'],imc_over_ipc2=c['median_wall_s']/b['median_wall_s'],lmc_over_ipc2=d['LMC']['median_wall_s']/b['median_wall_s'] if 'LMC' in d else '',ipc1_peak_rss_mib=a['median_peak_rss_mib'],ipc2_peak_rss_mib=b['median_peak_rss_mib'],imc_peak_rss_mib=c['median_peak_rss_mib'],lmc_peak_rss_mib=d['LMC']['median_peak_rss_mib'] if 'LMC' in d else '',rss_reduction_fraction=1-b['median_peak_rss_mib']/a['median_peak_rss_mib']))
write(R/'completed_summary.csv',complete);write(R/'comparison.csv',comparison);write(R/'incomplete_cases.csv',unfinished)
print('Completed ratio configurations',len(comparison),'solver summaries',len(complete))
