"""Final screw: numbers for the drawing, load sharing against groove pitch error, roller bending."""
import json; from screw_geo import *; from mech import E1
g=geo(h=.07,Rf=1.5,thin=.02); g['P']=.348; g['lead']=3*.348*g['orbit_ratio']; g['grooves']=int(RLEN/.348); s=stress(g,F80,share=2.); F=F80/3; m=g['grooves']; E=2*E1/1e6    # E' MPa
def comp(k1,k2):                               # axial deflection per N^(2/3) of normal load (Hamrock-Brewe)
    k1,k2=max(k1,k2),min(k1,k2); al=k1/k2; k=al**(2/np.pi); q=np.pi/2-1; EE=1+q/al; FF=np.pi/2+q*np.log(al); return FF*(9*(k1+k2)/(2*EE)*(1/(np.pi*k*E))**2)**(1/3)/S45
c=comp(S45/g['ra']+S45/g['rs'],1/g['Rf']); rng=np.random.default_rng(1); z=np.linspace(-1,1,m); o={}
def solve(e):
    # rigid roller: approach = d + tilt*z - e; balance axial force and the couple from screw/nut forces acting on opposite sides
    d,t=.004,0.; M=F*g['ra']/(RLEN/2)*1.0       # half of the couple per side; radial = axial at 45 deg
    f=lambda d,t:np.maximum(d+t*z-e,0)**1.5/c**1.5*S45
    for _ in range(200):
        x=f(d,t); r=np.array([x.sum()-F,(x*z).sum()-M]); q=1e-7; J=np.array([[(f(d+q,t).sum()-x.sum())/q,(f(d,t+q).sum()-x.sum())/q],[((f(d+q,t)-x)*z).sum()/q,((f(d,t+q)-x)*z).sum()/q]]); u=np.linalg.solve(J+1e-6*np.eye(2),r); u*=min(1,.002/np.abs(u).max()); d-=u[0]; t-=u[1]
        if abs(r).max()<1e-4*F: break
    return f(d,t).max()/(F/m) if abs(r).max()<1e-2*F else np.nan
for tol in(0,1,2,3,5): v=np.array([solve(rng.uniform(-tol,tol,m)*1e-3) for _ in range(200 if tol else 1)]); o[f'+/-{tol} um']=dict(median=round(float(np.nanmedian(v)),2),p95=round(float(np.nanpercentile(v,95)),2),p95_GPa=round(s['screw']['p0_GPa']*(float(np.nanpercentile(v,95))/2)**(1/3),2),unsolved=int(np.isnan(v).sum()))
rr=g['ra']-g['h']-g['root']; out=dict(geometry=g,stress_80N=s,load_share=o,share_allowed_at_4p2GPa=2*(4.2/s['screw']['p0_GPa'])**3,mesh_gap_um=[1e3*screw_gap(g,i) for i in range(3)],nut_gap_um=1e3*nut_gap(g),play_um=1e3*backlash(g),traction_needed=LEAD/2/np.pi/.78/g['rn']*S45,roller_bending_MPa=F*2*g['ra']/2/(np.pi*rr**3/4),screw_core_MPa=F80/(np.pi*(g['rs']-g['h']-g['root'])**2))
json.dump(out,open('results/screw_final.json','w'),indent=1,default=float); print(json.dumps(out,indent=1,default=float))
