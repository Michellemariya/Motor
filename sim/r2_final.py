"""B2, B3 and the final Monte-Carlo with every round-2 correction, for P16 and for the geared alternative."""
import json,numpy as np; from mech import *
o={}; l0,d0=.4e-3,3e-3
e=lambda mu,l=l0:1/(1+np.pi*d0*mu/l); o['B2']=dict(published_practical_mu=.021,eta_at_published=e(.021),old_band=[eta(.020),eta(.006)],old_nominal=eta(),breakaway_eta_at_2x_mu=e(.042))
# B3: continuous torque from Rth and Km only (no speed losses)
def cont(Km20,dT,Rth,Tmax,k=1): return Km20*np.sqrt(dT/Rth/(1+.00393*(Tmax-20)))*(1-.0012*(Tmax-20)*.6)
o['B3']={n:dict(pred_mNm=p*1e3,datasheet=t,err_pct=100*(p*1e3/t-1),condition=c) for n,p,t,c in(
 ('Kollmorgen TBM2G-05008',cont(.061,130,3.6,155),270.,'stall'),('Faulhaber 1660S024BHT',cont(6.98e-3/.7,103,20.3,125),13.9,'34,490 rpm'),('maxon ECX SPEED 16 L',cont(3.65e-3/np.sqrt(.208),130,14.08,155),16.1,'about 60,000 rpm'))}
rng=np.random.default_rng(1); N=60000; J=json.load(open('results/design_torque.json')); Km=J['curve'][4]['Km']*1e-3
u=screw_forces(1.,*POSES['pinch'])[0].max(); c3=.9959
der=rng.uniform(.80,1.25,N); fill=rng.uniform(.36,.48,N); br=rng.normal(1,.02,N); mu=rng.uniform(.010,.030,N); cab=rng.uniform(.90,.97,N); geo=rng.normal(1,.03,N); Rth=rng.uniform(16,38,N)
pc=lambda x:{f'p{q}':round(float(np.percentile(x,q)),1) for q in(5,10,50,95)}
def mc(Lst,l,ge,P=15.5):
    K=Km*np.sqrt((23.5/400)/((Lst+3.5)/Lst**2))*der*br*np.sqrt(fill/.45)*c3; f=e(mu,l)*ge*cab*2*np.pi/l*(3 if ge<1 else 1)/u*geo
    return K*np.sqrt(P)*f, K*np.sqrt((85/(2.1+Rth)-.2).clip(0))*np.sqrt(1.314/1.393)*f*.87     # .87: continuous re-rating from B3
for n,a in dict(P16=(20,.4e-3,1.),P16_no_latch=(24.75,.4e-3,1.),geared_latch=(11.35,.702e-3,.90),geared_no_latch=(16.8,.702e-3,.90)).items():
    p,c=mc(*a); o['MC_'+n]=dict(peak_N=pc(p),P60=float((p>=60).mean()),P34=float((p>=34).mean()),continuous_N=pc(c))
g=rng.uniform(.02,.05,N); cl=np.interp(g,[.02,.05],[54.67,37.63])-4; T=rng.uniform(.2,.35,N)*cl*5.35e-3; mh=rng.uniform(.006,.030,N); need=60*u/cab*l0/2/np.pi*np.clip(1-np.pi*d0*mh/l0,0,1)
o['latch_v2']=dict(torque_mNm=pc(T*1e3),P_hold60=float((T>need).mean()),min_margin=float((T/need.clip(1e-9)).min()))
print(json.dumps(o,indent=1)); json.dump(o,open('results/r2_final.json','w'),indent=1)
