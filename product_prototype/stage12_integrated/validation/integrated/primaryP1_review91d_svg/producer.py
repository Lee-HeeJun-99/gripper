"""Review image tessellated directly from actual P1 STEP, display subset only."""
import sys,json,shutil,numpy as np
from baseline_registry import ROOT,REPO,S1,ref,sha,dump
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.TopoDS import TopoDS
from OCP.TopLoc import TopLoc_Location
from OCP.BRep import BRep_Tool
out=ROOT/'validation/integrated/primaryP1_review91d_svg';out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_slideclear91d/definition.json';cad=json.loads(cp.read_text());ids=['BENCH_SUPPORT','EXTERNAL_BENCH_PLATE','F0_MICRO_MOTOR','F0_STOCK_HUB','F0_SPOOL','MOTOR_CAP','F0_ROOT_BACK','F0_ROOT_FRONT','F0_RAIL_L','F0_RAIL_R','F0_SKIN','F0_TERMINAL_FRONT','F0_TERMINAL_BACK','F0_SWIVEL_LOWER','F0_SWIVEL_UPPER','F0_TENDON_WIRE'];ids += [n for n in cad['part_references'] if n.startswith(('MOUNT_DISC','MOUNT_SEAT','MOUNT_BOLT','MOUNT_NUT','F0_TERMINAL_FLUSH','F0_SWIVEL_BOLT','F0_SWIVEL_NUT'))];meshes={}
for n in ids:
 assert not(ROOT/'runtime/STOP').exists();r=cad['part_references'][n];assert sha(REPO/r['path'])==r['SHA256'];s=read(REPO/r['path']);BRepMesh_IncrementalMesh(s,.18,False,.4,True).Perform();tris=[];ex=TopExp_Explorer(s,TopAbs_FACE)
 while ex.More():
  f=TopoDS.Face_s(ex.Current());ex.Next();loc=TopLoc_Location();tri=BRep_Tool.Triangulation_s(f,loc)
  if tri is None:raise RuntimeError('missingtriangulation')
  pp=[]
  for k in range(1,tri.NbNodes()+1):
   q=tri.Node(k).Transformed(loc.Transformation());pp.append([q.X(),q.Y(),q.Z()])
  pp=np.array(pp)
  for k in range(1,tri.NbTriangles()+1):tris.append(pp[np.array(tri.Triangle(k).Get())-1])
 meshes[n]=np.array(tris)
# Native vector engineering view avoids the incompatible installed matplotlib binary.
from html import escape
colors={'F0_TERMINAL_FRONT':'#3478bf','F0_TERMINAL_BACK':'#50a86b','F0_RAIL_L':'#e7a735','F0_RAIL_R':'#e7a735','F0_SKIN':'#e7a735','F0_TENDON_WIRE':'#cc3322','BENCH_SUPPORT':'#9aa4aa','EXTERNAL_BENCH_PLATE':'#bac3c9'}
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="840" viewBox="0 0 1400 840"><rect width="1400" height="840" fill="#fafafa"/>','<text x="30" y="35" font-family="sans-serif" font-size="24">Actual STEP geometry: P1 slideclear91d / 102 parts</text>','<text x="30" y="62" font-family="sans-serif" font-size="16">Nominal display subset. Front blue / Back green / Rail-PET orange. No strength, preload or release claim.</text>']
for panel in [0,1]:
 tris=[]
 for name,ts in meshes.items():
  if panel and name not in ['F0_TERMINAL_FRONT','F0_TERMINAL_BACK','F0_RAIL_L','F0_RAIL_R','F0_SKIN','F0_SWIVEL_LOWER','F0_SWIVEL_UPPER'] and not name.startswith(('F0_TERMINAL_FLUSH','F0_SWIVEL_BOLT','F0_SWIVEL_NUT')):continue
  for t in ts:
   if panel and t[:,2].mean()>-70:continue
   tris.append((t,name))
 M=np.array([[.82,-.57,0],[.20,.29,-1],[.57,.82,.35]])
 allp=np.concatenate([t@M.T for t,name in tris]);lo=allp[:,:2].min(0);hi=allp[:,:2].max(0);scale=min(640/(hi[0]-lo[0]),640/(hi[1]-lo[1]));offset=np.array([30+panel*700,115])+(np.array([640,640])-(hi-lo)*scale)/2
 for t,name in sorted(tris,key=lambda q:float((q[0]@M.T)[:,2].mean()),reverse=True):
  pp=((t@M.T)[:,:2]-lo)*scale+offset;points=' '.join(f'{x:.2f},{y:.2f}' for x,y in pp);col=colors.get(name,'#817497');alpha='.55' if name in ['BENCH_SUPPORT','EXTERNAL_BENCH_PLATE'] else '.94';svg.append(f'<polygon points="{points}" fill="{col}" fill-opacity="{alpha}" stroke="#334" stroke-width=".12"/>')
 title='Motor - Drum - Tendon - Finger - Root - Mount - fixture' if not panel else 'Outward guardrails + open distal Back passage'
 svg.append(f'<text x="{30+panel*700}" y="800" font-family="sans-serif" font-size="17">{escape(title)}</text>')
svg.append('</svg>');(out/'actual_CAD_review.svg').write_text('\n'.join(svg));dump(out/'summary.json',dict(status='ACTUAL_STEP_TESSELLATED_NATIVE_VECTOR_REVIEW_NOT_VALIDATION',candidate_reference=ref(cp),producer=ref(out/'producer.py'),image=ref(out/'actual_CAD_review.svg'),displayed_part_IDs=ids,actual_full_part_count=102,omitted_part_IDs=[n for n in cad['part_references'] if n not in ids],triangles={n:len(t) for n,t in meshes.items()},whole_system_release=False,newly_qualified_system_gate_ids=[]));print('Native SVG actual STEP review written')
