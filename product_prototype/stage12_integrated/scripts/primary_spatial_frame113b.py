"""P1 actual continuousbar split Terminal, existing floating-body contact QP.
Reuse Neumann compliance/contact reduction from primary_shoulder_elastic73b.
Real full Front/Back meshes, all clipped planar tab gaps and interface overlay.
Finite positive bearing-port axial connectors; zero-preload contrast only.
"""
import sys,json,time,shutil,hashlib,zipfile
import numpy as np
from scipy import sparse
from scipy.linalg import qr
from scipy.sparse.linalg import splu
from scipy.optimize import linprog
import osqp
from skfem import MeshTet,Basis,ElementVector,ElementTetP1,asm
from skfem.models.elasticity import lame_parameters,linear_elasticity
from primary_crossbar_mesh96 import meshpart
from primary_shoulder_elastic73b import skew,clip
from baseline_registry import ROOT,REPO,ref,sha,dump
TASK='goal_primary_locknut110a_spatial_cable_assembly_source_EA_and_full_Frame_wrench113'
def stream_ref(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
 return dict(path=str(path.relative_to(REPO)),SHA256=h.hexdigest())
def stop():assert not(ROOT/'runtime/STOP').exists() and not(ROOT/'runtime/goal_authorized_20261127_7/STOP').exists()
def main(tag,frontsource,h,reuse=""):
 start=time.monotonic();stop();h=float(h);out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_locknut110a/definition.json';cad=json.loads(cp.read_text());assert all(sha(REPO/q['path'])==q['SHA256'] for q in cad['part_references'].values());src=ROOT/'validation/integrated'/frontsource/'cases.json';state=json.loads(src.read_text())[0];frontstep=REPO/cad['part_references']['F0_TERMINAL_FRONT']['path'];pf,tf,trf,Vfront=meshpart(frontstep,h,float(reuse) if reuse else 0);fd={};ps=[pf];ts=[tf];tris=[trf];backstep=REPO/cad['part_references']['F0_TERMINAL_BACK']['path'];pb,tb,trib,Vcad=meshpart(backstep,h,0);ps.append(pb);ts.append(tb);tris.append(trib);sizes=[len(q) for q in ps];offset=[0,sizes[0]];p=np.concatenate(ps);N=3*len(p);origin=np.array([50.4,0.,-97.5]);la,mu=lame_parameters(69000,.3);blocks=[];vols=[];grads=[];RB=np.zeros((N,12));volume_gauge=np.zeros_like(RB)
 dump(out/'inputs.json',dict(task_id=TASK,candidate_reference=ref(cp),source=ref(src),Front_STEP=ref(frontstep),Back_STEP=ref(backstep),h_mm=h,contact_size_mm=float(reuse) if reuse else h,mesh_helper=ref(ROOT/'scripts/primary_crossbar_mesh96.py'),physical_fixed_DOF=0,E_ASSUMED_MPa=69000,nu_ASSUMED=.3,criteria=dict(force_N=1e-8,gap_mm=-1e-9,complementarity_Nmm=1e-8,mesh=.01,time=.001),scope='Actual entire new continuousbar Front/Back; original10captureface/fullsplitoverlay/positivebore/flathead/hexnut connectors. New curvednodalcontact/planarcounterface contrast; no oldFrontoperator reuse. Typicalmaterial/zero retainedpreload/rigidRail/rigidcounterbodies not product qualification.'))
 print(json.dumps(dict(phase='mesh',nodes=sizes,tetra=[len(q) for q in ts])),flush=True)
 for bi,(pp,tt) in enumerate(zip(ps,ts)):
  mesh=MeshTet(pp.T,tt.T);K=sparse.csr_matrix((3*len(pp),3*len(pp)))
  for a in range(0,len(tt),8000):stop();K+=asm(linear_elasticity(la,mu),Basis(mesh,ElementVector(ElementTetP1()),intorder=2,elements=np.arange(a,min(a+8000,len(tt)))))
  blocks.append(K);xyz=pp[tt];D=np.concatenate([np.ones((*xyz.shape[:2],1)),xyz],axis=2);vol=abs(np.linalg.det(D))/6;grads.append(np.linalg.inv(D)[:,1:,:].transpose(0,2,1));vols.append(vol);R=np.zeros((3*len(pp),6));R[:,:3]=np.tile(np.eye(3),(len(pp),1))
  for j,pt in enumerate(pp):R[3*j:3*j+3,3:]=-skew(pt-origin)/10
  RB[3*offset[bi]:3*(offset[bi]+len(pp)),6*bi:6*bi+6]=R;G=np.zeros_like(R);rbt=R.reshape(len(pp),3,6)[tt]
  for j in range(4):np.add.at(G.reshape(len(pp),3,6),tt[:,j],vol[:,None,None]/20*(rbt.sum(1)+rbt[:,j]))
  volume_gauge[3*offset[bi]:3*(offset[bi]+len(pp)),6*bi:6*bi+6]=G
 K=sparse.block_diag(blocks,format='csr');from primary_islands92c import t as rod_t
 q=rod_t.terminal(np.array(state['state']),state['mesh']);R3=np.array([[q[2][0,0],0,q[2][0,1]],[0,1,0],[q[2][1,0],0,q[2][1,1]]]);obj=R3.T@np.array([state['normal_N'],0,-.1*9.80665/3]);pet=-np.array([state['corner_force_local_XZ_N'][0],0,state['corner_force_local_XZ_N'][1]]);cable=R3.T@np.array([state['tension_N']*q[9][0],0,state['tension_N']*q[9][1]]);modes=np.zeros((N,6));pp=ps[0];tri=tris[0]
 def positive_bearing(ids,force,center,cone=False):
  cc=pp[ids].mean(1);cr=np.cross(pp[ids[:,1]]-pp[ids[:,0]],pp[ids[:,2]]-pp[ids[:,0]]);area=np.linalg.norm(cr,axis=1)/2;normal=cr/(2*area[:,None]);rad=cc-center;rad[:,0 if cone else 1]=0;desired=rad.copy()
  if cone:desired[:,0]=np.linalg.norm(rad,axis=1)
  normal*=np.where(np.sum(normal*desired,axis=1)>0,1.,-1.)[:,None];fv=normal*area[:,None];W=np.r_[fv.T,np.cross(cc-origin,fv).T];target=np.r_[force,np.cross(center-origin,force)];_,rr,piv=qr(W.T,mode='economic',pivoting=True);rank=int(np.sum(abs(np.diag(rr))>1e-10));sel=piv[:rank];fit=linprog(np.r_[np.zeros(len(ids)),1.],A_ub=np.c_[np.eye(len(ids)),-np.ones(len(ids))],b_ub=np.zeros(len(ids)),A_eq=np.c_[W[sel],np.zeros(rank)],b_eq=target[sel],bounds=(0,None),method='highs',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9});assert fit.success;f=np.zeros_like(pp)
  for j in range(3):np.add.at(f,ids[:,j],fit.x[:-1,None]*fv/3)
  err=float(abs(np.r_[f.sum(0),np.cross(pp-origin,f).sum(0)]-target).max());assert err<1e-8;return f,dict(nodes=ids.tolist(),pressure_per_N_MPa=fit.x[:-1].tolist(),six_wrench_error=err)
 heads=[]
 # Actual flat head ring: physical area quadrature, barycentric pullback to
 # the entire real Front mesh. No infinite plane, exterior polygon corner,
 # pointtie, spinfix, shear or fitted reaction couple is introduced.
 surf=tri[np.all(abs(pp[tri,0]-47.2)<1e-7,axis=1)]
 from numpy.polynomial.legendre import leggauss
 for y in [-9.5,9.5]:
  nr=4;na=96;gx,gw=leggauss(nr);radii=1.7+(gx+1)*1.05/2;rw=gw*1.05/2;points=[];weights=[];nodeids=[];barys=[]
  yz=pp[surf,1:];low=yz.min(1);high=yz.max(1)
  for rad,wr in zip(radii,rw):
   for angle in (np.arange(na)+.5)*2*np.pi/na:
    pt=np.array([47.2,y+rad*np.cos(angle),-88+rad*np.sin(angle)]);ids=np.where(np.all(pt[1:]>=low-1e-9,axis=1)&np.all(pt[1:]<=high+1e-9,axis=1))[0];found=False
    for j in ids:
     wt=np.linalg.solve(np.r_[np.ones((1,3)),pp[surf[j],1:].T],np.r_[1.,pt[1:]])
     if wt.min()>=-1e-9:
      points.append(pt);weights.append(rad*wr*2*np.pi/na);nodeids.append(surf[j]);barys.append(wt);found=True;break
    assert found,('Actual ring point not on Front mesh',pt)
  points=np.array(points);weights=np.array(weights);nodeids=np.array(nodeids);barys=np.array(barys);area=weights.sum();bf=np.zeros_like(pp)
  for nd,wt,ar in zip(nodeids,barys,weights):np.add.at(bf[:,0],nd,ar/area*wt)
  expected=np.array([1.,0.,0.,0.,-88-origin[2],-(y-origin[1])]);measured=np.r_[bf.sum(0),np.cross(pp-origin,bf).sum(0)];error=float(abs(measured-expected).max());assert error<1e-8
  inf=dict(y_mm=y,head_seat_X_mm=47.2,physical_points_mm=points.tolist(),area_weights_mm2=weights.tolist(),nodes=nodeids.tolist(),barycentric_weights=barys.tolist(),head_area_mm2=float(area),analytic_area_mm2=float(np.pi*(2.75**2-1.7**2)),six_wrench_error_per_N=error,pressure_per_N_MPa=float(1/area),radial_bounds_mm=[1.7,2.75],finite_point_support_pass=bool(np.all((np.linalg.norm(points[:,1:]-[y,-88],axis=1)>=1.7)&(np.linalg.norm(points[:,1:]-[y,-88],axis=1)<=2.75))),scope='Finite uniform pressure connector representation only. Not predicted elastic pressure/contact compatibility; angular and lateral connector stiffness ZERO, including physical free axial torsion.')
  fd['bolt_head_'+str(y)]=bf;heads.append(inf)
 dump(out/'head_ports.json',heads)
 rad=np.sqrt((pp[:,0]-43)**2+(pp[:,2]+92)**2);ids=tri[np.all(abs(rad[tri]-1.1)<1e-6,axis=1)&np.all(((pp[tri,1]>=-5.5-1e-7)&(pp[tri,1]<=-3.5+1e-7))|((pp[tri,1]>=3.5-1e-7)&(pp[tri,1]<=5+1e-7)),axis=1)];assert len(ids);cc=pp[ids].mean(1);cross=np.cross(pp[ids[:,1]]-pp[ids[:,0]],pp[ids[:,2]]-pp[ids[:,0]]);area=np.linalg.norm(cross,axis=1)/2;normal=cross/(2*area[:,None]);rad=cc-[43.,0.,-92.];rad[:,1]=0;normal*=np.where(np.sum(normal*rad,axis=1)>0,1.,-1.)[:,None];fv=normal*area[:,None];W=np.r_[fv.T,np.cross(cc-origin,fv).T];_,rr,piv=qr(W.T,mode='economic',pivoting=True);rank=int(np.sum(abs(np.diag(rr))>1e-10));sel=piv[:rank];bearing=[]
 for mi,force in [(2,np.array([-1.,0.,0.])),(3,np.array([0.,0.,1.]))]:
  target=np.r_[force,np.cross(np.array([43.,0.,-92.])-origin,force)];fit=linprog(np.r_[np.zeros(len(ids)),1.],A_ub=np.c_[np.eye(len(ids)),-np.ones(len(ids))],b_ub=np.zeros(len(ids)),A_eq=np.c_[W[sel],np.zeros(rank)],b_eq=target[sel],bounds=(0,None),method='highs',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9});assert fit.success;ff=np.zeros_like(pp)
  for j in range(3):np.add.at(ff,ids[:,j],fit.x[:-1,None]*fv/3)
  modes[:3*sizes[0],mi]=ff.ravel();bearing.append(dict(component=mi,normal_pressure_per_N_MPa=fit.x[:-1].tolist(),six_wrench_error_N_Nmm=float(abs(W@fit.x[:-1]-target).max())))
 coefficients=np.array([obj[0],obj[2],-cable[0],cable[2],-pet[0],-pet[2]]);F=modes@coefficients # Historical unused planar load modes; overwritten by actual six-wrench below.
 # Replace old centered cable-only port by freshly coupled actual carrier SIX wrench.
 from primary_carrier_potential110 import Model
 model=Model(frontsource);carrierpath=ROOT/'validation/integrated'/frontsource/'carrier.json';carrier=json.loads(carrierpath.read_text());xx=np.array(carrier['unknowns']);centers=np.array(carrier['centers_mm']);rots=np.array(carrier['rotations']);exit=np.array(carrier['exit_mm']);fieldpath=ROOT/'validation/integrated'/frontsource/'finite_cable_field.json';field=json.loads(fieldpath.read_text());force=np.array(field['force_on_terminal_N']);dd,PP,_=__import__('primary_tabs_independent80',fromlist=['independent']).independent(np.array(state['state']),state['mesh']);Paxis=np.array([PP[0],0,PP[1]])*1000;wg=np.r_[force,np.cross(exit-Paxis,force)+np.array(field['moment_on_terminal_Nmm'])];positions=[]
 for bi,rrr in enumerate(model.groups):
  for row in rrr:
   pos=centers[bi]+rots[bi]@(np.array(row['centroid_mm'])-model.nom);fg=np.array([0.,0.,-row['conditional_mass_kg']*9.80665]);wg+=np.r_[fg,np.cross(pos-Paxis,fg)];positions.append(dict(part_ID=row['part_ID'],position_mm=pos.tolist(),force_N=fg.tolist()))
 localF=R3.T@wg[:3];localM=R3.T@wg[3:];targetw=np.r_[localF,localM+np.cross(np.array([43.,0.,-92.])-origin,localF)]
 fit=linprog(np.r_[np.zeros(len(ids)),1.],A_ub=np.c_[np.eye(len(ids)),-np.ones(len(ids))],b_ub=np.zeros(len(ids)),A_eq=np.c_[W[sel],np.zeros(rank)],b_eq=targetw[sel],bounds=(0,None),method='highs',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9});assert fit.success,fit.message
 ff=np.zeros_like(pp)
 for j in range(3):np.add.at(ff,ids[:,j],fit.x[:-1,None]*fv/3)
 actualw=np.r_[ff.sum(0),np.cross(pp-origin,ff).sum(0)];porterr=float(abs(actualw-targetw).max());assert porterr<1e-8
 F=np.zeros(N);F[:3*sizes[0]]=ff.ravel();Fcarrier=F.copy();Fg=np.zeros(N);gravity_local=R3.T@np.array([0.,0.,-9.80665]);gravity_rows=[]
 # Same conditional6061density used by actual rod mass ledger; physical mass
 # remains unknown. Consistent tetra body gravity, not reaction cancellation.
 for bi,(ppg,ttg,vg,Vcadg) in enumerate(zip(ps,ts,vols,[Vfront,Vcad])):
  fg=np.zeros_like(ppg)
  for j in range(4):np.add.at(fg,ttg[:,j],vg[:,None]*2700e-9*gravity_local/4)
  Fg[3*offset[bi]:3*(offset[bi]+len(ppg))]=fg.ravel();targetg=np.r_[fg.sum(0),np.cross(ppg-origin,fg).sum(0)];gravity_rows.append(dict(body=bi,conditional_density_kg_m3=2700.,mesh_volume_mm3=float(vg.sum()),CAD_volume_mm3=float(Vcadg),relative_mesh_CAD_mass_error=abs(float(vg.sum()/Vcadg)-1),conditional_mesh_mass_kg=float(vg.sum()*2700e-9),local_reference_wrench_N_Nmm=targetg.tolist()))
 F+=Fg
 dump(out/'frame_selfweight.json',dict(source_material_ledger=ref(ROOT/'validation/integrated/primaryP1_materialgravity110a/material_ledger.json'),gravity_local_m_s2=gravity_local.tolist(),gravity_world_m_s2=[0.,0.,-9.80665],terminal_rotation=R3.tolist(),bodies=gravity_rows,physical_density_kg_m3=None,body_load_quadrature='Consistent P1 tetra body forces, original actual mesh; exact CAD difference reported, not fitted density.'))
 dump(out/'carrier_port.json',dict(source=ref(carrierpath),source_model=ref(ROOT/'scripts/primary_carrier_potential110.py'),source_spatial_wire=ref(fieldpath),all_three_cable_endmoments_included=True,conditional_world_wrench_at_Paxis_N_Nmm=wg.tolist(),nominal_Front_target_wrench_N_Nmm=targetw.tolist(),actual_nodal_wrench_N_Nmm=actualw.tolist(),six_wrench_error_N_Nmm=porterr,facet_ids=ids.tolist(),facet_pressure_MPa=fit.x[:-1].tolist(),pressure_minimax_MPa=float(fit.x[-1]),carrier_gravity_positions=positions,scope='Minimax positive pressure is ONE necessary load representation, not actual elastic shaft pressure or upper capacity bound. No fictitious axial force/countertorque; excluded modes reported by full6residual.'))
 arows=[];features=[];seen=set();tab_ports=json.loads((ROOT/'validation/integrated/primaryP1_terminalload92_40n64/ports.json').read_text());groups={}
 for c in tab_ports['tab_cells']:groups.setdefault((c['owner'],c['label']),[]).append(c)
 def addrow(kind,point,terms,key):
  if key in seen:return
  seen.add(key);row={}
  for bi,nodes,bary,normal in terms:
   for nd,wt in zip(nodes,bary):
    for j in range(3):
     val=float(wt*normal[j])
     if val:row[3*(offset[bi]+int(nd))+j]=row.get(3*(offset[bi]+int(nd))+j,0.)+val
  arows.append(row);features.append(dict(kind=kind,point_mm=np.array(point).tolist(),terms=[dict(body=bi,nodes=np.array(nd).tolist(),weights=np.array(wt).tolist(),normal=np.array(n).tolist()) for bi,nd,wt,n in terms]))
 for (owner,label),group in groups.items():
  bi=0 if owner=='F0_TERMINAL_FRONT' else 1;pp=ps[bi];normal=np.array(group[0]['normal_on_Terminal']);axis=int(np.argmax(abs(normal)));other=[j for j in range(3) if j!=axis];cc=np.array([q['centroid_mm'] for q in group]);half=(cc[:,other].max(0)-cc[:,other].min(0))/2;lo=cc[:,other].min(0)-half;hi=cc[:,other].max(0)+half;x=cc[0,axis]
  for nd in tris[bi][np.all(abs(pp[tris[bi],axis]-x)<1e-7,axis=1)]:
   poly=list(np.eye(3))
   for j,l,u in zip(other,lo,hi):
    for lim,sg in [(l,1),(u,-1)]:
     poly=clip(poly,pp[nd],j,lim,sg)
     if not poly:break
    if not poly:break
   for wt in poly:
    pt=wt@pp[nd];addrow('Rigid_Rail_'+owner+'_'+label,pt,[(bi,nd,wt,normal)],(bi,label,*np.round(pt,10)))
 # All overlay vertices of the two actual matching split-plane triangle traces.
 # Linear P1 difference over each overlay polygon reaches minima at vertices.
 for face in tab_ports['Front_Back_compression_faces']:
  bb=np.array(face['bounds_mm']);x=bb[0];ft=tris[0][np.all(abs(ps[0][tris[0],0]-x)<1e-7,axis=1)];bt=tris[1][np.all(abs(ps[1][tris[1],0]-x)<1e-7,axis=1)]
  for nf in ft:
   poly=list(np.eye(3))
   for ax,lim,sg in [(1,bb[1],1),(1,bb[4],-1),(2,bb[2],1),(2,bb[5],-1)]:
    poly=clip(poly,ps[0][nf],ax,lim,sg)
    if not poly:break
   if len(poly)<3:continue
   fxyz=ps[0][nf];fyz=fxyz[:,1:];bbox=(np.array(poly)@fxyz)[:,1:]
   for nb in bt:
    byz=ps[1][nb,1:]
    if np.any(byz.max(0)<bbox.min(0)-1e-9) or np.any(byz.min(0)>bbox.max(0)+1e-9):continue
    # Barycentric Back coordinates affine in Front barycentric coordinates.
    transform=np.c_[np.ones(3),fyz]@np.linalg.inv(np.c_[np.ones(3),byz]);overlay=poly.copy()
    for col in range(3):
     new=[]
     for a,b in zip(overlay,overlay[1:]+overlay[:1]):
      da=a@transform[:,col];db=b@transform[:,col]
      if da>=-1e-12:new.append(a)
      if da<0<db or db<0<da:new.append(a+da/(da-db)*(b-a))
     overlay=new
     if not overlay:break
    for wt in overlay:
     pt=wt@fxyz;wb=wt@transform;addrow('Front_Back_overlay',pt,[(0,nf,wt,[-1,0,0]),(1,nb,wb,[1,0,0])],('interface',*np.round(pt,10)))
 # Finite planar key bearing faces with actual nonzero initial gaps.
 # Opposing P1 facet traces are overlaid in the two tangential coordinates.
 # Rounded corner surfaces remain excluded and are an explicit contact-completeness blocker.
 key_start=len(arows)
 for key in cad['key_geometry']:
  yc=key['center_Y_mm'];zc=key['center_Z_mm']
  specs=[(1,yc-.5,yc-.55,1.,[50.5,zc-.35],[51.3,zc+.35]),(1,yc+.5,yc+.55,-1.,[50.5,zc-.35],[51.3,zc+.35]),(2,zc-.6,zc-.65,1.,[50.5,yc-.25],[51.3,yc+.25]),(2,zc+.6,zc+.65,-1.,[50.5,yc-.25],[51.3,yc+.25])]
  for axis,xf,xb,sg,low,high in specs:
   tang=[j for j in range(3) if j!=axis];ff=tris[0][np.all(abs(ps[0][tris[0],axis]-xf)<1e-7,axis=1)];bt=tris[1][np.all(abs(ps[1][tris[1],axis]-xb)<1e-7,axis=1)]
   for nf in ff:
    poly=list(np.eye(3))
    for ax,lo,hi in zip(tang,low,high):
     poly=clip(poly,ps[0][nf],ax,lo,1);poly=clip(poly,ps[0][nf],ax,hi,-1) if poly else []
    if len(poly)<3:continue
    xyz=ps[0][nf];uv=xyz[:,tang];bbox=(np.array(poly)@xyz)[:,tang]
    for nb in bt:
     bv=ps[1][nb][:,tang]
     if np.any(bv.max(0)<bbox.min(0)-1e-9) or np.any(bv.min(0)>bbox.max(0)+1e-9):continue
     transform=np.c_[np.ones(3),uv]@np.linalg.inv(np.c_[np.ones(3),bv]);ov=poly.copy()
     for col in range(3):
      new=[]
      for a,b in zip(ov,ov[1:]+ov[:1]):
       da=a@transform[:,col];db=b@transform[:,col]
       if da>=-1e-12:new.append(a)
       if da<0<db or db<0<da:new.append(a+da/(da-db)*(b-a))
      ov=new
      if not ov:break
     for wt in ov:
      pt=wt@xyz;normal=np.zeros(3);normal[axis]=sg;nold=len(arows)
      addrow('Front_Back_key_planar',pt,[(0,nf,wt,normal),(1,nb,wt@transform,-normal)],('key',yc,axis,sg,*np.round(pt[tang],10)))
      if len(arows)>nold:features[-1]['initial_gap_mm']=abs(xf-xb)
 key_end=len(arows);assert key_end>key_start
 dump(out/'key_rows.json',dict(planar_rows=key_end-key_start,initial_clearance_mm=.05,rounded_corner_and_tip_contact_included=False,nominal_shear_tie=False))
 rr=[];cc=[];vv=[]
 for i,row in enumerate(arows):
  for j,v in row.items():rr.append(i);cc.append(j);vv.append(v)
 A=sparse.coo_matrix((vv,(rr,cc)),shape=(len(arows),N)).tocsr();B=[];nutinfo=[]
 def wrench(pp,f):return np.r_[f.sum(0),np.cross(pp-origin,f).sum(0)]
 for y in [-9.5,9.5]:
  bf=fd['bolt_head_'+str(y)];pp=ps[1];tt=tris[1]
  # Actual hex nut / Back contact footprint, not an inscribed sampled disk.
  from baseline_registry import S1
  sys.path.insert(0,str(S1/'scripts'))
  from incremental_stage1 import read,bounds
  from primary_anchor_contact38 import common_faces,surface_moment
  from OCP.TopExp import TopExp_Explorer
  from OCP.TopAbs import TopAbs_VERTEX
  from OCP.BRep import BRep_Tool
  from OCP.TopoDS import TopoDS
  from scipy.spatial import ConvexHull
  nutname='F0_TERMINAL_FLUSH_NUT_'+str(y);nutstep=REPO/cad['part_references'][nutname]['path'];fs=common_faces(read(nutstep),read(backstep),0,54.);assert len(fs)==1;vertices=[];it=TopExp_Explorer(fs[0],TopAbs_VERTEX)
  while it.More():
   pt=BRep_Tool.Pnt_s(TopoDS.Vertex_s(it.Current()));vertices.append([pt.Y(),pt.Z()]);it.Next()
  verts=np.unique(np.round(vertices,12),axis=0);hull=ConvexHull(verts);ids=tt[np.all(abs(pp[tt,0]-54)<1e-7,axis=1)];records=[]
  for nd in ids:
   poly=list(np.eye(3));xyz=pp[nd]
   for normal in hull.equations:
    new=[];val=xyz[:,1:]@normal[:2]+normal[2]
    for a,b in zip(poly,poly[1:]+poly[:1]):
     da=-a@val;db=-b@val
     if da>=-1e-12:new.append(a)
     if da<0<db or db<0<da:new.append(a+da/(da-db)*(b-a))
    poly=new
    if not poly:break
   for a,b in zip(poly[1:-1],poly[2:]):
    bc=np.array([poly[0],a,b]);pts=bc@xyz;ar=np.linalg.norm(np.cross(pts[1]-pts[0],pts[2]-pts[0]))/2
    if ar>1e-14:records.append((nd,bc.mean(0),ar,pts.mean(0)))
  assert records;area=np.array([q[2] for q in records]);points=np.array([q[3] for q in records]);cols=np.zeros((6,len(records)));cols[0]=-area;cols[4]=-(points[:,2]+88)*area;cols[5]=(points[:,1]-y)*area;sel=[0,4,5];eq=np.c_[cols[sel],np.zeros(3)];ub=np.c_[np.eye(len(records)),-np.ones(len(records))];fit=linprog(np.r_[np.zeros(len(records)),1.],A_ub=ub,b_ub=np.zeros(len(records)),A_eq=eq,b_eq=[-1,0,0],bounds=(0,None),method='highs',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9});assert fit.success;bn=np.zeros_like(pp)
  for (nd,weights,ar,pt),pressure in zip(records,fit.x[:-1]):np.add.at(bn[:,0],nd,-pressure*ar*weights)
  assert abs(wrench(pp,bn)+wrench(ps[0],bf)).max()<1e-8;B.append(np.r_[bf.ravel(),bn.ravel()]);nutinfo.append(dict(y_mm=y,actual_nut_STEP=ref(nutstep),hull_YZ_mm=verts[hull.vertices].tolist(),mesh_clipped_area_mm2=float(area.sum()),BRep_shared_area_mm2=surface_moment(fs[0])[0],patches=[dict(nodes=q[0].tolist(),weights=q[1].tolist(),area_mm2=q[2],centroid_mm=q[3].tolist()) for q in records],pressure_per_N_MPa=fit.x[:-1].tolist(),pressure_shape_not_contact_law=True))
 B=sparse.csr_matrix(np.array(B));nc=A.shape[0];bolt_k=200000*np.pi*2.386**2/4/6.8;oldn=nc+2
 # Contact nodes lie on actual STEP cylinders, no closest-facet relocation or
 # corrective couple. P1 nodal forces act at their original physical points.
 pp=ps[0];half=(.024-.12*(state['corner_station_m']+.007))*500;petpoint=np.array([state['corner_local_XZ_m'][0]*1000,0,state['corner_local_XZ_m'][1]*1000]);guardpoint=np.array([50.4,0,-95])+np.array([state['guard_offset_XZ_m'][0]*1000,0,state['guard_offset_XZ_m'][1]*1000]);ng=R3.T@np.array([1.,0.,0.]);nt=R3.T@np.array([0.,0.,-1.]);npf=pet/np.linalg.norm(pet);ngmag=state['normal_N'];tmag=.1*9.80665/3;pmask=(abs(np.linalg.norm(pp[:,[0,2]]-[48.5,-84.5],axis=1)-.5)<1e-6)&(pp[:,0]>=48.5-1e-7)&(pp[:,2]>=-84.5-1e-7)&(abs(pp[:,1])<=half+1e-8);gmask=(abs(np.linalg.norm(pp[:,[0,2]]-[28.5,-103.5],axis=1)-.5)<1e-6)&(pp[:,0]<=28.5+1e-7)&(pp[:,2]<=-103.5+1e-7)&(abs(pp[:,1])>=5.7-1e-8)&(abs(pp[:,1])<=7.7+1e-8);pn=np.where(pmask)[0];gn=np.where(gmask)[0];assert len(pn)>2 and len(gn)>2;cols=[];groups=[];g0=[];info=[]
 for group,nodes,normal,center in [(0,pn,npf,petpoint),(1,gn,ng,guardpoint),(2,gn,nt,guardpoint)]:
  for nd in nodes:
   col=np.zeros(N);col[3*nd:3*nd+3]=normal;cols.append(col);groups.append(group);gap0=float(normal@(pp[nd]-center)) if group!=2 else 0.;g0.append(gap0);info.append(dict(group=group,node=int(nd),point_mm=pp[nd].tolist(),normal_on_Front=normal.tolist(),initial_gap_mm=gap0))
 G=np.array(cols).T;groups=np.array(groups);D=sparse.vstack([A,B,sparse.csr_matrix(G.T)],format='csr');ndof=D.shape[0];g0=np.r_[np.array([q.get("initial_gap_mm",0.) for q in features]),np.zeros(2),g0];assert min(q['initial_gap_mm'] for q in info if q['group']!=2)>-1e-6
 rawdir=ROOT/'build/raw'/tag;rawdir.mkdir(parents=True,exist_ok=False);chunks=[];Qg=np.linalg.qr(volume_gauge)[0];fac=splu(sparse.bmat([[K,sparse.csc_matrix(Qg)],[sparse.csc_matrix(Qg.T),None]],format='csc'));UF=fac.solve(np.r_[F,np.zeros(12)])[:N];H=np.empty((ndof,ndof))
 for i in range(0,ndof,16):
  stop();rhs=D[i:i+16].T.toarray();response=fac.solve(np.r_[rhs,np.zeros((12,rhs.shape[1]))])[:N];H[:,i:i+rhs.shape[1]]=D@response;path=rawdir/('response_'+str(i)+'.npy');np.save(path,response);chunks.append(dict(start=i,columns=rhs.shape[1],file=stream_ref(path)));del response,rhs
 del fac;asym=float(abs(H-H.T).max());H=(H+H.T)/2;H[nc:nc+2,nc:nc+2]+=np.eye(2)/bolt_k;hv=D@UF+g0;E=np.asarray(D@RB).T;target=-RB.T@F
 cf=[];demand=[]
 for group,force in [(0,np.linalg.norm(pet)),(1,ngmag),(2,tmag)]:
  row=np.zeros(ndof);ix=oldn+np.where(groups==group)[0];row[ix]=1;cf.append(row);demand.append(force);row=np.zeros(ndof);row[ix]=np.array([info[j-oldn]['point_mm'][1] for j in ix]);cf.append(row);demand.append(0.)
 E=np.vstack([E,cf]);target=np.r_[target,demand];_,rr,piv=qr(E.T,mode='economic',pivoting=True);rank=int(np.sum(abs(np.diag(rr))>1e-10));sel=piv[:rank];lo=np.zeros(ndof);hi=np.full(ndof,np.inf);lo[oldn+np.where(groups==2)[0]]=-np.inf
 # Cone constrained static candidate; independently check true normal gaps,
 # complementarity and all-stick tangent compatibility afterwards. This is
 # NOT an incremental friction return map or a dilatant model certificate.
 cone=np.zeros((2*len(gn),ndof));nix=oldn+np.where(groups==1)[0];tix=oldn+np.where(groups==2)[0]
 for i,(ni,ti) in enumerate(zip(nix,tix)):cone[2*i,ni]=.4;cone[2*i,ti]=1;cone[2*i+1,ni]=.4;cone[2*i+1,ti]=-1
 scale=.001;solver=osqp.OSQP();solver.setup(P=sparse.csc_matrix(H/scale),q=hv/scale,A=sparse.vstack([sparse.csc_matrix(E[sel]),sparse.eye(ndof),sparse.csc_matrix(cone)],format='csc'),l=np.r_[target[sel],lo,np.zeros(len(cone))],u=np.r_[target[sel],hi,np.full(len(cone),np.inf)],eps_abs=1e-12,eps_rel=1e-12,max_iter=200000,polishing=True,verbose=False);sol=solver.solve();dump(out/'qp.json',dict(status=sol.info.status,iterations=int(sol.info.iter),primal_residual=float(sol.info.prim_res),dual_residual=float(sol.info.dual_res),rank=rank,selected_rows=sel.tolist()));assert sol.x is not None and sol.info.status_val in [1,2],sol.info.status
 lam=sol.x;alpha=np.zeros(len(E));alpha[sel]=scale*sol.y[:rank];u=UF+RB@alpha[:12]
 for chunk in chunks:
  stop();path=REPO/chunk['file']['path'];assert stream_ref(path)==chunk['file'];response=np.load(path);i=chunk['start'];u+=response@lam[i:i+chunk['columns']];del response
 force=F+D.T@lam;gap=D@u+g0+np.array(cf).T@alpha[12:];res=K@u-force;energy=0.;internal=np.zeros(N);peak=[];stress=[]
 for bi,(pp0,tt0,vol,grad) in enumerate(zip(ps,ts,vols,grads)):
  sl=slice(3*offset[bi],3*(offset[bi]+len(pp0)));uu=u[sl].reshape(-1,3);dg=np.einsum('tai,taj->tij',uu[tt0],grad);eps=(dg+dg.transpose(0,2,1))/2;sig=2*mu*eps+la*np.trace(eps,axis1=1,axis2=2)[:,None,None]*np.eye(3);ef=np.einsum('tij,taj,t->tai',sig,grad,vol);fi=np.zeros_like(pp0)
  for j in range(4):np.add.at(fi,tt0[:,j],ef[:,j])
  internal[sl]=fi.ravel();energy+=float(np.sum(.5*np.sum(sig*eps,axis=(1,2))*vol));dev=sig-np.trace(sig,axis1=1,axis2=2)[:,None,None]*np.eye(3)/3;peak.append(float(np.sqrt(1.5*np.sum(dev*dev,axis=(1,2))).max()));stress.append(sig)
 boltenergy=float(np.sum(lam[nc:nc+2]**2/(2*bolt_k)));clearancework=float(lam[:nc]@g0[:nc]);surfacework=float(u@F/2+u@(G@lam[oldn:])/2-clearancework/2);nonnegative_ids=np.r_[np.arange(nc),oldn+np.where(groups!=2)[0]];contact_comp=float(abs(lam[nonnegative_ids]*gap[nonnegative_ids]).max());active=nix[lam[nix]>1e-9];tangent_error=float(abs(gap[tix[lam[nix]>1e-9]]).max()) if len(active) else 0.;cone_margin=.4*lam[nix]-abs(lam[tix]);balerr=float(abs(E@lam-target).max());forceerr=float(abs(internal-force).max());bolt_error=float(abs(gap[nc:nc+2]+lam[nc:nc+2]/bolt_k).max());finite=[];reference=[]
 for bi,pp0 in enumerate(ps):
  sl=slice(offset[bi],offset[bi]+len(pp0));ff=force.reshape(-1,3)[sl];uu=u.reshape(-1,3)[sl];reference.append(np.r_[ff.sum(0),np.cross(pp0-origin,ff).sum(0)].tolist());finite.append(np.r_[ff.sum(0),np.cross(pp0+uu-origin,ff).sum(0)].tolist())
 checks=dict(all102_CAD_hashes=True,actual_new_billet_Front_fresh_mesh=True,finite_head_quadrature=all(q['finite_point_support_pass'] and abs(q['head_area_mm2']-q['analytic_area_mm2'])<1e-8 for q in heads),explicit_free_bolt_spin=True,actual_carrier_six_wrench=porterr<1e-8,original_force=float(abs(res).max())<1e-8,independent_element_force=forceerr<1e-8,all18_rigid_and_counterface_resultants=balerr<1e-8,true_normal_gaps=float(gap[nonnegative_ids].min())>=-1e-9,nonnegative=float(lam[nonnegative_ids].min())>=-1e-9,true_normal_complementarity=contact_comp<1e-8,conditional_Coulomb_cones=float(cone_margin.min())>=-1e-9,actual_contact_tangent_stick=tangent_error<1e-9,bolt_tensile_law=bolt_error<1e-9,independent_elastic_bolt_and_surface_work=abs(energy+boltenergy-surfacework)<1e-10,compliance_reciprocity=asym<1e-10)
 save=dict(external_carrier_only_force_N=Fcarrier.reshape(-1,3),frame_selfweight_force_N=Fg.reshape(-1,3),displacement_mm=u.reshape(-1,3),external_axle_force_N=F.reshape(-1,3),total_force_N=force.reshape(-1,3),independent_internal_force_N=internal.reshape(-1,3),reaction_N=lam,contact_gap_mm=gap,counterface_and_rigid_dual=alpha,body_offset=np.array(offset),curved_contact_force_N=(G@lam[oldn:]).reshape(-1,3))
 for i in range(2):save.update({f'points_{i}_mm':ps[i],f'tetra_{i}':ts[i],f'boundary_triangles_{i}':tris[i],f'stress_{i}_MPa':stress[i]})
 np.savez_compressed(out/'field.npz',**save);dump(out/'curved_modes.json',info);dump(out/'capture_features.json',features);dump(out/'bolt_ports.json',nutinfo);raw=rawdir/'operator.npz';np.savez_compressed(raw,force_pullback=D.toarray(),rigid_basis=RB,stiffness_data=K.data,stiffness_indices=K.indices,stiffness_indptr=K.indptr,stiffness_shape=np.array(K.shape));dump(out/'operator.json',dict(raw_operator=stream_ref(raw),bytes=raw.stat().st_size,streamed_response_chunks=chunks,reason='Preserve4GiB hardlimit after h.5fullresponseallocation FAIL; stream16sourceverifiedresponsecolumns before releasingLU. No mathematical rows or criteria removed.'));np.savez_compressed(out/'condensed.npz',H_mm_N=H,h_mm=hv,E=E,target=target,reaction_N=lam,dual=alpha,group=groups,initial_gaps_mm=g0)
 contact=[]
 for group in range(3):
  ids=np.where(groups==group)[0];reac=lam[oldn+ids];pts=np.array([info[i]['point_mm'] for i in ids]);contact.append(dict(group=group,node_count=len(ids),active=int(np.sum(abs(reac)>1e-9)),sum_force_N=float(reac.sum()),reaction_weighted_point_mm=(reac@pts/reac.sum()).tolist(),min_gap_mm=float(gap[oldn+ids].min()),max_reaction_N=float(abs(reac).max())))
 dump(out/'summary.json',dict(status='ACTUAL_P1_FLATSEAT_FULL_FRONT_BACK_SELFWEIGHT_AND_FINITE_AXIAL_CONNECTOR_NECESSARY_LINEAR_CONTRAST_NOT_RELEASE',frame_selfweight=ref(out/'frame_selfweight.json'),frame_selfweight_included=True,carrier_port=ref(out/'carrier_port.json'),task_id=TASK,candidate_reference=ref(cp),producer=ref(out/'producer.py'),inputs=ref(out/'inputs.json'),field=ref(out/'field.npz'),curved_modes=ref(out/'curved_modes.json'),capture_features=ref(out/'capture_features.json'),bolt_ports=ref(out/'bolt_ports.json'),head_ports=ref(out/'head_ports.json'),connector_law=dict(type='finite_axial_two_force_pressure_connector_necessary_contrast',axial_k_N_mm=float(bolt_k),angular_stiffness=0.,lateral_stiffness=0.,spin_free=True,preload_N=0.,physical_preload_N=None,actual_head_contact_compatibility_verified=False),operator=ref(out/'operator.json'),condensed=ref(out/'condensed.npz'),qp=ref(out/'qp.json'),checks={k:bool(v) for k,v in checks.items()},h_mm=h,contact_size_mm=float(reuse) if reuse else h,nodes=sizes,tetra=[len(q) for q in ts],contact_nodes=[len(pn),len(gn)],contact_resultants=contact,contact_rows=nc,bolt_N=lam[nc:nc+2].tolist(),maximum_independent_force_N=forceerr,maximum_rigid_resultant_error_N_Nmm_scaled=balerr,minimum_normal_gap_mm=float(gap[nonnegative_ids].min()),complementarity_Nmm=contact_comp,minimum_Coulomb_margin_N=float(cone_margin.min()),tangent_stick_error_mm=tangent_error,elastic_energy_Nmm=energy,bolt_energy_Nmm=boltenergy,surface_halfwork_Nmm=surfacework,key_clearance_contact_work_Nmm=clearancework,key_rows=ref(out/'key_rows.json'),local_work_error_Nmm=abs(energy+boltenergy-surfacework),peak_nonconverged_vonMises_MPa=peak,reference_wrenches_N_Nmm=reference,finite_deformed_wrenches_N_Nmm=finite,finite_deformed_wrench_pass=bool(np.max(np.abs(finite))<1e-8),max_finite_deformed_wrench_N_Nmm=float(np.max(np.abs(finite))),actual_PET_halfwidth_mm=half,physical_fixed_DOF=0,accepted_complete_product_equilibria=0,newly_qualified_system_gate_ids=[],whole_system_release=False,elapsed_s=time.monotonic()-start,limitations=['New integral key Front and pocket Back freshly meshed; finite planar key contact with .05mm clearance; rounded corner/end contact omitted, no complete contact certification. Current112 actual spatial wholecable/commanded planar rod/14carrier state reused one-way; elastic Frame feedback into rod remains absent. Nonzero-clearance halfwork includes -lambda*g0/2; local identity is not global energy.  finite head ring quadrature uses only actual annulus points with exact spatial work pullback. Uniform axial-only pressure is a connector assumption, NOT resolved deformed head contact; no spin or shear fixation.  actualcylindernodalpoints with all capturedRail/splitoverlay/head/nut paths retained. Nodal curvedcontact is not pressureconverged continuum contact. Taperedwidthendnodes underresolved, no surfaceintegration or widthboundaryshape derivative certification.','Rigid planar PET/objectcounterface contrasts; force/gap/complementarity and tangential stick independently audited, coneQP is NOT incremental Coulomb return or loadinghistory.','Typical69GPa/.3, assumedboltcore/E/length,zero retainedpreload,rigidcapturedRail/idealRoot remain assumptions. Current spatial wholecable endpoint force and all3moments plus carrier bodyweights supply full6wrench. This Frame solve remains one-way feedback; elasticrod/contactcounterbody iteration absent. Actual FrontBack conditional consistent tetra bodygravity included; exact CAD-versus-mesh mass difference explicitly reported.','Local energy+bolt+surfacework is not globalenergy. Finite-deformed wrench independently reported; no correctionforces. Fullstroke/mesh1percent/time.1percent/mass/selfgravity/sourcecapacity/Stage1/final3Finger/all22 remain unqualified.']))
 print(json.dumps(dict(checks={k:bool(v) for k,v in checks.items()},nodes=sizes,curved=contact,bolt_N=lam[nc:nc+2].tolist(),force_N=forceerr,gap_mm=float(gap[nonnegative_ids].min()),cone_N=float(cone_margin.min()),stick_mm=tangent_error,finite_wrench=float(np.max(np.abs(finite))))),flush=True);return 0 if all(checks.values()) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
