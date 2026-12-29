"""Manufacturable G16 roller screw. mm, N, MPa.
Fault found: a helical screw needs roller i shifted by starts*P*i/n along the axis; a ring-grooved nut holds all rollers level.
Both hold only if the shift is a whole number of pitches, so starts must be a multiple of the number of rollers.
1 start with 7 rollers (old model) clashes. n starts with n identical rollers meshes."""
import json,numpy as np; from mech import hertz
LEAD=.702; OD=3.0; S45=np.sin(np.pi/4); RLEN=9.2; G=json.load(open('results/g_final.json')); F80=G['screw']['rated_tip_N']*357/60
def geo(n=3,ra=.75,h=.065,Rf=1.5,root=.02,thin=.012,starts=None):
    rs=OD/2-h; a=rs+ra; rn=a+ra; k=rn/(2*a); s=n if starts is None else starts; P=LEAD/k/s
    return dict(n=n,starts=s,rs=rs,ra=ra,rn=rn,a=a,h=h,P=P,Rf=Rf,root=root,thin=thin,grooves=int(RLEN/P),lead=s*P*k,orbit_ratio=k)
def stress(g,F,share=2.):
    m=g['n']*g['grooves']; N=share*F/m/S45; o=dict(contacts=m)
    for z,k in(('screw',S45/g['ra']+S45/g['rs']),('nut',S45/g['ra']-S45/g['rn'])):
        p,x,y=hertz(N,k*1e3,1e3/g['Rf']); fl=(x if k<1/g['Rf'] else y) if False else (x if k>1/g['Rf'] else y); o[z]=dict(p0_GPa=float(p/1e9),along_flank_um=float(fl*1e6))   # long axis lies along the lower curvature
    return o
def vee(z,P,r,h,root,thin=0,Rf=None):       # ridge profile about z=0; Rf = convex flank
    z=np.abs((z+P/2)%P-P/2); z0=P/4-thin/2
    if Rf is None: y=r+z0-z
    else: cx=z0-Rf*S45; y=r-Rf*S45+np.sqrt(np.maximum(Rf**2-(z-cx)**2,0)); y=np.where(z<cx,r+h,y)
    return np.clip(y,r-h-root,r+h)
def screw_gap(g,i,th=None,dz=0.):              # min normal gap, roller i against the true 3D helical thread
    P,n=g['P'],g['n']; th=2*np.pi*i/n if th is None else th; z=np.linspace(-P,P,1201); ph=np.radians(np.linspace(-45,45,721))[:,None]
    R=vee(z,P,g['ra'],g['h'],g['root'],g['thin'],g['Rf'])[None]; x,y=g['a']-R*np.cos(ph),R*np.sin(ph); r,t=np.hypot(x,y),np.arctan2(y,x)
    return float(((r-vee(z[None]+dz+P/2-g['starts']*P*(th+t)/2/np.pi,P,g['rs'],g['h'],g['root'],0))*S45).min())
def nut_gap(g):
    P=g['P']; z=np.linspace(-P,P,4001); return float(((g['rn']*2-vee(z+P/2,P,g['rn'],g['h'],g['root'],0)-0-(g['a']+vee(z,P,g['ra'],g['h'],g['root'],g['thin'],g['Rf'])))*S45).min())
def backlash(g):                               # axial play screw to roller
    d=np.linspace(-.03,.03,61); ok=[x for x in d if screw_gap(g,0,dz=x)>=-1e-5]; return max(ok)-min(ok) if ok else 0.
if __name__=='__main__':
    old=dict(geo(7,.75,.13,3.,starts=1)); old['P']=1.053; print('old 1-start/7-roller overlap um',[round(-1e3*screw_gap(old,i)) for i in range(7)])
    print('n  h   Rf   P    contacts  p0s  p0n  along-flank um s/n (room um) traction')
    for n in(3,4,5):
        for f in(.70,.80):
            for Rf in(.8,1.5,3.):
                P=LEAD/.67/n; h=round(f*P/4,3); g=geo(n,h=h,Rf=Rf); s=stress(g,F80); print(n,h,Rf,f"{g['P']:.3f}",s['contacts'],*(f"{s[z]['p0_GPa']:.2f}" for z in('screw','nut')),*(f"{s[z]['along_flank_um']:.0f}" for z in('screw','nut')),f"({h/S45*1e3:.0f})",f"{LEAD/2/np.pi/.78/g['rn']*S45:.3f}")
    for thin in(0,.006,.012,.02): g=geo(thin=thin); print('thin',thin,'screw gap um',[round(1e3*screw_gap(g,i),1) for i in range(3)],'nut',round(1e3*nut_gap(g),1),'axial play um',round(1e3*backlash(g)))
