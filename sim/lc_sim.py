"""Low-cost actuator (L16): F1404-class drone motor + stock 22:1 16 mm planetary + T5x2 screw + brass nut, one per finger, joints linked.
usage: lc_sim.py close|grip|hold|mc|heat|speedworst"""
import os,sys,json,numpy as np,mujoco; from mech import *; from lc_select import M,screw,TAU,C; import dyn
R=12.5e-3; N=22; L=2e-3; D=4.5; JM=2.6e-7; A0=np.radians(40); KV='drone F1404 2900KV'; KNEE=20000*np.pi/30; ACC=4.5e4; IM=5.2; RP='results/lc_'; VER=os.environ.get('L16VER','v1')
# v1 = first version (F1404 motor, 12.5 mm crank, 6 A). 5k = 5,000 INR version (GEPRC motor 0.33 ohm, 15 mm crank, controller taken at its lowest listed 5 A). RP = result prefix
if VER=='5k': R=15e-3; KV='drone GEPRC 1404 3000KV'; JM=3e-7; IM=5*.866; RP='results/lc5k_'
armR=lambda q:R*np.cos(q-A0); xs=lambda q:R*(np.sin(q-A0)+np.sin(A0))
class Lin:
    """motor DC-equivalent (phase to phase) -> gear -> screw -> stiff link -> knuckle"""
    def __init__(s,mu=.15,eg=.80,el=.90,kf=.85,k=4e5,V=12.,T=25.,Imax=None):        # 5.2 A here = 6 A peak phase current with FOC (factor sqrt(3)/2)
        m=M[KV]; s.K=m['Kt']*kf; s.KE=m['Kt']; s.R=m['R']; s.V,s.T,s.Imax=V*.9,T,Imax or IM; s.r=L/2/np.pi/N; s.w=s.x=s.i=0.; s.k=k; s.drag=.25e-3       # drag: bearing, cogging, grease (assumed)
        t,rr,e=screw(D,L*1e3,15,mu); s.t,s.rr=t,rr; s.fw=1/(e*eg*el); s.bk=(t-rr)/(t*(1+t*rr))*eg*el if t>rr else (t-rr)/t                # torque multipliers: driving, back-driven
    def step(s,q,qd,iref,dt):
        F=s.k*(s.x-xs(q))+250.*(s.w*s.r-armR(q)*qd); Rh=s.R*(1+.00393*(s.T-20)); ir=np.clip(iref,-s.Imax,s.Imax); e=s.KE*s.w; ir=np.clip(ir,(-s.V-e)/Rh,(s.V-e)/Rh); s.i+=(ir-s.i)*min(1,dt*2*np.pi*1000)
        Tm=s.K*s.i; TL=F*s.r; hi=TL*s.fw if TL>0 else TL*s.bk; lo=TL*s.bk if TL>0 else TL*s.fw                                          # friction band [lo,hi]
        hi+=s.drag; lo-=s.drag; dw=dt/JM
        if s.w>0 or (s.w==0 and Tm>hi): s.w=max(0,s.w+(Tm-hi)*dw)
        elif s.w<0 or (s.w==0 and Tm<lo): s.w=min(0,s.w+(Tm-lo)*dw)
        s.x+=s.w*s.r*dt; s.P=s.i**2*Rh; return F
def scene(gap):
    x=dyn.scene(gap); return x.replace('<equality>',f'<equality><joint joint1="pip" joint2="mcp" polycoef="0 {C:.5f} 0 0 0" solref="0.0003 1" solimp="0.9995 0.9999 0.0001"/>')
def q_pinch(): return POSES['pinch'][0]
def run(xml,q0,ctl,T,**k):
    m=mujoco.MjModel.from_xml_string(xml); d=mujoco.MjData(m); a=Lin(**k); d.qpos[:]=[q0,C*q0,.5*C*q0]; a.x=xs(q0); mujoco.mj_forward(m,d); dt=m.opt.timestep; o=[]; f=np.zeros(6); st={}
    for n in range(int(T/dt)):
        t=n*dt; F=a.step(d.qpos[0],d.qvel[0],ctl(t,a,d.qpos[0],st),dt); d.qfrc_applied[0]=F*armR(d.qpos[0]); mujoco.mj_step(m,d)
        if n%20==0:
            tot=np.zeros(3)
            for c in range(d.ncon): mujoco.mj_contactForce(m,d,c,f); tot+=d.contact[c].frame.reshape(3,3).T@f[:3]
            v=d.body('dp').xmat.reshape(3,3).T@tot; o.append([t,np.degrees(d.qpos[0]),a.w*30/np.pi,a.i,a.P,F,abs(v[2]),v[0],np.degrees(d.qpos[1])])
    return np.array(o)
def spd(a,wr): return (JM*2*np.pi*25*(wr-a.w)+a.drag*np.sign(wr))/a.K
def closing(t,a,q,st):                                  # fastest profile under the 20,000 rpm limit, stop at 85 deg
    x=(xs(np.radians(85))-a.x)/a.r; w=np.sign(x)*min(KNEE,np.sqrt(2*ACC*abs(x)),40*abs(x)); wr=st.get('w',0.); wr+=np.clip(w-wr,-ACC*5e-5,ACC*5e-5); st['w']=wr; return spd(a,wr)
def griper(Fd,a_nom,hold=None,ton=.45):
    c=lambda q:TAU*Fd/armR(q)*L/2/np.pi/N*a_nom.fw/a_nom.K
    B=2*np.sqrt(a_nom.k*a_nom.r**2*JM)                                      # damping, so the rotor does not overshoot and jam the screw
    def f(t,a,q,st):
        if t<.10: return min(spd(a,1500*np.pi/30),1.0)
        if hold is not None and t>ton: return hold
        g=min(1,(t-.10)/.12); wr=(1/.12 if g<1 else 0)*TAU*Fd/armR(q)/a_nom.k/a_nom.r
        return (g*c(q)*a_nom.K+a.drag-B*(a.w-wr))/a_nom.K
    return f
def tauF(L_,q):                                          # hand formula: virtual work with the measured sideways force
    a=np.cumsum([q,C*q,.5*C*q]); J,phi=jac(q,C*q); n=np.array([-np.sin(phi),np.cos(phi)]); tt=np.array([np.cos(phi),np.sin(phi)]); v=np.array([1,C]); return v@(J.T@n),v@(J.T@tt)
if __name__=='__main__':
    w=sys.argv[1]; out={}
    if w in('close','speedworst'):
        k={} if w=='close' else dict(mu=.20,eg=.70,el=.85,kf=.65,V=11.); o=run(dyn.scene(None).replace('<equality>',f'<equality><joint joint1="pip" joint2="mcp" polycoef="0 {C:.5f} 0 0 0" solref="0.0003 1" solimp="0.9995 0.9999 0.0001"/>'),0.,closing,.9 if VER=='v1' else 1.1,**k)
        if w=='close': np.savetxt(RP+'closing.csv',o[::4],delimiter=',',fmt='%.4g')
        i=np.argmax(o[:,1]>.95*85); out=dict(close95_s=o[i,0],max_rpm=np.abs(o[:,2]).max(),max_A=np.abs(o[:,3]).max(),E_J=float(o[:,4].sum()*1e-3),end=o[-1,[1,8]].tolist())
    if w in('grip','hold'):
        for Fd in(10,20,30): 
            nom=Lin(); h=None
            if w=='hold': mm=Lin(mu=.10,eg=.95,el=.95); tl=TAU*Fd/armR(q_pinch())*mm.r; h=1.2*max(0,tl*mm.bk)/mm.K        # hold current sized for the slipperiest case
            k={} if w=='grip' else dict(mu=.10,eg=.95,el=.95)
            o=run(scene(.002),q_pinch(),griper(Fd,nom if w=='grip' else Lin(**k),h),1.6 if h else .7,**k); e=o[o[:,0]>o[-1,0]-.1].mean(0); un,ut=tauF(o,np.radians(e[1])); arm_=armR(np.radians(e[1])); hand=[(e[5]*arm_-s*e[7]*ut)/un for s in(1,-1)]; b=o[(o[:,0]>.40)&(o[:,0]<.45),6].mean()
            out[Fd]=dict(tip_N=e[6],side_N=e[7],hand_N=min(hand,key=lambda z:abs(z-e[6])),pure_normal_formula_N=e[5]*arm_/TAU,screw_N=e[5],i_A=e[3],P_W=e[4],peak_W=o[:,4].max(),t90=float(o[np.argmax(o[:,6]>.9*e[6]),0]),gearbox_mNm=TAU*Fd/arm_*L/2/np.pi*nom.fw*.80*1e3,before_hold_N=b,hold_A=h)
            np.savetxt(f'{RP}{w}_{Fd}.csv',o[::4],delimiter=',',fmt='%.4g')
    if w=='mc':
        n=100000; g=np.random.default_rng(3); kf,mu,eg,el=g.uniform(.65,1,n),g.uniform(.10,.20,n),g.uniform(.70,.88,n),g.uniform(.85,.95,n); e=screw(D,L*1e3,15,mu)[2]; ar=armR(q_pinch())
        for nm,I in(('6A driver',5.2),('8A driver',6.93),('9.2A',8.)) if VER=='v1' else (('5A driver',4.33),('6A driver',5.2),('10A driver',8.66)):
            Tg=M[KV]['Kt']*kf*I*N*eg; F=np.minimum(Tg,.353)*2*np.pi/L*e*el*ar/TAU; weak=np.minimum(Tg,.059)*2*np.pi/L*e*el*ar/TAU; out[nm]=dict(gearbox59_p50=np.median(weak),p5=np.percentile(F,5),p50=np.median(F),p95=np.percentile(F,95),P30=(F>=30).mean(),gear_limited=(Tg>.353).mean())
            if nm=='6A driver': np.save(RP+'mc.npy',F[:20000].astype('f4'))
    if w=='heat':                                         # grip 30 N every 3 s: close, press 0.3 s, hold 1.5 s, open. 40 C room
        n=100000; g=np.random.default_rng(4); E=json.load(open(RP+'close.json'))['E_J']; Hh=json.load(open(RP+'hold.json'))['30']['P_W']
        for nm,rnd in(('nominal',0),('spread',1)):
            u=lambda a,b:g.uniform(a,b,n) if rnd else np.array([(a+b)/2]); kf,mu,eg,el,Rth=u(.65,1),u(.10,.20),u(.70,.88),u(.85,.95),u(16,38); e=screw(D,L*1e3,15,mu)[2]
            I=TAU*30/armR(q_pinch())*L/2/np.pi/N/(e*eg*el)/(M[KV]['Kt']*kf); Ec=2*E*(.825/kf)**2
            def temp(c):
                T=np.full(len(I),60.)
                for _ in range(80): Rh=M[KV]['R']*(1+.00393*(T-20)); T=np.minimum(400,40+(Ec+I**2*Rh*.3+Hh*1.5+.4)/c*(Rth+2.5)+I**2*Rh*.3/1.2)       # 0.4 J spare for iron and gear loss
                return T
            T=temp(3.); need=[c for c in np.arange(1.5,20,.25) if np.percentile(temp(c),95)<100][0]; out[nm]=dict(I_A=np.median(I),T50=np.percentile(T,50),T95=np.percentile(T,95),P_under100=(T<100).mean(),fastest_repeat_s_for_95pct=need)
    print(w,json.dumps(out,default=float)); json.dump(out,open(f'{RP}{w}.json','w'),indent=1,default=float)
