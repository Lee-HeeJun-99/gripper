"""Independent integrated force/moment balance of whole smooth P1 contact cable.
Includes both finite free spans, circular contact, contact edges and nipples.
"""
import sys,json,shutil
import numpy as np
from scipy.integrate import simpson
from baseline_registry import ROOT,REPO,ref,dump
from primary_current_floor112 import Cable,CP,TASK
from primary_carrier_potential110 import Model
from verify_bend_carrier111 import diff
from primary_islands92c import stop
stop();out=ROOT/'validation/integrated'/sys.argv[1];out.mkdir();shutil.copyfile(__file__,out/'producer.py');rows=[]
for name in ['primaryP1_currentsmooth112a','primaryP1_currentdrive112a']:
 src=ROOT/'validation/integrated'/name;d=json.loads((src/'summary.json').read_text());data=np.load(src/'curve.npz');y=data['free_fields'];u=data['u'];p=data['parameters'];la,lb,ta,tb=p[4:8];m=Cable(144,'slip',d.get('rotor_offset_rad',0.));R=m.radius;w=np.array([0,0,-m.mu*9.80665]);C=m.C;th=np.linspace(ta,tb,12001);arc=C+np.c_[R*np.cos(th),np.zeros(len(th)),R*np.sin(th)];sarc=R*(ta-th);t=np.c_[np.sin(th),np.zeros(len(th)),-np.cos(th)];nr=np.c_[np.cos(th),np.zeros(len(th)),np.sin(th)];nAe=np.array([p[0],0,p[1]-w[2]*la]);nBs=np.array([p[2],0,p[3]]);tauA=nAe@t[0];tau=tauA+w[2]*(arc[0,2]-arc[:,2]);pressure=tau/R-w[2]*np.sin(th);q=pressure[:,None]*nr;edgeA=nAe-tauA*t[0];edgeB=tau[-1]*t[-1]-nBs;Q=simpson(q,x=sarc,axis=0)+edgeA+edgeB;QM=simpson(np.cross(arc-C,q),x=sarc,axis=0)+np.cross(arc[0]-C,edgeA)+np.cross(arc[-1]-C,edgeB);totalweight=w*(la+lb+sarc[-1]);weightM=np.zeros(3)
 for coords,ss in [(np.c_[y[0],np.zeros(len(u)),y[1]],la*u),(arc,sarc),(np.c_[y[4],np.zeros(len(u)),y[5]],lb*u)]:weightM+=simpson(np.cross(coords-C,w),x=ss,axis=0)
 A=np.array([y[0,0],0,y[1,0]]);E=np.array([y[4,-1],0,y[5,-1]]);FA=np.array(d['ports'][0]['force_on_cable_N']);FB=np.array(d['ports'][1]['force_on_cable_N']);MA=np.array(d['ports'][0]['moment_on_cable_Nmm']);MB=np.array(d['ports'][1]['moment_on_cable_Nmm']);fres=FA+FB+Q+totalweight;mres=np.cross(A-C,FA)+MA+np.cross(E-C,FB)+MB+QM+weightM;drum=np.r_[FA+Q,np.cross(A-C,FA)+MA+QM];model=Model('primaryP1_bendrod111_50slip');c=json.loads((model.src.parent/'carrier.json').read_text());x=np.array(c['unknowns']);pose=np.r_[model.P0,float(np.arctan2(model.R[0,2],model.R[0,0]))];z=np.r_[x,pose];geom=lambda zz:model.geometry(zz[:14],pose=zz[14:]);rot=np.array(c['rotations'][2]);J=diff(lambda zz:geom(zz)[4],z);JR=diff(lambda zz:geom(zz)[3][2],z);a=np.einsum('abi,cb->aci',JR,rot);Jw=np.array([a[2,1],a[0,2],a[1,0]]);grad=J.T@FB+Jw.T@MB
 for i,parts in enumerate(model.groups):
  for body in parts:
   def point(zz):
    gg=geom(zz);return gg[2][i]+gg[3][i]@(np.array(body['centroid_mm'])-model.nom)
   f=np.array([0.,0.,-9.80665*body['conditional_mass_kg']]);grad-=diff(point,z).T@f
 active=np.array(c['active_constraints']);lam=np.array(c['dual_Nmm']);res=grad[:14]-diff(model.constraints,x)[active].T@lam
 rows.append(dict(source=ref(src/'summary.json'),force_residual_N=fres.tolist(),moment_residual_Nmm=mres.tolist(),checks=dict(whole_cable_force=bool(max(abs(fres))<1e-8),whole_cable_moment=bool(max(abs(mres))<1e-8),saved_product_carrier_equilibrium=bool(max(abs(res))<1e-8)),distributed_and_edge_floor_force_on_cable_N=Q.tolist(),whole_drum_wrench_on_cable_N_Nmm=drum.tolist(),required_motor_cable_only_torque_Nm=float(drum[4]/1000),all18_product_gradient_N_Nmm=grad.tolist(),actual_saved_carrier_residual_Nmm=res.tolist(),saved_carrier_max_residual_Nmm=float(max(abs(res))),source_planar_omits_actual_spatial_equilibrium=True))
dump(out/'summary.json',dict(status='ACTUAL_P1_CONTINUOUS_DRUM_CONTACT_INDEPENDENT_COMPLETE_CABLE_WRENCH_CUTS_HELD_PRODUCT_REJECTED',task_id=TASK,candidate_reference=ref(CP),producer=ref(out/'producer.py'),rows=rows,newly_qualified_system_gate_ids=[],whole_system_release=False,limitations=['Independently integrated both free spans, actualfloorcontact, boundarynormalforces, gravity and nippleforces/moments; curvaturematchedcircle supplies no arbitrary pointcouple.','Entire cablelocalbalance is NOT globalstoredenergy or physicalwholeproductrelease. SourceEI/mass/pointcontact/planarconditionallaw remains unqualified.','All18actualproductvirtualworkrows are evaluated at savedrod/carrierpose; newloadresidual cannot be cancelled by inventedboundaryreaction. Full3Drod/Frame/fixture,sourceprotectedpeak/mesh/time/history/globalenergy/all22 unchanged.']));print(json.dumps(rows),flush=True)
