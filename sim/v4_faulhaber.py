"""V4: can the same physics reproduce a real 16 mm motor? Faulhaber 1660S024BHT (2-pole, slotless, 60 mm long).
Datasheet: kM=6.98 mNm/A, R=0.49 ohm ph-ph -> Km=9.97 mNm/sqrt(W). Its internal dimensions are NOT published, so
plausible ranges are sampled and we ask whether the datasheet value lies inside the predicted band (weak test, by design)."""
import json,numpy as np; from types import SimpleNamespace as N; from v1_analytic import analytic
rng=np.random.default_rng(0);K=[]
for _ in range(4000):
    w=rng.uniform(1.0,1.6)*1e-3; g=rng.uniform(.25,.4)*1e-3; L=rng.uniform(38,46)*1e-3
    # solid magnet on thin shaft, parallel magnetised 2-pole: B in the gap/winding is A(1+(Rs/r)^2) (exact, mu_r=1, solid cylinder)
    Br=rng.uniform(1.25,1.40)
    # stator bore set by flux continuity in the yoke (first version sampled the bore freely -> 3.8 T yoke, predicted 17, WRONG)
    Rso=rng.uniform(7.5,7.8)*1e-3; By=rng.uniform(1.4,1.8); x=np.linspace(3.5e-3,7e-3,400); Rs=x[np.argmin(abs(Br*((x-w-g)/x)**2*x-By*(Rso-x)))]; Rm=Rs-w-g
    r=Rs-w/2; B1=Br/2*(Rm/Rs)**2*(1+(Rs/r)**2)*(1-(.75e-3/Rm)**2)
    kw=rng.uniform(.75,.90); fill=rng.uniform(.5,.65); Aw=np.pi*(Rs**2-(Rs-w)**2); rho=1.724e-8; le=rng.uniform(1.25,1.5)
    J=1e7; T=Aw*r*L*fill*.5*B1*(3/np.pi)*np.sqrt(2)*J*kw; P=rho*J*J*fill*Aw*L*le; K.append(T/np.sqrt(P)*1e3)
K=np.array(K)*(3/np.pi*np.sqrt(3)/np.sqrt(2))/np.sqrt(1.5)  # datasheet kM/R is block-commutated, line-line
o=dict(pred_p5=np.percentile(K,5),pred_median=np.median(K),pred_p95=np.percentile(K,95),datasheet=6.98/np.sqrt(.49)); o['derate']=o['datasheet']/o['pred_median']; o={k:round(float(v),3) for k,v in o.items()}
print(o); json.dump(o,open('results/v4_faulhaber.json','w'),indent=1)
