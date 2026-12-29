"""Remanence latch: AlNiCo-5 ring magnet (pulse-magnetised) clamps a friction disc on the rotor. Axisymmetric GetDP FEM."""
import subprocess,tempfile,json,sys,numpy as np,gmsh
from concurrent.futures import ProcessPoolExecutor
MU0=4e-7*np.pi
G=dict(r1=2.3,r2=4.9,r3=6.2,r4=7.2,Lm=2.0,back=1.3,arm=1.3,tip=.4)   # mm. v2; v1 (r1=3.4, back .9, arm 1.0) slipped in the round-2 worst case
def run(a):
    gap,Br,NI=a; g=G; d=tempfile.mkdtemp(); gmsh.initialize(interruptible=False); gmsh.option.setNumber('General.Terminal',0); O=gmsh.model.occ
    R=lambda r0,z0,r1,z1:O.addRectangle(r0,z0,0,r1-r0,z1-z0)
    z0=-g['Lm']-g['tip']; z=dict(mag=R(g['r1'],z0,g['r2'],-g['tip']),tip=R(g['r1'],-g['tip'],g['r2'],0),out=R(g['r3'],z0,g['r4'],0),back=R(g['r1'],z0-g['back'],g['r4'],z0),
      coil=R(g['r2']+.1,z0+.1,g['r3']-.1,-.35),arm=R(g['r1'],gap,g['r4'],gap+g['arm']),air=R(0,-14,16,14))
    ks=list(z); _,m=O.fragment([(2,z['air'])],[(2,z[k]) for k in ks if k!='air']); O.synchronize(); nm=[k for k in ks if k!='air']; used=set()
    for i,k in enumerate(nm): t=[x[1] for x in m[i+1]]; used|=set(t); gmsh.model.addPhysicalGroup(2,t,i+1)
    gmsh.model.addPhysicalGroup(2,[x[1] for x in m[0] if x[1] not in used],9)
    bd=[c[1] for c in gmsh.model.getEntities(1) if (lambda b:b[3]<1e-6 or b[0]>15.99 or abs(b[1])>13.99 and abs(b[4]-b[1])<1e-6)(gmsh.model.getBoundingBox(*c))]
    gmsh.model.addPhysicalGroup(1,bd,10)
    f=gmsh.model.mesh.field; b=f.add('Box'); [f.setNumber(b,k,v) for k,v in dict(VIn=.06,VOut=1.2,XMin=2.0,XMax=7.5,YMin=z0-1,YMax=1.4,Thickness=6).items()]
    c=f.add('Box'); [f.setNumber(c,k,v) for k,v in dict(VIn=max(.012,gap/3),VOut=1.2,XMin=2.1,XMax=7.4,YMin=-.02,YMax=gap+.02,Thickness=2).items()]
    n=f.add('Min'); f.setNumbers(n,'FieldsList',[b,c]); f.setAsBackgroundMesh(n); [gmsh.option.setNumber('Mesh.'+k,0) for k in('MeshSizeExtendFromBoundary','MeshSizeFromPoints')]
    gmsh.option.setNumber('Mesh.ScalingFactor',1e-3); gmsh.option.setNumber('Mesh.MshFileVersion',2.2); gmsh.model.mesh.generate(2); gmsh.write(d+'/a.msh'); gmsh.finalize()
    from emfem import _table
    H,B,nu=_table((3000.,2.0)); k=np.unique(np.searchsorted(B,np.linspace(0,3,500))); tab=','.join(f'{B[i]**2:.10g},{nu[i]:.10g}' for i in k)
    Ac=(g['r3']-g['r2']-.2)*(g['Lm']+g['tip']-.45)*1e-6
    open(d+'/a.pro','w').write(f'''Group{{Mag=Region[1];Fe=Region[{{2,3,4,6}}];Coil=Region[5];Arm=Region[6];Air=Region[9];B0=Region[10];Lin=Region[{{Mag,Coil,Air}}];Om=Region[{{Lin,Fe}}];}}
Function{{m0=4e-7*Pi;nu[Mag]=1/(4.5*m0);nu[Coil]=1/m0;nu[Air]=1/m0;t()={{{tab}}};nu[Fe]=InterpolationLinear[SquNorm[$1]]{{t()}};dn[Fe]=dInterpolationLinear[SquNorm[$1]]{{t()}};
dh[Fe]=2*dn[$1]*SquDyadicProduct[$1];hc[Mag]=Vector[0,{Br}/(4.5*m0),0];js[Coil]=Vector[0,0,{-NI/Ac}];
T[]=(SquDyadicProduct[$1]-SquNorm[$1]*0.5*TensorDiag[1,1,1])/m0;}}
Constraint{{{{Name a;Case{{{{Region B0;Value 0;}}}}}}}}
FunctionSpace{{{{Name H;Type Form1P;BasisFunction{{{{Name s;NameOfCoef a;Function BF_PerpendicularEdge;Support Region[{{Om,B0}}];Entity NodesOf[All];}}}}Constraint{{{{NameOfCoef a;EntityType NodesOf;NameOfConstraint a;}}}}}}}}
Jacobian{{{{Name V;Case{{{{Region All;Jacobian VolAxiSqu;}}}}}}}}
Integration{{{{Name I;Case{{{{Type Gauss;Case{{{{GeoElement Triangle;NumberOfPoints 4;}}}}}}}}}}}}
Formulation{{{{Name F;Type FemEquation;Quantity{{{{Name a;Type Local;NameOfSpace H;}}}}Equation{{
Galerkin{{[nu[{{d a}}]*Dof{{d a}},{{d a}}];In Om;Jacobian V;Integration I;}}Galerkin{{JacNL[dh[{{d a}}]*Dof{{d a}},{{d a}}];In Fe;Jacobian V;Integration I;}}
Galerkin{{[-hc[],{{d a}}];In Mag;Jacobian V;Integration I;}}Galerkin{{[-js[],{{a}}];In Coil;Jacobian V;Integration I;}}}}}}}}
Resolution{{{{Name R;System{{{{Name A;NameOfFormulation F;}}}}Operation{{InitSolution[A];IterativeLoop[60,1e-7,0.7]{{GenerateJac[A];SolveJac[A];}}SaveSolution[A];}}}}}}
PostProcessing{{{{Name P;NameOfFormulation F;Quantity{{{{Name W;Value{{Integral{{[2*Pi*SquNorm[{{d a}}]/(2*m0)];In Air;Jacobian V;Integration I;}}}}}}
{{Name b;Value{{Term{{[{{d a}}];In Om;Jacobian V;}}}}}}{{Name bm;Value{{Integral{{[2*Pi*CompY[{{d a}}]];In Mag;Jacobian V;Integration I;}}}}}}}}}}}}
PostOperation{{{{Name O;NameOfPostProcessing P;Operation{{Print[b,OnLine{{{{0.0021,{gap*.5e-3},0}}{{0.0076,{gap*.5e-3},0}}}}{{1200}},File "l.txt",Format Table];Print[bm[Mag],OnGlobal,File "m.txt",Format Table];}}}}}}
''')
    r=subprocess.run(['getdp','a.pro','-msh','a.msh','-solve','R','-pos','O','-v','1'],cwd=d,capture_output=True,text=True)
    try: L=np.loadtxt(d+'/l.txt')
    except Exception: raise RuntimeError(r.stdout[-1500:]+r.stderr[-1500:])
    rr=np.linspace(2.1e-3,7.6e-3,len(L)); br,bz=L[:,-3],L[:,-2]
    F=np.trapezoid((bz**2-br**2)/(2*MU0)*2*np.pi*rr,rr)
    R3=np.trapezoid((bz**2-br**2)/(2*MU0)*2*np.pi*rr**2,rr)/F if abs(F)>1e-6 else 0   # force-weighted friction radius
    Bm=float(open(d+'/m.txt').read().split()[-1])/(np.pi*(g['r2']**2-g['r1']**2)*g['Lm']*1e-9); Hm=(Bm-Br)/(4.5*MU0)
    return dict(gap_mm=gap,Br=Br,NI=NI,F_N=round(float(F),2),r_eff_mm=round(float(R3)*1e3,2),Bmag=round(Bm,3),Hmag_kA_m=round(Hm/1e3,1))
if __name__=='__main__':
    c=[(.02,1.2,0),(.05,1.2,0),(.15,1.2,0),(.15,1.2,300),(.02,.1,0),(.15,0.1,0),(.15,0.1,400),(.15,1.2,600)]
    with ProcessPoolExecutor(3) as ex: R=list(ex.map(run,c))
    for r in R: print(r)
    json.dump(R,open('results/latch_fem_v2.json','w'),indent=1)
