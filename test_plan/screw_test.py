"""Screw friction test for G16. Run from the repo root:
  python test_plan/screw_test.py plan                 decision limits + check that the rig can resolve them (synthetic data)
  python test_plan/screw_test.py analyse data.csv     friction, effective lead and go/derate/stop from real readings
Add 'd=4 l=1' (mm) to analyse a different screw, for example the commissioning ball screw (no G16 verdict then).
CSV columns: specimen,mass_kg,direction(up|down),kind(run|breakaway),cell_g   (one row per averaged reading; zero-load readings use mass_kg=0)
Model: T_up = F/2pi (l + pi d mu),  T_down = F/2pi (l - pi d mu).  Slope against load removes zero offset and load-independent drag."""
import sys,csv,json,numpy as np
G=9.80665; ARM=.050; D=3e-3; L=.702e-3; HANG=.35      # m, m, m, kg of hanger below the nut
def torque(F,mu,d,l=L): return F/2/np.pi*(l+d*np.pi*D*mu)
def fit(rows,D=D):
    out={}
    for sp in sorted({r['specimen'] for r in rows}):
        o={}
        for kind in('run','breakaway'):
            s={}
            for dr in('up','down'):
                q=[(float(r['mass_kg']),float(r['cell_g'])) for r in rows if r['specimen']==sp and r['kind']==kind and r['direction']==dr]
                if len({m for m,_ in q})>=3: m,c=np.array(q).T; s[dr]=np.polyfit(m*G,c*1e-3*G*ARM,1)[0]       # N.m per N
            if len(s)==2: o[kind]=dict(mu=(s['up']-s['down'])/D,lead_mm=np.pi*(s['up']+s['down'])*1e3)
            elif 'up' in s and 'run' in o: o[kind]=dict(mu=(2*np.pi*s['up']*1e3-o['run']['lead_mm'])/1e3/np.pi/D,lead_mm=o['run']['lead_mm'])
        out[sp]=o
    return out
def force_model(mu,n=60000):
    """G16 Monte-Carlo (sim/g_final.py) with screw friction known instead of guessed"""
    g=json.load(open('results/g_final.json')); r=np.random.default_rng(2); Km=g['Km_mNm']*1e-3; u=357/60; f=1/(1+np.pi*D*mu/L)*r.uniform(.84,.94,n)*r.uniform(.90,.97,n)*r.normal(1,.03,n)*2*np.pi/L*102/33/u
    p=Km*r.uniform(.80,1.25,n)*r.normal(1,.02,n)*np.sqrt(r.uniform(.36,.48,n)/.45)*.9959*np.sqrt(g['peak_loss_W'])*f; return np.percentile(p,10),np.median(p),(p>=60).mean()
def limits():
    m=np.linspace(.005,.12,231); q=np.array([force_model(x,15000) for x in m]); mu80=m[np.argmin(abs(q[:,0]-75))]; mu60=m[np.argmin(abs(q[:,0]-60))]; return float(mu80),float(mu60),m,q
def verdict(mu,a,b): return 'GO' if mu<=a else 'DERATE' if mu<=b else 'STOP'
if __name__=='__main__':
    a,b,m,q=limits()
    if sys.argv[1]=='analyse':
        opt={k:float(v) for k,v in(x.split('=') for x in sys.argv[3:])}; own=opt.get('d',3)==3 and opt.get('l',.702)==.702
        for sp,o in fit(list(csv.DictReader(open(sys.argv[2]))),opt.get('d',3)*1e-3).items():
            print(sp,json.dumps(o));
            if 'run' in o and own: p=force_model(o['run']['mu']); print(f"   {verdict(o['run']['mu'],a,b)}: G16 90%-of-builds force {p[0]:.0f} N, median {p[1]:.0f} N")
        sys.exit()
    rng=np.random.default_rng(0); masses=(0,5,10,20,36,48); E={}
    for mu in(.010,.021,.040,.060):
        e=[];le=[]
        for _ in range(400):
            arm=ARM*(1+rng.normal(0,.003)); gain=1+rng.normal(0,.002); ms={k:k*(1+rng.normal(0,.005)) for k in masses}; rows=[]; drag=rng.uniform(0,1e-3)
            for dr,s in(('up',1),('down',-1)):
                for k in masses:
                    for rep in range(3): T=torque((ms[k]+HANG)*G,mu,s)*(1+rng.normal(0,.015))+s*drag; c=T/arm/G*1e3*gain+rng.normal(0,.3)+rng.normal(0,.5); rows.append(dict(specimen='x',mass_kg=k,direction=dr,kind='run',cell_g=c))
            r=fit(rows)['x']['run']; e.append(r['mu']-mu); le.append(r['lead_mm']/L/1e3-1)
        E[mu]=dict(bias=float(np.mean(e)),err95=float(1.96*np.std(e)),lead_err95_pct=float(196*np.std(le)))
    o=dict(go_below_mu=a,stop_above_mu=b,rig_error=E,force_by_mu={str(x):[round(float(v),3) for v in force_model(x)] for x in(.01,.021,.03,.042,.06,.08)},expected_cell_g={f'{k} kg':{str(x):[round(torque((k+HANG)*G,x,s)/ARM/G*1e3,1) for s in(1,-1)] for x in(.01,.021,.04)} for k in masses})
    print(json.dumps(o,indent=1)); json.dump(o,open('test_plan/plan.json','w'),indent=1)
