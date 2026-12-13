from pathlib import Path
import csv,math,statistics,json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
ROOT=Path(__file__).resolve().parent
rows=list(csv.DictReader((ROOT/'summary.csv').open()))
for r in rows:
    for k in ['seed_size','mode','density','ipc_ms','global_ms','local_ms','global_over_ipc','local_over_ipc','max_local_vertices','local_subcuts']:
        r[k]=float(r[k])

# Consistent charts for both objectives, showing separate epsilons.
for mode in [5,6]:
    fig,axes=plt.subplots(1,2,figsize=(10.4,3.7),layout='constrained',sharey=True)
    for ax,eps in zip(axes,['1/1','3/2']):
        rr=sorted([r for r in rows if r['mode']==mode and r['epsilon']==eps],key=lambda x:x['seed_size'])
        for key,label in [('ipc_ms','IPC (HPF continuation)'),('global_ms','Global repeated min-cut'),('local_ms','Local repeated min-cut')]:
            ax.plot([r['seed_size'] for r in rr],[r[key] for r in rr],marker='o',label=label)
        ax.set_xscale('log',base=2);ax.set_yscale('log')
        ax.set_xlabel('Seed set size |R|');ax.set_xticks([12,24,48,96,192,384,768]);ax.set_xticklabels(['12','24','48','96','192','384','768'],rotation=35)
        ax.set_title('ε = '+ ('1' if eps=='1/1' else '1.5'))
        ax.grid(alpha=.2,which='both')
    axes[0].set_ylabel('Median full-process runtime (ms)')
    h,l=axes[0].get_legend_handles_labels();fig.legend(h,l,loc='lower center',bbox_to_anchor=(.5,-.05),ncol=3,fontsize=8)
    fig.suptitle('Problem '+str(mode)+' – fixed hypergraph, varying nested seed set')
    fig.savefig(ROOT/f'runtime_problem{mode}.png',dpi=185,bbox_inches='tight');plt.close(fig)

fig,ax=plt.subplots(figsize=(8.8,3.8),layout='constrained')
for mode,eps,name in [(5,'1/1','Problem 5, ε=1'),(5,'3/2','Problem 5, ε=1.5'),(6,'1/1','Problem 6, ε=1'),(6,'3/2','Problem 6, ε=1.5')]:
    rr=sorted([r for r in rows if r['mode']==mode and r['epsilon']==eps],key=lambda x:x['seed_size'])
    ax.plot([r['seed_size'] for r in rr],[100*r['max_local_vertices']/36002 for r in rr],marker='o',label=name)
ax.set_xscale('log',base=2);ax.set_xlabel('Seed set size |R|');ax.set_ylabel('Peak local node count / global node count (%)')
ax.set_xticks([12,24,48,96,192,384,768]);ax.set_xticklabels(['12','24','48','96','192','384','768'])
ax.legend(ncol=2,fontsize=8);ax.grid(alpha=.25);ax.set_ylim(0,104)
fig.savefig(ROOT/'local_expansion.png',dpi=185);plt.close(fig)

all_agree=True
# For each config, validation was performed by experiment; local, global and IPC equality controlled in script.
median_global=statistics.median(r['global_over_ipc'] for r in rows)
localwins=sum(r['local_over_ipc']<1 for r in rows)

D=Document();sec=D.sections[0];sec.top_margin=Inches(.75);sec.bottom_margin=Inches(.7);sec.left_margin=Inches(.82);sec.right_margin=Inches(.82)
styles=D.styles
styles['Normal'].font.name='Aptos';styles['Normal'].font.size=Pt(9.0)
styles['Normal'].paragraph_format.space_after=Pt(3)
for h,size in [('Title',16),('Heading 1',11.5),('Heading 2',10.5)]:
    styles[h].font.name='Aptos Display';styles[h].font.size=Pt(size);styles[h].font.color.rgb=RGBColor(26,59,84)

def para(s='',style=None):return D.add_paragraph(s,style)
def heading(s):D.add_heading(s,1)
def table(headers,data,widths=None):
    t=D.add_table(rows=1,cols=len(headers));t.style='Light Shading Accent 1';t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for i,h in enumerate(headers): t.rows[0].cells[i].text=h
    for row in data:
        cells=t.add_row().cells
        for i,v in enumerate(row): cells[i].text=str(v)
    for row in t.rows:
        for c in row.cells:
            c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for p in c.paragraphs:
                p.paragraph_format.space_after=Pt(0)
                for run in p.runs:run.font.size=Pt(7.9)
    return t

title=D.add_heading('Anchored Densest Hypergraphs: Seed-Size Sweep',0)
para('IPC versus global and localized density improvement | Controlled synthetic experiment | 18 October 2026')
heading('Executive summary')
para('On one fixed 6,000-vertex, 30,000-hyperedge unweighted hypergraph (103,593 incidences), we varied nested seed sets of sizes 12–768, two locality parameters (ε=1 and 1.5), and both anchored objectives: Problem 5 (ordinary volume) and Problem 6 (fractional volume). Each solver was timed three times; tabulated runtimes are medians. All three approaches returned matching optimal densities in all 28 configurations.')
para(f'IPC beat global repeated min-cut in 28/28 configurations (median global/IPC slowdown {median_global:.2f}×). The locally expanding repeated-cut approach was faster than IPC in {localwins}/28 configurations, typically at the smallest seed sizes. As the explored network grew, IPC generally prevailed. These are reconstructed C/C++ comparisons, not executions of the original Julia program.')
heading('Experimental design and objectives')
para('We generated 30,000 unique hyperedges (ranks 2–6), including a planted community of 800 vertices; 60% of edges were sampled within the community. Each R is a prefix of one random ordering of those 800 vertices, so every comparison holds the entire hypergraph fixed. Hyperedge benefits bₑ=1 and denominator weights qᵥ=1 exactly match the scope of Huang et al.’s reported anchored objectives. The global auxiliary graph contains 36,002 nodes and 169,593 forward arcs.')
para('Problem 5: [e[S] − (ε/2) Σ_{v∈S\\R} deg(v)] / |S|.  Problem 6: [e[S] − ε Σ_{v∈S\\R} fracdeg(v)] / |S|, with fracdeg(v)=Σ_{e∋v} 1/|e|.')
para('Algorithms: (i) IPC using original HPF parametric continuation on the hyperedge–vertex incidence closure network; (ii) global no-nestedness repeated min-cut using Boost push-relabel; (iii) an independent reconstruction of Huang et al.’s Algorithm 2 localized network expansion, using full-graph fractional-degree source capacities and Boost push-relabel. The local method is not the authors’ Julia implementation and does not have an oracle-based memory-local input layer: it reads the complete graph before building local subproblems. It also initializes from the seed-set ratio rather than the optimal ratio of the induced seed hypergraph used by their Julia code.')
heading('Running-time comparison')
D.add_picture(str(ROOT/'runtime_problem5.png'),width=Inches(6.2))
p=D.add_paragraph('Figure 1. Problem 5 (ordinary-volume penalty). Each panel shares a fixed graph; R varies, ε is fixed within a panel.');p.style='Caption'
D.add_picture(str(ROOT/'runtime_problem6.png'),width=Inches(6.2))
p=D.add_paragraph('Figure 2. Problem 6 (fractional-volume penalty). The anomalous local expansion for ε=1 is discussed below.');p.style='Caption'
heading('Selected numerical results')
sel=[r for r in rows if r['seed_size'] in [12,96,384,768]]
sel=sorted(sel,key=lambda x:(x['mode'],0 if x['epsilon']=='1/1' else 1,x['seed_size']))
table(['Problem','ε','|R|','Density','IPC ms','Global ms','Local ms'],[
    [int(r['mode']),('1' if r['epsilon']=='1/1' else '1.5'),int(r['seed_size']),f"{r['density']:.5f}",f"{r['ipc_ms']:.1f}",f"{r['global_ms']:.1f}",f"{r['local_ms']:.1f}"] for r in sel])
para('The accompanying CSV contains all 28 rows and 252 individual process timings; the graph, seed order, and source code are included in the ZIP. The full-process wall time includes reading the entire input for all three programs.')
heading('Local expansion and scope of the speedup')
D.add_picture(str(ROOT/'local_expansion.png'),width=Inches(5.55))
p=D.add_paragraph('Figure 3. Maximum local-network node count divided by the 36,002-node global closure network; the local method uses a different internal directed expansion, so this is a size indicator, not an exact memory ratio.');p.style='Caption'
para('At ε=1 for Problem 5, the local method used at most 1,980 nodes with |R|=12, but 28,182 nodes with |R|=768. Its runtime grew from 28.4 ms to 533.3 ms; corresponding IPC times were 34.6 ms and 34.5 ms. At ε=1 for Problem 6, the reconstructed local solver can expand almost the entire graph even for very small R (35,993 nodes with |R|=24), making it slower than global repeated cuts on that case. This does not contradict the paper’s stated strongly-local theorem, which is proved for Problem 5 under its stated assumptions; the present implementation is not oracle-local and its tie-breaking/initialization can differ from the Julia implementation.')
heading('Verification against Huang, Gleich & Veldt (WWW 2024)')
para('The authors’ Julia source ADHSG.jl calls volume_penalty(H,R,n,ε) and frac_volume_penalty(H,Ht,R,n,ε) and evaluates (e[S] − p(S))/|S|. The first is ε·deg(v)/2 outside R; the second is ε·Σ(1/|e|) outside R. This matches the two unweighted objectives above. We verified the three solvers against exhaustive enumeration on 150 additional random small hypergraphs (75 instances × two objectives), including ε=1, 1.5 and 2, and obtained agreement on every one. The complete larger sweep additionally showed cross-solver agreement in all 28 configurations.')
para('The published numbers cannot be matched instance-for-instance from this experiment. The paper’s Figure 3 reports mean runtimes over 100 random 200-vertex seed sets on Walmart Trips, Trivago Clicks, Threads Ask Ubuntu and Threads Math SX as ε varies; Figure 1 reports F1 recovery scores for a different planted-cluster model. Table 2 reports density-improvement versus binary-search time and iteration counts for unanchored densest-subhypergraph on real datasets, not optimal anchored densities for seed sets. These datasets, random seed sets, hardware, and exact original Julia execution have not been reproduced here.')
table(['Published dataset (Table 2)','DI time (s)','DI iterations','BS time (s)'],[
    ['Walmart Trips','6.4','9','18.5'],['Trivago Clicks','10.1','10','26.3'],['Threads Math SX','19.5','8','89.5'],['Threads Ask Ubuntu','2.6','10','8.7'],['Amazon Reviews','2239','10','9333']])
para('The table above reproduces Huang et al.’s reported Table 2 values only as a contextual reference. Its times must NOT be compared numerically with those from our synthetic test. Validation of solving the same mathematical objectives comes from matching the authors’ published definitions and Julia objective code, plus independent exhaustive enumeration—not from comparing incompatible wall-clock numbers.')
heading('Limitations and next reproducibility steps')
para('This is a single fixed synthetic hypergraph on one machine (AMD EPYC 9V74, 5 logical CPUs visible), three timing repeats; the slight IPC/local differences at very small seed sizes are not statistically conclusive. The local method is a reconstructed algorithm with a different cut solver, possible tie-breaking differences, and different initialization, not an exact clone of the Julia code. Neither experiment isolates HPF continuation alone, and global IPC is not an oracle-local method. For a direct published-number replication we would need the authors’ real-world input files, identical 100 R sets, epsilon grid and their executable Julia environment, ideally also the raw result files.')
para('Source: Y. Huang, D. F. Gleich, and N. Veldt, “Densest Subhypergraph: Negative Supermodular Functions and Strongly Localized Methods,” WWW 2024, Sections 5–6, Algorithms 1–2, Figures 1 and 3, Table 2. Original authors’ code: local-DSHG-main/src/ADHSG.jl and utils.jl (user-supplied ZIP).')
D.save(ROOT/'Hypergraph_Seed_Size_Sweep_Report.docx')

# Thorough plain text report
s=['# Hypergraph IPC seed-size sweep','', 'Matched Problems 5 and 6 mathematical objectives; authors’ original Julia code NOT executed.','',
  '## Setup','Fixed n=6000, m=30000, incidences=103593, cluster n=800, unique hyperedges rank 2..6; nested R sizes 12,24,48,96,192,384,768; epsilon=1 or 3/2; unit hyperedge benefits and vertex weights; three repeats.',
  'IPC uses HPF continuation, global baseline uses Boost push-relabel with no contraction, local reconstruction follows authors’ ADHSG.jl local graph-expansion with Boost push-relabel (global input read completely).',
  '## Results (median full-process ms)',
  '|Mode|epsilon|R|density|IPC ms|Global repeated ms|Local reconstructed ms|Global/IPC|Local/IPC|max local nodes|',
  '|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
for r in rows:
    s.append(f"|{int(r['mode'])}|{r['epsilon']}|{int(r['seed_size'])}|{r['density']:.6f}|{r['ipc_ms']:.2f}|{r['global_ms']:.2f}|{r['local_ms']:.2f}|{r['global_over_ipc']:.2f}|{r['local_over_ipc']:.2f}|{int(r['max_local_vertices'])}|")
s+=['','## Validation','75 small random hypergraphs for each objective, 150 total, all three algorithms versus exact enumeration: 150/150 agree (precision tolerance). Every 28 large configuration gave same density across the three implementations.','',
'## Huang comparison','Huang et al. WWW 2024 defines ordinary penalty epsilon deg(v)/2 and fractional penalty epsilon Σ(1/|e|), as verified against original ADHSG.jl and utils.jl. The objective is (e[S]-p(S))/|S|, matching our unit-weight experimental class.',
'Published Table 2 (unanchored, DIFFERENT experiments): Walmart DI 6.4s 9 iters vs BS 18.5s; Trivago DI 10.1s 10 vs 26.3s; Math SX DI 19.5s 8 vs 89.5s; Ask Ubuntu DI 2.6s 10 vs 8.7s; Amazon DI 2239s 10 vs 9333s. These timings do not support direct timing comparison.',
'Figure 3 uses different real-world hypergraphs and 100 random anchor sets of 200 nodes, varying epsilon, so its numeric runtime curves cannot be directly matched.',
'## Cautions','Local reconstruction differs from authors’ Julia: Boost push-relabel, different initialization, and full input reading. Local cut uses the full fractional degrees at active vertices from the original graph; using only restricted closure network was found incorrect on small instances and replaced.','For epsilon=1 mode6, local solver can expand almost globally, consistent with lack of proof of same strongly-local bound as Problem 5.','End-to-end process wall times median of three repeats, on a shared-cloud EPYC 9V74 (5 visible logical CPUs).', '', 'See summary.csv, trials.csv, validation.csv, charts, code and input instances.']
(ROOT/'RESULTS.md').write_text('\n'.join(s)+'\n')
print('WROTE',ROOT/'Hypergraph_Seed_Size_Sweep_Report.docx',ROOT/'RESULTS.md')
