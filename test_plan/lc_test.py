"""L16 first test. Run from the repo root.
  PYTHONPATH=sim python test_plan/lc_test.py plan                  expected readings, decision limits, error check
  PYTHONPATH=sim python test_plan/lc_test.py analyse data.json     decision from real readings (see lc_example.json)
Torque: DC through two of the three motor wires, lever on a scale. Slope of peak reading against current, so cogging and scale zero drop out."""
import os; os.environ.setdefault('L16VER','5k')        # the version to be bought; set L16VER=v1 for the first one
import sys,json,numpy as np; from lc_sim import M,KV,D,L,N,TAU,armR,q_pinch,screw
G=9.80665; KT=M[KV]['Kt']; ARM=.05; TH=np.arctan(L*1e3/np.pi/D); CA=np.cos(np.radians(15))
def mu_from(T,F): t=T/(F*D*.5e-3); lt=np.tan(TH); return (t-lt)/(1+t*lt)*CA                       # square-thread lifting formula solved for friction
def lift_T(mu,F): return F*L/2/np.pi/screw(D,L*1e3,15,mu)[2]
def tip(kf,mu,Idc,n=40000,skf=.06,smu=.015,cap=.250):                                         # remaining unknowns: gearbox .70-.88, linkage .85-.95, plus measuring error
    g=np.random.default_rng(5); k=kf+g.normal(0,skf,n)*kf; m=np.clip(mu+g.normal(0,smu,n),.02,.5); e=screw(D,L*1e3,15,m)[2]; T=np.minimum(KT*k*Idc*N*g.uniform(.70,.88,n),cap); F=T*2*np.pi/L*e*g.uniform(.85,.95,n)*armR(q_pinch())/TAU; return np.percentile(F,5),np.median(F)
def verdict(p): return 'GO' if p>=30 else 'DERATE' if p>=20 else 'STOP'
def fit(d):
    I=np.array(d['current_A']); t=(np.array(d['scale_g_cw'])+np.array(d['scale_g_ccw']))/2*1e-3*G*d['arm_mm']*1e-3; k=np.polyfit(I,t,1)[0]/KT
    s=d['screw']; W=np.array(s['mass_kg'])*G; T=np.array(s['scale_g'])*1e-3*G*s['arm_mm']*1e-3; mu=mu_from(np.polyfit(W,T,1)[0],1.); h=d['heat']; dT=(h['V_end']/h['I_end']/(h['V_start']/h['I_start'])-1)/.00393*(1+.00393*(h['room_C']-20)); P=h['V_end']*h['I_end']
    cap=min(d['gear']['scale_g_passed'])*1e-3*G*d['gear']['arm_mm']*1e-3
    return dict(gear_torque_passed_mNm=cap*1e3,torque_factor=float(k),kv_check=float(d['drill_rpm']/(d['drill_Vac_rms']*2**.5)),resistance_ohm=h['V_start']/h['I_start'],screw_friction=float(mu),winding_rise_C=float(dT),K_per_W=float(dT/P))
if __name__=='__main__':
    if sys.argv[1]=='analyse':
        r=fit(json.load(open(sys.argv[2]))); print(json.dumps(r,indent=1))
        for n,I in(('5 A controller',4.33),('6 A controller',5.2),('10 A controller',8.66)): p=tip(r['torque_factor'],r['screw_friction'],I,cap=r['gear_torque_passed_mNm']/1e3); print(f'{n}: {verdict(p[0])}, {p[0]:.0f} N in 95% of builds, median {p[1]:.0f} N')
        sys.exit()
    o=dict(scale_g={f'{I} A':{str(k):round(KT*k*I/ARM/G*1e3,1) for k in(1.,.8,.65,.5)} for I in(2,4,6)},screw_scale_g={f'{m} kg':{str(mu):round(lift_T(mu,m*G)/ARM/G*1e3) for mu in(.10,.15,.20,.30)} for m in(2,5,10)})
    o['drill_Vac_at_1000rpm']=1000/3000/2**.5; o['limits']={}
    for n,I in(('5A',4.33),('6A',5.2),('10A',8.66)):
        for mu in(.10,.15,.20):
            k=np.arange(.3,1.21,.01); p=np.array([tip(x,mu,I,8000)[0] for x in k]); o['limits'][f'{n} mu{mu}']={'GO_above':round(float(k[np.argmax(p>=30)]),2) if (p>=30).any() else None,'STOP_below':round(float(k[np.argmax(p>=20)]),2)}
    rng=np.random.default_rng(0); ek=[];em=[]
    for _ in range(3000):                          # 1 g scale, 0.5 mm arm, 2 % current, 2 mNm cogging residue, 5 % catch-the-peak loss
        I=np.array([2,4,6.]); a=ARM+rng.normal(0,.5e-3); tr=KT*.8*I*(1+rng.normal(0,.02,3)); rd=lambda:np.round((tr*rng.uniform(.95,1,3)+rng.normal(1e-3,.5e-3,3))/a/G*1e3); ek.append(np.polyfit(I,(rd()+rd())/2e3*G*ARM,1)[0]/KT-.8)
        W=np.array([2,5,10.])*G; T=lift_T(.15,W)*(1+rng.normal(0,.04,3))+rng.normal(1e-3,.3e-3); em.append(mu_from(np.polyfit(W,np.round(T/a/G*1e3)*1e-3*G*ARM,1)[0],1.)-.15)
    o['error']=dict(torque_bias=float(np.mean(ek)),torque_95=float(1.96*np.std(ek)),mu_bias=float(np.mean(em)),mu_95=float(1.96*np.std(em))); print(json.dumps(o,indent=1)); json.dump(o,open('test_plan/lc_plan.json','w'),indent=1)
