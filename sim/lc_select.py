"""Compare stock motors for a one-actuator-per-finger hand. Same finger, screw list, limits and closing profile for all."""
import json,numpy as np; from mech import *
C=95/85; q0=POSES['pinch']; _,t=screw_forces(1.,*q0); TAU=t[0]+C*t[1]          # N.m at the knuckle per N at the tip, linked joints (virtual work)
W=2*np.pi/60; kg=.0980665
# Kt [N.m/A] and R [ohm] phase-to-phase (DC equivalent); w0 no-load; Imax driver/motor; J rotor estimate
def bl(kv,R,I,J,V=12.): return dict(Kt=60/2/np.pi/kv,R=R,V=V,Imax=I,J=J)
def br(Ts,n0,V=12.,Is=None,J=6e-8): w=n0*W; Kt=V/w; return dict(Kt=Kt,R=Kt*V/Ts,V=V,Imax=99,J=J)
M={'drone F1404 2900KV':bl(2900,.310,8,2.6e-7),'drone F1404 3800KV':bl(3800,.195,10,2.6e-7),'drone GEPRC 1404 3000KV':bl(3000,.33,8,3e-7),'drone XING2 1404 3000KV':bl(3000,.309,8,2.6e-7),'drone 1204 6200KV':bl(6200,.202,8,1.2e-7),
   'coreless GMP16-1620':br(75e-3*kg,10000),'brushed 16GP-050':br(.8*kg/16/.85,16000),'N20 Pololu HP 12V':br(.39*kg/30/.75,33000)}
S={'M3x0.5':(2.7,.5,30),'M4x0.7':(3.55,.7,30),'T5x1':(4.5,1,15),'T5x2':(4.5,2,15)}
def screw(d,l,al,mu): t=l/np.pi/d; r=mu/np.cos(np.radians(al)); return t,r,t*(1-t*r)/(t+r)
def evalc(m,scr,N,R,F=30.,mu=.15,eg=None,el=.90,kf=.85,nmax=20000,Thot=1.25):
    d,l,al=S[scr]; tt,r,e=screw(d,l,al,mu); eg=eg or {4:.90,16:.85,64:.80}[N]; Fs=TAU*F/R; To=Fs*l*1e-3/2/np.pi/e/el; Tm=To/N/eg; Kt=m['Kt']*kf; I=Tm/Kt; Rh=m['R']*Thot
    stroke=R*(np.sin(np.radians(45))+np.sin(np.radians(40)))*1e3       # crank angle -40..45 deg over 0..85
    wt=stroke/l*2*np.pi*N; w0=min(m['V']*.9/m['Kt'],nmax*W); Ta=Kt*min(m['V']*.5/m['R'],m['Imax'])*.6; J=m['J']; ta=J*w0/Ta; tc=wt/w0+ta if wt>w0*ta else 2*np.sqrt(wt*J/Ta)
    Fmax=F*min(m['Imax'],m['V']/Rh*.95)/I
    return dict(Fs=Fs,To_mNm=To*1e3,I=I,P=I*I*Rh,close=tc,Fmax=Fmax,rpm=w0/W,stroke=stroke)
if __name__=='__main__':
    print('knuckle torque per tip N',round(TAU,4)); print('motor constants mNm/sqrtW',{k:round(1e3*m['Kt']/m['R']**.5,2) for k,m in M.items()})
    for n,m in M.items():
        c=[]
        for s in S:
            for N in(4,16,64):
                for R in(9e-3,11.5e-3,14e-3):
                    o=evalc(m,s,N,R)
                    if o['close']<=.6 and o['To_mNm']<=350 : c.append((o['P'],s,N,R*1e3,o))
        # best force available inside 0.6 s
        if c: b=max(c,key=lambda x:min(x[4]['Fmax'],30*350/x[4]['To_mNm'],30*(20/x[0])**.5)); o=b[4]; print(f"{n:26s} {b[1]} {b[2]}:1 R{b[3]:.1f}  30N needs {b[0]:.1f} W {o['I']:.1f} A gearbox {o['To_mNm']:.0f} mNm  close {o['close']:.2f}s  peak(20 W/driver/gearbox limit) {min(o['Fmax'],30*350/o['To_mNm'],30*(20/b[0])**.5):.0f} N stroke {o['stroke']:.0f}")
        else: print(n,'none within 0.6 s')
    print('F1404-2900 options'); 
    for s in S:
        for N in(16,64):
            for R in(9e-3,11.5e-3,14e-3): o=evalc(M['drone F1404 2900KV'],s,N,R); print(s,N,R*1e3,{k:round(float(v),2) for k,v in o.items()}) if o['close']<1 else None
