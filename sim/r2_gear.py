"""Can the 3:1 stage of the geared alternative fit and carry the load? Ring fixed, sun on the rotor, carrier on the nut through a hollow neck."""
import json,numpy as np
m,Zs,Zp,n=.2,33,18,3; Zr=Zs+2*Zp; i=1+Zr/Zs; b=3.; l=.702e-3; eta=1/(1+np.pi*3e-3*.021/l); o=dict(module_mm=m,teeth=dict(sun=Zs,planet=Zp,ring=Zr),ratio=i,assembly_ok=(Zs+Zr)%n==0,ring_outer_mm=(Zr+2.5)*m+.8,sun_root_mm=(Zs-2.5)*m)
for F in (60,95):
    T=357/60*F*l/2/np.pi/eta; Ts=T/i/.9; Ft=Ts/(Zs*m/2*1e-3)/n*1.4; o[f'at_{F}N_tip']=dict(nut_torque_mNm=T*1e3,tooth_load_N=Ft,bending_MPa=Ft/(b*m*.30),neck_axial_MPa=357/60*F/(np.pi*(2.5**2-1.6**2)))
o['sun_wall_mm']=o['sun_root_mm']/2-2.6; print(json.dumps(o,indent=1,default=float)); json.dump(o,open('results/r2_gear.json','w'),indent=1,default=float)
