import json,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from emfem import Motor; from design import DES
INK,SEC,A,B='#191919','#666666','#257de0','#f47230'
plt.rcParams.update({'font.size':10,'axes.edgecolor':'#cccccc','axes.labelcolor':SEC,'xtick.color':SEC,'ytick.color':SEC,'text.color':INK,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':170})
r2=json.load(open('results/r2_final.json')); g=lambda k,q:r2[k][q]   # round-2 corrected values
# 1 market
R=[('Inspire RH56DFX finger',10,0),('Unitree Dex5-1',10,0),('Zhaowei DM17 (upper value)',12,0),('ILDA hand, stretched pose',28,0),('ILDA hand, bent pose',34,0),('Human index, max (typical 50-60)',55,0),
   ('P16 gearless, continuous (simulated)',g('MC_P16','continuous_N')['p50'],1),('P16 gearless, peak (simulated)',g('MC_P16','peak_N')['p50'],1),
   ('Geared version, continuous (calculated)',g('MC_geared_latch','continuous_N')['p50'],1),('Geared version, peak (calculated)',g('MC_geared_latch','peak_N')['p50'],1)]
f,ax=plt.subplots(figsize=(8,4.6)); y=np.arange(len(R))[::-1]; ax.barh(y,[r[1] for r in R],height=.55,color=[B if r[2] else A for r in R])
for yy,r in zip(y,R): ax.text(r[1]+1+(0 if not r[2] else 0),yy+(.0 if not r[2] else .42),f'{r[1]:.0f}',va='center')
for yy,k,w in((3,'MC_P16','continuous_N'),(2,'MC_P16','peak_N'),(1,'MC_geared_latch','continuous_N'),(0,'MC_geared_latch','peak_N')): q=g(k,w); ax.plot([q['p5'],q['p95']],[yy,yy],color=INK,lw=1.2)
ax.set_yticks(y,[r[0] for r in R]); ax.set_xlabel('Fingertip force (N). Black line = 5th to 95th percentile of simulated build variation'); ax.tick_params(length=0); ax.set_xlim(0,130)
ax.legend([plt.Rectangle((0,0),1,1,color=A),plt.Rectangle((0,0),1,1,color=B)],['Published figure','This project, not yet built'],frameon=False,loc='upper right'); f.tight_layout(); f.savefig('results/fig/market.png'); plt.close()
# 2 dynamics
f,ax=plt.subplots(2,1,figsize=(8,4.8),sharex=True)
for n,c,l in(('60_motor',A,'motor holds'),('60_latch',B,'latch holds, motor off')):
    L=np.loadtxt(f'results/dyn_force_{n}.csv',delimiter=','); ls='-' if 'motor' in n else (0,(4,3)); ax[0].plot(L[:,0],L[:,1],color=c,lw=2,ls=ls,label=l); ax[1].plot(L[:,0],np.maximum(L[:,8],0),color=c,lw=2,ls=ls,label=l)
ax[0].set_ylabel('Tip force (N)'); ax[1].set_ylabel('Power, both motors (W)'); ax[1].set_xlabel('Time (s)'); ax[0].legend(frameon=False,loc='lower right')
for a in ax: a.axvline(.4,color='#bbbbbb',lw=1); a.grid(axis='y',color='#eeeeee')
ax[1].text(.41,ax[1].get_ylim()[1]*.85,'latch pulse',color=SEC); f.tight_layout(); f.savefig('results/fig/dynamics.png'); plt.close()
# 3 field map
M=Motor(**DES,nt=480); M.offset(); NI=M.NI_for_J(28e6); M.solve(0,M.currents(NI,0)); f,ax=plt.subplots(figsize=(5.6,4.8))
t=ax.tripcolor(M.X*1e3,M.Y*1e3,M.tri,facecolors=np.hypot(M.Bx,M.By),cmap='Blues',vmin=0,vmax=2); ax.tricontour(M.X*1e3,M.Y*1e3,M.tri,M.Az,24,colors='#444444',linewidths=.4); ax.set_aspect('equal'); ax.set_xlim(-8,8);ax.set_ylim(-8,8)
f.colorbar(t,label='|B| (T)'); ax.set_xlabel('mm'); f.tight_layout(); f.savefig('results/fig/field.png'); print('max stator B',np.hypot(M.Bx,M.By)[M.iron_s].max())
