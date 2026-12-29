"""B1: predict commercial slotted motors. Known inputs: OD, iron length, pole pairs. RULE FIXED BEFORE RUNNING: sample unknown
internals at random, keep the best quarter (a manufacturer optimises), prediction = median of those x 0.873. Slot count unpublished:
both 12 and 18 are run and both are reported. usage: r2_b1.py motor Q seconds"""
import sys,json,time,numpy as np; from emfem import *
MOT=dict(ilm=dict(OD=25e-3,L=4e-3,p=7,bore=5.8e-3,g=(.2,.35),Km=13.9,T=33e-3,fill=(.35,.50),hy=.45),        # TQ ILM25x04, kM at 20 C
         tbm=dict(OD=50e-3,L=8e-3,p=7,bore=None,g=(.35,.6),Km=61.,T=.27,fill=(.35,.50),hy=.9))              # Kollmorgen TBM2G-05008
n,Q,sec=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]); d=MOT[n]; rng=np.random.default_rng(5); K=[];X=[];t0=time.time(); Ro=d['OD']/2
while time.time()-t0<sec:
    Rsi=Ro*rng.uniform(.52,.78); g=rng.uniform(*d['g'])*1e-3; hm=Ro*rng.uniform(.06,.16); wt=2*np.pi*Rsi/Q*rng.uniform(.35,.65); hys=Ro*rng.uniform(.045,.12); hyr=Ro*rng.uniform(.05,.12); hs1=Ro*rng.uniform(.03,.05)
    if d['bore'] and Rsi-g-hm-hyr<d['bore']: continue
    if Ro-hys-Rsi-hs1<.08*Ro: continue
    try:
        m=Motor(Q=Q,p=d['p'],nt=252 if Q!=12 else 336,Rso=Ro,Roeff=Ro*1.3,g=g,Rro=Rsi-g,hm=hm,hy_r=hyr,wt=wt,hy_s=hys,hs1=hs1,bso=2*np.pi*Rsi/Q*.2,L=d['L'],Br=rng.uniform(1.25,1.38),alpha=rng.uniform(.8,1),fill=rng.uniform(*d['fill']),T=20.)
        m.offset(); NI=d['T']/(1.5*m.p*m.psi); T=m.T_at(NI)[0]; K.append(T/np.sqrt(m.loss(NI))*1e3); X.append((Rsi/Ro,hm/Ro))
    except Exception: pass
K=np.array(K); b=np.sort(K)[-max(1,len(K)//4):]; pr=np.median(b)*.873
r=dict(motor=n,Q=Q,samples=len(K),all_p5_p95=np.percentile(K,[5,95]).tolist(),best=float(K.max()),prediction=float(pr),datasheet=d['Km'],error_pct=float(100*(pr/d['Km']-1))); print(json.dumps(r)); json.dump(r,open(f'results/r2_b1_{n}_{Q}.json','w'),indent=1)
