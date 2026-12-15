from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
P=Path(__file__).resolve().parent
D=pd.read_csv(P/'data/seed_sweep_v2.csv'); old=pd.read_csv(P/'data/seed_sweep_archival_structure.csv')
plt.rcParams.update({'font.size':10,'axes.titlesize':11,'axes.labelsize':10,'pdf.fonttype':42,'ps.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
colors=['#176D5C','#4169A1','#B65C22']; markers=['o','s','^']; names=['IPC–Sel','IMC–Sel','LMC–HGV']; prefixes=['ipc2','imc','lmc']; labels=['ADS',r'$\overline{\mathrm{ADS}}$']
fig,ax=plt.subplots(2,2,figsize=(8.5,6.1),sharex='col',layout='constrained')
for j,mode in enumerate([5,6]):
 for i,metric in enumerate(['wall_s','peak_rss_mib']):
  a=ax[i,j]
  for ep,ls in [('1/1','-'),('3/2','--')]:
   q=D[(D['mode']==mode)&(D.eps==ep)].sort_values('R')
   for pre,c,m in zip(prefixes,colors,markers):
    a.plot(q.R,q[f'{pre}_{metric}']*(1000 if i==0 else 1),color=c,marker=m,linestyle=ls,linewidth=1.6,markersize=4,markerfacecolor='white')
  a.set_xscale('log',base=2); a.set_yscale('log');a.set_xticks([12,24,48,96,192,384,768],labels=[12,24,48,96,192,384,768]);a.grid(True,which='major',alpha=.23);a.set_title(f'({chr(97+i*2+j)}) {labels[j]} — '+('total time' if i==0 else 'peak memory'));a.set_ylabel('Total wall time [ms]' if i==0 else 'Peak RSS [MiB]');
  if i==1:a.set_xlabel('Seed-set size |R|')
handles=[Line2D([0],[0],color=c,marker=m,markerfacecolor='white',label=n) for c,m,n in zip(colors,markers,names)]+[Line2D([0],[0],color='0.3',linestyle=s,label=l) for s,l in [('-',r'$\varepsilon=1$'),('--',r'$\varepsilon=1.5$')]]
fig.legend(handles=handles,loc='outside upper center',ncol=5,frameon=False,fontsize=9)
for ext in ['pdf','png']:fig.savefig(P/f'figures/seed_sweep_four_panel.{ext}',dpi=250,bbox_inches='tight')
plt.close(fig)
fig,ax=plt.subplots(1,2,figsize=(8.2,2.8),sharey=True,layout='constrained')
for j,mode in enumerate([5,6]):
 a=ax[j]
 for ep,ls,m in [('1/1','-','o'),('3/2','--','s')]:
  q=old[(old['mode']==mode)&(old.epsilon==ep)].sort_values('seed_size'); a.plot(q.seed_size,q.max_local_vertices/36002*100,marker=m,linestyle=ls,label=r'$\varepsilon='+('1' if ep=='1/1' else '1.5')+'$',color=colors[0 if ep=='1/1' else 2],markersize=4)
 a.set_xscale('log',base=2);a.set_xticks([12,24,48,96,192,384,768],labels=[12,24,48,96,192,384,768]);a.set_ylim(0,105);a.grid(alpha=.23);a.set_title(labels[j]);a.set_xlabel('Seed-set size |R|');a.legend(frameon=False,loc='upper left')
ax[0].set_ylabel('Peak local nodes / global Sel [%]')
for ext in ['pdf','png']:fig.savefig(P/f'figures/seed_sweep_local_expansion.{ext}',dpi=250,bbox_inches='tight')
