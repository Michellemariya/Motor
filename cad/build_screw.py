"""STEP parts for the test screw set (3-start, 3 rollers, ring-grooved nut). mm"""
import cadquery as cq,numpy as np,json,os,sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); D=json.load(open('../results/screw_final.json')); g=D['geometry']; P=g['P']; h=g['h']; rt=g['root']; O='../rfq/step/'; os.makedirs(O,exist_ok=True)
N=26; LG=N*P; z0=(9.2-LG)/2
def prof(r,thin,sg=1):                              # half ridge/groove polyline over one pitch, straight flanks (crowning is on the drawing)
    a=P/4-thin/2; return [(0,r-sg*(h+rt)),(P/2-a-h-rt,r-sg*(h+rt)),(P/2-a+h,r+sg*h),(P/2+a-h,r+sg*h),(P/2+a+h+rt,r-sg*(h+rt))]
w=sys.argv[1]
if w=='roller':
    p=[(0,-.28),(.3,-.28),(.3,0),(g['ra']-h-rt,0)]
    for k in range(N): p+=[(r,z0+k*P+z) for z,r in prof(g['ra'],g['thin'])]
    p+=[(g['ra']-h-rt,9.2),(.3,9.2),(.3,9.48),(0,9.48)]; q=[p[0]]; [q.append(x) for x in p[1:] if max(abs(x[0]-q[-1][0]),abs(x[1]-q[-1][1]))>1e-6]
    s=cq.Workplane('XZ').polyline(q).close().revolve(360,(0,0,0),(0,1,0))
if w=='nut':                                        # z=0 open end, flange at 10.2..12.2
    rn=g['rn']; p=[(3.1,0),(3.1,.5)]; rc=rn+h+rt; p+=[(rc,.5)]
    for k in range(N): p+=[(r,.5+z0+k*P+P/2-P/2+z) for z,r in [(0,rn-h),(P/4-h,rn-h),(P/4+h+rt,rc),(3*P/4-h-rt,rc),(3*P/4+h,rn-h)]]
    p+=[(rn-h,.5+z0+LG),(rn-h,9.7),(3.1,9.7),(3.1,12.2),(5.9,12.2),(5.9,10.2),(3.8,10.2),(3.8,0)]
    q=[p[0]]; [q.append(x) for x in p[1:] if max(abs(x[0]-q[-1][0]),abs(x[1]-q[-1][1]))>1e-6]; s=cq.Workplane('XZ').polyline(q).close().revolve(360,(0,0,0),(0,1,0))
    s=s.cut(cq.Workplane('XY',origin=(0,0,10)).polarArray(5.1,0,360,3).circle(.5).extrude(3))
if w=='cage': s=cq.Workplane('XY').circle(3.05).circle(1.575).extrude(.3).cut(cq.Workplane('XY').polarArray(g['a'],0,360,3).circle(.32).extrude(.3))
if w=='screw':                                      # thread is defined on the drawing; plain cylinder here (z=0 lower end)
    s=cq.Workplane('XY').circle(1.5).extrude(90)
    for sg in(1,-1): s=s.cut(cq.Workplane('XY',origin=(0,sg*2.25,30)).rect(4,2).extrude(6))
if w=='check':                                      # solids in place: any overlap?
    R=cq.importers.importStep(O+'RS-03_roller.step'); U=cq.importers.importStep(O+'RS-02_nut.step'); Cg=cq.importers.importStep(O+'RS-04_cage.step'); S0=cq.Workplane('XY',origin=(0,0,-20)).circle(g['rs']-h-rt).extrude(60); v={}
    r=R.translate((g['a'],0,.5)); c=Cg.translate((0,0,.2)); vol=lambda a,b:sum(x.Volume() for x in a.intersect(b).solids().vals())
    print('overlap mm3',dict(roller_nut=vol(r,U),cage_nut=vol(c,U),roller_cage=vol(r,c),roller_screwcore=vol(r,S0))); sys.exit()
b=s.val().BoundingBox(); print(w,'valid',s.val().isValid(),'OD',round(b.xmax-b.xmin,3),'L',round(b.zmax-b.zmin,3),'vol',round(s.val().Volume(),3)); cq.exporters.export(s,O+f'RS-0{dict(screw=1,nut=2,roller=3,cage=4)[w]}_{w}.step')
