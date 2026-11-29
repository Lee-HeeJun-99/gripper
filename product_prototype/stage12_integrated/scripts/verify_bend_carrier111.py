"""Independent finite-real virtual-work check of actual recoupled cable/carrier.
All14carrier plus4rodpose rows. Bodyweights from existing materialowned ledgers.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,ref,dump
from primary_finite_cable111b import CP,TASK
from primary_carrier_potential110 import Model
from primary_module_design import route
from primary_islands92c import stop

def diff(fun,x,h=1e-4):
 return np.stack([(fun(x-2*h*e)-8*fun(x-h*e)+8*fun(x+h*e)-fun(x+2*h*e))/(12*h) for e in np.eye(len(x))],axis=-1)
def main(tag):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');rows=[]
 for case in ['30slip','40slip','50slip','50locked']:
  src=ROOT/'validation/integrated'/('primaryP1_bendcarrier111_'+case);c=json.loads((src/'carrier.json').read_text());summary=json.loads((src/'summary.json').read_text());deg=summary['command_deg'];m=Model(f'primaryP1_currentgeometry110_{deg}');x=np.array(c['unknowns']);pose=np.r_[m.P0,float(np.arctan2(m.R[0,2],m.R[0,0]))];z=np.r_[x,pose];geom=lambda zz:m.geometry(zz[:14],pose=zz[14:]);R=np.array(c['rotations'][2]);J=diff(lambda zz:geom(zz)[4],z);JR=diff(lambda zz:geom(zz)[3][2],z);A=np.einsum('abi,cb->aci',JR,R);Jw=np.array([A[2,1],A[0,2],A[1,0]]);field=json.loads((src/'cable_field.json').read_text());F=np.array(field['force_on_terminal_N']);M=np.array(field['moment_on_terminal_Nmm']);external=-J.T@F-Jw.T@M;weights=[]
  for i,parts in enumerate(m.groups):
   for r in parts:
    def point(zz):
     g=geom(zz);return g[2][i]+g[3][i]@(np.array(r['centroid_mm'])-m.nom)
    f=np.array([0.,0.,-9.80665*r['conditional_mass_kg']]);external-=diff(point,z).T@f;weights.append(dict(part_ID=r['part_ID'],force_N=f.tolist(),world_point_mm=point(z).tolist()))
  JJ=diff(m.constraints,x);active=np.array(c['active_constraints']);lam=np.array(c['dual_Nmm']);res=external[:14]-JJ[active].T@lam;old=np.array(c['rod_pose_gradient_N_Nmm']);pg=external[14:];cent=np.array(c['centers_mm'][0]);wrench=np.r_[F,np.cross(np.array(c['exit_mm'])-cent,F)+M]
  for r in weights:
   f=np.array(r['force_N']);wrench+=np.r_[f,np.cross(np.array(r['world_point_mm'])-cent,f)]
  Q=np.array(field['Q_mm']);C=np.array([0,0,20]);fd=np.array(field['force_on_drum_N']);md=np.array(field['moment_on_drum_Nmm']);oldF=np.array(json.loads((ROOT/'validation/integrated'/f'primaryP1_currentgeometry110_{deg}'/'carrier.json').read_text())['cable_force_N']);newdrum=np.cross(Q-C,fd)+md;olddrum=np.cross(Q-C,-oldF)
  checks=dict(all18rows=len(external)==18,independent14carrier_force_moment=bool(abs(res).max()<1e-8),all_gap=bool(min(c['gaps'])>=-1e-9),duals=bool(min(lam)>=0))
  rows.append(dict(case=case,source=ref(src/'summary.json'),cable_field=ref(src/'cable_field.json'),all18_generalized_gradient_Nmm=external.tolist(),independent14carrier_stationarity_residual_Nmm=res.tolist(),max_stationarity_Nmm=float(abs(res).max()),held_rod_pose_gradient_N_Nmm=pg.tolist(),old_rod_pose_gradient_N_Nmm=old.tolist(),new_minus_old_held_rod_gradient_N_Nmm=(pg-old).tolist(),carrier_wrench_at_axle_center_N_Nmm=wrench.tolist(),old_rod_unchanged_but_new_load_differs=True,drum_free_span_torque_change_Nmm=(newdrum-olddrum).tolist(),weights=weights,checks=checks,finite_drum_clamp_couple_is_physical_device=False))
  print(case,checks,abs(res).max(),pg-old,flush=True)
 dump(out/'summary.json',dict(status='ACTUAL_P1_INDEPENDENT18ROW_FINITE_CABLE_CARRIER_WRENCH_AUDIT_HELDROD_LOAD_CHANGED_NOT_RELEASE',task_id=TASK,candidate_reference=ref(CP),producer=ref(out/'producer.py'),rows=rows,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['All18virtualwork rows evaluated with independent real fivepoint derivatives of actualworld positions and rotations; bearingpoint constraints retained unchanged.','Carrier14stationarity checked. Remaining4rows report changedload onto heldplanarrod; no fictitiousreaction silently cancels it. Full3Drod/Frame/fixture still unqualified.','Free-span drumreaction is conditional on unprovided tangentclamp/curvaturejump. It is not new valid motor operating/protectedpeak rating or a releasedcontinuousrodcontact result.']))
 return 0 if all(all(r['checks'].values()) for r in rows) else 2
if __name__=='__main__':sys.exit(main(sys.argv[1]))
