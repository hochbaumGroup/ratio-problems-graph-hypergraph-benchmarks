#!/usr/bin/env python3
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import csv,statistics
from pathlib import Path
root=Path(__file__).resolve().parent
out=Path('/mnt/data/Huang_Walmart_Trivago_Real_Data_Comparison.docx')
rows=list(csv.DictReader((root/'real'/'real_data_summary.csv').open()))
index={(r['dataset'],int(r['mode']),float(r['epsilon']),r['algorithm']):r for r in rows}

W='walmart-trips';T='trivago-clicks'
def r(ds,mode,eps,alg):return index.get((ds,mode,eps,alg))
def fval(v,n=6):return ('—' if v is None else f'{float(v):.{n}f}')
def get(ds,mode,eps,alg,key):
 q=r(ds,mode,eps,alg);return None if q is None else q[key]
def shade(cell,color='E9EEF5'):
 tcPr=cell._tc.get_or_add_tcPr(); sh=OxmlElement('w:shd');sh.set(qn('w:fill'),color);tcPr.append(sh)
def celltext(c,t):
 c.text=str(t);c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
 for p in c.paragraphs:
  for run in p.runs:run.font.size=Pt(8.15)

doc=Document();sec=doc.sections[0];sec.top_margin=Inches(.54);sec.bottom_margin=Inches(.52);sec.left_margin=Inches(.66);sec.right_margin=Inches(.66)
styles=doc.styles;styles['Normal'].font.name='Aptos';styles['Normal'].font.size=Pt(8.85);styles['Normal'].paragraph_format.space_after=Pt(3)
styles['Title'].font.name='Aptos Display';styles['Title'].font.size=Pt(16);styles['Title'].font.color.rgb=RGBColor(25,50,78)
styles['Heading 1'].font.name='Aptos Display';styles['Heading 1'].font.size=Pt(10.3);styles['Heading 1'].font.color.rgb=RGBColor(25,50,78);styles['Heading 1'].paragraph_format.space_before=Pt(7);styles['Heading 1'].paragraph_format.space_after=Pt(2)
styles['Heading 2'].font.size=Pt(9.5);styles['Heading 2'].font.color.rgb=RGBColor(25,50,78)

def para(text='',boldlead=None):
 p=doc.add_paragraph()
 if boldlead and text.startswith(boldlead):p.add_run(boldlead).bold=True;p.add_run(text[len(boldlead):])
 else:p.add_run(text)
 return p

def table(headers,body, widths=None):
 tb=doc.add_table(rows=1,cols=len(headers));tb.style='Light Shading Accent 1';tb.alignment=WD_TABLE_ALIGNMENT.CENTER
 for i,h in enumerate(headers):
  celltext(tb.rows[0].cells[i],h);shade(tb.rows[0].cells[i],'DDE7F1')
  for run in tb.rows[0].cells[i].paragraphs[0].runs:run.bold=True
 for row in body:
  cells=tb.add_row().cells
  for i,v in enumerate(row):celltext(cells[i],v)
 doc.add_paragraph().paragraph_format.space_after=Pt(0)
 return tb

h=sec.header.paragraphs[0];h.text='IPC  |  Reproducible hypergraph experiments';h.style='Caption';h.alignment=WD_ALIGN_PARAGRAPH.RIGHT
p=sec.footer.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.CENTER
p.add_run('Walmart Trips / Trivago Clicks     •     October 19, 2026')

doc.add_paragraph('Real-data replication: IPC versus Huang et al. (WWW 2024)',style='Title')
para('Walmart Trips and Trivago Clicks  |  Unanchored Table 2 and anchored Problems 5–6')
doc.add_heading('Main findings',1)
para('The two original Cornell data archives supplied by the user were processed with the hypergraph cleaning steps in the authors’ Julia repository. On the resulting identical inputs, IPC and a C++ implementation of Huang et al.’s GLOBAL density-improvement method using their flow gadget return the same optimum for every completed Problem 5 comparison. All reported selected-set objectives have been recomputed directly from the incidences, independent of either solver.')
para('Most notably, initializing the global reconstruction with S₀ = V exactly reproduces Table 2’s reported iteration counts: 9 for Walmart and 10 for Trivago. These counts are an independent agreement with a result actually published in the paper. Julia itself was not executed.')
doc.add_heading('Data processing and dataset identity',1)
table(['Dataset','Original vertices','Processed vertices','Hyperedges','Incidences','Mean rank'],[
 ['Walmart Trips','88,860','87,380','65,351','450,940','6.9003'],
 ['Trivago Clicks','172,738','172,738','220,971','701,952','3.1767']])
para('Processing: deduplicate repeated incidences and repeated hyperedges; discard rank-1 hyperedges; retain the largest vertex component; order hyperedges by rank. Source ZIP SHA-256 and processed-hypergraph SHA-256 are recorded in the manifests in the reproducibility package.')

doc.add_heading('Direct check of published Table 2 (unanchored DSHG)',1)
table(['Dataset','Paper DI iterations','Reconstructed DI iterations','Independently evaluated optimum','Optimal set'],[
 ['Walmart','9','9','226/39 = 5.7948717949','39 vertices, 226 edges'],
 ['Trivago','10','10','679/37 = 18.3513513514','37 vertices, 679 edges']])
para('Published Table 2 global-density-improvement times: 6.4 s (Walmart), 10.1 s (Trivago). Our C++/Boost reconstruction takes approximately 6–7 s and 10–11 s respectively on this host. Similar numerical times across different hardware and programming languages are not a controlled timing replication; the identical iteration counts are the stronger check.')

doc.add_heading('Anchored Problem 5: same new 200-vertex seed sets',1)
para('For each dataset, one deterministic seed set was generated by sampling 10 starting vertices and expanding by hypergraph walks to 200 vertices. The same seed set was reused for both algorithms and every ε. It is NOT one of the authors’ unpublished Figure 3 seed sets. All capacities and rewards use unit weights.')
body=[]
for ds,label in [(W,'Walmart'),(T,'Trivago')]:
 for eps in [0,0.1,0.25,0.5,1.0]:
  if not r(ds,5,eps,'Huang_GADGET_CPP_Boost'):continue
  ipc=r(ds,5,eps,'IPC');hg=r(ds,5,eps,'Huang_GADGET_CPP_Boost')
  sp=float(hg['median_wall_s'])/float(ipc['median_wall_s'])
  body.append([label,f'{eps:g}',fval(ipc['optimum'],8),fval(ipc['median_wall_s'],3),fval(hg['median_wall_s'],3),f'{sp:.1f}×'])
table(['Dataset','ε','Same optimum','IPC (s)','Huang-style (s)','Speed ratio'],body)
para('Times are median end-to-end wall times over two runs. The C++ baseline uses Boost push-relabel without continuation; IPC uses HPF. Neither Julia nor the strongly localized Algorithm 2 was timed.')

# Give page break if page 1 might be long; page styles keep table together automatically.
doc.add_heading('Anchored Problem 6: fractional volume',1)
para('Walmart’s processed hyperedge ranks have least common multiple 26,771,144,400. An extended exact-integer-penalty build of the original HPF/IPC prototype can represent these costs using scale 26,771,144,400 and internal accuracy 0; the resulting parameter grid is therefore much finer than 10⁻¹⁰. Its returned values agree with the authors’ gadget reconstruction and the independent evaluator.')
body=[]
for eps in [0,0.1,0.25,0.5,1.0,1.5]:
 ipc=r(W,6,eps,'IPC_wideLCM_accuracy0');bg=r(W,6,eps,'Huang_GADGET_CPP_Boost')
 body.append([f'{eps:g}',fval(ipc['optimum'],10),fval(ipc['median_wall_s'],3),fval(bg['median_wall_s'],3),
             f"{float(bg['median_wall_s'])/float(ipc['median_wall_s']):.1f}×"])
table(['Walmart ε','Both methods: optimum','IPC (s)','Huang-style (s)','Speed ratio'],body)
para('For Trivago, the rank LCM is approximately 3.675 × 10²⁵, beyond the IPC prototype’s signed 64-bit capacity representation. At ε=0.5, TWO independently constructed C++ networks—the authors’ hyperedge gadget and the direct bipartite closure network—return the same Problem 6 optimum, 5.0960197950. Its selected set has 81 vertices and 1,164 contained hyperedges, with fractional anchoring penalty 751.2223966. This is not an IPC timing comparison for Trivago Problem 6.')

doc.add_heading('Objective definitions and numerical validation',1)
para('Problem 5: max over nonempty S of [e[S] − (ε/2)∑(v in S\\R) d(v)] / |S|.  Problem 6: max over nonempty S of [e[S] − ε∑(v in S\\R)∑(e∋v)1/|e|] / |S|.')
para('The two objectives are genuinely different on these hypergraphs. For Walmart at ε=0.1, Problem 5 = 2.5086206897 whereas Problem 6 = 4.1723883779. For Trivago at ε=0.5, Problem 5 = 1.5000000000 whereas Problem 6 = 5.0960197950. Each returned value is independently recomputed from the selected vertices and hyperedges.')

doc.add_heading('Limits, interpretation, and reproducibility',1)
para('1. Original Julia not executed: the comparison is against an independently compiled C++/Boost implementation matching the authors’ global gadget network and seed-set initialization, not a measurement of Julia execution. The published local Algorithm 2 is a different strongly localized procedure and was not timed on these real datasets.')
para('2. Seeds: the original Figure 3 uses 100 different 200-vertex reference sets per dataset, generated by 10 sampled vertices and random walks. Their seeds and plotted per-trial objective values are not supplied; our reproducible seeds cannot reproduce their exact Figure 3 points.')
para('3. Exactness: a selected-set objective is evaluated precisely from its incidence data (up to floating-point presentation). This confirms feasibility and numerical agreement, but alone does not constitute a formal post-hoc cut optimality certificate for every floating-point computation. Walmart Problem 6 uses exact integralized fractional penalties; Trivago Problem 6 cannot currently run with the exact 64-bit IPC prototype.')
para('4. Benchmark fairness: CPU, programming language, garbage collection, flow primitive, network topology, and continuation all differ. The times should be described as complete-implementation comparisons, not the isolated acceleration due to parametric continuation.')
para('Package contents: original Cornell archives and hashes, preprocessing scripts and processed incidence files, vertex remapping, seed IDs, C and C++ solver sources with notices, reproducible build and run instructions, all solver-trial CSVs, Table 2 selected vertex sets, and the consolidated summary. All new experiment identifiers and objectives are explicit.')

out.parent.mkdir(parents=True,exist_ok=True)
doc.save(out)
print(out,'bytes',out.stat().st_size)
