"""Frozen motor design 'P16' and its full characterisation. usage: design.py [torque|ripple|cofe|iron]"""
import sys,json,numpy as np; from emfem import *
DER=json.load(open('results/v4_faulhaber.json'))['derate']
DES=dict(Q=12,p=5,Rso=7.7e-3,g=.25e-3,Rro=5.05e-3,hm=1.25e-3,hy_r=.65e-3,wt=1.1e-3,hy_s=.55e-3,bso=.5e-3,L=20e-3,Br=1.20,fill=.45,T=100.)
NT=12
import os
TAG=os.environ.get('DESIGN','')          # DESIGN=g16 selects the geared version
if TAG:
    _g=json.load(open(f'results/{TAG}_design.json')); _x=_g['x']; NT=_g['turns']; DES.update(Rro=_x[0]*1e-3,hm=_x[1]*1e-3,wt=_x[2]*1e-3,hy_s=_x[3]*1e-3,hy_r=(_x[0]-_x[1]-1.65)*1e-3,L=_g['stack_mm']*1e-3)
# turns per tooth coil, 4 coils in series per phase, star
def curve(**k):
    m=Motor(**{**DES,'nt':480,**k}); m.offset(); o=[]
    for J in (4,8,14,20,28,40,60):
        NI=m.NI_for_J(J*1e6); m.solve(0,m.currents(NI,0)); T=m.torque(); P=m.loss(NI)
        mg=m.er==2; pp=m.nt/(2*m.p); pole=np.floor((m.jt[mg]+.5)/pp); ax=(pole+.5)*np.pi/m.p; s=np.where(pole%2==0,1,-1)
        ok=np.abs(((m.jt[mg]+.5)%pp)/pp-.5)<m.alpha/2; Bm=((m.Bx[mg]*np.cos(ax)+m.By[mg]*np.sin(ax))*s)[ok]; w=m.A[mg][ok]
        i=np.argsort(Bm); c=np.cumsum(w[i])/w.sum(); B1=Bm[i][np.searchsorted(c,.01)]
        o.append(dict(J_A_mm2=J,I_pk_A=NI/NT,T_fem_mNm=T*1e3,T_mNm=T*1e3*DER,Pcu_W=P,Km=T*1e3*DER/P**.5,B_magnet_p1_T=B1))
    return m,o
if __name__=='__main__':
    w=sys.argv[1]
    if w in('torque','cofe'):
        m,o=curve(**({'stator':COFE} if w=='cofe' else {})); rho=1.724e-8
        N=NT; Rph=rho*4*N**2*2*(m.L+m.lend)/(m.fill*m.Aside); r=dict(curve=o,psi_mWb=m.psi*N*1e3*DER,Rph20=Rph,lend_mm=m.lend*1e3,Aside_mm2=m.Aside*1e6,copper_mm2=m.fill*m.Aside/N*1e6)
        V=m.A; r['mass_g']=dict(copper=2*m.Q*m.fill*m.Aside*(m.L+m.lend)*8960e3,stator_iron=V[m.iron_s].sum()*m.L*7650e3,magnet=V[m.er==2].sum()*m.L*7550e3,nut_yoke=V[m.er==1].sum()*m.L*7800e3)
        J=lambda a,b,q:q*np.pi/2*(b**4-a**4)*m.L; r['J_rotor_kgm2']=J(3.8e-3,5.05e-3,7550)+J(3.0e-3,3.8e-3,7800)+7*np.pi*.75e-3**2*10.2e-3*7800*(2.25e-3)**2+8e-9 if not TAG else 0
        if TAG:   # magnets + tube, sun, latch disc; nut, rollers and planets reflected through the gear
            j=lambda a,b,l,q=7800:q*np.pi/2*(b**4-a**4)*l; R=m.Rro; i=_g['gear']['ratio']; r['J_rotor_kgm2']=j(R-m.hm,R,m.L,7550)+j(1.65e-3,R-m.hm,m.L)+j(1.65e-3,2.45e-3,8e-3)+j(1.65e-3,3.3e-3,3e-3)+j(1.65e-3,7.2e-3,.9e-3)+(j(3e-3,3.8e-3,10.2e-3)+j(1.75e-3,5.9e-3,.6e-3)+7*np.pi*.75e-3**2*10e-3*7800*(2.25e-3)**2+3*np.pi*1.8e-3**2*3e-3*7800*(5.1e-3)**2)/i**2
    if w=='ripple':
        m=Motor(**DES,nt=480); m.offset(); q=range(0,8)   # one full cogging period (6 deg = 8 cells); first version stepped 4 cells and aliased to zero
        cog=[(m.solve(k),m.torque())[1]*1e3 for k in q]; NI=m.NI_for_J(28e6); T=m.T_at(NI,q)*1e3
        r=dict(cogging_pkpk_mNm=float(np.ptp(cog)),load_mean_fem=float(T.mean()),ripple_pkpk_pct=float(np.ptp(T)/T.mean()*100),T=T.tolist(),cog=cog)
    if w=='iron':
        m=Motor(**DES,nt=240); m.offset(); NI=m.NI_for_J(14e6); B=[]; n=24
        for k in range(0,48,2): m.solve(k,m.currents(NI,k)); B.append(np.c_[m.Bx[m.iron_s],m.By[m.iron_s]])
        B=np.array(B); ms=m.A[m.iron_s]*m.L*7650; r={}
        for rpm in (3000,9000,15000,30000):
            f=rpm/60*m.p; dB=(np.roll(B,-1,0)-B)*n*f; pk=np.ptp(B,axis=0)/2; d=.2e-3
            r[rpm]=dict(f_Hz=f,P_W=2*float(((.02*f*(pk**2).sum(1)+2e6*d*d/12/7650*(dB**2).sum(2).mean(0))*ms).sum()),note='0.2 mm NO20, x2 build factor')
    json.dump(r,open(f'results/{TAG+"_" if TAG else ""}design_{w}.json','w'),indent=1,default=float); print(w,json.dumps(r,default=float))
