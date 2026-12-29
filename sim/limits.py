"""Force limits by pose, thermal endurance, Monte-Carlo, latch margin, screw life."""
import json,numpy as np; from mech import *
rng=np.random.default_rng(0); d=json.load(open('results/design_torque.json')); Km=d['curve'][4]['Km']*1e-3; N=40000; r0=S['lead']/2/np.pi
Tpk=d['curve'][5]['T_mNm']*1e-3; Fpk=Tpk*eta()/r0; out=dict(Km_mNm=Km*1e3,peak_torque_mNm=Tpk*1e3,peak_loss_W=(Tpk/Km)**2,screw_peak_N=Fpk)
RTH=2.1+24.; dT=120-35; kmT=lambda Tw:Km*np.sqrt((1+.00393*80)/(1+.00393*(Tw-20)))
Pc=dT/RTH-.2; Tc=np.sqrt(Pc)*kmT(120); Fc=Tc*eta()/r0; out.update(cont_loss_W=Pc,cont_torque_mNm=Tc*1e3,screw_cont_N=Fc)
def cap(F,q): u=screw_forces(1.,*q)[0]; return float(F/max(u))
out['tip_force_by_pose_N']={k:dict(motor_continuous=cap(Fc,q),peak_then_latched=cap(Fpk,q)) for k,q in POSES.items()}
# endurance of a 60 N pinch without the latch: PIP motor, worst case = screw friction gives no help
def endure(Ftip,Ta=35):
    F=screw_forces(Ftip,*POSES['pinch'])[0].max(); T=F*r0/eta(); Tw=Th=Ta; t=0; h=.02
    while Tw<120 and t<3600:
        P=(T/kmT(Tw))**2+.2; q=(Tw-Th)/2.1; Tw+=h*(P-q)/3.2; Th+=h*(q-(Th-Ta)/24)/28; t+=h
    return t
out['endurance_no_latch_s']={f:round(endure(f),1) for f in(20,30,40,60,75)}
mu=rng.uniform(.006,.020,N); fill=rng.uniform(.36,.48,N); der=rng.uniform(.74,1.0,N)/.873; br=rng.normal(1,.02,N); Rth=rng.uniform(16,38,N); fr=rng.normal(1,.03,N)
t=S['lead']/np.pi/S['ds']; rh=mu/np.sin(S['beta']); et=t*(1-t*rh)/(t+rh); eb=(t-rh)/(1+t*rh)/t
u=screw_forces(1.,*POSES['pinch'])[0].max(); k=Km*der*br*np.sqrt(fill/.45)
Fp=k*np.sqrt(out['peak_loss_W'])*et/r0/u*fr; Fct=k*np.sqrt((85/(2.1+Rth)-.2).clip(0))*np.sqrt((1.314)/(1.393))*et/r0/u*fr
pc=lambda x:dict(p5=float(np.percentile(x,5)),p50=float(np.median(x)),p95=float(np.percentile(x,95)))
out['MC_pinch_peak_N']=pc(Fp); out['MC_P(peak>=60N)']=float((Fp>=60).mean()); out['MC_P(peak>=34N, ILDA best pose)']=float((Fp>=34).mean()); out['MC_pinch_continuous_N']=pc(Fct)
# latch: clamp force from FEM vs residual gap, minus 4 N release spring; dry friction disc
L=json.load(open('results/latch_fem.json')); g=rng.uniform(.02,.05,N); clamp=np.interp(g,[L[0]['gap_mm'],L[1]['gap_mm']],[L[0]['F_N'],L[1]['F_N']])-4
Th=rng.uniform(.2,.35,N)*clamp*5.4e-3; need=60*u*r0*eb; out['latch_torque_mNm']=pc(Th*1e3); out['latch_need_mNm_at_60N']=pc(need*1e3); out['latch_P(hold 60N)']=float((Th>need).mean()); out['latch_max_tip_N']=pc(Th/(u*r0*eb))
for f in (30,60): p=screw_p0(f*u)[0]/1e9; out[f'screw_at_{f}N']=dict(p0_GPa=p,L10_Mrev_estimate=(3.6/p)**9)
print(json.dumps(out,indent=1)); json.dump(out,open('results/limits.json','w'),indent=1)
