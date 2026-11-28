"""Read-only actual P1 rejected-state derivative witness localization.
These states are never used as a new equilibrium seed or structural load cut.
"""
import sys,json,shutil
import numpy as np
from scipy.optimize._numdiff import approx_derivative
from baseline_registry import ROOT,REPO,ref,dump
from primary_material_projection81b import install
m,t=install()
def main(tag):
 out=ROOT/'validation/integrated'/tag;out.mkdir();shutil.copyfile(__file__,out/'producer.py');cp=ROOT/'cad/exports/primaryP1_threadreserve84a/definition.json';cad=json.loads(cp.read_text());srcs=['primaryP1_contact84_n4','primaryP1_contact84_2deg_n4'];results=[]
 for name in srcs:
  src=ROOT/'validation/integrated'/name/'cases.json';row=json.loads(src.read_text())[0];n=row['mesh'];v=np.array(row['state']);m.EXTRA_POINTS=row['extra_contact_stations_m'];t.EXTRA_POINTS=m.EXTRA_POINTS.copy();g,labels=m.constraints(v,n,None);J=t.constraints_jac(v,n,None);Jn=approx_derivative(lambda x:m.constraints(x,n,None)[0],v,method='3-point');er=abs(J-Jn);ij=np.unravel_index(er.argmax(),er.shape);i,j=map(int,ij);tests=[]
  for h in [1e-4,1e-5,1e-6,1e-7,1e-8]:
   a=v.copy();b=v.copy();a[j]+=h;b[j]-=h;ga=m.constraints(a,n,None)[0][i];gb=m.constraints(b,n,None)[0][i];tests.append(dict(step=h,forward=float((ga-g[i])/h),backward=float((g[i]-gb)/h),central=float((ga-gb)/(2*h)),analytic=float(J[i,j]),forward_backward_difference=float(abs(ga+gb-2*g[i])/h)))
  gg,ll=m.constraints(v,n,None,100);k=int(gg.argmin());results.append(dict(source=ref(src),diagnostic_only_rejected=True,command_deg=row['command_angle_deg'],worst_analytic_numerical_error_m=float(er[i,j]),row=i,DOF=j,label=labels[i],gap_at_worst_m=float(g[i]),difference_tests=tests,dense100_min_gap_m=float(gg[k]),dense100_witness=ll[k],prescribed_load_adopted=False))
 dump(out/'summary.json',dict(status='ACTUAL_P1_REJECTED_CONTACT_WITNESS_LOCALIZATION_NOT_EQUILIBRIUM',candidate_reference=ref(cp),producer=ref(out/'producer.py'),dependencies=[ref(ROOT/'scripts/primary_material_projection81b.py')],unchanged_contact_parts={k:cad['part_references'][k] for k in ['F0_SKIN','F0_RAIL_L','F0_RAIL_R','F0_TERMINAL_FRONT','F0_TERMINAL_BACK']},rows=results,accepted_physical_product_equilibria=0,whole_system_release=False,newly_qualified_system_gate_ids=[],scope='Read-only sensitivity/localization of rejected4element states on unchanged contact bodies; new screw tails do not validate rejected state. No source/load/BC or physical criterion change.'))
 print(json.dumps(results),flush=True);return 0
if __name__=='__main__':sys.exit(main(sys.argv[1]))
