"""Dimensioned pictures: overlays on the 3D renders, and 2D section drawings cut from the CAD solids. usage: dims.py g16|p16"""
import sys,json,importlib,subprocess,numpy as np,cadquery as cq,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.path import Path; from matplotlib.patches import PathPatch
w=sys.argv[1]; B=importlib.import_module('build' if w=='p16' else 'build_g16'); P,LT=B.P,B.LT; O='../results/fig/'; K='#191919'; D='#1b4f9c'; N=w.upper()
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
         p16=[(0,1.5,'cap 1.5'),(4.3,24.3,'motor stack 20'),(27.1,32.3,'bearings 5.2'),(32.6,37.75,'latch 5.15'),(39.75,41.25,'load cell 1.5')])[w]
RD=3.0 if w=='g16' else 3.96
def cut(ax,at,J):
    ang=lambda k:np.degrees(np.arctan2(-(at(k,0)-at(k,LT))[1],(at(k,0)-at(k,LT))[0]))
    for z0,z1,t in SEG: small=z1-z0<4.6; dim(ax,at('top',z1),at('top',z0),(8,-55 if not small else -120),t,fs=13,rot=ang('top'))
    dim(ax,at('bot',LT),at('bot',0),(-6,95),f'{LT:g} mm',fs=16,rot=ang('bot')); a,b=at('top',0),at('bot',0); r=at('axis',-6)
    dim(ax,a,b,(300,60),f'Ø16',fs=16); ax.annotate(f'rod Ø{RD:g}, stroke 16',r,r+np.array([-70,400]),fontsize=14,ha='center',color=K,arrowprops=dict(arrowstyle='-|>',color=D))
def out(ax,at,J):
    ang=np.degrees(np.arctan2(-(at('bot',0)-at('bot',LT))[1],(at('bot',0)-at('bot',LT))[0])); dim(ax,at('bot',LT),at('bot',0),(-6,95),f'{LT:g} mm',fs=16,rot=ang); dim(ax,at('top',0),at('bot',0),(300,60),'Ø16',fs=16); r=at('axis',-6); ax.annotate(f'rod Ø{RD:g}\nstroke 16',r,r+np.array([-70,420]),fontsize=14,ha='center',color=K,arrowprops=dict(arrowstyle='-|>',color=D))
def expl(ax,at,J):
    T=dict(front_cap_loadcell='Load-cell cap\nØ15.4 x 1.5',screw='Screw and nut\nscrew Ø3 x 26.2\nnut Ø7.6 x 10.2',thrust_pair='Bearings\nØ15.4 x 8.8',planets_x3='Planets and ring\n0.2 module, 18 / 69 teeth\nØ15.4 x 3',front_bulkhead='Front bulkhead\nØ15.4 x 2.2',sun_gear='Rotor\nØ8.9 x 14.5 magnets\nsun gear Ø6.96, 33 teeth',stator='Stator\nØ15.4 x 14.5\nbore Ø9.4',rear_bulkhead='Rear bulkhead\nØ15.4 x 2.2',latch_disc='Latch disc\nØ14.4 x 0.9',latch_magnet='Latch\nØ14.4 x 3.3',encoder_cover='Encoder\nØ15.4 x 0.6')
    for i,(g,sh) in enumerate(J['groups']):
        zs=[b for x in P[g][0].vals() for b in(x.BoundingBox().zmin,x.BoundingBox().zmax)]; z=(min(zs)+max(zs))/2+sh; up=i%2==0; e=at('top' if up else 'bot',z); q=e+np.array([0,-(95 if i%4==0 else 175) if up else (95 if i%4==1 else 190)]); ax.annotate(T[g],e,q,fontsize=11,ha='center',va='bottom' if up else 'top',color=K,arrowprops=dict(arrowstyle='-',color=D,lw=.8))
def section():
    col=dict(Al='#d5dae0',NO20='#8d99ab',Cu='#e8a36c',N45SH='#7f9bd6',AlNiCo='#b48ac0',FR4='#7fbf8d',hardened='#e6cd77'); f,(ax,a2)=plt.subplots(1,2,figsize=(17,7.6),width_ratios=[2.45,1],dpi=130)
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
{'cutaway':lambda:overlay('cutaway',cut),'outside':lambda:overlay('outside',out),'exploded':lambda:overlay('exploded',expl),'drawing':section}[sys.argv[2]]()
