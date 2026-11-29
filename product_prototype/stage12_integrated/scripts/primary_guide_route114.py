"""Actual guide nominal radial seating in the existing product-specific string contrast.
No finite-EA/EI, axial race support or installed rating is inferred.
"""
import numpy as np
from primary_guide_model113 import Model as Fixed,CI as C0,CD,RI,RD,NOMINAL_FREE
from primary_carrier_potential110 import Model as Base
import primary_guide_port113 as port
class Model(Fixed):
 def __init__(self,source):
  super().__init__(source);self.CI=C0.copy()
 def geometry(self,x,pose=None):
  sh,sl,centers,rots,E,_,_=Base.geometry(self,x,pose);CI=self.CI;d=(CD-CI)[[0,2]];u=d/np.sqrt(sum(d*d));k=(RI-RD)/np.sqrt(sum(d*d));nr=k*u-np.sqrt(1-k*k)*np.array([-u[1],u[0]])
  QB=CI+RI*np.array([nr[0],0,nr[1]]);QD=CD+RD*np.array([nr[0],0,nr[1]]);pb=np.arctan(nr[1]/nr[0]);delta=E-CI;dist=np.sqrt(delta[0]**2+delta[2]**2);u=delta[[0,2]]/dist;k=RI/dist;nr=k*u+np.sqrt(1-k*k)*np.array([-u[1],u[0]]);Q=CI+RI*np.array([nr[0],0,nr[1]]);phi=np.arctan(nr[1]/nr[0]);free=np.sqrt(sum((Q-E)**2))+RI*(pb-phi)+np.sqrt(sum((QB-QD)**2))+RD*(np.pi/2-pb)
  self.QB,self.QD,self.pb=QB,QD,pb
  return sh,sl,centers,rots,E,Q,free
 def set_center(self,alpha,takeup):self.CI=C0+takeup*np.array([np.cos(alpha),0.,np.sin(alpha)])
def pullback(model,x,pose):
 model.geometry(x,pose);port.CI=model.CI;port.QB=model.QB;port.QD=model.QD;port.THETA_B=model.pb
 return port.pullback(model,x,pose)
