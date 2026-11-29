"""Product-specific ideal frictionless two-circle route in existing carrier model.
Massless/inextensible tangent cable contrast; not finite bending or bearing solve.
"""
import json
import numpy as np
from primary_carrier_potential110 import Model as Base,derivative
from baseline_registry import ROOT
CP=ROOT/'cad/exports/primaryP1_guide113e/definition.json'
TASK='goal_primary_locknut110a_spatial_cable_assembly_source_EA_and_full_Frame_wrench113'
D=json.loads(CP.read_text());NOMINAL_FREE=D['finished_cable_length_mm']-6
CI=np.array([19.,0.,-6.]);CD=np.array([0.,0.,20.]);RI=11.5;RD=11.25
d=(CD-CI)[[0,2]];u=d/np.linalg.norm(d);k=(RI-RD)/np.linalg.norm(d);n=k*u+np.sqrt(1-k*k)*np.array([-u[1],u[0]])
if n[1]<0:n=k*u-np.sqrt(1-k*k)*np.array([-u[1],u[0]])
QB=CI+RI*np.array([n[0],0,n[1]]);QD=CD+RD*np.array([n[0],0,n[1]]);THETA_B=np.arctan2(n[1],n[0]);BRIDGE=np.linalg.norm(QB-QD)
class Model(Base):
 def __init__(self,source='primaryP1_spatialrod112a'):
  super().__init__(source);self.D=D
 def geometry(self,x,pose=None):
  sh,sl,centers,rots,E,_,_=super().geometry(x,pose);delta=E-CI;dist=np.sqrt(delta[0]**2+delta[2]**2);u=delta[[0,2]]/dist;k=RI/dist;nr=k*u+np.sqrt(1-k*k)*np.array([-u[1],u[0]]);Q=CI+RI*np.array([nr[0],0.,nr[1]]);phi=np.arctan(nr[1]/nr[0]);L=np.sqrt(sum((Q-E)**2));free=L+RI*(THETA_B-phi)+BRIDGE+RD*(np.pi/2-THETA_B)
  return sh,sl,centers,rots,E,Q,free
