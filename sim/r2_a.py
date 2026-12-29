"""A: every technology in the same 16 x 40.55 mm envelope: 357 N, 12.5 mm in 0.20 s (quintic profile, 1.875x average speed)."""
import json,numpy as np
F,X,T=357.,12.5e-3,.20; V=1.875*X/T; LT=40.55; OV=LT-20-4.75     # overhead without the latch (4.75 mm)
Km=11.1e-3; J0=1.49e-7; MU=.021                                    # screw friction re-centred on the published practical value
km=lambda L:Km*np.sqrt((23.5/400)/((L+3.5)/L**2)); scr=lambda l,mu=MU:1/(1+np.pi*3e-3*mu/l); iron=lambda n,L:1.57*(n/9000)**1.48*L/20
R=[]
def rot(name,leff,L,eta,latch,note=''):
    n=V/leff*60; Tq=F*leff/2/np.pi/eta; P=(Tq/km(L))**2 if L>2 else np.inf; a=J0*(L/20*.75+.25)*(2*np.pi/leff)**2*(8.5/49)**2
    R.append(dict(option=name,fits=bool(L>2),force_ok=bool(P<25),speed_ok=bool(n<=30001),stack_mm=round(L,1),rpm=round(n),hold_W=0. if latch else round(P,1),peak_W=round(P,1),iron_W_at_speed=round(iron(n,L),1),tip_mass_kg=round(a,2),note=note))
rot('P16 as designed (latched)',.4e-3,20,scr(.4e-3),True); rot('P16 without latch',.4e-3,20+4.75,scr(.4e-3),False,'latch space given to the motor')
g=8.; lg=V/500
for lat in(False,True):                                             # hollow motor, rear single-stage planetary, same roller screw at 0.4 mm lead
    rot('Geared rotor-nut (planetary %.1f:1)%s'%(.4e-3/lg,' + latch' if lat else ''),lg,LT-OV-g-(4.75 if lat else 0),scr(.4e-3)*.90,lat,'8 mm gear stage, 90 % efficient')
for lat in(False,True): rot('Geared 3:1 + 0.70 mm screw%s'%(' + latch' if lat else ''),lg,LT-OV-g-(4.75 if lat else 0),scr(3*lg)*.90,lat,'normal planetary ratio, coarser and more efficient screw')
for mu in(.10,.15): 
    l=max(V/500,.234e-3); best=min((F*x/2/np.pi*(1+np.pi*3e-3*mu*1.15/x),x) for x in np.linspace(l,2e-3,80)); rot(f'Sliding leadscrew, friction {mu}',best[1],24.75,scr(best[1],mu*1.15),True,'self-locking, so no latch needed')
A=F/200e6; Lw=X/.04; vol=A*Lw*1e9; Q=vol*1e-3*6.45*(24+.5*60); d=.15e-3; tau=6450*500*d/4/ (2*60)   # SMA: 200 MPa, 4 %, 0.15 mm wires, h=60 W/m2K
R.append(dict(option='Shape-memory wire',fits=False,force_ok=True,speed_ok=False,hold_W=round(Q/tau*.3,1),peak_W=round(Q/T),note=f'needs {Lw*1e3:.0f} mm of wire (envelope 40.6), {Q:.0f} J per close, cooling time constant about {tau:.1f} s'))
R.append(dict(option='Piezo walking drive',fits=False,force_ok=False,speed_ok=False,hold_W=0.,note='small unit PI N-331: 50 N, 12-15 mm/s (need 357 N, 117 mm/s). N-216 reaches 600 N but weighs 1150 g'))
R.append(dict(option='HASEL electrohydraulic',fits=False,force_ok=False,speed_ok=True,hold_W=0.,note='published units block 18-65 N; about 6 or more in parallel would be needed, plus kV electronics'))
Ap=np.pi*(6.5e-3)**2; p=F/Ap; q=Ap*V; Lm=LT-1.5-X*1e3-6-6-OV*.5
rot('Electro-hydraulic (pump in the envelope)',lg,Lm,.50,True,f'{p/1e6:.1f} MPa, {q*6e4:.2f} L/min; 50 % pump efficiency, 6 mm pump')
R.append(dict(option='Strain-wave gear at the joint',fits=False,force_ok=False,speed_ok=True,note='needs 3.2 N·m; CSF-5-50 (smallest frame) allows 0.9 repeated, 1.8 momentary'))
[print({k:v for k,v in r.items()}) for r in R]; json.dump(R,open('results/r2_a.json','w'),indent=1)
