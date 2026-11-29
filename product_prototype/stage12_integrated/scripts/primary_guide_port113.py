"""Explicit ideal-cable field for existing carrier/rod product continuation.
No imported finite-bending result or unsupported zero stored-energy declaration.
"""
import numpy as np
from primary_guide_model113 import CI,CD,RI,RD,QB,QD,THETA_B,NOMINAL_FREE

def pullback(model,x,pose):
 g=model.geometry(x,pose);E,Q=g[4:6];T=model.T;F=T*(Q-E)/np.sqrt(sum((Q-E)**2));lead=np.linalg.norm(Q-E);phi=np.arctan2(Q[2]-CI[2],Q[0]-CI[0]);free=float(g[-1]);eta=(free-NOMINAL_FREE)/RD;start=np.pi/2-eta;thd=np.linspace(start,THETA_B,101);thi=np.linspace(THETA_B,phi,101);r=lambda C,R,t:C+R*np.c_[np.cos(t),np.zeros(len(t)),np.sin(t)];rr=np.array([[np.cos(eta),0,np.sin(eta)],[0,1,0],[-np.sin(eta),0,np.cos(eta)]]);tail=CD+np.array([[-6.,0,RD],[0,0,RD]])@rr.T;curve=np.vstack([tail,r(CD,RD,thd)[1:],QB,r(CI,RI,thi)[1:],E]);Fi=T*((E-Q)/np.linalg.norm(E-Q)+(QD-QB)/np.linalg.norm(QD-QB))
 field=dict(model='IDEAL_FRICTIONLESS_MASSLESS_TWO_CIRCLE_ROUTE_CONTRAST',E_mm=E.tolist(),force_on_terminal_N=F.tolist(),moment_on_terminal_Nmm=[0.,0.,0.],endmoment_zero_is_constitutive_massless_string_assumption_not_measured_cable=True,extra_length_mm=0.,whole_command_free_mm=free,finished_material_length_mm=NOMINAL_FREE+6,rotor_angle_rad=eta,source_EA_EI_unknown=True,actual_spatial_cable_equilibrium=False,unprovided_departure_point_couple_Nmm=None,guide_center_mm=CI.tolist(),guide_incoming_tangent_mm=Q.tolist(),guide_outgoing_tangent_mm=QB.tolist(),drum_tangent_mm=QD.tolist(),guide_force_N=Fi.tolist(),guide_normal_pressure_N_mm=T/RI,guide_dynamic_catalogue_rating_N=150.,actual_installed_bearing_capacity_N=None,actual_drag_torque_Nmm=None,drum_motor_cable_torque_Nm=T*RD*.001,drum_wrap_length_mm=float(RD*(start-THETA_B)),guide_wrap_length_mm=float(RI*(THETA_B-phi)),free_lead_length_mm=float(lead),bridge_length_mm=float(np.linalg.norm(QD-QB)),embedded_straight_nipple_wire_mm=6.,stored_cable_energy_J=None,curve_mm=curve.tolist(),tangents=[])
 return np.zeros(14),np.zeros(4),field
