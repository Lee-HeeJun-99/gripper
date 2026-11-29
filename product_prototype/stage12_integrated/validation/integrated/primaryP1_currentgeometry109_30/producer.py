"""Independent current-state geometry reconstruction, preserving stale source fields.
No second equilibrium solve, geometry tolerance relaxation, or historical edit.
"""
import sys,json,shutil
import numpy as np
from scipy.optimize import minimize_scalar
from baseline_registry import ROOT,REPO,ref,dump
from primary_tabs_independent80 import independent
from primary_carrier_potential109 import CP,TASK
from primary_islands92c import stop
def pt(data,n,L,s,offset):
 p,a,e,_=data;h=L/n;i=min(int(float(np.real(s))/h),n-1);f=(s-i*h)/h;aa=a[i];bb=aa+f*(a[i+1]-aa);mid=(aa+bb)/2
 return p[i]-h*f*(1+e[i])*np.sinc((bb-aa)/(2*np.pi))*np.array([np.sin(mid),np.cos(mid)])+offset*np.array([-np.cos(bb),np.sin(bb)])
def closest(data,n,ps):
 candidates=[];h=.088/n
 for i in range(n):
  def distance(f):
   delta=pt(data,n,.088,(i+f)*h,.0001)-ps;return float(delta@delta)
  sol=minimize_scalar(distance,bounds=(0,1),method='bounded',options={'xatol':1e-14})
  candidates.extend((distance(f),(i+f)*h) for f in [0.,1.,sol.x])
 return min(candidates)[1]
def main(tag,source):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');src=ROOT/'validation/integrated'/source;d=json.loads((src/'summary.json').read_text());assert d['candidate_reference']==ref(CP);r=json.loads((src/'cases.json').read_text())[0];v=np.array(r['state']);n=r['mesh'];data,P,_=independent(v,n);a=data[0][1][-1];R=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]);end=data[0][0][-1];c=R.T@(pt(data[1],n,.0862,r['corner_station_m'],.00015)-end)+[.0504,-.095];sp=closest(data[0],n,pt(data[1],n,.0862,r['secondary_contact_station_m'],-.00015));third=closest(data[0],n,pt(data[1],n,.0862,r['third_contact_station_m'],-.00015));ps=pt(data[1],n,.0862,r['additional_contact_station_m'],-.00015);pr=pt(data[0],n,.088,.088,.0001);sr2=.088+(ps-pr)@np.array([-np.sin(a),-np.cos(a)]);values=dict(corner_local_XZ_m=c.tolist(),secondary_rail_station_m=float(sp),additional_rail_station_m=float(sr2),third_rail_station_m=float(third));delta={k:dict(source_value=r[k],current_reconstructed_value=value,source_minus_current=(np.array(r[k])-value).tolist()) for k,value in values.items()};r.update(values);cc=json.loads((src/'carrier.json').read_text());sh=np.array(cc['cumulative_shift_XZ_mm'])*.001
 r.update(actual_axle_shift_XZ_m=sh[0].tolist(),actual_sleeve_shift_XZ_m=sh[1].tolist(),actual_swivel_shift_XZ_m=sh[2].tolist(),shaft_local_shift_XZ_m=sh[2].tolist(),port_shift_XZ_m=sh[2].tolist(),swivel_angle_rad=cc['absolute_swivel_angle_rad'],command_deg=d['command_deg'],gravity_source=ref(ROOT/'validation/integrated/primaryP1_materialgravity109a/quadratures.json'),geometry_metadata_source=ref(src/'cases.json'),legacy_other_cached_scalar_fields_excluded=True)
 dump(out/'cases.json',[r]);shutil.copyfile(src/'carrier.json',out/'carrier.json');dump(out/'metadata_differences.json',delta)
 dump(out/'summary.json',dict(status='ACTUAL_P1_SAVED_EQUILIBRIUM_GEOMETRY_RECONSTRUCTED_NOT_NEW_EQUILIBRIUM_OR_RELEASE',task_id=TASK,candidate_reference=ref(CP),producer=ref(out/'producer.py'),source=ref(src/'summary.json'),source_cases=ref(src/'cases.json'),cases=ref(out/'cases.json'),carrier=ref(out/'carrier.json'),metadata_differences=ref(out/'metadata_differences.json'),command_deg=d['command_deg'],checks=dict(source_local_solver_checks=all(d['checks'].values()),geometry_finite=bool(np.all(np.isfinite(np.r_[c,sp,sr2,third])))),new_equilibrium_solves=0,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Inherited cached corner/rail station fields are demonstrably stale after changed mass. Original108rod and failed independent audit remain immutable.','Independent sin/cos/sinc geometry plus bounded scalar distance minimization over every actual rod arc reconstructs current material stations. Reconstructed state still needs independent force/Jacobian audit.','This result corrects derived metadata only, does not constitute another physical equilibrium or manufacturing change. Old Frame results used stale corner position and remain conditional failed provenance; recompute only affected downstream results.']))
 print(json.dumps(delta),flush=True)
if __name__=='__main__':main(*sys.argv[1:])
