"""Independent complex potential derivative of actual freehinge and three nested translations.
No analytic derivative/cable helper from producer reused. Conditional fixedrod contrast.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,ref,dump
from primary_tabs_independent80 import independent
from primary_module_design import route
from primary_islands92c import stop

def main(tag,source):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');cp=ROOT/'cad/exports/primaryP1_relief97a/definition.json';D=json.loads(cp.read_text());src=ROOT/'validation/integrated'/source/'cases.json';s=json.loads(src.read_text())[0];ledger=ROOT/'validation/integrated/primaryP1_materialgravity101a/material_ledger.json';rows=json.loads(ledger.read_text())['parts'];dd,P0,_=independent(np.array(s['state']),s['mesh']);a=dd[0][1][-1];R=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]);rot=lambda b:np.array([[np.cos(b),np.sin(b)],[-np.sin(b),np.cos(b)]]);e0=route(0)['t'][[0,2]]*.016;ys=np.array(s['free_swivel_unknowns']);clear=np.array([.0001,.00001,.00002]);swparts=('F0_SWIVEL_LOWER','F0_SWIVEL_UPPER','F0_SWIVEL_BOLT','F0_SWIVEL_NUT','F0_TIP_FACTORY_NIPPLE');groups={};masses=np.zeros(3)
 for r in rows:
  k=r['part_ID'];i=2 if k.startswith(swparts) else 1 if k=='F0_SWIVEL_SLEEVE' else 0 if k.startswith(('F0_SWIVEL_AXLE','F0_SWIVEL_SPACER')) else None
  if i is not None:groups[k]=(i,r);masses[i]+=r['conditional_mass_kg'];assert D['part_references'][k]==r['STEP']==ref(REPO/r['STEP']['path'])
 def potential(y,gravity=True):
  shifts=np.cumsum(y[:6].reshape(3,2)*clear[:,None],axis=0);P=P0+R@shifts[2];E=P+rot(y[6])@e0;v=E-[0,.020];length=np.sqrt(v@v);u=v/length;k=.01125/length;normal=k*u+np.sqrt(1-k*k)*np.array([-u[1],u[0]]);Q=np.array([0,.020])+.01125*normal;free=.01125*(np.pi/2-np.arctan(normal[1]/normal[0]))+np.sqrt((E-Q)@(E-Q));U=s['tension_N']*free
  if gravity:
   for i,r in groups.values():
    c=np.array(r['centroid_mm'])[[0,2]]*.001
    x=P+rot(y[6])@(c-route(0)['P'][[0,2]]*.001) if i==2 else dd[0][0][-1]+R@(c-[.0504,-.095]+shifts[i]);U+=9.80665*r['conditional_mass_kg']*x[1]
  return U
 grad=[]
 for j in range(7):
  y=ys.astype(complex);y[j]+=1e-25j;grad.append(float(potential(y).imag/1e-25))
 grad=np.array(grad);directions=ys[:6].reshape(3,2);downforce=np.cumsum(masses[::-1])[::-1,None]*np.array([0.,-9.80665]);source=json.loads((src.parent/'summary.json').read_text());F=s['tension_N']*np.array(source['cable_direction_XZ']);expected=np.array([-clear[i]*(R.T@(F+downforce[i])) for i in range(3)]).ravel();err=float(abs(grad[:6]-expected).max());tangent=[float(grad[2*i:2*i+2]@np.array([-directions[i,1],directions[i,0]])) for i in range(3)];y=ys.astype(complex);y[-1]+=1e-25j;drop=float(potential(y,False).imag/1e-25);checks=dict(source_local_branch=all(s['checks'].values()),actual_part_hashes=True,independent_freehinge=abs(grad[-1])<1e-11,independent_translation_gradient=err<1e-12,independent_seating_virtual_work=max(abs(np.array(tangent)))<1e-12,negative_control_omit_gravity_rejected=abs(drop)>1e-8)
 dump(out/'summary.json',dict(status='ACTUAL_P1_INDEPENDENT_FREE_SWIVEL_AND_NESTED_TRANSLATION_VIRTUAL_WORK_NOT_RELEASE',task_id='goal_primary_relief97a_free_swivel_gravity_and_nested_carrier_equilibrium102',candidate_reference=ref(cp),source=ref(src),material_ledger=ref(ledger),verifier=ref(out/'verifier.py'),independent_gradient_J=grad.tolist(),translation_gradient_error_J=err,freehinge_residual_Nm=float(grad[-1]),translation_tangent_virtual_work_J=tangent,negative_control_drop_gravity_axis_Nm=drop,checks={k:bool(v) for k,v in checks.items()},newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Frozenrod and no axialtilt derivative. New vectorfiniteYcontrast identifies missingtilts; this localcheck cannot qualify completebodyequilibrium.','Masslesscable/conditionalsolid densities/rigidcarrier; no globalenergy/history/dynamics/strength/sourcebounds.']))
 print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},gradient=grad.tolist(),error=err)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
