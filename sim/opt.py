"""Optimise motor section inside a 16 mm OD x 20 mm active envelope: minimise copper loss at the peak torque.
usage: opt.py Q p steel seconds seed"""
import sys,time,json,numpy as np; from emfem import *
Q,p,steel,sec,seed=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],float(sys.argv[4]),int(sys.argv[5]); rng=np.random.default_rng(seed)
DER=json.load(open('results/v4_faulhaber.json'))['derate']; TPK=32e-3; RNUT=3.15e-3      # nut groove outer radius
lo=np.array([4.6,.8,.8,.45]);hi=np.array([5.8,1.6,1.7,.9])   # narrowed after round 1
def make(x,nt=240,**k): return Motor(Q=Q,p=p,nt=nt,Rro=x[0]*1e-3,hm=x[1]*1e-3,wt=x[2]*1e-3,hy_s=x[3]*1e-3,hy_r=(x[0]-x[1])*1e-3-RNUT,g=.25e-3,bso=.5e-3,stator=COFE if steel=='CoFe' else SIFE,**k)
def loss_for(m,T):
    m.offset(); NI=m.NI_for_J(30e6); 
    for _ in range(4):
        t=m.T_at(NI)[0]*DER
        if abs(t/T-1)<.01: break
        NI*=(T/t)**1.15
    return m.loss(NI)*(T/t)**2,NI
def f(x):
    if (x<lo).any() or (x>hi).any() or x[0]-x[1]-3.15<.45 or 7.7-x[3]-(x[0]+.25+.35)<.5: return 1e3
    try:
        m=make(x)
        if m.kt*2>=m.k-3: return 1e3
        v=loss_for(m,TPK)[0]; return v if np.isfinite(v) else 1e3
    except Exception: return 1e3
if __name__=='__main__':
    t0=time.time(); X=[];Y=[]; n=0
    while len(X)<10:
        x=lo+(hi-lo)*rng.random(4); y=f(x)
        if y<1e3: X.append(x);Y.append(y);n+=1
    X=np.array(X);Y=np.array(Y)
    while time.time()-t0<sec:                                           # DE, current-to-best
        i=rng.integers(len(X)); a,b=X[rng.integers(len(X),size=2)]; v=X[i]+.6*(X[Y.argmin()]-X[i])+.6*(a-b)
        v=np.where(rng.random(4)<.9,v,X[i]); y=f(np.round(v,3)); n+=1
        if y<Y[i]: X[i],Y[i]=np.round(v,3),y
    b=X[Y.argmin()]; o=dict(Q=Q,p=p,steel=steel,evals=n,x=b.tolist(),Ppk_W=float(Y.min()),Km_mNm=float(TPK*1e3/np.sqrt(Y.min())),spread=float(np.ptp(Y)))
    print(json.dumps(o)); open('results/opt_log.jsonl','a').write(json.dumps(o)+'\n')
