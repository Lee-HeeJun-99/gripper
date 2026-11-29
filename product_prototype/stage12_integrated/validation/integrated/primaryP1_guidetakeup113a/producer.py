"""Actual standard guide nominal bore/shaft radial takeup at a held failed pose.
Necessary geometry and wrench sensitivity only, no transferred operating PASS.
"""
import sys,json,shutil,itertools
import numpy as np
from baseline_registry import ROOT,REPO,S1,ref,dump
import primary_idler_route113e as design
from primary_module_design import tr,Ry
from primary_islands92c import stop
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,translate,common,bounds,overlap,export,volume
from build_stage1 import compound
TASK='goal_primary_locknut110a_spatial_cable_assembly_source_EA_and_full_Frame_wrench113'
def main(tag,source):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_guide113e/definition.json';D=json.loads(cp.read_text());src=ROOT/'validation/integrated'/source;f=json.loads((src/'finite_cable_field.json').read_text());r=json.loads((src/'cases.json').read_text())[0];E=np.array(f['E_mm']);C0=np.array([19.,0.,-6.]);CD=np.array([0.,0.,20.]);Ri=11.5;Rd=11.25;delta=.4;T=r['tension_N'];G=np.array([0.,0.,-.00974*9.80665]);C=C0.copy();history=[]
 def geom(C):
  de=E-C;u=de[[0,2]]/np.linalg.norm(de[[0,2]]);k=Ri/np.linalg.norm(de[[0,2]]);nr=k*u+np.sqrt(1-k*k)*np.array([-u[1],u[0]]);QA=C+Ri*np.array([nr[0],0,nr[1]]);pa=np.arctan2(nr[1],nr[0]);dd=(CD-C)[[0,2]];u=dd/np.linalg.norm(dd);k=(Ri-Rd)/np.linalg.norm(dd);nr=k*u+np.sqrt(1-k*k)*np.array([-u[1],u[0]])
  if nr[1]<0:nr=k*u-np.sqrt(1-k*k)*np.array([-u[1],u[0]])
  pb=np.arctan2(nr[1],nr[0]);QB=C+Ri*np.array([nr[0],0,nr[1]]);QD=CD+Rd*np.array([nr[0],0,nr[1]]);load=T*((E-QA)/np.linalg.norm(E-QA)+(QD-QB)/np.linalg.norm(QD-QB))+G;other=6+np.linalg.norm(QA-E)+Ri*(pb-pa)+np.linalg.norm(QB-QD);start=pb+(D['finished_cable_length_mm']-other)/Rd;return dict(E=E,QA=QA,QB=QB,QD=QD,thetaA=pa,thetaB=pb,start=start,eta=np.pi/2-start),load,other
 for i in range(30):
  g,F,other=geom(C);newC=C0+delta*F/np.linalg.norm(F);err=np.linalg.norm(newC-C);history.append(dict(iteration=i,center_mm=C.tolist(),force_N=F.tolist(),center_error_mm=float(err)));C=newC
  if err<1e-13:break
 g,F,other=geom(C);design.CI=C;w=design.wire(g);oldeta=f['rotor_angle_rad'];same_length=other+Rd*(np.pi/2-oldeta-g['thetaB']);posed={};selected=[]
 for k,rr in D['part_references'].items():
  if k.startswith('F0_GUIDE') or k=='PRODUCT_MOUNT':
   s=read(REPO/rr['path']);posed[k]=translate(s,*(C-C0)) if k=='F0_GUIDE_UP_UM000047' else s
  elif k.startswith(('F0_SPOOL','F0_DRUM','F0_STOCK_HUB','F0_SET_SCREW')):
   R=Ry(g['eta']);posed[k]=tr(read(REPO/rr['path']),R,CD-R@CD)
 posed['WIRE']=w;obj=read(ROOT/'validation/integrated/primaryP1_guideloaded113a/TEST_OBJECT.step');posed['OBJECT']=obj
 der=json.loads((ROOT/'validation/integrated/primaryP1_guideloaded113a/loaded_definition.json').read_text())['part_derivation']['F0_TIP_FACTORY_NIPPLE'];posed['TIP_NIPPLE']=tr(read(REPO/D['part_references']['F0_TIP_FACTORY_NIPPLE']['path']),np.array(der['rotation']),np.array(der['translation_mm']))
 hits=[];queries=0
 for a,b in itertools.combinations(posed,2):
  if a not in ['WIRE','F0_GUIDE_UP_UM000047'] and b not in ['WIRE','F0_GUIDE_UP_UM000047']:continue
  stop()
  if overlap(bounds(posed[a]),bounds(posed[b])):
   queries+=1;v=common(posed[a],posed[b])
   if v>1e-8:hits.append(dict(a=a,b=b,common_mm3=v))
 export(w,out/'TAKEUP_WIRE');export(posed['F0_GUIDE_UP_UM000047'],out/'SETTLED_GUIDE');export(compound(posed.values()),out/'NECESSARY_LOCAL_ASSEMBLY');alignment=np.linalg.norm(np.cross(C-C0,F));gap=2.4-2.-np.linalg.norm(C-C0);deta=g['eta']-oldeta
 checks=dict(nominal_bore_contact=abs(gap)<1e-9,positive_contact_reaction=np.linalg.norm(F)>0,normal_force_alignment=alignment<1e-8,local_exact_geometry_clear=not hits,same_command_fixed_length=abs(same_length-D['finished_cable_length_mm'])<1e-9)
 dump(out/'summary.json',dict(status='ACTUAL_GUIDE_RADIAL_TAKEUP_SAME_COMMAND_FIXED_LENGTH_CONTRAST_NOT_RELEASE',task_id=TASK,candidate_reference=ref(cp),producer=ref(out/'producer.py'),source=ref(src/'summary.json'),checks={k:bool(v) for k,v in checks.items()},source_pose_contact_domain_failed=not all(r['checks'].values()),iteration_history=history,nominal_pulley_center_mm=C0.tolist(),settled_pulley_center_mm=C.tolist(),nominal_radial_takeup_mm=delta,nominal_bore_gap_mm=float(gap),necessary_reaction_N=(-F).tolist(),same_command_length_error_mm=float(same_length-D['finished_cable_length_mm']),extra_rotor_angle_for_held_pose_fixed_length_rad=float(deta),exact_queries=queries,intersections=hits,actual_CAD=[ref(p) for p in sorted(out.iterdir()) if p.suffix in ['.step','.stl']],newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Nominal4.8bore/4shaft takeup only, not delivered tolerance/race/shaft deformation or installed preload/drag/strength. Axial float and full3D support law remain unqualified.','Held source pose already fails PET/Rail contact. Extra rotor angle explicitly changes commanded payout: not a valid same-command solution or new operating load. SourceEA/EI absent, no hidden compliance/fitted length.','Only required local guide/wire/object/Mount/rotor/nipple set checked; not full107part assembly or continuous path. Entire standard bearing is a nominal envelope, not internal race model.']))
 print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},center=C.tolist(),gap=gap,length_error=same_length-D['finished_cable_length_mm'],deta=deta,hits=hits)),flush=True)
if __name__=='__main__':main(*sys.argv[1:])
