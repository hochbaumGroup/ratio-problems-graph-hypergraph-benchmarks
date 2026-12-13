import csv,pathlib,statistics
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
ROOT=pathlib.Path(__file__).resolve().parent
rows=list(csv.DictReader(open(ROOT/'results/summary.csv')))
fmt=lambda x:f'{float(x):.2f}'
d=Document();sec=d.sections[0];sec.top_margin=Inches(.77);sec.bottom_margin=Inches(.75);sec.left_margin=Inches(.8);sec.right_margin=Inches(.8)
styles=d.styles;styles['Normal'].font.name='Aptos';styles['Normal'].font.size=Pt(9.2);styles['Normal'].paragraph_format.space_after=Pt(5)
for t,s in [('Title',17),('Heading 1',12),('Heading 2',10.5)]:
 styles[t].font.name='Aptos Display'; styles[t].font.size=Pt(s);styles[t].font.color.rgb=RGBColor(21,55,80)
d.add_heading('IPC versus reconstructed incremental min-cut\nAnchored density: graph cases of Problems 5 and 6',0)
p=d.add_paragraph('Preliminary controlled experiment  |  18 October 2026');p.runs[0].italic=True
p=d.add_paragraph();p.add_run('Scope. ').bold=True;p.add_run('The graph version of Huang–Gleich–Veldt Problem 5 (ordinary volume) is exactly equivalent to their Problem 6 (fractional volume), using the same locality parameter ε. This equivalence holds only for graph edges of cardinality two; the experiments do not cover general hypergraphs or their strongly local Algorithm 2.')
d.add_heading('Mathematical reduction',1)
d.add_paragraph('For seed set R, edge-weighted degree dᵢ, and optional positive denominator weights qᵢ, maximize:')
p=d.add_paragraph('    [ C(S,S) − (ε/2) d(S ∩ (V\\R)) ]  /  Σᵢ∈S qᵢ  ,   S nonempty.');p.runs[0].bold=True
p=d.add_paragraph('Orient each graph edge once. Write dᵢ⁺ for weighted outdegree. The λ-cut network has constant arcs of capacity uᵢⱼ and node coefficient aᵢ(λ) = dᵢ⁺ − (ε/2)dᵢ·1[i∉R] − λqᵢ. Its source/sink capacities are max(aᵢ,0) and max(−aᵢ,0). The network has n+2 nodes and at most m+2n arcs.')
d.add_heading('Compared implementations',1)
d.add_paragraph('IPC: original UC Berkeley C implementation, with weighted edges, signed vertex rewards and positive weighted denominators; uses continuation and the super-compact graph. Baseline: independently implemented Huang-style density improvement, rebuilding the compact symmetric graph at each λ, using Boost push-relabel, without nestedness contraction or parametric continuation. Neither uses peeling initialization; both begin at the full-graph ratio.')
d.add_heading('Benchmark results',1)
d.add_paragraph('15 deterministic synthetic graphs, from 80 to 10,000 vertices. Both methods returned matching optima within the IPC reporting tolerance. IPC was faster on all 15. Median slowdown for the baseline was 8.30×. Times below are medians of 4–5 end-to-end subprocess measurements, after per-instance warm-ups.')
t=d.add_table(rows=1,cols=6);t.style='Light Shading Accent 1';t.alignment=WD_TABLE_ALIGNMENT.CENTER
headers=['Instance','n','ε','IPC (ms)','Baseline (ms)','Ratio']
for c,h in zip(t.rows[0].cells,headers):c.text=h
for i,row in enumerate(rows):
 rr=t.add_row().cells
 vals=[row['kind']+(' / wt-q' if row['weighted_denominator']=='True' else ''),str(row['n']),row['epsilon'],fmt(float(row['ipc_median_s'])*1000),fmt(float(row['inc_median_s'])*1000),fmt(row['slowdown'])+'×']
 for c,v in zip(rr,vals):c.text=v
 for c in rr:c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
for cell in t.rows[0].cells:
  tcPr=cell._tc.get_or_add_tcPr();tag=OxmlElement('w:tblHeader');tag.set(qn('w:val'),'true');tcPr.append(tag)
for row in t.rows:
 for cell in row.cells:
  for para in cell.paragraphs:
   para.paragraph_format.space_after=Pt(0)
   for run in para.runs:run.font.size=Pt(8)
d.add_heading('Independent correctness validation',1)
d.add_paragraph('A separate 230-instance test used exhaustive enumeration on random graphs with 3–11 vertices, ε ∈ {0, 0.5, 1, 1.5, 2}, weighted edges and denominators, and arbitrary nonempty seed sets. Across 460 solver comparisons, the maximum absolute density error was 9.1×10⁻⁶.')
d.add_heading('Interpretation and limitations',1)
d.add_paragraph('These results are evidence for the complete IPC implementation versus the independent C++ reconstruction of an incremental/compact/push-relabel method. They are not timings of Huang et al.’s Julia code. The methods differ in continuation, contraction, auxiliary network size, and underlying min-cut implementation; therefore, observed speed differences cannot be attributed solely to continuation. The graph-only tests do not evaluate strongly local algorithms, whose running time can depend on the seed region rather than the full input graph. Results are preliminary, not a peer-reviewed comparison.')
d.add_paragraph('Sources: Huang, Gleich and Veldt, WWW 2024, Problems 5–6; Hochbaum, KDIR 2024, Incremental Parametric Cut; supplied graph reduction for anchored density. The reproduction package includes original IPC source and license, C++ baseline, 15 graph inputs, 230-instance validator, raw timing records and exact run instructions.')
ft=sec.footer.paragraphs[0];ft.alignment=WD_ALIGN_PARAGRAPH.CENTER;ft.add_run('Graph specialization • independent benchmark • source and data included')
path=ROOT/'Anchored_Problems5_6_IPC_benchmark.docx';d.save(path);print(path)
