"""Parametric CAD of G16 (geared). z=0 front face, mm. Nut and gear at the front so the screw retracts through the hollow rotor."""
import cadquery as cq,numpy as np,json,os,itertools
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('out',exist_ok=True)
D=json.load(open('../results/g16_design.json')); Rro,hm,wt,hys=D['x']; BORE=1.65; Rsi=Rro+.25; hyr=min(Rro-hm-BORE,1.6); Ryi=Rro-hm-hyr; Rsy=7.7-hys; Rs1=Rsi+.35; Ls=14.5; Q=12; NP=2*D['p']
C=lambda r1,r0,z,l:(cq.Workplane('XY',origin=(0,0,z)).circle(r1).circle(r0) if r0>0 else cq.Workplane('XY',origin=(0,0,z)).circle(r1)).extrude(l)
W=lambda z:cq.Workplane('XY',origin=(0,0,z)); rot=lambda s,a:s.rotate((0,0,0),(0,0,1),a)
def ring(f,n,a,k0=0,st=1):
    o=None
    for k in range(k0,n,st): x=rot(f,a*k); o=x if o is None else o.add(x)
    return o
zn=1.7; zc=11.9; zp=12.6; zb=15.8; z1=18.7; z2=z1+Ls; zr=z2+2.5; zd=zr+.6; za=.9; zl=zd+za+.15; LT=41.5; stroke=16.
m=.2; rs,rpl,rr=33*m/2,18*m/2,69*m/2
def gear(z,mod,zw,l,bore):                       # trapezoidal-flank teeth: visual/volume model, involute comes from the hob
    r=z*mod/2; p=[]; h=np.pi/z
    for k in range(z):
        a=2*np.pi*k/z
        for rad,f in((r-1.2*mod,-.72),(r-1.2*mod+.02,-.70),(r+.9*mod,-.24),(r+.9*mod,.24),(r-1.2*mod+.02,.70)): p.append((rad*np.cos(a+f*h),rad*np.sin(a+f*h)))
    g=W(zw).polyline(p).close().extrude(l); return g.cut(C(bore,0,zw-1,l+2)) if bore else g
def stator():
    h=np.tan(np.pi/Q-.25/Rsi); s=C(7.7,Rsy,z1,Ls); sh=C(Rs1,Rsi,z1,Ls).intersect(W(z1).polyline([(0,0),(9,9*h),(9,-9*h)]).close().extrude(Ls)); t=W(z1).center((Rsy+Rs1)/2,0).rect(Rsy-Rs1+.12,wt).extrude(Ls).union(sh)
    for k in range(Q): s=s.union(rot(t,30*k))
    return s
def coils():
    a,b=Rs1+.07,Rsy-.07; hw=lambda r:r*np.tan(np.pi/Q)-.06; yb=min(hw(b),2.2); rk=np.sqrt(max(b*b-yb*yb,a*a)); pts=[(a,wt/2+.03),(a,hw(a)),(rk,hw(rk)),(b,wt/2+.03)]; o=None
    for s in(1,-1): x=W(z1-.03).polyline([(p,s*q) for p,q in pts]).close().extrude(Ls+.06); o=x if o is None else o.union(x)
    for z in(z1-1.33,z1+Ls+.03): o=o.union(W(z).polyline([(a,-hw(a)),(a,hw(a)),(rk,hw(rk)),(rk,-hw(rk))]).close().extrude(1.3))
    return ring(o,Q,30),pts
def mags(k0):
    h=.95*np.pi/NP; x=C(Rro,Rro-hm,z1,Ls).intersect(W(z1).polyline([(0,0),(12*np.cos(h),12*np.sin(h)),(12*np.cos(h),-12*np.sin(h))]).close().extrude(Ls)); return ring(x,NP,360/NP,k0,2)
co,pts=coils(); S='bearing steel'; P={}
P['housing']=(C(8.,7.7,0,LT),'Al',2.7); P['front_cap_loadcell']=(C(7.7,1.56,0,1.5),'17-4PH, strain gauged',7.8)
P['screw']=(C(1.5,0,zn,10.2+stroke),S,7.8); P['rod']=(C(1.5,0,-6,zn+6),'stainless',7.8)
nut=C(3.8,3.0,zn,10.2).union(C(5.9,1.75,zc,.6))
for k in range(3): nut=nut.union(rot(C(.6,0,zc+.5,3.2).translate((rs+rpl,0,0)),120*k))
P['nut_carrier']=(nut,S,7.8); P['rollers_x7']=(ring(C(.75,0,zn+.05,10.0).translate((2.25,0,0)),7,360/7),S,7.8)
P['thrust_pair']=(C(7.7,3.8,2.0,5.2).cut(C(6.3,5.1,2.7,1.2)).cut(C(6.3,5.1,5.3,1.2)),'steel + 2x18 balls 1.2 mm',7.6)
P['nut_radial_bearing']=(C(5.2,3.8,8.6,2.2).cut(C(4.8,4.2,8.6,2.2)),'steel',7.8); P['nut_bearing_carrier']=(C(7.7,5.2,8.6,2.2),'Al',2.7)
P['sun_gear']=(gear(33,m,zp,3.05,BORE),'hardened steel',7.8)
pl=gear(18,m,zp,3.,.63); P['planets_x3']=(ring(rot(pl,10).translate((rs+rpl,0,0)),3,120),'hardened steel',7.8)
P['ring_gear']=(C(7.7,rr+.25,zp,3.),'hardened steel',7.8)
P['rotor_tube']=(C(2.45,BORE,zp+3.05,z1-zp-3.05).union(C(Rro-hm,Ryi,z1,Ls)).union(C(2.45,BORE,z2,zd-z2)),'steel',7.8)
P['front_bulkhead']=(C(7.7,4.0,zb,.4).union(C(4.3,4.0,zb,2.2)),'Al',2.7); P['rotor_bearing_front']=(C(4.0,2.45,zb+.3,1.8).cut(C(3.5,2.95,zb+.3,1.8)),'steel',7.8)
P['rear_bulkhead']=(C(7.7,4.0,zr,.4).union(C(4.3,4.0,zr-1.8,2.2)),'Al',2.7); P['rotor_bearing_rear']=(C(4.0,2.45,zr-1.7,1.8).cut(C(3.5,2.95,zr-1.7,1.8)),'steel',7.8)
P['stator']=(stator(),'NO20 lamination',7.65); P['coils']=(co,'Cu (45% slot fill)',8.96*.54); P['magnets_N']=(mags(0),'N45SH',7.55); P['magnets_S']=(mags(1),'N45SH',7.55)
P['latch_disc']=(C(7.2,BORE,zd,za),'steel + friction face',7.8); P['latch_magnet']=(C(4.9,3.4,zl+.4,2.),'AlNiCo 5',7.3); P['latch_pole']=(C(4.9,3.4,zl,.4),'steel',7.8)
P['latch_yoke']=(C(7.2,6.2,zl,2.4).union(C(7.2,3.4,zl+2.4,.9)),'steel',7.8); P['latch_coil']=(C(6.1,5.0,zl+.35,1.95),'Cu',8.96*.5); P['encoder_cover']=(C(7.7,1.7,LT-.6,.6),'FR4+IC',2.2)
if __name__=='__main__':
    A=cq.Assembly(name='G16'); M={}; bad=[]; comp={n:cq.Workplane(obj=cq.Compound.makeCompound(s.vals())) for n,(s,_,_) in P.items()}; bb={n:c.val().BoundingBox() for n,c in comp.items()}
    for n,(s,mt,rho) in P.items(): A.add(s,name=n); M[n]=round(sum(x.Volume() for x in s.vals())*rho/1000,3)
    for a,b in itertools.combinations(P,2):
        if {a,b}=={'screw','rod'} or bb[a].zmax<=bb[b].zmin+1e-6 or bb[b].zmax<=bb[a].zmin+1e-6: continue
        v=sum(x.Volume() for x in comp[a].intersect(comp[b]).vals() if hasattr(x,'Volume'))
        if v>2e-3: bad.append([a,b,round(v,4)])
    A.save('out/G16_assembly.step'); cq.exporters.export(cq.Workplane(obj=A.toCompound()),'out/G16_assembly.stl',tolerance=.03)
    area=abs(sum(x0*y1-x1*y0 for (x0,y0),(x1,y1) in zip(pts,pts[1:]+pts[:1])))/2
    r=dict(OD_mm=16,length_mm=LT,stroke_mm=stroke,volume_cm3=round(np.pi*.64*LT/10,2),mass_g=round(sum(M.values()),1),masses=M,interferences_mm3=bad,screw_retracted_end_mm=zn+10.2+stroke,cavity_end_mm=LT-.6,coil_window_mm2=round(area,3),copper_per_side_mm2=D.get('copper_side_mm2')); print(json.dumps(r)); json.dump(r,open('../results/cad_g16.json','w'),indent=1)
