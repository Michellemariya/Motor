"""V2: same loaded, saturated slotted motor solved by GetDP 3.2 (independent FE code). Compares phase flux & torque."""
import json,subprocess,os,tempfile,numpy as np
from emfem import *; from emfem import _table
from design import DES,TAG
m=Motor(**DES,nt=480) if TAG else Motor(); m.offset(); NI=m.NI_for_J(30e6); I=m.currents(NI,0); m.solve(0,I); T1=m.torque(); f1=m.flux(); Az1=m.Az.copy()
d=tempfile.mkdtemp(); n=len(m.A); reg=np.full(n,1); reg[m.iron_s]=2; reg[m.er==1]=3
mg=m.er==2; pp=m.nt/(2*m.p); reg[mg]=100+np.floor((m.jt[mg]+.5)/pp).astype(int)
sl_=m.slot; reg[sl_]=200+2*m.tooth[sl_]+(m.side[sl_]>0)
bn=np.arange(m.N-m.nt,m.N); bl=np.c_[bn,np.roll(bn,-1)]
with open(d+'/a.msh','w') as f:
    f.write('$MeshFormat\n2.2 0 8\n$EndMeshFormat\n$Nodes\n%d\n'%m.N); [f.write(f'{i+1} {x:.12g} {y:.12g} 0\n') for i,(x,y) in enumerate(zip(m.X,m.Y))]
    f.write('$EndNodes\n$Elements\n%d\n'%(n+len(bl))); [f.write(f'{i+1} 2 2 {g} {g} {a+1} {b+1} {c+1}\n') for i,(g,(a,b,c)) in enumerate(zip(reg,m.tri))]
    [f.write(f'{n+i+1} 1 2 900 900 {a+1} {b+1}\n') for i,(a,b) in enumerate(bl)]; f.write('$EndElements\n')
def tab(mat):
    H,B,nu=_table(mat); k=np.unique(np.searchsorted(B,np.r_[np.linspace(0,1.5*mat[1],600)])); k=k[k<len(B)]
    return ','.join(f'{B[i]**2:.10g},{nu[i]:.10g}' for i in k)
mags=range(100,100+2*m.p); cu=range(200,200+2*m.Q); M0=m.Br/(MU0*m.mur); fn=''
for q,k in enumerate(mags):
    a=(q+.5)*np.pi/m.p; s=M0*(1 if q%2==0 else -1); jr=0
    fn+=f'mg[Region[{k}]]=((Fabs[Atan2[Y[]*Cos[{a}]-X[]*Sin[{a}],X[]*Cos[{a}]+Y[]*Sin[{a}]]])<{m.alpha*np.pi/2/m.p:.12g}) ? Vector[{s*np.cos(a):.12g},{s*np.sin(a):.12g},0] : Vector[0,0,0];\n'
for k in range(m.Q):
    for sd in (0,1): fn+=f'js[Region[{200+2*k+sd}]]=Vector[0,0,{I[m.ph[k]]*m.sg[k]*(1 if sd else -1)/m.Aside:.12g}];\n'
R=lambda x:'{'+','.join(map(str,x))+'}'
open(d+'/a.pro','w').write(f'''Group{{Air=Region[1];St=Region[2];Ro=Region[3];Mg=Region[{R(mags)}];Cu=Region[{R(cu)}];G=Region[900];
Lin=Region[{{Air,Mg,Cu}}];NL=Region[{{St,Ro}}];Om=Region[{{Lin,NL}}];}}
Function{{nu[Air]={1/MU0:.12g};nu[Cu]={1/MU0:.12g};nu[Mg]={1/(MU0*m.mur):.12g};
ts()={{{tab(m.stator)}}};tr()={{{tab(m.rotor)}}};
nu[St]=InterpolationLinear[SquNorm[$1]]{{ts()}};nu[Ro]=InterpolationLinear[SquNorm[$1]]{{tr()}};
dn[St]=dInterpolationLinear[SquNorm[$1]]{{ts()}};dn[Ro]=dInterpolationLinear[SquNorm[$1]]{{tr()}};
dhdb[NL]=2*dn[$1]*SquDyadicProduct[$1];
{fn}}}
Constraint{{{{Name a;Case{{{{Region G;Value 0;}}}}}}}}
FunctionSpace{{{{Name H;Type Form1P;BasisFunction{{{{Name s;NameOfCoef a;Function BF_PerpendicularEdge;Support Region[{{Om,G}}];Entity NodesOf[All];}}}}Constraint{{{{NameOfCoef a;EntityType NodesOf;NameOfConstraint a;}}}}}}}}
Jacobian{{{{Name V;Case{{{{Region All;Jacobian Vol;}}}}}}}}
Integration{{{{Name I;Case{{{{Type Gauss;Case{{{{GeoElement Triangle;NumberOfPoints 3;}}}}}}}}}}}}
Formulation{{{{Name F;Type FemEquation;Quantity{{{{Name a;Type Local;NameOfSpace H;}}}}
Equation{{Galerkin{{[nu[{{d a}}]*Dof{{d a}},{{d a}}];In Om;Jacobian V;Integration I;}}
Galerkin{{JacNL[dhdb[{{d a}}]*Dof{{d a}},{{d a}}];In NL;Jacobian V;Integration I;}}
Galerkin{{[-mg[],{{d a}}];In Mg;Jacobian V;Integration I;}}
Galerkin{{[-js[],{{a}}];In Cu;Jacobian V;Integration I;}}}}}}}}
Resolution{{{{Name R;System{{{{Name A;NameOfFormulation F;}}}}Operation{{InitSolution[A];IterativeLoop[60,1e-8,1]{{GenerateJac[A];SolveJac[A];}}SaveSolution[A];}}}}}}
PostProcessing{{{{Name P;NameOfFormulation F;Quantity{{{{Name az;Value{{Term{{[CompZ[{{a}}]];In Om;Jacobian V;}}}}}}}}}}}}
PostOperation{{{{Name O;NameOfPostProcessing P;Operation{{Print[az,OnElementsOf Om,File "az.txt",Format NodeTable];}}}}}}
''')
r=subprocess.run(['getdp','a.pro','-msh','a.msh','-solve','R','-pos','O','-v','3'],cwd=d,capture_output=True,text=True)
if not os.path.exists(d+'/az.txt'): print(r.stdout[-3000:],r.stderr[-2000:]); raise SystemExit(1)
v=[l.split() for l in open(d+'/az.txt') if len(l.split())>=2 and l[0]!='$']; A=np.zeros(m.N)
for l in v: A[int(l[0])-1]=float(l[-1])
m.Az=A; At=A[m.tri]; m.Bx=(At*m.c).sum(1)/(2*m.A); m.By=-(At*m.b).sum(1)/(2*m.A); T2=m.torque(); f2=m.flux()
o=dict(torque_own_mNm=T1*1e3,torque_getdp_mNm=T2*1e3,torque_err_pct=100*(T1/T2-1),flux_err_pct=float(100*np.abs(f1-f2).max()/np.abs(f2).max()),Az_rel_L2=float(np.linalg.norm(A-Az1)/np.linalg.norm(A)))
print(json.dumps(o,indent=1)); json.dump(o,open(f'results/{TAG+"_" if TAG else ""}v2_getdp.json','w'),indent=1)
