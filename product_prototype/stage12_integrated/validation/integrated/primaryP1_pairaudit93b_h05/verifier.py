"""Independent full pair field, physical-port and original rod compatibility audit.
Rebuild element forces by edge cross products, overlay vertices by 2D polygons,
all12 true resultants, finite-deformed moment and actual port displacement.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,ref,sha,dump

def polygon(poly,normal,limit):
 out=[]
 for q,r in zip(poly,poly[1:]+poly[:1]):
  fq=normal@q-limit;fr=normal@r-limit
  if fq<=1e-11:out.append(q)
  if fq*fr<0:out.append(q+(r-q)*fq/(fq-fr))
 return out

def main(tag,*sources):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');audits=[];cp=ROOT/'cad/exports/primaryP1_gusset92a/definition.json';cad=json.loads(cp.read_text());assert all(sha(REPO/q['path'])==q['SHA256'] for q in cad['part_references'].values());origin=np.array([50.4,0.,-97.5]);tp=json.loads((ROOT/'validation/integrated/primaryP1_terminalload92_40n64/ports.json').read_text());groups={}
 for c in tp['tab_cells']:groups.setdefault((c['owner'],c['label']),[]).append(c)
 for source in sources:
  src=ROOT/'validation/integrated'/source/'summary.json';s=json.loads(src.read_text());assert s['candidate_reference']==ref(cp);f=np.load(REPO/s['field']['path']);inputs=json.loads((REPO/s['inputs']['path']).read_text());es=json.loads((REPO/inputs['Front_physical_port_source']['path']).read_text());fld=np.load(REPO/es['loads']['path']);state=json.loads((ROOT/'validation/integrated/primaryP1_islands92c_40n64/cases.json').read_text())[0];p=[f[f'points_{i}_mm'] for i in range(2)];tet=[f[f'tetra_{i}'] for i in range(2)];tri=[f[f'boundary_triangles_{i}'] for i in range(2)];offset=[0,len(p[0])];uu=f['displacement_mm'];F=np.zeros_like(uu);F[:len(p[0])]=fld['axle_cable']+fld['object_guard']+fld['PET_corner'];features=json.loads((REPO/s['contact_features']['path']).read_text());lm=f['normal_force_N'];gaps=[];feature_errors=[];portsets={};expected={};overlayarea=0.;contactforce=np.zeros_like(uu)
  for q,force in zip(features,lm):
   delta=np.zeros(3)
   for term in q['terms']:
    bi=term['body'];ids=np.array(term['nodes']);weights=np.array(term['weights']);normal=np.array(term['normal']);point=weights@p[bi][ids];feature_errors.append(float(abs(point-q['point_mm']).max()));feature_errors.append(abs(float(weights.sum())-1));delta+=normal*(weights@uu[offset[bi]+ids]);np.add.at(contactforce,offset[bi]+ids,weights[:,None]*normal*force)
   gaps.append(float(delta.sum()));portsets.setdefault(q['kind'],set()).add(tuple(np.round(np.array(q['point_mm'])[1:],9)))
  # Independent clipped planar Rail support vertices.
  missing=[];extra=[]
  for (owner,label),group in groups.items():
   bi=int(owner.endswith('BACK'));normal=np.array(group[0]['normal_on_Terminal']);axis=int(np.argmax(abs(normal)));other=[i for i in range(3) if i!=axis];cc=np.array([q['centroid_mm'] for q in group]);half=(cc[:,other].max(0)-cc[:,other].min(0))/2;lo=cc[:,other].min(0)-half;hi=cc[:,other].max(0)+half;x=cc[0,axis];points=set()
   for nd in tri[bi][np.all(abs(p[bi][tri[bi],axis]-x)<1e-7,axis=1)]:
    poly=[v.copy() for v in p[bi][nd]]
    for ax,l,h in zip(other,lo,hi):poly=polygon(poly,-np.eye(3)[ax],-l);poly=polygon(poly,np.eye(3)[ax],h)
    points.update(tuple(np.round(q[1:],9)) for q in poly)
   name='Rigid_Rail_'+owner+'_'+label;expected[name]=points;missing.extend([(name,q) for q in points-portsets.get(name,set())]);extra.extend([(name,q) for q in portsets.get(name,set())-points])
  iface=set()
  for face in tp['Front_Back_compression_faces']:
   bb=np.array(face['bounds_mm']);x=bb[0];ft=tri[0][np.all(abs(p[0][tri[0],0]-x)<1e-7,axis=1)];bt=tri[1][np.all(abs(p[1][tri[1],0]-x)<1e-7,axis=1)]
   for a in ft:
    poly=[v.copy() for v in p[0][a,1:]]
    for ax,lo,hi in [(0,bb[1],bb[4]),(1,bb[2],bb[5])]:poly=polygon(poly,-np.eye(2)[ax],-lo);poly=polygon(poly,np.eye(2)[ax],hi)
    if len(poly)<3:continue
    blo=np.array(poly).min(0);bhi=np.array(poly).max(0)
    for b in bt:
     vertices=p[1][b,1:];q=poly.copy()
     if np.any(vertices.max(0)<blo-1e-9) or np.any(vertices.min(0)>bhi+1e-9):continue
     for v,w in zip(vertices,np.roll(vertices,-1,axis=0)):
      edge=w-v;normal=np.array([edge[1],-edge[0]]);third=vertices.mean(0)
      if normal@(third-v)>0:normal=-normal
      q=polygon(q,normal,normal@v)
      if not q:break
     iface.update(tuple(np.round(z,9)) for z in q)
     if len(q)>=3:
      arr=np.array(q);overlayarea+=abs(float(arr[:,0]@np.roll(arr[:,1],-1)-arr[:,1]@np.roll(arr[:,0],-1)))/2
  expected['Front_Back_overlay']=iface;missing.extend([('Front_Back_overlay',q) for q in iface-portsets['Front_Back_overlay']]);extra.extend([('Front_Back_overlay',q) for q in portsets['Front_Back_overlay']-iface]);boltforce=np.zeros_like(uu);oldcase=json.loads((ROOT/'validation/integrated/primaryP1_terminalload92_40n64/summary.json').read_text())['cases'][0];nutports=json.loads((REPO/s['bolt_ports']['path']).read_text())
  for i,(y,T,port) in enumerate(zip([-9.5,9.5],f['bolt_tension_N'],nutports)):
   boltforce[:len(p[0])]+=T*fld['bolt_head_'+str(y)]/oldcase['bolt_axial_tension_N'][i]
   for patch,pressure in zip(port['patches'],port['pressure_per_N_MPa']):np.add.at(boltforce[:,0],offset[1]+np.array(patch['nodes']),-T*pressure*patch['area_mm2']*np.array(patch['weights']))
  physical=F+contactforce+boltforce;internal=np.zeros_like(physical);energy=0.;wrenches=[];finitewrenches=[];stress_error=[];jac=[];maxstrain=[]
  for bi,(pp,tt) in enumerate(zip(p,tet)):
   sl=slice(offset[bi],offset[bi]+len(pp));v=pp[tt];du=uu[sl][tt];e1=v[:,1]-v[:,0];e2=v[:,2]-v[:,0];e3=v[:,3]-v[:,0];det=np.einsum('ti,ti->t',e1,np.cross(e2,e3));g1=np.cross(e2,e3)/det[:,None];g2=np.cross(e3,e1)/det[:,None];g3=np.cross(e1,e2)/det[:,None];grad=np.stack([-g1-g2-g3,g1,g2,g3],axis=1);volume=abs(det)/6;G=np.einsum('tai,taj->tij',du,grad);eps=(G+G.transpose(0,2,1))/2;E=69000.;nu=.3;mu=E/(2*(1+nu));la=E*nu/((1+nu)*(1-2*nu));sig=2*mu*eps+la*np.trace(eps,axis1=1,axis2=2)[:,None,None]*np.eye(3);fi=np.einsum('tij,taj,t->tai',sig,grad,volume)
   for j in range(4):np.add.at(internal,offset[bi]+tt[:,j],fi[:,j])
   energy+=float(np.sum(sig*eps*volume[:,None,None])/2);stress_error.append(float(abs(sig-f[f'stress_{bi}_MPa']).max()));force=physical[sl];wrenches.append(np.r_[force.sum(0),np.cross(pp-origin,force).sum(0)].tolist());finitewrenches.append(np.r_[force.sum(0),np.cross(pp+uu[sl]-origin,force).sum(0)].tolist());new=v+du;deformed_det=np.einsum('ti,ti->t',new[:,1]-new[:,0],np.cross(new[:,2]-new[:,0],new[:,3]-new[:,0]));jac.append(float(np.min(deformed_det/det)));maxstrain.append(float(np.max(abs(eps))))
  k=200000*np.pi*2.386**2/4/6.8;boltenergy=float(np.sum(f['bolt_tension_N']**2/(2*k)));work=float(np.sum(F*uu)/2);energyerror=abs(energy+boltenergy-work);forceerror=float(abs(internal-physical).max());savedforceerror=float(abs(physical-f['total_force_N']).max());gaperror=float(abs(np.array(gaps)-f['contact_gap_mm']).max());werr=float(abs(np.array(wrenches)).max());finiteerr=float(abs(np.array(finitewrenches)).max());externalerror=float(abs(F-f['external_force_N']).max());gaps=np.array(gaps)
  def port_mean(component,force):
   weights=component@force/(force@force);assert abs(weights.sum()-1)<1e-10;return weights@uu[:len(p[0])]
  objforce=fld['object_guard'].sum(0);petforce=fld['PET_corner'].sum(0);guard=port_mean(fld['object_guard'],objforce);pet=port_mean(fld['PET_corner'],petforce);angle=state['state'][state['mesh']-1];R=np.array([[np.cos(angle),0,np.sin(angle)],[0,1,0],[-np.sin(angle),0,np.cos(angle)]]);objshift=float((R@guard)[0])*.001;cableshift=-float(np.sum(fld['axle_cable']*uu[:len(p[0])]))/state['tension_N']*.001;corner_shift=pet[[0,2]]*.001
  original_rigid_state_compatibility=dict(object_active_gap_m=objshift,cable_length_change_m=cableshift,PET_corner_shift_local_XZ_m=corner_shift.tolist(),guard_mean_local_displacement_mm=guard.tolist(),PET_contact_mean_local_displacement_mm=pet.tolist(),original_object_and_cable_1e9m=abs(objshift)<1e-9 and abs(cableshift)<1e-9,original_corner_1e12m=float(abs(corner_shift).max())<1e-12,rod_and_load_updated=False)
  checks=dict(independent_element_force=forceerror<1e-8,independent_total_load=savedforceerror<1e-12,independent_external_load=externalerror<1e-12,independent_stress=max(stress_error)<1e-8,independent_elastic_bolt_energy=energyerror<1e-10,all12_reference_wrenches=werr<1e-8,all_original_linearized_gaps=float(gaps.min())>=-1e-9,nonnegative=float(lm.min())>=-1e-9,complementarity=float(abs(lm*gaps).max())<1e-8,all_overlay_and_tab_vertices_present=not missing and not extra,overlay_exact_8mm2=abs(overlayarea-8)<1e-8,feature_pullback=max(feature_errors)<1e-8,independent_gap_values=gaperror<1e-12,positive_deformed_tetrahedra=min(jac)>0,negative_control_omit_PET_force=float(abs(internal-physical+np.r_[fld['PET_corner'],np.zeros_like(p[1])]).max())>1e-8,negative_control_omit_bolts=float(abs(internal-physical+boltforce).max())>1e-8)
  record=dict(source=ref(src),checks=checks,independent_force_N=forceerror,independent_total_load_error_N=savedforceerror,independent_stress_error_MPa=max(stress_error),independent_energy_error_Nmm=energyerror,independent_reference_wrenches_N_Nmm=wrenches,finite_deformed_wrenches_N_Nmm=finitewrenches,max_finite_deformed_wrench_N_Nmm=finiteerr,finite_deformed_moment_below1e8=finiteerr<1e-8,complete_planar_gap_min_mm=float(gaps.min()),independent_gap_error_mm=gaperror,missing_feature_vertices=missing,extra_feature_vertices=extra,overlay_area_mm2=overlayarea,minimum_deformed_det_ratio=jac,max_absolute_linear_strain=maxstrain,original_rigid_state_compatibility=original_rigid_state_compatibility,bolt_N=f['bolt_tension_N'].tolist(),static_local_reference_accepted=all(checks.values()),complete_physical_product_accepted=False)
  audits.append(record);dump(out/'audits.json',audits)
 dump(out/'summary.json',dict(status='ACTUAL_TERMINAL_PAIR_INDEPENDENT_LINEAR_FIELD_AND_FULL_PORT_COMPATIBILITY_AUDIT_NOT_RELEASE',task_id='goal_primary_gusset92a_compliant_terminal_contact_and_joint93',candidate_reference=ref(cp),verifier=ref(out/'verifier.py'),audits=ref(out/'audits.json'),rows=len(audits),independently_accepted_linear_references=sum(r['static_local_reference_accepted'] for r in audits),complete_physical_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,all_linear_checks=all(all(r['checks'].values()) for r in audits),all_original_rigid_state_compatible=all(r['original_rigid_state_compatibility']['original_object_and_cable_1e9m'] and r['original_rigid_state_compatibility']['original_corner_1e12m'] for r in audits),limitations=['Independent linear field/complete nominal planar overlay acceptance is not finite-deformation contact or joint capacity. Finite-deformed moments and original rigid-rod compatibility are separately reported and never hidden.','Conditional local40 loads/typical materials/zero preload and assumed bolt stiffness; rigid Rail cut and three neutral Back modes. Actual prescribed bearing pressure shapes are not coupled head/thread contact.','Same P1 CAD unchanged. All22 mesh/time/globalenergy/material/physicalmass/installedclamp/fullstroke/final3Finger gates stay unqualified.']));print(json.dumps(dict(linear_checks=[r['checks'] for r in audits],feedback=[r['original_rigid_state_compatibility'] for r in audits],finite_moments=[r['max_finite_deformed_wrench_N_Nmm'] for r in audits])),flush=True);return 0 if all(all(r['checks'].values()) for r in audits) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
