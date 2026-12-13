#!/usr/bin/env python3
"""Independent brute-force validation of both baselines on small random graphs."""
import csv,random,re,subprocess,pathlib
ROOT=pathlib.Path(__file__).resolve().parent
INC=ROOT/'inc_no_nest_compact_problem7';IPC=ROOT/'Incremental-parametric-hpf-for-densest-subgraph-main/bin/IPC-DSP'
rng=random.Random(619901);rows=[]
for t in range(180):
    n=rng.randrange(3,12)
    q=[rng.randrange(1,6) for _ in range(n)]
    r=[rng.randrange(-8,13) for _ in range(n)]
    edges=[]
    for i in range(n):
        for j in range(i+1,n):
            if rng.random()<0.42:edges.append((i,j,rng.randrange(1,10)))
    data=''.join([f'{n} {len(edges)}\n']+[f'{qq} {rr}\n' for qq,rr in zip(q,r)]+[f'{i+1} {j+1} {w}\n' for i,j,w in edges])
    opt=float('-inf')
    for mask in range(1,1<<n):
        numer=sum(r[i] for i in range(n) if mask>>i&1)
        numer+=sum(w for i,j,w in edges if mask>>i&1 and mask>>j&1)
        den=sum(q[i] for i in range(n) if mask>>i&1)
        opt=max(opt,numer/den)
    rs=[]
    for cmd in ([str(INC)],[str(IPC),'--weightedEdges','--weightedNodes','--valuedNodes','--accuracy','5']):
        p=subprocess.run(cmd,input=data,text=True,capture_output=True)
        if p.returncode:raise RuntimeError(f'Case {t} failure {cmd}: {p.stderr[-1000:]}')
        regex=r'RESULT\s+([-+\d.]+)' if len(cmd)==1 else r'density\*\s*=\s*([-+\d.]+)'
        m=re.search(regex,p.stdout)
        if not m:raise RuntimeError(f'Case {t} parse fail {cmd}: {p.stdout}')
        rs.append(float(m.group(1)))
    errorinc=abs(opt-rs[0]);erroripc=abs(opt-rs[1]);rows.append(dict(id=t,n=n,m=len(edges),optimum=opt,inc=rs[0],ipc=rs[1],error_inc=errorinc,error_ipc=erroripc))
    if errorinc>1e-9 or erroripc>1.1e-5:
        (ROOT/'failed_example.txt').write_text(data)
        raise RuntimeError(f'FAILED {t} brute={opt} baseline={rs[0]} ipc={rs[1]}')
with (ROOT/'results'/'exhaustive_validation.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(f'{len(rows)} validated, max baseline error {max(x["error_inc"] for x in rows):.3g}, max IPC reported error {max(x["error_ipc"] for x in rows):.3g}')
