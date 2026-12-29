"""5,000 INR options. usage: lc_cheap.py R_mm lead_mm gear peak_phase_A"""
import os; os.environ['L16VER']='v1'
import sys,json,numpy as np,lc_sim as S; from lc_select import M,screw,TAU,C
R,Ld,N,Ip=map(float,sys.argv[1:5]); S.R=R*1e-3; S.L=Ld*1e-3; S.N=N; ar=S.armR(S.q_pinch()); I=Ip*.866; e2=.75 if N>30 else .80
x=S.dyn.scene(None).replace('<equality>',f'<equality><joint joint1="pip" joint2="mcp" polycoef="0 {C:.5f} 0 0 0" solref="0.0003 1" solimp="0.9995 0.9999 0.0001"/>')
T=1.4*max(.5,.565*(R/12.5)*(2/Ld)*(N/22))+.3; o=S.run(x,0.,S.closing,T,Imax=I,eg=e2); tc=o[np.argmax(o[:,1]>.95*85),0]
n=100000; r=np.random.default_rng(3); kf,mu,eg,el=r.uniform(.65,1,n),r.uniform(.10,.20,n),r.uniform(e2-.10,e2+.08,n),r.uniform(.85,.95,n); K=2*np.pi/S.L*screw(S.D,Ld,15,mu)[2]*el*ar/TAU; T_=M[S.KV]['Kt']*kf*I*N*eg
F=np.minimum(T_,.353)*K; d=dict(R=R,lead=Ld,gear=N,phase_A=Ip,close_s=tc,reached_deg=o[-1,1],p5=np.percentile(F,5),p50=np.median(F),P30=(F>=30).mean(),P20=(F>=20).mean(),gear_mNm_p50=np.median(np.minimum(T_,.353))*1e3)
print(json.dumps(d,default=lambda v:round(float(v),3))); json.dump(d,open(f'results/lc_cheap_{R:g}_{Ld:g}_{N:g}_{Ip:g}.json','w'),default=float)
