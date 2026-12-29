"""V3: mesh convergence (slot opening snaps to cells, so bso is chosen to be exactly representable)."""
import json,sys,numpy as np; from emfem import *
o={}
for nt in (240,480,960):
    tau=2*np.pi/12; b=tau*4.95e-3*4/20; m=Motor(nt=nt,bso=b,alpha=1.0); m.offset(); NI=m.NI_for_J(10e6); s=nt//240
    o[nt]=float(m.T_at(NI,(0,2*s)).mean()*1e3)
print(o); json.dump(o,open('results/v3_mesh.json','w'))
