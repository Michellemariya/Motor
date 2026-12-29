import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle as R
plt.rcParams.update({'font.size':10}); f,ax=plt.subplots(figsize=(8.5,7),dpi=170); g,s,o,b,y='#c9ced6','#7d8794','#f47230','#257de0','#f2a600'
r=lambda x,yy,w,h,c,z=2:ax.add_patch(R((x,yy),w,h,fc=c,ec='#333',lw=.8,zorder=z))
r(-42,58,84,7,g); r(-46,-52,6,117,g); r(40,-52,6,117,g); r(-60,-58,120,6,g)
ax.add_patch(R((-7,57),14,9,fc='white',ec='none',zorder=3))
r(-11,65,22,5,s,4); r(-14,70,28,7,y,4); r(-6,59,12,11,'#e6cd77',5); r(-1.7,6,3.4,84,s,6)
r(24,66,12,24,b,3); r(27,62,6,4,s,4); ax.plot([14,24],[73.5,73.5],color='#333',lw=1.5); ax.plot([14,24],[71.5,71.5],color='#333',lw=1.5); r(22,70,3,7,y,4)
r(-3,24,33,4,o,5); r(30,20,5,12,b,5); r(35,24,5,4,s,4)
ax.plot([0,0],[6,-6],color='#333',lw=1.5); r(-14,-30,28,24,s); ax.text(0,-18,'0 to 48 kg',ha='center',va='center',color='white',zorder=9); r(-18,-50,36,8,'#eadfcb')
L=lambda t,p,q,ha:ax.annotate(t,p,q,ha=ha,va='center',arrowprops=dict(arrowstyle='-',color='#666',lw=.8),zorder=10)
L('Screw: moves up and down,\ndoes not turn',(-1.7,86),(-52,90),'right'); L('Pulley clamped to nut',(-14,74),(-52,76),'right'); L('Thrust bearing carries the weight\n(its friction is not measured)',(-11,67),(-52,64),'right'); L('Test nut with 7 rollers',(-6,60.5),(-52,50),'right')
L('Geared motor and belt\nturn the nut, 60 rpm',(36,80),(52,84),'left'); L('Load cell reads the push\nneeded to stop the screw turning',(35,30),(52,32),'left'); L('Arm, 50 mm from screw\ncentre to load cell',(14,26),(-52,26),'right'); L('Weights on a low hanger',(-14,-14),(-52,-14),'right'); L('Wood block, gap under 25 mm:\ncatches the weights if the screw breaks',(18,-46),(52,-40),'left')
ax.set_xlim(-122,122); ax.set_ylim(-62,98); ax.set_aspect('equal'); ax.axis('off'); ax.set_title('Screw friction rig (schematic, not to scale)',loc='left'); f.savefig('results/fig/screw_rig.png',bbox_inches='tight')
