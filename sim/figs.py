import os; os.environ['DESIGN']='g16'
import json,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from emfem import Motor; from design import DES
INK,SEC,A,B,C3='#191919','#666666','#257de0','#f47230','#00b894'; J=lambda f:json.load(open(f'results/{f}.json')); O='results/fig/'
plt.rcParams.update({'font.size':10,'axes.edgecolor':'#cccccc','axes.labelcolor':SEC,'xtick.color':SEC,'ytick.color':SEC,'text.color':INK,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':170,'axes.titlesize':11,'axes.titlelocation':'left'})
r2,g=J('r2_final'),J('g_final')
R=[('Inspire RH56DFX finger',10,0),('Unitree Dex5-1',10,0),('Zhaowei DM17 (upper value)',12,0),('ILDA hand, stretched pose',28,0),('ILDA hand, bent pose',34,0),('Human index, max (typical 50-60)',55,0)]+[(n,d['p50'],d) for n,d in(('P16 gearless, continuous',r2['MC_P16']['continuous_N']),('P16 gearless, peak',r2['MC_P16']['peak_N']),('G16 geared, continuous',g['continuous_N']),('G16 geared, peak',g['peak_N']))]
f,ax=plt.subplots(figsize=(8,4.6)); y=np.arange(len(R))[::-1]; ax.barh(y,[r[1] for r in R],height=.55,color=[B if r[2] else A for r in R])
for yy,r in zip(y,R):
    ax.text(r[1]+1,yy+(.42 if r[2] else 0),f'{r[1]:.0f}',va='center')
    if r[2]: ax.plot([r[2]['p5'],r[2]['p95']],[yy,yy],color=INK,lw=1.2)
ax.set_yticks(y,[r[0] for r in R]); ax.set_xlabel('Fingertip force (N). Black line = 5th to 95th percentile of simulated builds'); ax.tick_params(length=0); ax.set_xlim(0,138)
ax.legend([plt.Rectangle((0,0),1,1,color=A),plt.Rectangle((0,0),1,1,color=B)],['Published figure','This project, simulated, not yet built'],frameon=False,loc='upper right'); f.tight_layout(); f.savefig(O+'market.png'); plt.close()
# press and hold
L=np.loadtxt('results/g16_dyn_force_60_motor.csv',delimiter=','),np.loadtxt('results/g16_dyn_force_60_latch.csv',delimiter=','); f,ax=plt.subplots(2,1,figsize=(8,4.8),sharex=True)
for l,c,n,ls in zip(L,(A,B),('motor holds','latch holds, motor off'),('-',(0,(4,3)))): ax[0].plot(l[:,0],l[:,1],color=c,lw=2,ls=ls,label=n); ax[1].plot(l[:,0],np.maximum(l[:,8],0),color=c,lw=2,ls=ls)
ax[0].set_title('G16 finger pressing to 60 N, then holding (simulated)'); ax[0].set_ylabel('Tip force (N)'); ax[1].set_ylabel('Power, both motors (W)'); ax[1].set_xlabel('Time (s)'); ax[0].legend(frameon=False,loc='lower right'); [(a.axvline(.4,color='#bbb',lw=1),a.grid(axis='y',color='#eee')) for a in ax]; ax[1].text(.41,ax[1].get_ylim()[1]*.85,'latch pulse',color=SEC); f.tight_layout(); f.savefig(O+'dynamics.png'); plt.close()
# closing
l=np.loadtxt('results/g16_dyn_speed.csv',delimiter=','); f,ax=plt.subplots(2,1,figsize=(8,4.8),sharex=True)
for k,c,n in((1,A,'MCP (knuckle)'),(2,B,'PIP (middle joint)')): ax[0].plot(l[:,0],l[:,k],color=c,lw=2,label=n); ax[1].plot(l[:,0],l[:,k+2]/1e3,color=c,lw=2)
ax[0].set_title('G16 finger closing fully (simulated)'); ax[0].set_ylabel('Joint angle (deg)'); ax[1].set_ylabel('Motor speed (1000 rpm)'); ax[1].set_xlabel('Time (s)'); ax[0].legend(frameon=False,loc='lower right'); [a.grid(axis='y',color='#eee') for a in ax]; f.tight_layout(); f.savefig(O+'closing.png'); plt.close()
# heat vs force, both designs, nominal friction
dp,dg=J('design_torque'),J('g16_design_torque'); f,ax=plt.subplots(figsize=(8,4.2)); kp=.669*2*np.pi/.4e-3/(357/60); kg=.780*.9*2*np.pi*(102/33)/.702e-3/(357/60)
for d,k,c,n in((dp,kp,A,'P16 gearless'),(dg,kg,B,'G16 geared')): x=np.array([[q['T_mNm']*1e-3*k,q['Pcu_W']] for q in d['curve']]); X=np.r_[0,x[:,0]]; Y=np.r_[0,x[:,1]]; t=np.linspace(0,110,200); s=np.interp(t,X,np.sqrt(Y))**2; ax.plot(t,s,color=c,lw=2,label=n); q=np.interp(60,X,np.sqrt(Y))**2; ax.plot(60,q,'o',color=c,ms=8,mec='white',mew=2); ax.annotate(f'{q:.1f} W',(60,q),xytext=(-8,8),textcoords='offset points',ha='right')
ax.axvspan(50,60,color='#f0f0f0',zorder=0); ax.text(55,27.5,'human\nmaximum',ha='center',va='top',color=SEC); ax.set_xlim(0,110); ax.set_ylim(0,28); ax.set_title('Motor heat needed to make fingertip force (nominal, pinch)'); ax.set_xlabel('Fingertip force (N)'); ax.set_ylabel('Copper heat, PIP motor (W)'); ax.grid(axis='y',color='#eee'); ax.legend(frameon=False,loc='upper left'); f.tight_layout(); f.savefig(O+'heat.png'); plt.close()
# spread
v=np.load('results/g16_mc_peak.npy'); f,ax=plt.subplots(figsize=(8,3.6)); ax.hist(v,bins=np.arange(40,171,3),color=B,rwidth=.88); ax.axvline(60,color=INK,lw=1.2); ax.axvline(34,color=INK,lw=1.2,ls=':'); t=ax.get_ylim()[1]; ax.text(61,t*.95,'60 N target'); ax.text(35,t*.95,'34 N ILDA'); ax.set_xlim(28,170); ax.set_yticks([]); ax.spines['left'].set_visible(False); ax.set_title('Peak force across 20,000 simulated G16 builds'); ax.set_xlabel('Peak fingertip force (N)'); f.tight_layout(); f.savefig(O+'spread.png'); plt.close()
# field
M=Motor(**DES,nt=480); M.offset(); NI=M.NI_for_J(20e6); M.solve(0,M.currents(NI,0)); f,ax=plt.subplots(figsize=(5.6,4.8)); t=ax.tripcolor(M.X*1e3,M.Y*1e3,M.tri,facecolors=np.hypot(M.Bx,M.By),cmap='Blues',vmin=0,vmax=2); ax.tricontour(M.X*1e3,M.Y*1e3,M.tri,M.Az,24,colors='#444444',linewidths=.4); ax.set_aspect('equal'); ax.set_xlim(-8,8);ax.set_ylim(-8,8); ax.set_title('G16 motor cross-section, near 60 N'); f.colorbar(t,label='Flux density (T)'); ax.set_xlabel('mm'); f.tight_layout(); f.savefig(O+'field.png')
