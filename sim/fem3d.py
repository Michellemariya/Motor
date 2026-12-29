"""C1: 3D end effects at no load. Magnetic scalar potential (H=-grad phi, exact here: no currents) on wedge elements extruded
from the 2D mesh, non-linear iron. phi- and A-formulations bound the answer from opposite sides, so comparing the 1-layer phi
solution with the 2D A solution also checks the method. usage: fem3d.py [2d|3d] nt"""
import sys,json,time,numpy as np,scipy.sparse as sp,scipy.sparse.linalg as sl,pyamg
from emfem import *; from emfem import _table
from design import DES
def mu_of(B_H,mat):                     # chord permeability from |H|
    H,B,nu=_table(mat); return np.interp(np.log10(np.maximum(B_H,.1)),np.log10(H[1:]),B[1:]/H[1:])
def solve(m,z,kind):
    """z: node planes (z=0 is the mid-plane symmetry, natural BC). kind(k)-> dict of which regions exist in layer k"""
    nz=len(z); N2=m.N; X,Y=m.X,m.Y; tri=m.tri; ne=len(tri); A2=m.A; b,c=m.b/(2*A2[:,None]),m.c/(2*A2[:,None])      # 2D gradients
    mg=m.er==2; pp=m.nt/(2*m.p); pole=np.floor((m.jt+.5)/pp); ax=(pole+.5)*np.pi/m.p; s=np.where(pole%2==0,1,-1)*(np.abs(((m.jt+.5)%pp)/pp-.5)<m.alpha/2)
    n=N2*nz; bnd=np.zeros(n,bool); bnd[-N2:]=len(z)>2
    if len(z)==2: bnd[:]=False
    bnd[0]=True; phi=np.zeros(n); K2=np.einsum('ei,ej->eij',b,b)+np.einsum('ei,ej->eij',c,c); M2=(np.ones((3,3))+np.eye(3))/12
    mu=np.full((nz-1,ne),MU0); irs=[];mgl=[]
    for k in range(nz-1):
        q=kind(k); mu[k][mg&q['mag']]=MU0*m.mur; irs.append((m.iron_s&q['stack'],(m.er==1)&q['nut'])); mgl.append(mg&q['mag'])
        mu[k][irs[k][0]]=2000*MU0; mu[k][irs[k][1]]=300*MU0
    conn=[np.c_[tri+k*N2,tri+(k+1)*N2] for k in range(nz-1)]; I=np.concatenate([np.repeat(q,6,1).ravel() for q in conn]); J=np.concatenate([np.tile(q,6).ravel() for q in conn])
    rhs=np.zeros(n)
    for k in range(nz-1):
        h=z[k+1]-z[k]; e=mgl[k]; M=m.Br*s[e]; g=(b[e]*(M*np.cos(ax[e]))[:,None]+c[e]*(M*np.sin(ax[e]))[:,None])*(A2[e]*h/2)[:,None]
        np.add.at(rhs,tri[e]+k*N2,g); np.add.at(rhs,tri[e]+(k+1)*N2,g)
    free=np.where(~bnd)[0]; last=None
    for it in range(14):
        V=[]
        for k in range(nz-1):
            h=z[k+1]-z[k]; a=(mu[k]*A2)[:,None,None]; P,Q=a*K2*h/6,a*M2/h
            Ke=np.zeros((ne,6,6)); Ke[:,:3,:3]=Ke[:,3:,3:]=2*P+Q; Ke[:,:3,3:]=Ke[:,3:,:3]=P-Q; V.append(Ke.ravel())
        K=sp.csr_matrix((np.concatenate(V),(I,J)),shape=(n,n))[free][:,free]
        ml=pyamg.smoothed_aggregation_solver(K,strength=('symmetric',{'theta':.02}),max_coarse=500); x,info=sl.cg(K,rhs[free],x0=phi[free],rtol=1e-6,maxiter=400,M=ml.aspreconditioner()); phi[free]=x
        ch=0
        for k in range(nz-1):
            h=z[k+1]-z[k]; p0=phi[tri+k*N2];p1=phi[tri+(k+1)*N2]; pm=(p0+p1)/2; Hx=-(pm*b).sum(1);Hy=-(pm*c).sum(1);Hz=-((p1-p0).mean(1))/h; H=np.sqrt(Hx**2+Hy**2+Hz**2)
            for ix,mat in zip(irs[k],(m.stator,m.rotor)):
                if ix.any():
                    new=mu_of(H[ix],mat); mu[k][ix]=mu[k][ix]**.4*new**.6
        # flux through the tooth bodies per layer: average B along each tooth axis times tooth area / tooth length
        F=[]; tb=(m.er==5)&m.iron_s
        for k in range(nz-1):
            h=z[k+1]-z[k]; pm=(phi[tri+k*N2]+phi[tri+(k+1)*N2])/2; Bx=-(pm*b).sum(1)*mu[k];By=-(pm*c).sum(1)*mu[k]; ang=m.tooth*2*np.pi/m.Q
            if not irs[k][0].any(): F.append(np.zeros(m.Q)); continue
            Ba=(Bx*np.cos(ang)+By*np.sin(ang))*A2; r=np.hypot(m.xc,m.yc); Lr=(m.Rso-m.hy_s)-(m.Rsi+m.hs1); F.append(np.bincount(m.tooth[tb],Ba[tb],m.Q)/Lr*h)
        F=np.array(F); f=np.zeros(3); np.add.at(f,m.ph,F.sum(0)*m.sg); psi=abs(np.dot(f,np.exp(1j*np.array([0,2,4])*np.pi/3))*2/3)
        print(it,'cg',info,'psi',psi,flush=True)
        if last and abs(psi/last-1)<2e-4: break
        last=psi
    return psi,F
if __name__=='__main__':
    nt=int(sys.argv[2]); m=Motor(**DES,nt=nt); m.offset(); m.solve(0); half=m.L/2; pA=m.psi; t=time.time()
    # A-formulation tooth-body flux with the same definition
    tb=(m.er==5)&m.iron_s; ang=m.tooth*2*np.pi/m.Q; Lr=(m.Rso-m.hy_s)-(m.Rsi+m.hs1); Fa=np.bincount(m.tooth[tb],((m.Bx*np.cos(ang)+m.By*np.sin(ang))*m.A)[tb],m.Q)/Lr*m.L
    f=np.zeros(3); np.add.at(f,m.ph,Fa*m.sg); pT=abs(np.dot(f,np.exp(1j*np.array([0,2,4])*np.pi/3))*2/3)
    if sys.argv[1]=='2d': z=np.array([0,half]); kind=lambda k:dict(stack=True,mag=True,nut=True)
    else:
        z=np.r_[0,half-np.array([6,3.5,2,1.1,.5])*1e-3,half,half+np.array([.4,1,2,3.5,6,10])*1e-3]
        def kind(k): zm=(z[k]+z[k+1])/2; return dict(stack=zm<half,mag=zm<half,nut=zm<half+3.3e-3)      # nut runs ~3.3 mm past the stack
    p,F=solve(m,z,kind); r=dict(mode=sys.argv[1],nt=nt,psi_A2D_slot=pA,psi_A2D_tooth=pT,psi_phi=2*p,ratio_to_A_tooth=2*p/pT,sec=time.time()-t); print(json.dumps(r)); json.dump(r,open(f'results/r2_c1_{sys.argv[1]}_{nt}.json','w'),indent=1)
