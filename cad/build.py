"""Parametric CAD of the P16 cartridge (CadQuery). z=0 is the front (output) face, mm. Exports STEP/STL + mass + interference check."""
import cadquery as cq,numpy as np,json,os,itertools
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('out',exist_ok=True)
C=lambda r1,r0,z,l:(cq.Workplane('XY',origin=(0,0,z)).circle(r1).circle(r0) if r0>0 else cq.Workplane('XY',origin=(0,0,z)).circle(r1)).extrude(l)
cap,ew,Ls,thr,cl,enc,lc=1.5,2.8,20.,5.2,.3,2.0,1.5; z1=cap+ew; z2=z1+Ls; z3=z2+ew; z4=z3+thr; arm_t,gap,tip,Lm,bk=1.3,.15,.4,2.,1.3   # latch v2
z5=z4+cl; zl=z5+arm_t+gap; z6=zl+tip+Lm+bk; LT=z6+enc+lc; stroke=16.
def stator():
    s=C(7.7,7.15,z1,Ls)
    for k in range(12):
        t=(cq.Workplane('XY',origin=(0,0,z1)).center(6.45,0).rect(1.7,1.1).extrude(Ls)); sh=C(5.65,5.30,z1,Ls).intersect(cq.Workplane('XY',origin=(0,0,z1)).polyline([(0,0),(8,8*np.tan(np.radians(12.35))),(8,-8*np.tan(np.radians(12.35)))]).close().extrude(Ls))
        s=s.union(t.union(sh).rotate((0,0,0),(0,0,1),30*k))
    return s
def coils():
    """trapezoidal tooth coil. v1 was a rectangle needing ~90 % wire packing and clipping the yoke; this window is 1.42 mm2/side -> 54 %"""
    o=None
    for k in range(12):
        pts=[(5.72,.58),(5.72,1.42),(6.88,1.72),(7.08,.58)]; b=None
        for sg in (1,-1):
            x=cq.Workplane('XY',origin=(0,0,z1-.03)).polyline([(p,sg*q) for p,q in pts]).close().extrude(Ls+.06); b=x if b is None else b.union(x)
        for z in (z1-1.23,z1+Ls+.03): b=b.union(cq.Workplane('XY',origin=(0,0,z)).polyline([(5.72,-1.42),(5.72,1.42),(6.88,1.72),(6.88,-1.72)]).close().extrude(1.2))
        b=b.rotate((0,0,0),(0,0,1),30*k); o=b if o is None else o.add(b)
    return o
def magnets(sel):
    o=None
    for k in range(sel,10,2):
        h=np.radians(17.1); m=C(5.05,3.80,z1,Ls).intersect(cq.Workplane('XY',origin=(0,0,z1)).polyline([(0,0),(9*np.cos(h),9*np.sin(h)),(9*np.cos(h),-9*np.sin(h))]).close().extrude(Ls)).rotate((0,0,0),(0,0,1),36*k); o=m if o is None else o.add(m)
    return o
def grooves(sol,r,z,l,d,inner):         # annular 90-degree V grooves
    for i in range(int(l/.6)):
        zc=z+.3+.6*i; a=d; p=[(r,zc-a),(r-a if not inner else r+a,zc),(r,zc+a)]
        sol=sol.cut(cq.Workplane('XZ').polyline([(x,y) for x,y in p]).close().revolve(360,(0,0,0),(0,1,0)))
    return sol
nz=z1+.5
P={}
P['housing']=(C(8.,7.7,0,LT),'Al',2.7); P['front_cap']=(C(7.7,2.05,0,cap),'Al',2.7)
P['stator']=(stator(),'NO20 lamination',7.65); P['coils']=(coils(),'Cu (45% slot fill)',8.96*.54)
P['magnets_N']=(magnets(0),'N45SH',7.55);P['magnets_S']=(magnets(1),'N45SH',7.55)
nut=C(3.8,3.15,cap+.3,z4+.0-cap-.3).union(C(3.15,3.0-.0,nz,10.2)); P['rotor_nut']=(nut,'bearing steel 100Cr6',7.8)
P['screw']=(C(1.5,0,nz-3.0,10.2+stroke+3.0-.0),'bearing steel',7.8); P['rod']=(C(1.98,0,-6.,nz-3.0+6.),'stainless',7.8)
rol=None
for k in range(7):
    x=C(.75,0,nz,10.2).translate((2.25*np.cos(2*np.pi*k/7),2.25*np.sin(2*np.pi*k/7),0)); rol=x if rol is None else rol.add(x)
P['rollers_x7']=(rol,'bearing steel',7.8)
P['front_radial_bearing']=(C(5.0,3.8,cap,2.3).cut(C(4.6,4.2,cap,2.3)),'steel',7.8); P['bearing_carrier']=(C(5.2,5.0,cap,2.3),'steel',7.8)
P['thrust_pair']=(C(7.7,3.8,z3,thr).cut(C(6.3,5.1,z3+.7,1.2)).cut(C(6.3,5.1,z3+3.3,1.2)),'steel + 2x18 balls 1.2 mm',7.6)
P['latch_disc']=(C(7.2,2.3,z5,arm_t),'steel + friction face',7.8); P['latch_hub']=(C(3.7,3.4,z4,cl),'steel flexure',7.8)
P['latch_magnet']=(C(4.9,2.3,zl+tip,Lm),'AlNiCo 5',7.3); P['latch_pole_in']=(C(4.9,2.3,zl,tip),'steel',7.8); P['latch_yoke']=(C(7.2,6.2,zl,tip+Lm).union(C(7.2,2.3,zl+tip+Lm,bk)),'steel',7.8); P['latch_coil']=(C(6.1,5.0,zl+.35,tip+Lm-.45),'Cu',8.96*.5)
P['encoder_pcb']=(C(7.6,2.0,z6+.6,.8),'FR4+IC',2.2); P['load_cell_cap']=(C(7.7,2.0,z6+enc,lc),'17-4PH, strain gauged',7.8)
if __name__=='__main__':
    col=dict(Al=(.75,.77,.8),NO20=(.35,.4,.5),Cu=(.85,.45,.2),N45SH=(.2,.2,.75),AlNiCo=(.6,.2,.5),FR4=(.1,.5,.2)); A=cq.Assembly(name='P16'); M={}
    for n,(s,m,rho) in P.items():
        c=(.8,.15,.15) if n=='magnets_S' else next((v for k,v in col.items() if m.startswith(k)),(.62,.62,.66)); A.add(s,name=n,color=cq.Color(*c)); M[n]=round(sum(x.Volume() for x in s.vals())*rho/1000,3)
    bad=[]
    for (a,(sa,*_)),(b,(sb,*_)) in itertools.combinations(P.items(),2):
        ba,bb=sa.combine().val().BoundingBox() if len(sa.vals())>1 else sa.val().BoundingBox(),sb.combine().val().BoundingBox() if len(sb.vals())>1 else sb.val().BoundingBox()
        if ba.zmax<=bb.zmin+1e-6 or bb.zmax<=ba.zmin+1e-6: continue
        v=sum(x.Volume() for x in cq.Workplane(obj=cq.Compound.makeCompound(sa.vals())).intersect(cq.Workplane(obj=cq.Compound.makeCompound(sb.vals()))).vals() if hasattr(x,'Volume'))
        if v>2e-3: bad.append([a,b,round(v,4)])
    A.save('out/P16_assembly.step'); cq.exporters.export(cq.Workplane(obj=A.toCompound()),'out/P16_assembly.stl',tolerance=.03)
    r=dict(OD_mm=16,length_mm=round(LT,2),stroke_mm=stroke,volume_cm3=round(np.pi*.64*LT/10,2),mass_g=round(sum(M.values()),1),masses=M,interferences_mm3=bad,screw_retracted_end_mm=nz+10.2+stroke,cavity_end_mm=LT); print(json.dumps(r)); json.dump(r,open('../results/cad.json','w'),indent=1)
