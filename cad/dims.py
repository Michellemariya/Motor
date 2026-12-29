"""Dimensioned pictures: overlays on the 3D renders, and 2D section drawings cut from the CAD solids. usage: dims.py g16|p16"""
import sys,json,importlib,subprocess,numpy as np,cadquery as cq,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.path import Path; from matplotlib.patches import PathPatch
w=sys.argv[1]; B=importlib.import_module(dict(p16='build',g16='build_g16',l16='build_l16')[w]); P,LT=B.P,B.LT; O='../results/fig/'; K='#191919'; D='#1b4f9c'; N=w.upper()
def dim(ax,a,b,off,t,side=1,fs=11,rot=None):
    """dimension between points a,b, line shifted by vector off"""
    a,b,o=map(np.array,(a,b,off)); a,b,o=a*1.,b*1.,o*1.
    for p in(a,b): ax.plot(*zip(p+o*.08,p+o*1.12),color=D,lw=.8,zorder=9)
    ax.annotate('',a+o,b+o,arrowprops=dict(arrowstyle='<|-|>',color=D,lw=1,shrinkA=0,shrinkB=0,mutation_scale=9),zorder=9); m=(a+b)/2+o*1.0
    ax.text(*m,t,color=K,fontsize=fs,ha='center',va='center',rotation=rot or 0,rotation_mode='anchor',zorder=10,bbox=dict(fc='white',ec='none',pad=1.2))
def overlay(view,fn):
    subprocess.run([sys.executable,'render.py',w,view],capture_output=True); im=plt.imread(O+f'{w}_{view}.png'); J=json.load(open(f'/tmp/{w}_{view}.json')); h,wd=im.shape[:2]; pad=170
    f=plt.figure(figsize=(wd/150,(h+2*pad)/150),dpi=150); ax=f.add_axes([0,0,1,1]); ax.imshow(im,extent=(0,wd,h,0)); ax.set_xlim(0,wd); ax.set_ylim(h+pad,-pad); ax.axis('off')
    at=lambda k,z:np.array(J[k][int(round((z-J['z0'])/J['dz']))]); fn(ax,at,J); f.savefig(O+f'{w}_{view}_dims.png'); plt.close(f)
SEG=dict(g16=[(0,1.5,'cap 1.5'),(1.7,11.9,'screw nut 10.2'),(12.6,15.6,'gear 3'),(18.7,33.2,'motor stack 14.5'),(36.3,LT-.85,'latch 4.35')],
         p16=[(0,1.5,'cap 1.5'),(4.3,24.3,'motor stack 20'),(27.1,32.3,'bearings 5.2'),(32.6,37.75,'latch 5.15'),(39.75,41.25,'load cell 1.5')])
if w=='l16': SEG['l16']=[(0,B.zc,f'nut travel {B.zc:.1f}'),(B.zc,B.zt,'coupler 9'),(B.zt,B.zg,'bearing 3.5'),(B.zg,B.zg+16,'gearbox 16'),(B.zm,B.zq,'motor 13.8')]
SEG=SEG[w]; DIA=18.2 if w=='l16' else 16; STK=B.ST if w=='l16' else 16
RD=dict(g16=3.0,p16=3.96,l16=7)[w]
def cut(ax,at,J):
    ang=lambda k:np.degrees(np.arctan2(-(at(k,0)-at(k,LT))[1],(at(k,0)-at(k,LT))[0]))
    for z0,z1,t in SEG: small=z1-z0<4.6; dim(ax,at('top',z1),at('top',z0),(8,-55 if not small else -120),t,fs=13,rot=ang('top'))
    dim(ax,at('bot',LT),at('bot',0),(-6,95),f'{LT:g} mm',fs=16,rot=ang('bot')); a,b=at('top',0),at('bot',0); r=at('axis',-6)
    dim(ax,a,b,(300,60),f'Ø{DIA}',fs=16); ax.annotate(f'rod Ø{RD:g}, stroke {STK:g}',r,r+np.array([-70,400]),fontsize=14,ha='center',color=K,arrowprops=dict(arrowstyle='-|>',color=D))
def out(ax,at,J):
    ang=np.degrees(np.arctan2(-(at('bot',0)-at('bot',LT))[1],(at('bot',0)-at('bot',LT))[0])); dim(ax,at('bot',LT),at('bot',0),(-6,95),f'{LT:g} mm',fs=16,rot=ang); dim(ax,at('top',0),at('bot',0),(300,60),f'Ø{DIA}',fs=16); r=at('axis',-6); ax.annotate(f'rod Ø{RD:g}\nstroke {STK:g}',r,r+np.array([-70,420]),fontsize=14,ha='center',color=K,arrowprops=dict(arrowstyle='-|>',color=D))
def expl(ax,at,J):
    TL=dict(frame_tube=f'Frame tube\nØ18 x {B.zg:.1f}, wall 0.95',nut='Brass nut and push tube\nØ15.6 flange, Ø7 tube',screw='Screw Ø5\n2 mm per turn',coupler='Coupler\nØ8 x 9\nbores Ø5 / Ø3',thrust_bearing='Thrust bearing\nØ8 x 3.5, bore 3',gearbox_22to1='Gearbox 22:1 (bought)\nØ16 x 16\nshaft Ø3 with flat',adapter='Adapter\nØ17.8 x 3',motor_shaft='Motor, fixed part (bought)\nstator Ø13.8 x 4\nshaft Ø1.5',bell='Motor, spinning part\nØ18.2 x 12',encoder_magnet='Encoder\nØ16 board')
    T=dict(front_cap_loadcell='Load-cell cap\nØ15.4 x 1.5',screw='Screw and nut\nscrew Ø3 x 26.2\nnut Ø7.6 x 10.2',thrust_pair='Bearings\nØ15.4 x 8.8',planets_x3='Planets and ring\n0.2 module, 18 / 69 teeth\nØ15.4 x 3',front_bulkhead='Front bulkhead\nØ15.4 x 2.2',sun_gear='Rotor\nØ8.9 x 14.5 magnets\nsun gear Ø6.96, 33 teeth',stator='Stator\nØ15.4 x 14.5\nbore Ø9.4',rear_bulkhead='Rear bulkhead\nØ15.4 x 2.2',latch_disc='Latch disc\nØ14.4 x 0.9',latch_magnet='Latch\nØ14.4 x 3.3',encoder_cover='Encoder\nØ15.4 x 0.6')
    for i,(g,sh) in enumerate(J['groups']):
        zs=[b for x in P[g][0].vals() for b in(x.BoundingBox().zmin,x.BoundingBox().zmax)]; z=(min(zs)+max(zs))/2+sh; up=i%2==0; e=at('top' if up else 'bot',z); q=e+np.array([0,-(95 if i%4==0 else 175) if up else (95 if i%4==1 else 190)]); q=q+np.array([-85 if g=='motor_shaft' else 0,0]); ax.annotate((TL if w=='l16' else T)[g],e,q,fontsize=11,ha='center',va='bottom' if up else 'top',color=K,arrowprops=dict(arrowstyle='-',color=D,lw=.8))
def section():
    col=dict(Al='#d5dae0',NO20='#8d99ab',Cu='#e8a36c',N45SH='#7f9bd6',AlNiCo='#b48ac0',FR4='#7fbf8d',hardened='#e6cd77'); f,(ax,a2)=plt.subplots(1,2,figsize=(17,7.6),width_ratios=[2.45,1],dpi=130) if w!='l16' else (lambda g:(g[0],(g[1],None)))(plt.subplots(figsize=(14,6.6),dpi=150))
    slab=cq.Workplane('XZ',origin=(0,.01,0)).rect(40,200).extrude(.01)          # y in [0,0.01]
    def faces(s,pick,uv):
        for x in s.vals():
            for fc in x.Faces():
                n=fc.normalAt(); 
                if pick(n,fc.Center()): yield [[uv(v) for v in order(wr)] for wr in [fc.outerWire()]+fc.innerWires()]
    def order(wr): 
        e=cq.Wire.assembleEdges(wr.Edges()); p=[]
        for k in np.linspace(0,1,2401)[:-1]: p.append(wr.positionAt(k).toTuple())
        return p
    def paint(ax,s,m,name,pick,uv):
        c='#d98a86' if name=='magnets_S' else next((v for k,v in col.items() if m.startswith(k)),'#b9bcc4')
        for loops in faces(s,pick,uv):
            v=[];cd=[]
            area=lambda l:sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(l,l[1:]+l[:1]))
            loops=[l if (area(l)>0)==(i==0) else l[::-1] for i,l in enumerate(loops)]      # holes wind the other way
            for l in loops: v+=l+[l[0]]; cd+=[Path.MOVETO]+[Path.LINETO]*(len(l)-1)+[Path.CLOSEPOLY]
            ax.add_patch(PathPatch(Path(v,cd),fc=c,ec='#333',lw=.45))
    for n,(s,m,_) in P.items():
        b=cq.Workplane(obj=cq.Compound.makeCompound(s.vals())); q=b.intersect(slab)
        if q.vals(): paint(ax,q,m,n,lambda nn,c:abs(nn.y)>.99 and abs(c.y)<1e-6,lambda v:(v[2],v[0]))
    if w=='l16': return sec_l16(f,ax)
    ax.plot([-8,LT+2],[0,0],color='#888',lw=.7,dashes=(12,3,2,3)); ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-17,LT+8); ax.set_ylim(-17,17.5); fs=9.5
    for i,(z0,z1,t) in enumerate(SEG): dim(ax,(z0,8),(z1,8),(0,2 if z1-z0>4.6 else 4.2),t,fs=fs)
    dim(ax,(0,-8),(LT,-8),(0,-5.6),f'{LT:g}',fs=12); dim(ax,(LT,8),(LT,-8),(4.5,0),'Ø16',fs=11); dim(ax,(-6,RD/2),(-6,-RD/2),(-2.6,0),f'Ø{RD:g}',fs=fs)
    e=B.zn+10.2+16 if w=='g16' else B.nz+26.2; dim(ax,(0,-8),(e,-8),(0,-2.4),f'screw end, retracted {e:.1f}',fs=fs)
    ax.text(-17,16.8,f'{N}: section along the axis (mm)',fontsize=14,weight='bold',color=K); ax.text(-17,-16.6,'Rod shown retracted, 6 mm showing. It extends a further 16. Threads and roller grooves not drawn.',fontsize=9.5,color='#666')
    zm=(B.z1+B.z2)/2; sl=cq.Workplane('XY',origin=(0,0,zm)).rect(40,40).extrude(.01)
    for n,(s,m,_) in P.items():
        q=cq.Workplane(obj=cq.Compound.makeCompound(s.vals())).intersect(sl)
        if q.vals(): paint(a2,q,m,n,lambda nn,c:nn.z>.99 or nn.z<-.99 and False,lambda v:(v[0],v[1]))
    x=json.load(open('../results/g16_design.json'))['x'] if w=='g16' else [5.05,1.25,1.1,.55]; Ro,hm,wt,hy=x
    for k,(r,t,an) in enumerate(((8,'housing Ø16',62),(7.7,'stator Ø15.4',38),(Ro+.25,f'stator bore Ø{2*Ro+.5:.1f}',14),(Ro,f'rotor Ø{2*Ro:.1f} (gap 0.25)',-12),(Ro-hm,f'under magnets Ø{2*(Ro-hm):.1f}',-36),(1.5,'screw Ø3',-60))):
        a=np.radians(an); a2.annotate(t,(r*np.cos(a),r*np.sin(a)),(10.2,9.5-3.8*k),fontsize=9.5,va='center',color=K,arrowprops=dict(arrowstyle='-|>',color=D,lw=.8))
    a2.text(-9,-11.6,f'12 slots, 10 poles. Tooth {wt:.2f}, yoke {hy:.2f}, magnet {hm:.2f} thick',fontsize=9.5,color='#666'); a2.text(-9,10.6,'Motor cross-section (mm)',fontsize=14,weight='bold',color=K); a2.set_aspect('equal'); a2.axis('off'); a2.set_xlim(-9,20); a2.set_ylim(-12.5,12)
    f.tight_layout(); f.savefig(O+f'{w}_drawing.png',bbox_inches='tight',pad_inches=.2); f.savefig(f'out/{w.upper()}_drawing.pdf'); plt.close(f)
def sec_l16(f,ax):
    ax.plot([-9,LT+3],[0,0],color='#888',lw=.7,dashes=(12,3,2,3)); ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-15,LT+9); ax.set_ylim(-23,21)
    for z0,z1,t in SEG: dim(ax,(z0,9),(z1,9),(0,2.2 if z1-z0>6 else 5.2),t,fs=10)
    dim(ax,(0,-9),(LT,-9),(0,-6.4),f'body {LT:g}',fs=12); dim(ax,(-6,-9),(LT,-9),(0,-9.6),f'overall, retracted {LT+6:g}',fs=11); dim(ax,(LT,9),(LT,-9),(4.5,0),'Ø18.2',fs=11); dim(ax,(-6,3.5),(-6,-3.5),(-3.4,0),'Ø7',fs=10)
    q=B.zf-12
    for t,p,o in (('screw Ø5, 2 mm per turn',(6,-1.2),(9,-12.2)),('nut flange Ø15.6',(B.zf-2,-6.5),(27,-12.2)),('gearbox shaft Ø3',(B.zc+7,-.8),(43,-12.2)),('motor Ø18.2 (bought)',(B.zm+8,-8.6),(61,-12.2)),('gearbox Ø16 (bought)',(B.zg+8,4),(B.zg+8,16.2)),('motor shaft Ø1.5\nmust exit this side',(B.zm-1.5,.3),(B.zm-1,18.6))): ax.annotate(t,p,o,fontsize=10,ha='center',va='center',color=K,arrowprops=dict(arrowstyle='-|>',color=D,lw=.8),bbox=dict(fc='white',ec='none',pad=1),zorder=11)
    ax.text(-15,20.3,'L16, 5,000 rupee version: section along the axis (mm)',fontsize=14,weight='bold',color=K); ax.text(-15,-22.6,f'Shown retracted; the tube extends a further {B.ST:g}. Gears and threads are drawn as plain cylinders. Layout only, not checked against real parts.',fontsize=10,color='#666')
    f.tight_layout(); f.savefig(O+'l16_drawing.png',bbox_inches='tight',pad_inches=.2); f.savefig('out/L16_drawing.pdf')
{'cutaway':lambda:overlay('cutaway',cut),'outside':lambda:overlay('outside',out),'exploded':lambda:overlay('exploded',expl),'drawing':section}[sys.argv[2]]()
