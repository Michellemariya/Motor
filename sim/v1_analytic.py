"""V1: slotless no-load air-gap field vs exact scalar-potential solution (radially magnetised ring, mu_r=1)."""
import json,numpy as np
from emfem import *
IDEAL=(1e5,1e3)
def analytic(m,r,nh=60):
    Rr,Rm,Rs=m.Rro-m.hm,m.Rro,m.Rsi_y; out={}
    for n in range(1,nh,2):
        q=n*m.p; M=4/(n*np.pi)*np.sin(n*np.pi*m.alpha/2)*m.Br/MU0; c=M/(1-q*q)
        f=lambda R:[(R/Rm)**q,(R/Rm)**-q]; d=lambda R:[q/R*(R/Rm)**q,-q/R*(R/Rm)**-q]
        a=[f(Rr)+[0,0],[0,0]+f(Rs),f(Rm)+[-v for v in f(Rm)],[-v for v in d(Rm)]+d(Rm)]
        x=np.linalg.solve(a,[-c*Rr,0,-c*Rm,-(M-c)]); out[n]=-MU0*np.dot(x[2:],d(r))
    return out
if __name__=='__main__':
    m=Motor(slotless=True,mag='radial',mur=1.0,alpha=.8,stator=IDEAL,rotor=IDEAL,p=2,Q=6,g=.3e-3,hs1=.3e-3,nt=480)
    m.Rsi_y=m.Rso-m.hy_s; m.solve(0); r=np.hypot(m.xc,m.yc); th=np.arctan2(m.yc,m.xc); res=[]
    L=m.lay; l=np.unique(L[m.er==3])[1]; e=np.where(L==l)[0]; rm=r[e].mean(); Brf=m.Bx[e]*np.cos(th[e])+m.By[e]*np.sin(th[e])
    an=analytic(m,rm); o={}
    for n in (1,3,5):
        F=2*abs((Brf*np.exp(-1j*n*m.p*th[e])*m.A[e]).sum()/m.A[e].sum()); o[n]=dict(fem_T=F,analytic_T=abs(an[n]),err_pct=100*(F/abs(an[n])-1))
    print(json.dumps(o,indent=1)); json.dump(o,open('results/v1_analytic.json','w'),indent=1)
