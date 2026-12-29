"""C2 latch with finite friction, C3 cable past the knuckle. usage: r2_c.py case"""
import sys,json,numpy as np,dyn
# latch v2 (docs/ROUND2.md): FEM clamp 54.7 N at 0.02 mm, 37.6 N at 0.05 mm, less 4 N spring, friction radius 5.31 mm.  "v1" keeps the failed latch.
Tn=.275*(46.1-4)*5.35e-3; Tw=.20*(37.63-4)*5.31e-3; T1=.20*(20.99-4)*5.4e-3
if dyn.TAG: Tn=.275*(25.55-4)*5.4e-3; Tw=T1                     # G16 clamps the rotor, ahead of the gear, so the smaller v1 latch is enough
c=sys.argv[1]; K=dict(nominal=dict(mu=.0148,Tlat=Tn),worst_v1=dict(mu=.0042,Tlat=T1),worst=dict(mu=.0042,Tlat=Tw),
  cable=dict(mu=.0148,Tlat=Tn,route=(4.5e-3,.95),k=2.5e5),cable_worst=dict(mu=.0042,Tlat=Tw,route=(4.5e-3,.90),k=1.5e5))[c]
L=dyn.exp_force(60,1.45,'latch',**K); a=dyn.exp_force.last.a; b=L[(L[:,0]>.36)&(L[:,0]<.40),1].mean(); e=L[-5:,1].mean()
r=dict(case=c,before_N=b,after_1s_N=e,loss_pct=100*(1-e/b),slip_deg=[np.degrees(x.slip) for x in a],screw_N=L[-1,2:4].tolist(),latch_capacity_mNm=K['Tlat']*1e3,peak_A=np.abs(L[:,4:6]).max(0).tolist(),hold_W=float(L[-1,8]),static_N=float(L[-1,11]))
print(json.dumps(r,default=float)); json.dump(r,open(f'results/{dyn.TAG}r2_c_{c}.json','w'),indent=1,default=float); np.savetxt(f'results/{dyn.TAG}r2_c_{c}.csv',L[::2],delimiter=',',fmt='%.4g')
