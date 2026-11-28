from pathlib import Path
p=Path('product_prototype/stage12_integrated/scripts/primary_terminal_pair93d.py');s=p.read_text();s=s[:s.index(' B=sparse.csr_matrix(np.array(B));D=')]
s=s.replace("TASK='goal_primary_gusset92a_compliant_terminal_contact_and_joint93'","TASK='goal_primary_gusset92a_finite_contact_land_CAD_and_objective_load_path96'")
s=s.replace("cp=ROOT/'cad/exports/primaryP1_gusset92a/definition.json'","cp=ROOT/'cad/exports/primaryP1_crossbar96d/definition.json'")
a=s.index("src=ROOT/'validation/integrated'/frontsource/'summary.json'");b=s.index("backstep=",a)
s=s[:a]+"src=ROOT/'validation/integrated'/frontsource/'cases.json';state=json.loads(src.read_text())[0];frontstep=REPO/cad['part_references']['F0_TERMINAL_FRONT']['path'];pf,tf,trf,Vfront=meshpart(frontstep,h,0);fd={};ps=[pf];ts=[tf];tris=[trf];"+s[b:]
a=s.index(" dump(out/'inputs.json'");b=s.index(" print(json.dumps(dict(phase='mesh'",a)
s=s[:a]+" dump(out/'inputs.json',dict(task_id=TASK,candidate_reference=ref(cp),source=ref(src),Front_STEP=ref(frontstep),Back_STEP=ref(backstep),h_mm=h,physical_fixed_DOF=0,E_ASSUMED_MPa=69000,nu_ASSUMED=.3,criteria=dict(force_N=1e-8,gap_mm=-1e-9,complementarity_Nmm=1e-8,mesh=.01,time=.001),scope='Actual entire new continuousbar Front/Back; original10captureface/fullsplitoverlay/positivebore/conicalhead/hexnut connectors. New curvednodalcontact/planarcounterface contrast; no oldFrontoperator reuse. Typicalmaterial/zero retainedpreload/rigidRail/rigidcounterbodies not product qualification.'))\n"+s[b:]
a=s.index(" K=sparse.block_diag(blocks,format='csr');");b=s.index(" inv=json.loads",a)
s=s[:a]+""" K=sparse.block_diag(blocks,format='csr');from primary_islands92c import t as rod_t
 q=rod_t.terminal(np.array(state['state']),state['mesh']);R3=np.array([[q[2][0,0],0,q[2][0,1]],[0,1,0],[q[2][1,0],0,q[2][1,1]]]);obj=R3.T@np.array([state['normal_N'],0,-.1*9.80665/3]);pet=-np.array([state['corner_force_local_XZ_N'][0],0,state['corner_force_local_XZ_N'][1]]);cable=R3.T@np.array([state['tension_N']*q[9][0],0,state['tension_N']*q[9][1]]);modes=np.zeros((N,6));pp=ps[0];tri=tris[0]
 def positive_bearing(ids,force,center,cone=False):
  cc=pp[ids].mean(1);cr=np.cross(pp[ids[:,1]]-pp[ids[:,0]],pp[ids[:,2]]-pp[ids[:,0]]);area=np.linalg.norm(cr,axis=1)/2;normal=cr/(2*area[:,None]);rad=cc-center;rad[:,0 if cone else 1]=0;desired=rad.copy()
  if cone:desired[:,0]=np.linalg.norm(rad,axis=1)
  normal*=np.where(np.sum(normal*desired,axis=1)>0,1.,-1.)[:,None];fv=normal*area[:,None];W=np.r_[fv.T,np.cross(cc-origin,fv).T];target=np.r_[force,np.cross(center-origin,force)];_,rr,piv=qr(W.T,mode='economic',pivoting=True);rank=int(np.sum(abs(np.diag(rr))>1e-10));sel=piv[:rank];fit=linprog(np.r_[np.zeros(len(ids)),1.],A_ub=np.c_[np.eye(len(ids)),-np.ones(len(ids))],b_ub=np.zeros(len(ids)),A_eq=np.c_[W[sel],np.zeros(rank)],b_eq=target[sel],bounds=(0,None),method='highs',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9});assert fit.success;f=np.zeros_like(pp)
  for j in range(3):np.add.at(f,ids[:,j],fit.x[:-1,None]*fv/3)
  err=float(abs(np.r_[f.sum(0),np.cross(pp-origin,f).sum(0)]-target).max());assert err<1e-8;return f,dict(nodes=ids.tolist(),pressure_per_N_MPa=fit.x[:-1].tolist(),six_wrench_error=err)
 heads=[]
 for y in [-9.5,9.5]:
  rad=np.sqrt((pp[:,1]-y)**2+(pp[:,2]+88)**2);ids=tri[np.all(abs(rad[tri]+pp[tri,0]-50.2)<1e-6,axis=1)&np.all((pp[tri,0]>=47.2-1e-7)&(pp[tri,0]<=48.5+1e-7),axis=1)];assert len(ids);fd['bolt_head_'+str(y)],inf=positive_bearing(ids,np.array([1.,0.,0.]),np.array([49.,y,-88.]),True);heads.append(inf)
"""+s[b:]
a=s.index(" inv=json.loads");b=s.index("cc=pp[ids].mean(1)",a)
s=s[:a]+" rad=np.sqrt((pp[:,0]-43)**2+(pp[:,2]+92)**2);ids=tri[np.all(abs(rad[tri]-1.1)<1e-6,axis=1)&np.all(((pp[tri,1]>=-5.5-1e-7)&(pp[tri,1]<=-3.5+1e-7))|((pp[tri,1]>=3.5-1e-7)&(pp[tri,1]<=5+1e-7)),axis=1)];assert len(ids);"+s[b:]
a=s.index(" coefficients=np.array");b=s.index(" for c in tab_ports['tab_cells']",a)
s=s[:a]+" coefficients=np.array([obj[0],obj[2],-cable[0],cable[2],-pet[0],-pet[2]]);assert coefficients[2]>=0 and coefficients[3]>=0;F=modes@coefficients;arows=[];features=[];seen=set();tab_ports=json.loads((ROOT/'validation/integrated/primaryP1_terminalload92_40n64/ports.json').read_text());groups={}\n"+s[b:]
a=s.index("  oldcase=json.loads",s.index(' for y in [-9.5,9.5]:',s.index('A=sparse.coo_matrix')));b=s.index('pp=ps[1];tt=tris[1]',a)
s=s[:a]+"  bf=fd['bolt_head_'+str(y)];"+s[b:]
s=s.replace('"""P1 actual split Terminal, specialized existing floating-body contact QP.','"""P1 actual continuousbar split Terminal, existing floating-body contact QP.')
Path('product_prototype/stage12_integrated/scripts/primary_crossbar_frame96.py').write_text(s)
