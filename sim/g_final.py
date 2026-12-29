"""G16 stress limits and Monte-Carlo from its own FEM (not scaled from P16). Same ranges and seed logic as r2_final.py."""
import json,numpy as np; from mech import *
D=json.load(open('results/g16_design_torque.json')); Km=D['curve'][4]['Km']*1e-3; rng=np.random.default_rng(2); N=60000; l,i=.702e-3,102/33; u=screw_forces(1.,*POSES['pinch'])[0].max(); d0=3e-3
P=round(15.5*(14.5+3.3)/23.5,1); e=lambda mu:1/(1+np.pi*d0*mu/l); o=dict(peak_loss_W=P,Km_mNm=Km*1e3,eta_screw=e(.021),P60_loss_W=(357*l/2/np.pi/e(.021)/i/.9/Km)**2)
der=rng.uniform(.80,1.25,N);fill=rng.uniform(.36,.48,N);br=rng.normal(1,.02,N);mu=rng.uniform(.010,.030,N);cab=rng.uniform(.90,.97,N);geo=rng.normal(1,.03,N);Rth=rng.uniform(16,38,N);eg=rng.uniform(.84,.94,N)
f=e(mu)*eg*cab*geo*2*np.pi/l*i/u; K=Km*der*br*np.sqrt(fill/.45)*.9959; pk=K*np.sqrt(P)*f; ct=K*np.sqrt((85/(2.1+Rth)-.2).clip(0))*np.sqrt(1.314/1.393)*f*.87
pc=lambda x:{f'p{q}':round(float(np.percentile(x,q)),1) for q in(5,10,50,95)}
o.update(peak_N=pc(pk),continuous_N=pc(ct),P60=float((pk>=60).mean()),P34=float((pk>=34).mean())); np.save('results/g16_mc_peak.npy',pk[:20000].astype('f4'))
Fr=o['peak_N']['p10']; S2=dict(S); n=7*int(10.0/1.053); Nn=2*Fr*u/n/np.sin(np.pi/4); rf=S['dr']/2/np.sin(np.pi/4); rs=S['ds']/2/np.sin(np.pi/4)
o['screw']=dict(rated_tip_N=Fr,contacts=n,p0_GPa_spherical_flank=hertz(Nn,1/rf+1/rs,1/rf)[0]/1e9,p0_GPa_flank_R3=hertz(Nn,1/rf+1/rs,1/3e-3)[0]/1e9,ellipse_um=[x*1e6 for x in hertz(Nn,1/rf+1/rs,1/3e-3)[1:]])
T=Fr*u*l/2/np.pi/e(.021)/i/.9; Ft=T/3.3e-3/3*1.4; al=np.radians(20); r1,r2=3.3e-3*np.sin(al),1.8e-3*np.sin(al); o['gear']=dict(sun_torque_mNm=T*1e3,bending_MPa=Ft/(3*.2*.30),contact_MPa=float(np.sqrt(Ft/np.cos(al)/3e-3*(1/r1+1/r2)*E1/np.pi)/1e6))
J=D['J_rotor_kgm2']; o['tip_mass_kg']=J*(2*np.pi*i/l)**2*(8.5/49)**2; print(json.dumps(o,indent=1)); json.dump(o,open('results/g_final.json','w'),indent=1)
