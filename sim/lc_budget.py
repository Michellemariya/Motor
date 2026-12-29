"""Budget L16: cheaper 6 A shared controller. Does a longer crank win back the force? usage: lc_budget.py R_mm"""
import os; os.environ['L16VER']='v1'
import sys,json,numpy as np,lc_sim as S; from lc_select import M,screw,TAU,C; R=float(sys.argv[1]); S.R=R*1e-3; ar=S.armR(S.q_pinch())
x=S.dyn.scene(None).replace('<equality>',f'<equality><joint joint1="pip" joint2="mcp" polycoef="0 {C:.5f} 0 0 0" solref="0.0003 1" solimp="0.9995 0.9999 0.0001"/>')
o=S.run(x,0.,S.closing,1.1); tc=o[np.argmax(o[:,1]>.95*85),0]; g=S.run(S.scene(.002),S.q_pinch(),S.griper(30,S.Lin()),.7); e=g[g[:,0]>.6].mean(0)
n=100000; r=np.random.default_rng(3); kf,mu,eg,el=r.uniform(.65,1,n),r.uniform(.10,.20,n),r.uniform(.70,.88,n),r.uniform(.85,.95,n); K=2*np.pi/S.L*screw(S.D,2,15,mu)[2]*el*ar/TAU; d={}
for nm,cap in(('strong_gearbox',.353),('gearbox_59mNm',.059)): F=np.minimum(M[S.KV]['Kt']*kf*5.2*S.N*eg,cap)*K; d[nm]=dict(p5=np.percentile(F,5),p50=np.median(F),P30=(F>=30).mean())
stroke=S.xs(np.radians(85))*1e3; d.update(R=R,close_s=tc,grip30=dict(tip_N=e[6],I_A=e[3],W=e[4]),gear_mNm_30N=TAU*30/ar*S.L/2/np.pi/screw(S.D,2,15,.15)[2]/.9*1e3,stroke=stroke,body_mm=68.7+stroke-S.np.round(12.5*(np.sin(np.radians(45))+np.sin(np.radians(40))),1))
print(json.dumps(d,default=float)); json.dump(d,open(f'results/lc_budget_R{R:g}.json','w'),indent=1,default=float)
