"""Actual current rigid-counterface signed gaps and owner torque primitives.
Not a new solver: geometry/virtual-work tests on freshly meshed actual P1 field.
"""
import sys,json,shutil
import numpy as np
from scipy.spatial.transform import Rotation
from baseline_registry import ROOT,REPO,ref,dump
from primary_islands92c import stop

def main(tag,source):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');src=ROOT/'validation/integrated'/source/'summary.json';d=json.loads(src.read_text());assert ref(REPO/d['candidate_reference']['path'])==d['candidate_reference'];f=np.load(REPO/d['field']['path']);p=[f['points_0_mm'],f['points_1_mm']];u=f['displacement_mm'];off=f['body_offset'];features=json.loads((REPO/d['capture_features']['path']).read_text());curved=json.loads((REPO/d['curved_modes']['path']).read_text());bolts=json.loads((REPO/d['bolt_ports']['path']).read_text());rows=[];origin=np.array([50.4,0,-97.5]);reaction=f['reaction_N']
 def add(kind,x0,x,n=None,anchor=None,y=None,weight=1.):rows.append(dict(kind=kind,x0=np.array(x0),x=np.array(x),n=None if n is None else np.array(n),anchor=None if anchor is None else np.array(anchor),y=y,weight=float(weight)))
 for i,q in enumerate(features):
  if not q['kind'].startswith('Rigid_Rail'):continue
  a=q['terms'][0];bi=a['body'];nd=np.array(a['nodes']);w=np.array(a['weights']);x0=w@p[bi][nd];x=x0+w@u[off[bi]+nd];add(q['kind'],x0,x,a['normal'],x0,weight=reaction[i])
 # These are finite nodal/plane contrasts only, not transverse pressure integration.
 for i,q in enumerate(curved):
  if q['group']==2:continue
  nd=q['node'];n=np.array(q['normal_on_Front']);x0=p[0][nd];add('curved_PET_plane' if q['group']==0 else 'curved_object_plane',x0,x0+u[nd],n,x0-q['initial_gap_mm']*n,weight=reaction[len(features)+2+i])
 tri=f['boundary_triangles_0'];pp=p[0]
 for y in [-9.5,9.5]:
  rad=np.sqrt((pp[:,1]-y)**2+(pp[:,2]+88)**2);ids=tri[np.all(abs(rad[tri]+pp[tri,0]-50.2)<1e-6,axis=1)&np.all((pp[tri,0]>=47.2-1e-7)&(pp[tri,0]<=48.5+1e-7),axis=1)];assert len(ids)
  for nd in np.unique(ids):add('actual_conical_head',pp[nd],pp[nd]+u[nd],y=y,weight=1/len(np.unique(ids)))
 rad=np.sqrt((pp[:,0]-43)**2+(pp[:,2]+92)**2);ids=tri[np.all(abs(rad[tri]-1.1)<1e-6,axis=1)&np.all(((pp[tri,1]>=-5.5-1e-7)&(pp[tri,1]<=-3.5+1e-7))|((pp[tri,1]>=3.5-1e-7)&(pp[tri,1]<=5+1e-7)),axis=1)];assert len(ids)
 for nd in np.unique(ids):add('actual_axle_cylinder',pp[nd],pp[nd]+u[nd],weight=1/len(np.unique(ids)))
 for bolt in bolts:
  for q in bolt['patches']:
   nd=np.array(q['nodes']);w=np.array(q['weights']);x0=w@p[1][nd];add('actual_hex_nut_plane',x0,x0+w@u[off[1]+nd],[1,0,0],x0,weight=q['area_mm2']/bolt['mesh_clipped_area_mm2'])
 def local(q,x):
  k=q['kind']
  if k=='actual_axle_cylinder':
   v=(x-[43,0,-92])*[1,0,1];rho=np.linalg.norm(v);return rho-1.1,v/rho
  if k=='actual_conical_head':
   v=(x-[0,q['y'],-88])*[0,1,1];rho=np.linalg.norm(v);return (rho+x[0]-50.2)/np.sqrt(2),(v/rho+[1,0,0])/np.sqrt(2)
  return (x-q['anchor'])@q['n'],q['n']
 rng=np.random.default_rng(97);results=[];traces=[]
 for kind in sorted(set(q['kind'] for q in rows)):
  group=[q for q in rows if q['kind']==kind];x=np.array([q['x'] for q in group]);weights=np.array([q['weight'] for q in group]);values=[];grads=[]
  for q in group:
   val,grad=local(q,q['x']);values.append(val);grads.append(grad)
  values=np.array(values);grads=np.array(grads);force=weights[:,None]*grads;owner_force=-force.sum(0);owner_moment=-np.cross(x-origin,force).sum(0);wrench=np.r_[force.sum(0)+owner_force,np.cross(x-origin,force).sum(0)+owner_moment]
  dx=rng.normal(size=x.shape)*.2;dt=rng.normal(size=3)*.2;dr=rng.normal(size=3)*.02;analytic=float(np.sum(force*dx)+owner_force@dt+owner_moment@dr)
  def scalar(step):
   R=Rotation.from_rotvec(step*dr).as_matrix();xx=(x+step*dx-origin-step*dt)@R+origin;return float(sum(w*local(q,a)[0] for w,q,a in zip(weights,group,xx)))
  h=.004;central=[(scalar(h/2**j)-scalar(-h/2**j))/(2*h/2**j) for j in range(4)];r4=[(4*central[j+1]-central[j])/3 for j in range(3)];r6=[(16*r4[j+1]-r4[j])/15 for j in range(2)];err=abs(r6[-1]-analytic)
  R=Rotation.from_rotvec([.3,-.2,.4]).as_matrix();shift=np.array([1.2,-.4,3.1]);world=x@R.T+shift;owner_origin=origin@R.T+shift;localx=(world-owner_origin)@R+origin;invariance=max(abs(local(q,a)[0]-v) for q,a,v in zip(group,localx,values));current_error=float(abs(wrench).max());resterr=max(abs(local(q,q['x0'])[0]) for q in group) if kind.startswith(('actual_','Rigid_Rail')) else None
  results.append(dict(kind=kind,rows=len(group),weight_sum=float(weights.sum()),virtual_work_error=err,finite_rigid_gap_error_mm=invariance,paired_current_wrench_error=current_error,reference_surface_error_mm=resterr,analytic=analytic,Richardson6=r6))
  for q,val,grad in zip(group,values,grads):traces.append(dict(kind=kind,point_mm=q['x'].tolist(),gap_mm=float(val),normal=grad.tolist(),owner_translation_gradient=(-grad).tolist(),owner_rotation_gradient=(-np.cross(q['x']-origin,grad)).tolist(),weight=q['weight']))
 dump(out/'traces.json',traces);checks=dict(all_current_owner_virtual_work=max(q['virtual_work_error'] for q in results)<1e-8,all_paired_current_wrenches=max(q['paired_current_wrench_error'] for q in results)<1e-8,finite_rigid_gap_invariance=max(q['finite_rigid_gap_error_mm'] for q in results)<1e-8,actual_reference_surfaces=max(q['reference_surface_error_mm'] or 0 for q in results)<1e-8)
 dump(out/'summary.json',dict(status='ACTUAL_P1_CURRENT_RIGID_OWNER_GAP_AND_TORQUE_PULLBACK_PRIMITIVES_NOT_EQUILIBRIUM',task_id='goal_primary_crossbar96d_constructive_toolcompatible_ear_blend_and_objective_contact_coupling97',candidate_reference=d['candidate_reference'],source=ref(src),producer=ref(out/'producer.py'),traces=ref(out/'traces.json'),checks={k:bool(v) for k,v in checks.items()},classes=results,rows=len(rows),new_equilibrium_solved=False,whole_system_release=False,newly_qualified_system_gate_ids=[],limitations=['Actual current meshes/ports and reference analytic cylinder/cone/planes. Finite owner reaction derived from signedgap variation, never force/moment residual compensation.','Rail and curved scalarweights reuse actual reference reactions; hardwareweights normalized diagnostic unit probes, NOT physical new bearing/head/nut load solution.','Bore/cone normals update at current material point; actual hexnut footprint clipping remains reference-fixed. No moving width/footprint-boundary derivative, finite surface closestpoint/pressure or topology/history implementation.','All primitive derivatives tested with material and rigidowner variation and finite commonrigid motion. They are not assembled into nonlinear Frame/rod equilibrium. Saved field remains linearcontrast, no energy/strength/22gate PASS.']))
 print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},classes=results)),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
