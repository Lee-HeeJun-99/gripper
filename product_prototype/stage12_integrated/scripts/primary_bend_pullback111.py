"""Actual free-span finite cable end force/moment pullback onto18 product coordinates.
Drum tangentclamp is explicit missing device, never a product-release claim.
"""
import json
import numpy as np
from primary_finite_cable111b import solve
from primary_carrier_potential110 import derivative
from primary_module_design import route
from baseline_registry import ROOT

def pullback(model,x,pose,label='slip'):
 g=model.geometry(x,pose);R=g[3][2];E,Q=g[4:6];t0=R@model.t0;rad=Q-[0,0,20];d=(Q-E)/np.linalg.norm(Q-E);t1=np.cross([0,1,0],rad);t1/=np.linalg.norm(t1)
 if t1@d<0:t1=-t1
 wire=next(r for r in json.loads((ROOT/'validation/integrated/primaryP1_materialgravity110a/material_ledger.json').read_text())['parts'] if r['part_ID']=='F0_TENDON_WIRE');mu=wire['conditional_mass_kg']/(route(0)['free']+6);EI=49*193000*np.pi*(.5/9)**4/64 if label=='slip' else 193000*np.pi*.5**4/64
 f=solve(E,Q,t0,t1,model.T,EI,mu);F=np.array(f['force_on_terminal_N']);M=np.array(f['moment_on_terminal_Nmm']);z=np.r_[x,pose]
 J=derivative(lambda zz:model.geometry(zz[:14],zz[14:])[4],z);JR=derivative(lambda zz:model.geometry(zz[:14],zz[14:])[3][2],z);A=np.einsum('abi,cb->aci',JR,R);Jw=np.array([A[2,1],A[0,2],A[1,0]]);dg=-J.T@(F-model.T*d)-Jw.T@M
 return dg[:14],dg[14:],f
