"""Allpair actualfullpart spatialenergy and rawvector observations.
Fourpointtetraquadrature,targetactualP1 interpolation; no fitted alignment.
"""
import sys,json,shutil,itertools
import numpy as np
from scipy.spatial import cKDTree
from baseline_registry import ROOT,REPO,ref,sha,dump

def main(tag,*tags):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');sources=[ROOT/'validation/integrated'/t/'summary.json' for t in tags];ds=[json.loads(p.read_text()) for p in sources];fs=[np.load(REPO/d['field']['path']) for d in ds];assert all(d['candidate_reference']==ds[0]['candidate_reference'] and d['STEP']==ds[0]['STEP'] and d['volume_integral_gauge'] for d in ds)
 for d in ds:assert sha(REPO/d['field']['path'])==d['field']['SHA256']
 bc=np.full((4,4),.1381966011250105);np.fill_diagonal(bc,.5854101966249685);pairs=[];fieldmap={}
 for ia,ib in itertools.combinations(range(len(ds)),2):
  obs=[]
  for i,j in [(ia,ib),(ib,ia)]:
   a,b=fs[i],fs[j];p,t=a['points_mm'],a['tetra'];pt,tt=b['points_mm'],b['tetra'];points=np.einsum('qa,taj->tqj',bc,p[t]).reshape(-1,3);vol=abs(np.linalg.det(p[t[:,1:]]-p[t[:,0,None]]))/6;weights=np.repeat(vol/4,4);centres=pt[tt].mean(1);radius=float(np.linalg.norm(pt[tt]-centres[:,None,:],axis=2).max())+1e-8;tree=cKDTree(centres);inv=np.linalg.inv(np.transpose(pt[tt[:,1:]]-pt[tt[:,0,None]],(0,2,1)));target=np.full(len(points),-1,dtype=int);bary=np.zeros((len(points),4))
   for first in range(0,len(points),128):
    assert not(ROOT/'runtime/STOP').exists();xx=points[first:first+128];neigh=tree.query_ball_point(xx,radius);qi=np.repeat(np.arange(len(xx)),[len(q) for q in neigh]);fi=np.concatenate([np.array(q,dtype=int) for q in neigh]);v=np.einsum('nij,nj->ni',inv[fi],xx[qi]-pt[tt[fi,0]]);bs=np.c_[1-v.sum(1),v];ok=bs.min(1)>=-1e-10;uq,idx=np.unique(qi[ok],return_index=True);chosen=np.flatnonzero(ok)[idx];target[first+uq]=fi[chosen];bary[first+uq]=bs[chosen]
   mask=target>=0;rows=[]
   for sign in [-1,1]:
    ua=np.einsum('qa,taj->tqj',bc,a[f'u_{sign}'][t]).reshape(-1,3);ub=np.einsum('ni,nij->nj',bary[mask],b[f'u_{sign}'][tt[target[mask]]]);delta=float(np.sqrt(np.sum(weights[mask]*np.sum((ua[mask]-ub)**2,axis=1))/weights[mask].sum()));base=float(np.sqrt(np.sum(weights[mask]*np.sum(ub**2,axis=1))/weights[mask].sum()));relative=delta/base;rows.append(dict(pitch_Nmm=sign,covered_vector_relative_RMS=relative,full_volume_vector_relative_RMS=relative if mask.all() else None,source_RMS_difference_mm=delta,reference_RMS_mm=base,original1percent_observation=bool(mask.all() and relative<.01)))
   obs.append(dict(source=ref(sources[i]),target=ref(sources[j]),point_coverage_complete=bool(mask.all()),quadrature_points=len(mask),uncovered_points=int((~mask).sum()),uncovered_volume_weight_mm3=float(weights[~mask].sum()),rows=rows,no_alignment=True))
   print(json.dumps(dict(source=tags[i],target=tags[j],uncovered=int((~mask).sum()),vector=[r['covered_vector_relative_RMS'] for r in rows])),flush=True)
  energies=[]
  for k in range(2):
   ea=ds[ia]['rows'][k]['static_energy_Nmm'];eb=ds[ib]['rows'][k]['static_energy_Nmm'];rel=abs(ea-eb)/abs(eb);energies.append(dict(pitch_Nmm=ds[ia]['rows'][k]['pitch_Nmm'],coarse_energy_Nmm=ea,fine_energy_Nmm=eb,energy_relative_difference=rel,original1percent=rel<.01))
  pairs.append(dict(a=ref(sources[ia]),b=ref(sources[ib]),scalar_energy=energies,vector_observations=obs))
 passed=all(all(e['original1percent'] for e in r['scalar_energy']) and all(all(e['original1percent_observation'] for e in o['rows']) for o in r['vector_observations']) for r in pairs)
 dump(out/'summary.json',dict(status='ACTUAL_FULL_PART_SPATIAL_OBSERVATIONS_WITHIN1PERCENT_NOT_CERTIFIED' if passed else 'ACTUAL_FULL_PART_SPATIAL1PERCENT_FAIL',task_id='goal_primary_standard76h_root_joint_mount_stiffness77',candidate_reference=ds[0]['candidate_reference'],STEP=ds[0]['STEP'],producer=ref(out/'producer.py'),sources=[ref(p) for p in sources],pairs=pairs,all_original1percent_observations=passed,physical_coordinate_gauge='Same fixedorigin,exactconsistentP1volumeintegral translation/rotation zero; no fittedalignment.',quadrature='Degree2fourpointsonactualsourcetetra,targetexactP1. Curvedboundarygeometrychangesretainunmappedpoints; fullvolume metricNULLifanyunmapped. ThisisNOTobserverconvergenceorcontinuousL2certificate.',newly_qualified_system_gate_ids=[],whole_system_release=False,time_relative_observation=None,global_energy_qualified=False))
 return 0 if passed else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
