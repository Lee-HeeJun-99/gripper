"""Independent actual smooth-cone and full clipped nut polygon audit.
No centroid-only result is promoted to actual surface nonpenetration.
"""
import sys,json,shutil
import numpy as np
from baseline_registry import ROOT,REPO,ref,dump
from primary_finite_counterbody106 import TASK,CP
from primary_carrier_frame104 import stop

def main(tag,*sources):
 stop();out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'verifier.py');results=[]
 for source in sources:
  src=ROOT/'validation/integrated'/source;s=json.loads((src/'summary.json').read_text());parent=REPO/s['source_result']['path'];ps=json.loads(parent.read_text());obj=REPO/ps['source_result']['path'];os=json.loads(obj.read_text());base=REPO/os['source_result']['path'];d=np.load(base.parent/'field.npz');field=np.load(obj.parent/'field.npz');X=field['points_mm'];x=X+field['displacement_mm'];off=int(d['body_offset'][1]);nuts=json.loads((base.parent/'bolt_ports.json').read_text());patches=json.loads((parent.parent/'patches.json').read_text());bolts=[]
  for bi,y in enumerate([-9.5,9.5]):
   sol=json.loads((src/f'bolt{bi}.json').read_text());R=np.array(sol['rotation']);c=np.array(sol['head_center_mm']);e=sol['axial_extension_mm'];head=[r for r in patches if r['kind']=='conical_head' and (r['point_mm'][1]<0)==(y<0)];nd=np.unique(np.concatenate([r['nodes'] for r in head]));current=(x[nd]-c)@R;rest=X[nd]-[50.2,y,-88.];smooth=(current[:,0]+np.sqrt(np.sum(current[:,1:]**2,axis=1)))/np.sqrt(2);reference=(rest[:,0]+np.linalg.norm(rest[:,1:],axis=1))/np.sqrt(2);facet_corner=[]
   for r in head:
    n=R@np.array(r['reference_normal']);a=c+R@np.array(r['reference_anchor_mm']);facet_corner.extend(((x[np.array(r['nodes'])]-a)@n).tolist())
   # Reconstruct original full polygon clipping, not only stored centroid.
   nut=nuts[bi];hull=np.array(nut['hull_YZ_mm']);from scipy.spatial import ConvexHull
   hullobj=ConvexHull(hull);pp=d['points_1_mm'];tris=d['boundary_triangles_1'];tri=tris[np.all(abs(pp[tris,0]-54)<1e-7,axis=1)];gaps=[];count=0
   for ids in tri:
    poly=list(np.eye(3));xyz=pp[ids]
    for normal in hullobj.equations:
     new=[];values=xyz[:,1:]@normal[:2]+normal[2]
     for a,b in zip(poly,poly[1:]+poly[:1]):
      da=-a@values;db=-b@values
      if da>=-1e-12:new.append(a)
      if da<0<db or db<0<da:new.append(a+da/(da-db)*(b-a))
     poly=new
     if not poly:break
    if len(poly)<3:continue
    for a,b in zip(poly[1:-1],poly[2:]):
     weights=np.array([poly[0],a,b]);restpts=weights@xyz;area=np.linalg.norm(np.cross(restpts[1]-restpts[0],restpts[2]-restpts[0]))/2
     if area<=1e-14:continue
     count+=1;actual=weights@x[ids+off];nn=-R[:,0];anchor=c+R@np.array([3.8,0,0])+e*R[:,0];gaps.extend(((actual-anchor)@nn).tolist())
   assert count==len(nut['patches']);checks=dict(reference_actual_cone_nodes=float(abs(reference).max())<1e-8,all_nut_polygons_reconstructed=count==len(nut['patches']),actual_smooth_cone_vertex_nonpenetration=float(smooth.min())>=-1e-9,all_head_facet_corner_nonpenetration=min(facet_corner)>=-1e-9,full_hexnut_patch_corner_nonpenetration=min(gaps)>=-1e-9)
   bolts.append(dict(y_mm=y,checks=checks,head_unique_nodes=len(nd),head_patch_count=len(head),nut_clipped_triangles=count,reference_cone_gap_error_mm=float(abs(reference).max()),minimum_actual_smooth_cone_vertex_gap_mm=float(smooth.min()),minimum_actual_facet_corner_gap_mm=min(facet_corner),minimum_actual_hexnut_corner_gap_mm=min(gaps),centroid_discrete_KKT_checks=sol['checks']))
  results.append(dict(source=ref(src/'summary.json'),candidate_reference=ref(CP),bolts=bolts))
 dump(out/'surface_audits.json',results);dump(out/'summary.json',dict(status='ACTUAL_P1_FINITE_CONE_AND_FULL_HEX_CONTACT_SURFACE_CHECK_CENTROID_KKT_NOT_SURFACE_RELEASE',task_id=TASK,candidate_reference=ref(CP),verifier=ref(out/'verifier.py'),audits=ref(out/'surface_audits.json'),results=results,actual_surface_nonpenetration=all(all(b['checks'].values()) for r in results for b in r['bolts']),newly_qualified_system_gate_ids=[],whole_system_release=False,accepted_complete_product_equilibria=0,limitations=['Checks actual source smooth conical bolt surface at every original head mesh vertex and EVERY reconstructed clipped nut triangle corner. No thresholds changed.','Smooth-cone vertices and exact planar nut polygon extrema expose missing centroid-only admissibility. Passing these finite samples would still not prove continuous curvedsurface CCD.','Discrete centroid7DOF KKT/derivative verification remains valid only for its specified discrete model. It never certified actual surface or complete Frame/rod product.','No sourcecapacity/preload/mass/duty/mesh/time/history/globalenergy/Stage1/final3Finger/all22 release.']))
 print(json.dumps(results),flush=True);return 0 if all(all(b['checks'].values()) for r in results for b in r['bolts']) else 2
if __name__=='__main__':sys.exit(main(*sys.argv[1:]))
