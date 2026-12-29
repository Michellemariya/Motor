"""Finger statics, annular-groove planetary roller screw (Hertz, efficiency, life), thrust bearing, buckling."""
import json,numpy as np
# ---- finger: 50th-pct-male-like index phalanges to pad centre [m]; DIP mechanically coupled 0.5:1 to PIP
Lp=np.array([.045,.026,.018]); CPL=.5
ARM=dict(mcp=.0115,pip=.0085); ARM0=dict(mcp=np.radians(40),pip=np.radians(50))   # crank radius, angle of max arm
def arm(j,q): return ARM[j]*np.cos((q-ARM0[j]))           # slider-crank first-order arm (coupler ~parallel to screw)
def jac(q1,q2,Lk=Lp):
    a=np.cumsum([q1,q2,CPL*q2]); x,y=Lk*np.cos(a),Lk*np.sin(a)
    J1=[-y.sum(),x.sum()]; J2=[-y[1:].sum(),x[1:].sum()]; J3=[-y[2],x[2]]
    return np.array([J1,np.array(J2)+CPL*np.array(J3)]).T,a[-1]        # 2x2 wrt (q1,q2)
def screw_forces(F,q1,q2):
    """fingertip force F normal to the distal pad -> screw forces (MCP, PIP)"""
    J,phi=jac(q1,q2); n=np.array([-np.sin(phi),np.cos(phi)])*F; t=J.T@n
    return t/np.array([arm('mcp',q1),arm('pip',q2)]),t
POSES={k:np.radians(v) for k,v in dict(straight=(5,5),pinch=(45,50),hook=(20,80),power=(65,75)).items()}
# ---- screw: single-start thread on the shaft, rollers + nut carry plain annular grooves (no helix, no timing gears)
S=dict(ds=3.0e-3,dr=1.5e-3,pitch=.6e-3,nr=7,Lnut=10.2e-3,beta=np.radians(45),share=2.0,mu=.012)
S['dn']=S['ds']+2*S['dr']; S['lead']=S['pitch']*S['dn']/(S['ds']+S['dn'])
E1=208e9/(1-.3**2)/2
def hertz(N,k1,k2):
    """max pressure, point contact, sum curvatures k1,k2 (1/m) in the principal planes (Hamrock-Brewe approx)"""
    if k1<k2:k1,k2=k2,k1
    al=k1/k2; k=al**(2/np.pi); Q=np.pi/2-1; EE=1+Q/al; R=1/(k1+k2)
    a=(6*k*k*EE*N*R/(np.pi*2*E1))**(1/3); b=a/k                      # E' = 2*E1
    return 1.5*N/(np.pi*a*b),a,b
def screw_p0(F,s=S):
    n=s['nr']*int(s['Lnut']/s['pitch']); N=s['share']*F/n/np.sin(s['beta'])
    rf=s['dr']/2/np.sin(s['beta']); rs=s['ds']/2/np.sin(s['beta']); return hertz(N,1/rf+1/rs,1/rf)[0],N,n
def eta(mu=None,s=S,back=False):
    """mu = equivalent friction coefficient (rolling+spin+slip) referred to the 45-deg flank"""
    mu=s['mu'] if mu is None else mu; t=s['lead']/(np.pi*s['ds']); r=mu/np.sin(s['beta'])
    return (t-r)/(1+t*r)/t if back else t/((t+r)/(1-t*r))
if __name__=='__main__':
    o=dict(lead_mm=S['lead']*1e3,eta_fwd=eta(),eta_back=eta(back=True),eta_range_mu_006_020=[eta(.006),eta(.020)])
    for F in (15,30,60): o[f'screw_N_at_{F}N_tip']={k:[round(float(x),0) for x in screw_forces(F,*q)[0]] for k,q in POSES.items()}
    o['stroke_mm']={j:float((np.sin(np.radians(b)-ARM0[j])-np.sin(np.radians(a)-ARM0[j]))*ARM[j]*1e3) for j,a,b in(('mcp',0,85),('pip',0,95))}
    for F in (150,250,400,500): p,N,n=screw_p0(F); o[f'hertz_GPa_{F}N']=round(p/1e9,2)
    o['contacts']=n; F=np.linspace(50,5000,2000); o['static_capacity_N_at_4.2GPa']=float(F[np.argmin([abs(screw_p0(f)[0]-4.2e9) for f in F])])
    # thrust bearing ISO 76: C0a=f0 Z Dw^2 (N, mm; f0=62 for 90 deg)
    o['thrust_C0a_N']=62*18*1.2**2; I=np.pi*2.6e-3**4/64; o['buckling_N(fixed-free,25mm)']=np.pi**2*205e9*I/(4*.025**2); o['core_stress_MPa_400N']=400/(np.pi*1.3e-3**2)/1e6
    print(json.dumps(o,indent=1,default=float)); json.dump(o,open('results/mech.json','w'),indent=1,default=float)
