"""2D non-linear magnetostatic FEM (A-formulation, P1 triangles, Newton) for inner-rotor SPM motors.

Structured polar mesh whose angular lines are warped to follow parallel-sided teeth. The rotor lies on the
uniform part of the grid, so rotation = shifting material/magnetisation by whole cells (no remeshing noise).
Units SI. See docs/VALIDATION.md for the checks this has to pass.
"""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
MU0=4e-7*np.pi

def bh_nu(B2, mat):
    """nu(B^2), dnu/d(B^2). mat=(mu_r_initial, Bsat): B = mu0 H + Js*(2/pi)*atan(pi(mur-1)mu0 H/(2Js)), tabulated."""
    H,B,nu=_table(mat); b=np.sqrt(B2)
    n=np.interp(b,B,nu); bb=np.minimum(b+1e-4,B[-1]); aa=np.maximum(b-1e-4,0)
    d=(np.interp(bb,B,nu)-np.interp(aa,B,nu))/np.maximum(bb**2-aa**2,1e-12)
    return n,np.maximum(d,0)
_T={}
def _table(mat):
    if mat not in _T:
        mur,Js=mat; H=np.r_[0,np.logspace(-1,7,4000)]
        B=MU0*H+Js*2/np.pi*np.arctan(np.pi*(mur-1)*MU0*H/(2*Js)); nu=np.r_[H[1]/B[1],H[1:]/B[1:]]
        _T[mat]=(H,B,nu)
    return _T[mat]
SIFE=(6000.,1.98); COFE=(8000.,2.30); BEARING=(300.,1.75)   # (initial mu_r, saturation polarisation T)

from pypardiso import PyPardisoSolver
_ps=PyPardisoSolver(mtype=11)
def _lin(K,b):
    K=K.tocsr(); x=_ps.solve(K,b); _ps.free_memory(everything=False); return x

class Motor:
    D=dict(Q=12,p=5,Rso=7.7e-3,g=0.2e-3,Rro=4.75e-3,hm=1.0e-3,hy_r=0.75e-3,wt=1.3e-3,hy_s=0.7e-3,hs1=0.35e-3,
           bso=0.6e-3,L=20e-3,Br=1.20,mur=1.05,alpha=0.95,mag='parallel',fill=0.45,T=100.,stator=SIFE,rotor=BEARING,
           slotless=False,Roeff=10e-3)
    def __init__(s,**k):
        P=dict(s.D);P.update(k);s.P=P
        for a,b in P.items(): setattr(s,a,b)
        Q,p=s.Q,s.p; base=np.lcm(Q*2,2*p*2); s.nt=int(base*max(1,round(P.get('nt',420)/base)))
        s.Rsi=s.Rro+s.g; s.k=s.nt//Q; s._mesh(); s._wind()
    def _mesh(s):
        Rm=s.Rro-s.hm; Ry=Rm-s.hy_r; Rsy=s.Rso-s.hy_s; Rs1=s.Rsi+s.hs1
        def lay(a,b,n,**_): return np.linspace(a,b,n+1)[1:]
        r=np.r_[Ry*0.35,lay(Ry*0.35,Ry,4),lay(Ry,Rm,5),lay(Rm,s.Rro,7),lay(s.Rro,s.Rsi,4),lay(s.Rsi,Rs1,4),
                lay(Rs1,Rsy,14),lay(Rsy,s.Rso,5),lay(s.Rso,s.Roeff,5)]
        s.reg=np.r_[np.zeros(4),np.ones(5),np.full(7,2),np.full(4,3),np.full(4,4),np.full(14,5),np.full(5,6),np.full(5,7)].astype(int)
        nr,nt,k=len(r),s.nt,s.k; u=np.arange(nt)
        # slot pitch: tooth centre at local index 0; tooth edge index kt; shoe edge index ks
        th0=2*np.pi*u/nt; tau=2*np.pi/s.Q; loc=((u+k//2)%k)-k//2; cen=(u-loc)*2*np.pi/nt
        s.ks=int(round((tau-s.bso/s.Rsi)/2/tau*k)); s.kt=max(2,int(round(np.arcsin(min(.99,s.wt/2/(.5*(Rs1+Rsy))))/tau*k)))
        s.kt=min(s.kt,s.ks-1); TH=np.tile(th0,(nr,1))
        if not s.slotless:
            for i,ri in enumerate(r):
                if ri>Rs1-1e-9 and ri<=Rsy+1e-9:
                    ht=np.arcsin(min(.99,s.wt/2/ri)); a=np.abs(loc)
                    m=np.where(a<=s.kt,a/s.kt*ht,ht+(a-s.kt)/(k/2-s.kt)*(tau/2-ht)); TH[i]=cen+np.sign(loc)*m
        s.X=(r[:,None]*np.cos(TH)).ravel(); s.Y=(r[:,None]*np.sin(TH)).ravel()
        I,J=np.meshgrid(np.arange(nr-1),np.arange(nt),indexing='ij'); I=I.ravel();J=J.ravel();J1=(J+1)%nt
        a,b,c,d=I*nt+J,(I+1)*nt+J,(I+1)*nt+J1,I*nt+J1
        alt=((I+J)%2==0)[:,None]
        t1=np.where(alt,np.c_[a,b,c],np.c_[a,b,d]); t2=np.where(alt,np.c_[a,c,d],np.c_[b,c,d])
        s.tri=np.r_[t1,t2]; s.lay=np.r_[I,I]; s.jt=np.r_[J,J]; s.er=s.reg[s.lay]
        x,y=s.X[s.tri],s.Y[s.tri]
        s.b=np.c_[y[:,1]-y[:,2],y[:,2]-y[:,0],y[:,0]-y[:,1]]; s.c=np.c_[x[:,2]-x[:,1],x[:,0]-x[:,2],x[:,1]-x[:,0]]
        s.A=.5*(s.b[:,0]*s.c[:,1]-s.b[:,1]*s.c[:,0]); assert (s.A>0).all(),'inverted element'
        s.xc,s.yc=x.mean(1),y.mean(1); s.N=nr*nt; s.free=np.arange(s.N-nt)
        locc=((s.jt+k//2)%k)-k//2+.5; s.tooth=((s.jt+k//2)//k)%s.Q; s.side=np.where(locc>0,1,-1)
        s.iron_s=(s.er==6)
        if not s.slotless: s.iron_s|=((s.er==5)&(np.abs(locc)<s.kt))|((s.er==4)&(np.abs(locc)<s.ks))
        s.slot=(s.er==5)&~s.iron_s if not s.slotless else (s.er==5)|(s.er==4)
        s.Aside=s.A[s.slot].sum()/(2*s.Q)
        i=np.repeat(s.tri,3,axis=1).ravel(); j=np.tile(s.tri,3).ravel(); s.ij=(i,j)
        s.G=(s.b[:,:,None]*s.b[:,None,:]+s.c[:,:,None]*s.c[:,None,:])/(4*s.A)[:,None,None]
    def _wind(s):
        """concentrated tooth coils: phase by star of slots. tooth k -> (phase, sign)"""
        best=None
        for off in range(0,60,3):                      # choose sector origin giving max distribution factor + balance
            e=np.degrees(s.p*2*np.pi*np.arange(s.Q)/s.Q)%360; z=(((e+off+.5)%360)//60).astype(int)
            ph=np.array([0,2,1,0,2,1])[z]; sg=np.array([1,-1,1,-1,1,-1])[z]
            w=sg*np.exp(1j*(np.radians(e)-ph*2*np.pi/3)); k=[abs(w[ph==q].sum())*3/s.Q for q in range(3)]
            if best is None or min(k)>best[0]+1e-6: best=(min(k),ph,sg)
        s.kw,s.ph,s.sg=best
    def solve(s,shift=0,NI=(0,0,0),A0=None,tol=1e-6,Bronly=1.,maxit=40):
        """shift: rotor rotation in cells; NI: ampere-turns per coil of phases a,b,c."""
        nu=np.full(len(s.A),1/MU0); nl={}
        nl[s.stator]=np.where(s.iron_s)[0]; r=np.where(s.er==1)[0]
        nl[s.rotor]=np.r_[nl.get(s.rotor,np.array([],int)),r]
        rhs=np.zeros(s.N); m=np.where(s.er==2)[0]; pp=s.nt/(2*s.p); jr=(s.jt[m]-shift+.5)%s.nt
        pole=np.floor(jr/pp); inp=np.abs((jr%pp)/pp-.5)<s.alpha/2; nu[m]=1/(MU0*s.mur)
        sgn=np.where(pole%2==0,1,-1)*inp; thc=np.arctan2(s.yc[m],s.xc[m])
        ax=(pole+.5)*pp*2*np.pi/s.nt+shift*2*np.pi/s.nt
        an=thc if s.mag=='radial' else ax
        if s.mag=='halbach': an=ax*0+thc-(s.p)*(thc-ax); 
        M=s.Br*Bronly/(MU0*s.mur)*sgn; Mx,My=M*np.cos(an),M*np.sin(an)
        np.add.at(rhs,s.tri[m],.5*(Mx[:,None]*s.c[m]-My[:,None]*s.b[m]))
        e=np.where(s.slot)[0]; J=np.array(NI)[s.ph[s.tooth[e]]]*s.sg[s.tooth[e]]*s.side[e]/s.Aside
        np.add.at(rhs,s.tri[e],(J*s.A[e]/3)[:,None].repeat(3,1))
        A=np.zeros(s.N) if A0 is None else A0.copy(); f=s.free; n0=None; relax=1.
        for it in range(maxit):
            At=A[s.tri]; Bx=(At*s.c).sum(1)/(2*s.A); By=-(At*s.b).sum(1)/(2*s.A); B2=Bx**2+By**2
            dn=np.zeros(len(nu))
            for mat,ix in nl.items(): nu[ix],dn[ix]=bh_nu(B2[ix],mat)
            KA=np.einsum('eij,ej->ei',s.G,At); R=rhs.copy(); np.add.at(R,s.tri,-nu[:,None]*KA)
            res=np.linalg.norm(R[f])/np.linalg.norm(rhs[f]) if rhs[f].any() else 0
            if res<tol: break
            # d(B2)/dA_j = 2/A * KA_j ; J = nu G + KA_i * dn * 2 KA_j / A
            Ke=nu[:,None,None]*s.G+(2*dn/s.A)[:,None,None]*KA[:,:,None]*KA[:,None,:]
            K=sp.csr_matrix((Ke.ravel(),s.ij),shape=(s.N,)*2)[f][:,f].tocsc()
            d=_lin(K,R[f])
            if n0 is not None and res>n0*1.0: relax=max(relax*.5,.1)
            else: relax=min(1,relax*1.5)
            A[f]+=relax*d; n0=res
        s.it,s.res=it,res; s.Bx,s.By,s.Az=Bx,By,A
        if res>1e-3: raise RuntimeError(f'no convergence {res}')
        return A
    def torque(s):
        g=s.er==3; r=np.hypot(s.xc,s.yc)[g]; c,sn=s.xc[g]/r,s.yc[g]/r
        Br=s.Bx[g]*c+s.By[g]*sn; Bt=-s.Bx[g]*sn+s.By[g]*c
        return s.L/(MU0*s.g)*np.sum(r*Br*Bt*s.A[g])
    def flux(s):
        """flux linkage per series turn of each phase [Wb-turn/turn]"""
        o=np.zeros(3);e=np.where(s.slot)[0];Am=s.Az[s.tri[e]].mean(1)*s.A[e]*s.side[e]*s.sg[s.tooth[e]]
        np.add.at(o,s.ph[s.tooth[e]],Am); return o*s.L/s.Aside
    def offset(s):
        """electrical angle of the d axis at shift=0"""
        s.solve(0); f=s.flux(); s.psi=np.abs(np.dot(f,np.exp(1j*np.array([0,2,4])*np.pi/3))*2/3)
        z=np.dot(f,np.exp(1j*np.array([0,2,4])*np.pi/3)); s.th_d=np.angle(z); 
        s.solve(1); z2=np.dot(s.flux(),np.exp(1j*np.array([0,2,4])*np.pi/3)); s.dirn=np.sign(np.angle(z2/z)); return s.th_d
    def currents(s,NIpk,shift,adv=0.):
        th=s.th_d+s.dirn*(s.p*2*np.pi*shift/s.nt+np.pi/2+adv); return NIpk*np.cos(th-np.array([0,2,4])*np.pi/3)
    def loss(s,NIpk):
        rho=1.724e-8*(1+.00393*(s.T-20)); w=s.Aside/max(1e-9,(s.Rso-s.hy_s-s.Rsi-s.hs1))
        s.lend=np.pi/2*(s.wt+w); s.Pcu=s.Q*rho*(NIpk/np.sqrt(2))**2*2*(s.L+s.lend)/(s.fill*s.Aside); return s.Pcu
    def T_at(s,NIpk,shifts=(0,)):
        T=[];A=None
        for q in shifts: A=s.solve(q,s.currents(NIpk,q),A0=None); T.append(s.torque())
        return np.array(T)
    def NI_for_J(s,Jrms): return Jrms*np.sqrt(2)*s.fill*s.Aside
