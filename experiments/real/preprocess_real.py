#!/usr/bin/env python3
"""Preprocess raw Cornell labeled hypergraphs like local-DSHG src/readdata.jl.
No Julia runtime necessary; produces auditable vertex map and graph metadata.
"""
import argparse,collections,csv,hashlib,json,random,zipfile
from pathlib import Path

def sha256(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()

def unpack_input(source,dataset,target):
    source=Path(source);target.mkdir(parents=True,exist_ok=True)
    if source.is_dir():
        fs=list(source.rglob(f'hyperedges-{dataset}.txt'))
        if len(fs)!=1:raise ValueError(f'Expected one hyperedges-{dataset}.txt in {source}, found {len(fs)}')
        e=fs[0]; labels=list(source.rglob(f'node-labels-{dataset}.txt'))
        if len(labels)!=1:raise ValueError('Missing original node-labels file: needed to reproduce Julia input dimension')
        return e,labels[0]
    if not zipfile.is_zipfile(source):raise ValueError(f'Input is not Cornell ZIP: {source}')
    with zipfile.ZipFile(source) as z:
        targets={}
        for typ in ('hyperedges','node-labels'):
            matches=[p for p in z.namelist() if p.endswith('/'+typ+'-'+dataset+'.txt') or p==typ+'-'+dataset+'.txt']
            if len(matches)!=1:raise ValueError(f'Expected one {typ}-{dataset}.txt in ZIP; found {len(matches)}')
            q=target/(typ+'-'+dataset+'.txt');q.write_bytes(z.read(matches[0]));targets[typ]=q
    return targets['hyperedges'],targets['node-labels']

def process(src,dataset,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    ep,lp=unpack_input(src,dataset,out/'raw')
    with open(lp,encoding='utf-8') as f:n_raw=sum(1 for _ in f)
    E=[];seen=set();n_multi=0;n_dupvertex=0;n_small=0
    with open(ep,encoding='utf-8') as f:
        for idx,line in enumerate(f,1):
            if not line.strip():raise ValueError(f'Empty hyperedge line {idx}')
            vs=[int(x) for x in line.strip().split(',')]
            if min(vs)<1 or max(vs)>n_raw:raise ValueError(f'1-based raw vertex out of range at hyperedge {idx}')
            dedup=tuple(sorted(set(vs)))
            n_dupvertex+=len(vs)-len(dedup)
            if dedup in seen:n_multi+=1;continue
            seen.add(dedup)
            if len(dedup)<2:n_small+=1;continue
            E.append(dedup)
    # Julia removes repeated hyperedges before self-loops. For distinct singleton edges this order is equivalent.
    # Union-find yields the same vertex components as incidence-graph BFS. Ties choose lowest-ID component.
    parent=list(range(n_raw+1)); sz=[1]*(n_raw+1)
    def root(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    def union(a,b):
        a=root(a);b=root(b)
        if a==b:return
        if sz[a]<sz[b]:a,b=b,a
        parent[b]=a;sz[a]+=sz[b]
    for e in E:
        for v in e[1:]:union(e[0],v)
    comp=collections.defaultdict(list)
    for v in range(1,n_raw+1):comp[root(v)].append(v)
    largest=max(comp.values(),key=lambda vs:(len(vs),-min(vs)))
    keep=set(largest);mapping={v:i+1 for i,v in enumerate(largest)}
    # Reconstruct H[lcc_edges, lcc] and stable order by hyperedge size.
    PE=[tuple(mapping[v] for v in e) for e in E if e[0] in keep]
    PE.sort(key=len)
    if any(len(e)<2 for e in PE):raise AssertionError('self loop survived')
    edges=out/'hyperedges_preprocessed.tsv'
    with open(edges,'w') as f:
        for e in PE:f.write(' '.join(map(str,e))+'\n')
    with open(out/'vertex_map.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['processed_julia_vertex_id_1based','original_cornell_id_1based']);w.writerows((i+1,v) for i,v in enumerate(largest))
    ranks=collections.Counter(map(len,PE))
    meta={'dataset':dataset,'source':str(src),'raw_nodes':n_raw,'raw_edges':idx,'removed_duplicate_incidences':n_dupvertex,'removed_repeated_hyperedges':n_multi,'removed_size_lt2':n_small,'components_after_preprocessing':len(comp),'largest_component_original_min_vertex':min(largest),'processed_nodes':len(largest),'processed_hyperedges':len(PE),'processed_incidences':sum(map(len,PE)),'mean_rank':sum(map(len,PE))/len(PE),'max_rank':max(ranks),'rank_distribution':dict(sorted(ranks.items())),'raw_hyperedges_sha256':sha256(ep),'processed_tsv_sha256':sha256(edges),'note':'Mirrors local-DSHG preprocess(...,delmultiedge=true), modulo ordering of ties between equally sized hyperedges. Original node IDs are one-based.'}
    (out/'manifest.json').write_text(json.dumps(meta,indent=2))
    return meta

def gen_seeds(graph, size, seed=20261019, k=10):
    rng=random.Random(seed);n=graph['n'];edges=graph['edges']
    inc=[[] for _ in range(n+1)]
    for i,e in enumerate(edges):
        for v in e:inc[v].append(i)
    seeds=rng.sample(range(1,n+1),min(k,n));S=set(seeds)
    curr=rng.choice(seeds)
    while len(S)<min(size,n):
        if rng.random()<0.3 or not inc[curr]:curr=rng.choice(seeds)
        if inc[curr]:curr=rng.choice(edges[rng.choice(inc[curr])])
        else:curr=rng.randrange(1,n+1)
        S.add(curr)
        # On disconnected or degenerate inputs avoid indefinite retries.
        if len(S)<size and len(S)%50==0 and not inc[curr]:curr=rng.randrange(1,n+1)
    return sorted(S)

def make_instances(root,mode,epsnum,epsden,seeds=None,seedcount=200,randseed=20261019):
    root=Path(root);meta=json.loads((root/'manifest.json').read_text())
    es=[tuple(map(int,l.split())) for l in (root/'hyperedges_preprocessed.tsv').read_text().splitlines()]
    g={'n':meta['processed_nodes'],'edges':es}
    if seeds is None:seeds=gen_seeds(g,seedcount,randseed)
    elif isinstance(seeds,(str,Path)):
        seeds=[int(x) for x in Path(seeds).read_text().split()]
    if len(set(seeds))!=len(seeds) or any(v<1 or v>g['n'] for v in seeds):raise ValueError('Invalid seed vertex IDs (must be unique and one-based preprocessed IDs)')
    seedset=set(seeds)
    d=root/'instances';d.mkdir(exist_ok=True)
    fname=f'mode{mode}_eps{epsnum}_{epsden}_seed{len(seeds)}.txt'
    with (d/fname).open('w') as f:
        f.write(f"{g['n']} {len(es)} {meta['processed_incidences']} {mode} {epsnum} {epsden}\n")
        for v in range(1,g['n']+1):f.write(f'1 {int(v in seedset)}\n')
        for e in es:f.write(f'1 {len(e)} '+ ' '.join(map(str,e))+'\n')
    (d/f'R_seed{len(seeds)}.txt').write_text('\n'.join(map(str,seeds))+'\n')
    return d/fname

def main():
    a=argparse.ArgumentParser()
    a.add_argument('--dataset',choices=['walmart-trips','trivago-clicks'],required=True)
    a.add_argument('--source',required=True,help='Cornell raw dataset zip or extracted folder')
    a.add_argument('--out',required=True)
    a.add_argument('--epsilon',default='1/1')
    a.add_argument('--seed-ids',default=None,help='Optional text file of EXACT 1-based preprocessed seed node IDs; overrides generated R')
    a.add_argument('--seed-size',type=int,default=200)
    a.add_argument('--random-seed',type=int,default=20261019)
    x=a.parse_args();en,ed=map(int,x.epsilon.split('/'))
    m=process(x.source,x.dataset,x.out)
    for mode in (5,6):
        fname=make_instances(x.out,mode,en,ed,seeds=x.seed_ids,seedcount=x.seed_size,randseed=x.random_seed)
        print('Instance:',fname)
    print(json.dumps({k:v for k,v in m.items() if k.startswith('processed') or k in ('max_rank','mean_rank')},indent=2))
if __name__=='__main__':main()
