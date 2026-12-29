"""L16 low-cost actuator, layout model from stock-part sizes (mm). z=0 front. Gears drawn as plain cylinders."""
import cadquery as cq,numpy as np,json,os,itertools
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('out',exist_ok=True)
C=lambda r1,r0,z,l:(cq.Workplane('XY',origin=(0,0,z)).circle(r1).circle(r0) if r0>0 else cq.Workplane('XY',origin=(0,0,z)).circle(r1)).extrude(l)
# 5,000 INR version: 15 mm crank (stroke 20.25), GEPRC SpeedX2 1404 motor, listed 18.2 x 13.8
ST=20.25; b=2.; CO=9.; BR=3.5; GL=16.     # stroke, front bush, coupler length, thrust bearing, gearbox (listed 16 long, 3 mm D shaft cut from 11 to 7.5)
zf=b+.5+ST+5; zc=zf-5+1.5+.3; zt=zc+CO; zg=zt+BR; zm=zg+GL+3; ML=13.8; zq=zm+ML; LT=round(zq+3.5,2); P={}
P['frame_tube']=(C(9.,8.05,0,zg),'Al',2.7); P['front_bush']=(C(8.05,3.55,0,b),'brass',8.4)
P['screw']=(C(2.5,0,-4.5,zc+4.9+4.5),'steel',7.8); P['nut']=(C(7.8,2.5,zf-5,1.5).union(C(7.8,4.2,zf-3.5,3.5)).union(C(3.5,2.5,zf-12,7.)),'hardened brass',8.4)
P['push_tube']=(C(3.5,2.7,-6,zf-12+6),'steel',7.8); P['coupler']=(C(4.,2.5,zc,5.).union(C(4.,1.5,zc+5,4.)),'steel',7.8); P['thrust_bearing']=(C(4.,1.5,zt,BR),'steel',7.0); P['bearing_seat']=(C(8.05,4.,zt,BR),'Al',2.7)
P['gearbox_22to1']=(C(8.,0,zg,GL).union(C(1.5,0,zg-7.5,7.5)),'hardened steel',6.0); P['adapter']=(C(8.9,1.2,zg+GL,3.),'Al',2.7); P['motor_shaft']=(C(.75,0,zg+GL,3.),'steel',7.8)
P['stator']=(C(6.9,2.5,zm+3,4.),'NO20',7.6); P['coils']=(C(6.7,3.5,zm+1.9,1.05).union(C(6.7,3.5,zm+7.05,1.05)),'Cu',5.); P['magnets']=(C(8.35,7.1,zm+2.6,5.2),'N45SH',7.5)
P['bell']=(C(9.1,8.35,zm+1.8,ML-1.8).union(C(8.35,0,zq-1.5,1.5)),'Al',3.5); P['encoder_magnet']=(C(2.,0,zq,1.),'AlNiCo',7.3); P['encoder_board']=(C(8.,0,LT-1.6,1.6),'FR4',1.9)
if __name__=='__main__':
    v={n:sum(x.Volume() for x in s.solids().vals()) for n,(s,_,_) in P.items()}; m={n:v[n]*P[n][2]/1e3 for n in P}; bad=[]
    for a,c in itertools.combinations(P,2):
        o=sum(x.Volume() for x in P[a][0].intersect(P[c][0]).solids().vals())
        if o>.01: bad.append([a,c,round(o,3)])
    # palm: 4 finger units side by side, 2 thumb units nested in the grooves behind them
    pit,D,gap=19.5,18.2,.5; h=np.sqrt((D+gap)**2-(pit/2)**2); c=[(i*pit,0) for i in range(4)]+[(pit*(k+.5),h) for k in(0,2)]
    dmin=min(np.hypot(x[0]-y[0],x[1]-y[1]) for x,y in itertools.combinations(c,2)); r=dict(OD=18.2,length=LT,mass_g=round(sum(m.values()),1),overlaps=bad,palm=dict(width=round(3*pit+D,1),thickness=round(h+D,1),length=LT,min_gap_mm=round(dmin-D,2),centres=c))
    print(json.dumps(r)); json.dump(r,open('../results/lc_cad.json','w'),indent=1); a=cq.Assembly(); [a.add(s,name=n) for n,(s,_,_) in P.items()]; a.export('out/L16_assembly.step')
