"""Actual P1 finite outlet, independent local rigid geometry and section integration.
No historical shape/tolerance/acceptance change. Coordinate contrasts are evidence only.
"""
import sys,json,shutil,math
import numpy as np
from scipy.integrate import quad
from baseline_registry import ROOT,REPO,S1,ref,dump
from primary_module_design import route,Ry,tr
from primary_islands92c import stop
from primary_outlet103 import wedge
sys.path.insert(0,str(S1/'scripts'))
from incremental_stage1 import read,cyl,cut,common,volume,export
from OCP.BRepCheck import BRepCheck_Analyzer
TASK='goal_primary_endfloat103a_finite_outlet_consistency_and_spatial_carrier_feedback104'
CP=ROOT/'cad/exports/primaryP1_endfloat103a/definition.json'

def section(a,th):
 # Integrate the positive radial sliver over wire end-disk coordinates u,v.
 # s ranges from bore intersection to the nipple end plane. Independent order
 # from103: no disk-area subtraction; exact axial length integrated directly.
 st,ct=math.sin(th),math.cos(th)
 if st==0:return 0.,0.
 def outer(u):
  vmax=math.sqrt(max(0,a*a-u*u))
  def f(v):
   r=math.sqrt(max(0,a*a-v*v))
   return max(0.,(u*u/(ct*ct)-a*a+v*v)/(st*(u/ct+r)))
  vmin=math.sqrt(max(0,a*a-u*u/(ct*ct)))
  return 2*quad(f,vmin,vmax,epsabs=1e-17,epsrel=1e-9,limit=200)[0]
 return quad(outer,0,a,epsabs=1e-15,epsrel=1e-9,points=[a*ct],limit=200)

def main(tag):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py')
 D=json.loads(CP.read_text());sr=ROOT/'validation/integrated/primaryP1_freeswivel103a/summary.json';s=json.loads(sr.read_text());g=route(0);P=np.array(s['axis_XZ_m']);P=np.array([P[0],0,P[1]])*1000;R=Ry(s['free_swivel_angle_rad']);E=P+16*R@g['t'];di=np.array(s['cable_direction_XZ']);di=np.array([di[0],0,di[1]]);bore=R@g['t'];th=math.acos(np.clip(di@bore,-1,1));x=(di-bore*(di@bore));x/=np.linalg.norm(x);y=np.cross(bore,x);L=np.column_stack([x,y,bore]);assert np.linalg.det(L)>0
 nipple=read(REPO/D['part_references']['F0_TIP_FACTORY_NIPPLE']['path']);posed=tr(nipple,R,P-R@g['P']);local=tr(posed,L.T,-L.T@E);lead=cyl(.25,tuple(E),10,tuple(di));llead=tr(lead,L.T,-L.T@E)
 ideal=cut(cyl(1.4,(0,0,-3),3,(0,0,1)),cyl(.25,(0,0,-3),3,(0,0,1)));straight=cyl(.25,(0,0,0),10,(math.sin(th),0,math.cos(th)))
 C=np.array([0.,0.,20.]);de=E-C;u=de/np.linalg.norm(de);k=11.25/np.linalg.norm(de);nr=k*u+np.sqrt(1-k*k)*np.array([-u[2],0,u[0]]);Q=C+11.25*nr
 reverselead=cyl(.25,tuple(Q),float(np.linalg.norm(E-Q)),tuple((E-Q)/np.linalg.norm(E-Q)))
 savedwire=read(ROOT/'validation/integrated/primaryP1_freewire103a/WIRE_40.0.step')
 pairs=[('actual_world',posed,lead),('actual_local',local,llead),('ideal_local',ideal,straight),('saved_whole_wire',posed,savedwire),('reverse_full_length_lead',posed,reverselead)]
 rows=[]
 for name,a,b in pairs:
  stop();rows.append(dict(contrast=name,common_mm3=common(a,b),valid_inputs=bool(BRepCheck_Analyzer(a).IsValid() and BRepCheck_Analyzer(b).IsValid())))
 a=.25;v1,e1=wedge(a,th);v2,e2=section(a,th);controls=[]
 for angle in [0.,th/2,th,th*2]:
  v,e=section(a,angle);controls.append(dict(angle_rad=angle,section_mm3=v,prior_order_mm3=wedge(a,angle)[0],error_mm3=e))
 # The OCCT tiny common may have poor geometric integration even when its
 # boundary is usable. Reintegrate its exact boundary with successively tighter
 # GProp adaptive integration. No shape healing and no changed Boolean tolerance.
 from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
 from OCP.BRepGProp import BRepGProp
 from OCP.GProp import GProp_GProps
 integ=[]
 for name,a,b in pairs:
  c=BRepAlgoAPI_Common(a,b).Shape();export(c,out/('COMMON_'+name))
  for eps in [1e-6,1e-9,1e-12]:
   p=GProp_GProps();err=BRepGProp.VolumeProperties_s(c,p,eps,True,False)
   integ.append(dict(contrast=name,requested_relative_error=eps,reported_error=float(err),volume_mm3=p.Mass()))
 export(local,out/'ACTUAL_NIPPLE_LOCAL');export(llead,out/'ACTUAL_LEAD_LOCAL')
 checks=dict(source_identity=ref(REPO/D['part_references']['F0_TIP_FACTORY_NIPPLE']['path'])==D['part_references']['F0_TIP_FACTORY_NIPPLE'],rigid_rotation=float(np.linalg.norm(L.T@L-np.eye(3)))<1e-12,independent_orders=abs(v1-v2)<1e-13,all_controls=all(abs(r['section_mm3']-r['prior_order_mm3'])<1e-13 for r in controls),valid_inputs=all(r['valid_inputs'] for r in rows),positive_ideal_interference=v2>0)
 dump(out/'summary.json',dict(status='ACTUAL_P1_FINITE_OUTLET_LOCAL_COORDINATE_AND_INDEPENDENT_SECTION_VALIDATION_NOT_RELEASE',task_id=TASK,candidate_reference=ref(CP),producer=ref(out/'producer.py'),source=ref(sr),dependencies=[ref(ROOT/'scripts'/p) for p in ['primary_module_design.py','primary_outlet103.py']],actual_exit_mm=E.tolist(),actual_bore_direction=bore.tolist(),actual_cable_direction=di.tolist(),misalignment_rad=th,local_basis=L.tolist(),default_BRep_measurements=rows,adaptive_volume_measurements=integ,independent_endpoint_integrals_mm3=[v1,v2],quadrature_errors_mm3=[e1,e2],controls=controls,original_intersection_limit_mm3=1e-8,checks=checks,actual_loaded_CAD=[ref(p) for p in out.iterdir() if p.suffix in ['.step','.stl']],newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Rigid straight wire at equal-radius finished outlet only; no source-owned strand/EI/clamp law.','Original complete-assembly103 Boolean FAIL remains immutable. Independent integration cannot promote it to PASS.','Positive local geometric intrusion is not an admissible finite cable equilibrium; all22 gates remain.']))
 print(json.dumps(dict(checks=checks,default=rows,adaptive=integ,integrals=[v1,v2])),flush=True)
 return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
