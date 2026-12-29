"""Closed-loop finger simulation: MuJoCo rigid-body finger + per-actuator electrical (dq), screw friction, latch and thermal models.
Control runs on the motor side only (encoder + screw load cell): 20 kHz FOC current loop -> 2 kHz force/position loop."""
import json,sys,numpy as np,mujoco; from mech import *
import os
TAG='g16_' if os.environ.get('DESIGN')=='g16' else ''
GEAR=dict(file='results/g16_design_torque.json',ratio=102/33,lead=.702e-3,eta=float(os.environ.get('GEAR_ETA','.90'))) if TAG else None      # None = P16
def params():
    d=json.load(open(GEAR['file'] if GEAR else 'results/design_torque.json')); N=12; c=d['curve']
    return dict(psi=d['psi_mWb']*1e-3,R20=d['Rph20'],J=d['J_rotor_kgm2'],p=5,L=None,I=np.r_[0,[x['I_pk_A'] for x in c]],T=np.r_[0,[x['T_mNm'] for x in c]]*1e-3)
XML='''<mujoco><compiler angle="radian"/><option timestep="5e-5" gravity="0 0 -9.81" integrator="implicitfast"/>
<default><geom friction="0.8" solref="0.003 1" condim="3"/></default><worldbody>
<body name="palm"><body name="pp"><joint name="mcp" axis="0 1 0" range="-0.1 1.65" damping="1e-3"/><geom type="capsule" fromto="0 0 0 .045 0 0" size=".0085" mass=".055"/>
<body name="mp" pos=".045 0 0"><joint name="pip" axis="0 1 0" range="0 1.8" damping="5e-4"/><geom type="capsule" fromto="0 0 0 .026 0 0" size=".0075" mass=".012"/>
<body name="dp" pos=".026 0 0"><joint name="dip" axis="0 1 0" range="0 1" damping="5e-4"/><geom type="capsule" fromto="0 0 0 .018 0 0" size=".0065" mass=".008"/>
<site name="tip" pos=".018 0 -.0065"/></body></body></body></body>%s</worldbody>
<equality><joint joint1="dip" joint2="pip" polycoef="0 .5 0 0 0" solref="0.0003 1" solimp="0.9995 0.9999 0.0001"/></equality></mujoco>'''
class Act:
    """motor+screw+latch; screw position x tied to the joint by a stiff series element (load cell + linkage)"""
    def __init__(s,j,P,k=1.0e6,mu=None,Rth=(2.1,24.),Cth=(3.2,28.),Vbus=24.,Ta=25.,latch=True,seed=0,Tlat=None,route=None):
        s.Tlat,s.route,s.slip,s.tlat=Tlat,route,0.,None
        s.j,s.P,s.k,s.lat_en,s.Vb,s.Ta=j,P,k,latch,Vbus,Ta; s.mu=S['mu'] if mu is None else mu; s.ls=GEAR['lead'] if GEAR else S['lead']; s.r=s.ls/(2*np.pi)/(GEAR['ratio'] if GEAR else 1); s.gl=1/GEAR['eta']-1 if GEAR else 0.; s.drag=.6e-3 if GEAR else .4e-3
        tt=s.ls/np.pi/S['ds']; rr=s.mu/np.sin(S['beta']); s.ef=1/(1+rr/tt+s.gl) if GEAR else eta(mu)
        s.Rth,s.Cth=Rth,Cth; s.w=0.; s.Tw=s.Th=Ta; s.iq=0.; s.E=0.; s.latched=False; s.int=0.; s.rng=np.random.default_rng(seed); s.x=0.; s.Pin=0.
    def xj(s,q): return ARM[s.j]*(np.sin(q-ARM0[s.j])+np.sin(ARM0[s.j]))
    def init(s,q): s.x=s.xj(q)
    def step(s,q,qd,iref,dt,cap=11.):
        F=s.k*(s.x-s.xj(q))+300.*(s.w*s.r-arm(s.j,q)*qd)                                 # force pushed into the joint
        T=np.interp(abs(s.iq),s.P['I'],s.P['T'])*np.sign(s.iq)
        we=s.w*s.P['p']; Rh=s.P['R20']*(1+.00393*(s.Tw-20)); iref=np.clip(iref,-cap,cap)
        vmax=s.Vb/np.sqrt(3)*.95; emf=we*s.P['psi']; iref=np.clip(iref,(-vmax-emf)/Rh,(vmax-emf)/Rh)
        s.iq+=(iref-s.iq)*min(1,dt*2*np.pi*1500)                                          # current loop, 1.5 kHz bandwidth
        Tl=F*s.r; rho=s.mu/np.sin(S['beta']); t=s.ls/np.pi/S['ds']; Tf=abs(Tl)*(rho/t+s.gl)+s.drag   # load friction + 0.4 mNm drag
        if s.latched and s.Tlat is None: s.w=0.
        else:
            if s.latched:                                         # finite friction clamp: 2 ms coil/armature delay, then 1 ms rise
                s.tlat=(0. if s.tlat is None else s.tlat+dt); Tf+=s.Tlat*np.clip((s.tlat-2e-3)/1e-3,0,1); s.slip+=abs(s.w)*dt
            Tn=T-Tl; dw=dt/s.P['J']
            wn=s.w+Tn*dw; s.w=np.sign(wn)*max(0,abs(wn)-Tf*dw)
        s.x+=s.w*s.r*dt; Pc=1.5*Rh*s.iq**2; s.Pin=Pc+T*s.w; s.E+=max(s.Pin,0)*dt
        q1=(s.Tw-s.Th)/s.Rth[0]; s.Tw+=dt*(Pc-q1)/s.Cth[0]; s.Th+=dt*(q1-(s.Th-s.Ta)/s.Rth[1])/s.Cth[1]
        return F
def scene(gap=None):
    """rigid fixed bar that the pad meets in a pinch pose"""
    if gap is None: return XML%''
    J,phi=None,None; a=np.cumsum([POSES['pinch'][0],POSES['pinch'][1],.5*POSES['pinch'][1]]); c=np.array([(Lp*np.cos(a)).sum(),-(Lp*np.sin(a)).sum()])
    n=np.array([-np.sin(a[2]),-np.cos(a[2])]); c=c+n*(.0065+.004+gap)-0*c      # pad radius + bar radius
    return XML%f'<body pos="{c[0]} 0 {c[1]}"><geom name="bar" type="box" euler="0 {a[2]} 0" size=".0015 .010 .004"/></body>'
class Finger:
    def __init__(s,xml,**k):
        s.m=mujoco.MjModel.from_xml_string(xml); s.d=mujoco.MjData(s.m); P=params(); s.a=[Act('mcp',P,**{**k,'k':1e6}),Act('pip',P,**k)]; s.dt=s.m.opt.timestep; s.t=0.
    def init(s,q): s.d.qpos[:]=[q[0],q[1],.5*q[1]]; mujoco.mj_forward(s.m,s.d); [a.init(v) for a,v in zip(s.a,q)]; s.F=np.zeros(2)
    def step(s,iref):
        for k,a in enumerate(s.a): s.F[k]=a.step(s.d.qpos[k],s.d.qvel[k],iref[k],s.dt); s.d.qfrc_applied[k]=s.F[k]*arm(a.j,s.d.qpos[k])*(1. if k==0 or not a.route else a.route[1])
        if s.a[1].route: s.d.qfrc_applied[0]+=s.F[1]*s.a[1].route[0]                  # cable over an idler on the MCP axis
        mujoco.mj_step(s.m,s.d); s.t+=s.dt
    def tip(s):
        """net contact force on the pad: (normal, tangential) in the distal-link frame. (v1 summed magnitudes: overstated by ~40%)"""
        f=np.zeros(6); tot=np.zeros(3)
        for c in range(s.d.ncon): mujoco.mj_contactForce(s.m,s.d,c,f); tot+=s.d.contact[c].frame.reshape(3,3).T@f[:3]
        R=s.d.body('dp').xmat.reshape(3,3).T@tot; return abs(R[2]),R[0]
    def tip_static(s):
        """independent estimate: solve the 2x2 torque balance J^T F = tau from screw forces only"""
        q=s.d.qpos; J,phi=jac(q[0],q[1]); F=np.linalg.solve(J.T,s.F*np.array([arm('mcp',q[0]),arm('pip',q[1])])); return F@np.array([-np.sin(phi),np.cos(phi)])
KT=lambda P:np.interp(4,P['I'],P['T'])/4
def pos_ctl(a,xr,vr,ar=0,kw=2*np.pi*35):
    x=a.x; w=a.w; wr=vr/a.r+kw*(xr-x)/a.r; J=a.P['J']; return (J*(2*kw*(wr-w))+J*ar/a.r+np.sign(vr)*a.drag)/KT(a.P)
def exp_speed():
    f=Finger(scene()); f.init((0,0)); q1=(np.radians(85),np.radians(95)); log=[]; T=.20
    for i in range(int(.35/f.dt)):
        s=min(1,f.t/T); q=s*s*s*(10-15*s+6*s*s); qd=30*s*s*(1-s)**2/T if s<1 else 0; qdd=60*s*(1-s)*(1-2*s)/T**2 if s<1 else 0
        ir=[pos_ctl(a,a.xj(q*Q),arm(a.j,q*Q)*qd*Q,arm(a.j,q*Q)*qdd*Q) for a,Q in zip(f.a,q1)]; f.step(ir)
        if i%20==0: log.append([f.t,*np.degrees(f.d.qpos[:2]),*[a.w*30/np.pi for a in f.a],*[a.iq for a in f.a]])
    return np.array(log)
def ff(F,f):                                   # desired screw forces for a tip force along the pad normal
    return screw_forces(F,f.d.qpos[0],f.d.qpos[1])[0]
def exp_force(Fd,hold,mode,Ta=25.,noise=1.,**k):
    """approach, ramp to Fd [N], hold; mode 'motor' = servo hold, 'latch' = clamp after settling then i=0"""
    f=Finger(scene(.002),Ta=Ta,**k); f.init(POSES['pinch']); log=[]; I=np.zeros(2); rng=np.random.default_rng(1); lt=None; rp=None; iav=np.zeros(2); xm=f.a[0].x; ip=0.; ir=np.zeros(2)
    n=int(hold/f.dt); P=f.a[0].P; c=np.interp
    for i in range(n):
        if i%10==0:
            r=ff(1.,f)/np.array([1,f.a[1].route[1] if f.a[1].route else 1])*(2. if f.t<.06 else 2+(Fd-2)*min(1,(f.t-.06)/.12)); e=r-(f.F+rng.normal(0,noise,2)); dt=10*f.dt; I=np.clip(I+e*dt*20*(f.t>.18),-150,150)
            et=eta(f.a[0].mu); Tm=np.maximum(r+.6*e+I,0)*f.a[0].r/(f.a[0].ef if GEAR else eta()); w=np.array([a.w for a in f.a]); wr=(r-rp)/dt/np.array([a.k*a.r for a in f.a]) if rp is not None else 0; rp=r; Tm=Tm-np.array([2*np.sqrt(1.6e6*a.P['J'])*a.r for a in f.a])*(w-wr)   # v3: damping about the ramp speed; v2 oscillated with a compliant cable
            ir=np.sign(Tm)*c(np.abs(Tm),P['T'],P['I'])
            # v2: hybrid control. v1 force-controlled both joints; posture was unstable and the finger slipped off at ~58 N
            a=f.a[0]; km=2*np.pi*25; ip=ip+(xm-a.x)*dt*km*.3; T0=(a.P['J']*2*km*(km*(xm+ip-a.x)/a.r-a.w))+f.F[0]*a.r/((a.ef if GEAR else eta()) if f.F[0]*(xm-a.x)>0 else 1)
            ir[0]=np.sign(T0)*c(abs(T0),P['T'],P['I'])
            if mode=='latch' and f.t>.40:
                if lt is None: lt=f.t; [setattr(a,'latched',True) for a in f.a]; [setattr(a,'E',a.E+.1) for a in f.a]   # 0.1 J pulse each
                ir=ihold*np.clip(1-(f.t-lt-4e-3)/2e-3,0,1) if f.a[0].Tlat else np.zeros(2)    # motors stay on until the clamp has closed
            else: iav+=(ir-iav)*.02; ihold=iav.copy()      # 25 ms average, so load-cell noise is not frozen in
        f.step(ir)
        if i%100==0: log.append([f.t,f.tip()[0],*f.F,*[a.iq for a in f.a],*[a.Tw for a in f.a],sum(a.Pin for a in f.a),sum(a.E for a in f.a),f.tip()[1],f.tip_static()])
    exp_force.last=f; return np.array(log)
if __name__=='__main__':
    w=sys.argv[1]
    if w=='speed':
        L=exp_speed(); i=np.argmax((L[:,1]>.95*85)&(L[:,2]>.95*95)); r=dict(close_95pct_s=float(L[i,0]),peak_rpm=np.abs(L[:,3:5]).max(0).tolist(),peak_A=np.abs(L[:,5:7]).max(0).tolist(),final_deg=L[-1,1:3].tolist())
    else:
        Fd,mode=float(sys.argv[2]),sys.argv[3]; L=exp_force(Fd,1.2,mode); q=L[:,0]>.9; i=np.argmax(L[:,1]>.9*Fd)
        r=dict(target_N=Fd,mode=mode,mean_N=float(L[q,1].mean()),std_N=float(L[q,1].std()),peak_N=float(L[:,1].max()),t90_s=float(L[i,0]),tangential_N=float(L[q,10].mean()),static_check_N=float(L[q,11].mean()),screw_N=L[q,2:4].mean(0).tolist(),hold_power_W=float(L[q,8].mean()),i_A=L[q,4:6].mean(0).tolist())
    n='_'.join(sys.argv[1:]); np.savetxt(f'results/{TAG}dyn_{n}.csv',L,delimiter=',',fmt='%.5g'); json.dump(r,open(f'results/{TAG}dyn_{n}.json','w'),indent=1); print(n,json.dumps(r))
