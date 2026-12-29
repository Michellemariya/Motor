"""Manufacturing drawings for the test screw set -> rfq/RS-00_drawings.pdf"""
import json,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.backends.backend_pdf import PdfPages; from matplotlib.patches import Polygon,Circle,Rectangle
g=json.load(open('results/screw_final.json'))['geometry']; P,h,rt=g['P'],g['h'],g['root']; K='#191919'; D='#1b4f9c'; H='#e4e7ec'; G='#666666'; FS=11
plt.rcParams.update({'font.size':FS,'text.color':K,'lines.linewidth':1.2})
def page(no,title,mat):
    f=plt.figure(figsize=(16.54,11.69)); f.add_artist(Rectangle((.02,.025),.96,.95,fill=False,ec=K,lw=1.2,transform=f.transFigure)); f.add_artist(Rectangle((.62,.025),.36,.09,fill=False,ec=K,lw=1,transform=f.transFigure))
    f.text(.63,.093,f'{no}  {title}',fontsize=14,weight='bold',va='center'); f.text(.63,.068,mat,fontsize=10,va='center'); f.text(.63,.043,f'Rev A   all sizes in mm   views not to a common scale   sheet {len(pages)+1} of 4',fontsize=10,va='center',color=G); pages.append(f); return f
def dim(ax,a,b,off,t,fs=FS,rot=0):
    a,b,o=(np.array(v,float) for v in(a,b,off))
    for p in(a,b): ax.plot(*zip(p+o*.05,p+o*1.08),color=D,lw=.7)
    ax.annotate('',a+o,b+o,arrowprops=dict(arrowstyle='<|-|>',color=D,lw=.9,shrinkA=0,shrinkB=0,mutation_scale=9)); ax.text(*((a+b)/2+o),t,ha='center',va='center',fontsize=fs,rotation=rot,bbox=dict(fc='white',ec='none',pad=1.5))
def note(ax,t,p,q,ha='left'): ax.annotate(t,p,q,ha=ha,va='center',arrowprops=dict(arrowstyle='-|>',color=D,lw=.8))
def body(ax,p,fc=H): ax.add_patch(Polygon(p,closed=True,fc=fc,ec=K,lw=1.1))
def cl(ax,a,b): ax.plot(*zip(a,b),color=G,lw=.7,dashes=(12,3,2,3))
def view(f,r,x,y): ax=f.add_axes(r); ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(*x); ax.set_ylim(*y); return ax
pages=[]
def ridges(z0,r,s,n=26):
    p=[]
    for k in range(n):
        for z,q in((0,-(h+rt)),(P/4-h-rt,-(h+rt)),(P/4+h,h),(3*P/4-h,h),(3*P/4+h+rt,-(h+rt))): p.append((z0+k*P+z,r+s*q))
    return p+[(z0+n*P,r-s*(h+rt))]
z0=(9.2-26*P)/2
rol=[(-.28,0),(-.28,.3),(0,.3),(0,.66)]+ridges(z0,.75,1)+[(9.2,.66),(9.2,.3),(9.48,.3),(9.48,0)]
def nut(s): return [(0,s*3.1),(.5,s*3.1),(.5,s*3.02)]+[(z,s*(2*g['rn']-r)) for z,r in [(a,b) for a,b in ridges(.5+z0,g['rn'],-1)] for r in [2*g['rn']-r]]+[(9.7,s*3.02),(9.7,s*3.1),(12.2,s*3.1),(12.2,s*5.9),(10.2,s*5.9),(10.2,s*3.8),(0,s*3.8)]
mir=lambda p:p+[(x,-y) for x,y in p[::-1]]
# 1 assembly
f=page('RS-00','Miniature roller screw, assembly','Quantity: 3 complete sets (also quote 10 and 100)'); ax=view(f,[.04,.40,.56,.55],(-9,24),(-11,13))
body(ax,[(-7,1.5),(22,1.5),(22,-1.5),(-7,-1.5)],'#cfd6e0'); [body(ax,nut(s)) for s in(1,-1)]
body(ax,[(z+.5,y+g['a']) for z,y in mir(rol)],'#f0d9a8')
for z in(.2,9.7): [body(ax,[(z,s*1.575),(z+.3,s*1.575),(z+.3,s*3.05),(z,s*3.05)],'#9fc3e8') for s in(1,-1)]
cl(ax,(-8.5,0),(23.5,0)); note(ax,'RS-01 screw',(-5,1.4),(-8.5,5)); note(ax,'RS-02 nut, 1 off',(3,3.6),(-3,9)); note(ax,'RS-03 roller, 3 off at 120°',(5,2.5),(5,10.5)); note(ax,'RS-04 cage, 2 off',(9.85,2.9),(13.5,8.5)); note(ax,'RS-05 snap ring, 2 off (Ø0.2 spring wire;\nsupplier to detail ring and its seat)',(.1,-3.05),(-8,-8.5)); ax.set_title('Assembly, section through one roller',loc='left',fontsize=13,weight='bold')
f.text(.64,.93,'How it works',fontsize=13,weight='bold',va='top'); f.text(.64,.90,'The nut turns. The screw is held from turning\nand moves along its axis.\n\nThe screw has a 3-start RIGHT-HAND thread.\nNut and rollers have plain ring grooves, NOT threads.\nStarts must equal the number of rollers (3), so that all\nthree identical rollers mesh together.\n\nNo timing gears.',va='top',linespacing=1.4)
f.text(.64,.66,'Working conditions',fontsize=13,weight='bold',va='top'); [(f.text(.64,.625-.025*i,x,va='top'),f.text(.80,.625-.025*i,y,va='top')) for i,(x,y) in enumerate((('Travel per nut turn, no slip','0.702 mm along the axis'),('Stroke','16 mm'),('Working load','360 N'),('Peak load','480 N, either direction'),('Nut speed','up to 11,500 rpm, unloaded'),('Calculated contact pressure','3.6 GPa peak at 480 N')))]
f.text(.04,.37,'General requirements (apply to all sheets)',fontsize=13,weight='bold',va='top')
f.text(.04,.34,'''1.  Untoleranced sizes: ISO 2768-fH. Break edges 0.05 max. No burrs on groove flanks.
2.  Screw, nut and rollers: 100Cr6 (AISI 52100), through hardened 60 to 63 HRC. Supplier may offer an equal bearing steel.
3.  Groove and thread flanks ground or lapped after hardening, Ra 0.1 max.
4.  Groove position error, any groove to best-fit pitch: 0.0015 max target. State what you can hold. This matters more than absolute pitch.
5.  The three rollers of one set: pitch diameters matched within 0.001. Select rollers to reach the axial play below.
6.  Assembled axial play, nut to screw: 0.005 to 0.050. Turning must feel smooth over the full thread, by hand, unloaded.
7.  Assemble with a light film of bearing grease. No PTFE or MoS2 additives: the drive relies on rolling grip at the nut.
8.  Assembly order: place each roller in the bore and move it outwards into the nut grooves, fit cages and snap rings, then turn the screw in.
9.  Supply: inspection report with measured pitch diameters, groove positions, hardness and axial play for each set. Mark sets 1, 2, 3.''',va='top',linespacing=1.55)
# 2 screw
f=page('RS-01','Screw, 3-start','100Cr6, 60-63 HRC on thread. Lower M3 end: 45 HRC max   Qty 1 per set'); ax=view(f,[.04,.45,.92,.5],(-4,96),(-15,17))
body(ax,[(0,1.4),(.2,1.5),(89.5,1.5),(90,1.1),(90,-1.1),(89.5,-1.5),(.2,-1.5),(0,-1.4)]); [ax.plot([50+x+.52,50+x],[-1.5,1.5],color=K,lw=.35) for x in np.arange(0,39,P)]; [ax.plot([0,8],[y,y],color=K,lw=.6,ls='--') for y in(1.25,-1.25)]; ax.plot([8,8],[-1.5,1.5],color=K,lw=.8); body(ax,[(30,1.25),(36,1.25),(36,-1.25),(30,-1.25)],'#c4ccd8'); cl(ax,(-3,0),(93,0))
dim(ax,(0,-1.5),(90,-1.5),(0,-10),'90 ±0.2'); dim(ax,(50,1.5),(90,1.5),(0,5),'40 min full thread'); dim(ax,(0,1.5),(8,1.5),(0,5),'8'); dim(ax,(0,-1.5),(30,-1.5),(0,-5),'30'); dim(ax,(30,-1.5),(36,-1.5),(0,-5),'6'); note(ax,'M3 x 0.5 - 6g',(4,1.4),(-2,13)); note(ax,'2 flats, 2.5 ±0.02 across',(33,1.2),(27,11)); note(ax,'Ø3.000 / 2.990 plain shank',(43,1.5),(40,14.5)); note(ax,'3-start right-hand thread, groove profile on RS-10\nPitch 0.348, thread lead 1.044 (3 x 0.348)',(56,1.4),(56,12)); note(ax,'0.5 x 45° lead-in',(89.8,1.3),(84,16.2))
f.text(.05,.40,'Notes',fontsize=13,weight='bold',va='top'); f.text(.05,.37,'1.  Thread crest diameter 3.000 / 2.990. Pitch diameter 2.860 ±0.003. Root diameter 2.704 max.\n2.  The three starts equally spaced: 0.348 ±0.0015 between neighbouring starts.\n3.  Thread axis to shank axis: runout 0.01 max. Straightness 0.02 over the full length.\n4.  Thread end next to the shank: normal grinding run-out, inside the plain shank zone, 3 max.',va='top',linespacing=1.6)
# 3 nut roller cage
f=page('RS-02 / 03 / 04','Nut, roller and cage','Nut and roller: 100Cr6, 60-63 HRC. Cage: PEEK or bronze   Qty 1 / 3 / 2 per set'); ax=view(f,[.04,.42,.45,.53],(-7,19),(-11,11))
[body(ax,nut(s)) for s in(1,-1)]; cl(ax,(-2,0),(14.5,0)); [ax.plot([x,x],[-3.1,3.1],color=K,lw=.5) for x in(0,.5,9.7,12.2)]
dim(ax,(0,-3.8),(12.2,-3.8),(0,-5.6),'12.2 ±0.02'); dim(ax,(0,-3.8),(10.2,-3.8),(0,-3.6),'10.2 ±0.01'); dim(ax,(0,3.8),(0,-3.8),(-3.4,0),'Ø7.6 g6',rot=90); dim(ax,(12.2,5.9),(12.2,-5.9),(3.6,0),'Ø11.8 ±0.02',rot=90); dim(ax,(12.2,3.1),(12.2,-3.1),(1.6,0),'Ø6.2 H8',rot=90); dim(ax,(0,3.8),(.5,3.8),(0,1.6),''); ax.text(-.1,5.8,'0.5 ±0.02',ha='right'); dim(ax,(9.7,5.9),(12.2,5.9),(0,1.8),'2.5'); note(ax,'26 ring grooves, profile on RS-10\ncrest Ø5.720, pitch Ø5.860 ±0.004,\nroot Ø6.016 min',(4.5,2.9),(-1,9.2)); ax.text(1.2,-1.6,'3 holes Ø1.0 H8 in flange on Ø10.2,\nequally spaced (flange side)',fontsize=9.5,color=G,ha='left'); ax.set_title('RS-02 nut',loc='left',fontsize=13,weight='bold')
ax=view(f,[.50,.62,.47,.33],(-3,13),(-3.6,3.6)); body(ax,mir(rol)); cl(ax,(-1,0),(10.4,0)); dim(ax,(0,-.8),(9.2,-.8),(0,-1.2),'9.2 +0 / -0.02'); dim(ax,(-.28,-.3),(9.48,-.3),(0,-2.7),'9.76'); dim(ax,(-.28,.3),(-.28,-.3),(-1.1,0),'Ø0.6 h7',rot=90); note(ax,'26 ridges, profile on RS-10. Crest Ø1.640, pitch Ø1.500 ±0.002, root Ø1.320',(4.5,.8),(-1.5,2.2)); dim(ax,(9.2,.8),(9.2,-.8),(1.6,0),'Ø1.64',rot=90); ax.set_title('RS-03 roller, 3 identical',loc='left',fontsize=13,weight='bold')
ax=view(f,[.50,.20,.30,.38],(-5,7),(-5,5)); ax.add_patch(Circle((0,0),3.05,fc=H,ec=K)); ax.add_patch(Circle((0,0),1.575,fc='white',ec=K)); [ax.add_patch(Circle((2.18*np.cos(a),2.18*np.sin(a)),.32,fc='white',ec=K)) for a in np.radians([90,210,330])]; ax.add_patch(Circle((0,0),2.18,fill=False,ec=G,lw=.7,ls='-.')); note(ax,'Ø6.10 +0 / -0.03',(2.6,1.6),(3.3,3.4)); note(ax,'Ø3.15 +0.05 / 0',(1.55,.1),(3.6,.6)); note(ax,'3 x Ø0.64 +0.02 / 0\non Ø4.36 ±0.01, 120° apart',(2.15,-1.2),(3.4,-2.7)); ax.text(3.3,-4.2,'Thickness 0.30 ±0.01'); ax.set_title('RS-04 cage',loc='left',fontsize=13,weight='bold')
f.text(.05,.38,'Notes',fontsize=13,weight='bold',va='top'); f.text(.05,.35,'1.  Nut grooves are closed rings, not a thread. Their middle plane\n     is 5.1 from the open end.\n2.  Nut bore to outside Ø7.6: runout 0.01 max.\n     Flange face to bore axis: square within 0.01.\n3.  The nut is one piece. Rollers enter through the bore.\n4.  Roller: pitch diameter to spigots runout 0.003 max.\n5.  Roller grooves are closed rings, not a thread.',va='top',linespacing=1.6)
# 4 profile
f=page('RS-10','Groove profiles, enlarged','Applies to RS-01, RS-02 and RS-03'); 
def prof(ax,r,s,rf,thin,title,labels):
    from math import sqrt
    z=np.linspace(-1.25*P,1.25*P,2600); q=np.abs((z+P/2)%P-P/2); z0=P/4-thin/2; S=sqrt(.5); y=(z0-q) if rf is None else np.where(q<z0-rf*S,h,-rf*S+np.sqrt(np.maximum(rf**2-(q-z0+rf*S)**2,0))); y=np.clip(y,-h-rt,h)
    ax.fill_between(z,y,-.26,color=H); ax.plot(z,y,color=K); ax.axhline(0,color=G,lw=.8,dashes=(12,3,2,3)); ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-.62,.80); ax.set_ylim(-.36,.34); ax.set_title(title,loc='left',fontsize=13,weight='bold')
    dim(ax,(0,h),(P,h),(0,.12),'pitch 0.348'); dim(ax,(-P/4+thin/2-P*0,0),(P/4-thin/2,0),(0,-.17),f'{P/2-thin:.3f} +0 / -0.004'); dim(ax,(.45,0),(.45,h),(.08,0),''); ax.text(.55,h/2,'0.070',va='center'); dim(ax,(.45,0),(.45,-h-rt),(.08,0),''); ax.text(.55,-h/2-.01,'0.078 min' if rf is None else '0.090',va='center'); ax.text(-.60,-.31,labels,fontsize=10.5,va='center'); ax.text(-.60,.012,'pitch line',fontsize=9,color=G); ax.text(-.02,.03,'45°',fontsize=9.5,ha='center',va='center')
prof(f.add_axes([.04,.54,.44,.40]),0,1,None,0,'Screw (axial section, thread ridge)','Straight flanks, 90° included angle. Metal is below the line.')
prof(f.add_axes([.51,.54,.44,.40]),0,1,None,0,'Nut (ring ridge, bore side up)','Straight flanks, 90° included angle. Metal is below the line.')
prof(f.add_axes([.04,.13,.44,.40]),0,1,1.5,.02,'Roller (ring ridge)','Flanks convex, arc radius R1.5 ±0.2, 45° tangent at the pitch line.')
f.text(.54,.49,'Notes',fontsize=13,weight='bold',va='top'); f.text(.54,.46,'1.  45° flank angle: ±0.5°.\n2.  Working flanks: Ra 0.1 max. Root and crest: Ra 0.4.\n3.  Root corners R0.02 max; crest corners broken 0.01 max.\n4.  Roller ridges are 0.020 thinner than half the pitch.\n     This gives the running clearance.\n5.  Calculated clearance on every roller is about 0.005\n     at each flank, using the true 3D thread shape.\n6.  Supplier may propose a different groove form if contact\n     pressure at 480 N stays at or below 3.6 GPa.',va='top',linespacing=1.6)
with PdfPages('rfq/RS-00_drawings.pdf') as pdf:
    for i,f in enumerate(pages): pdf.savefig(f); f.savefig(f'/tmp/p{i+1}.png',dpi=85)
