"""Optimise the G16 motor: 14.5 mm stack, rotor bore only has to clear the 3 mm screw. usage: g_opt.py Q p seconds seed"""
import sys,time,json,numpy as np; from emfem import *
DER=.873; Q,p,sec,seed=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]); rng=np.random.default_rng(seed); L=14.5e-3; BORE=1.65
le=.702e-3; TN=357*le/2/np.pi*(1+np.pi*3e-3*.021/le); T60=TN/3.0909/.90          # rotor torque for 60 N in pinch
lo=np.array([3.6,.8,.8,.4]);hi=np.array([5.6,2.0,2.2,1.1])
def mk(x,nt=240,**k): return Motor(**{**dict(Q=Q,p=p,nt=nt,Rro=x[0]*1e-3,hm=x[1]*1e-3,wt=x[2]*1e-3,hy_s=x[3]*1e-3,hy_r=min(x[0]-x[1]-BORE,1.6)*1e-3,g=.25e-3,bso=.5e-3,L=L),**k})
def f(x):
    if (x<lo).any() or (x>hi).any() or x[0]-x[1]-BORE<.5 or 7.7-x[3]-(x[0]+.6)<.6 or x[2]>2*np.pi*(x[0]+.6)/Q-.45: return 1e3
    try:
        m=mk(x); m.offset(); NI=T60/DER/(1.5*p*m.psi); t=m.T_at(NI)[0]*DER; NI*=T60/t; return m.loss(NI)
    except Exception: return 1e3
if __name__=='__main__':
    t0=time.time();X=[];Y=[];n=0
    while len(X)<9:
        x=np.round(lo+(hi-lo)*rng.random(4),3);y=f(x)
        if y<1e3:X.append(x);Y.append(y);n+=1
    X=np.array(X);Y=np.array(Y)
    while time.time()-t0<sec:
        i=rng.integers(len(X));a,b=X[rng.integers(len(X),size=2)];v=np.round(np.where(rng.random(4)<.9,X[i]+.6*(X[Y.argmin()]-X[i])+.6*(a-b),X[i]),3);y=f(v);n+=1
        if y<Y[i]:X[i],Y[i]=v,y
    print(json.dumps(dict(Q=Q,p=p,seed=seed,n=n,T60_mNm=T60*1e3,x=X[Y.argmin()].tolist(),P60_W=float(Y.min()))))
