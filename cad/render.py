"""Offscreen renders. usage: render.py p16|g16 cutaway|exploded|outside"""
import sys,json,importlib,vtk,numpy as np,cadquery as cq
w_,view=sys.argv[1:3]; B=importlib.import_module(dict(p16='build',g16='build_g16',l16='build_l16')[w_]); P,LT=B.P,B.LT
ren=vtk.vtkRenderer(); ren.SetBackground(1,1,1);
col=dict(Al=(.80,.82,.85),NO20=(.42,.47,.55),Cu=(.85,.47,.2),N45SH=(.2,.35,.75),AlNiCo=(.55,.25,.6),FR4=(.1,.5,.25),hardened=(.88,.72,.30))
keep={'screw','rod',*[n for n in P if n.startswith('rollers')],'sun_gear','planets_x3','gearbox_22to1','motor_shaft','encoder_magnet','coupler'}; box=cq.Workplane('XY',origin=(0,0,-10)).rect(20,20,centered=False).extrude(80)
# exploded groups along the axis, front to back
G=[('front_cap_loadcell',),('screw','rod','nut_carrier',*[n for n in P if n.startswith('rollers')]),('thrust_pair','nut_radial_bearing','nut_bearing_carrier'),('planets_x3','ring_gear'),('front_bulkhead','rotor_bearing_front'),('sun_gear','rotor_tube','magnets_N','magnets_S'),('stator','coils'),('rear_bulkhead','rotor_bearing_rear'),('latch_disc',),('latch_magnet','latch_pole','latch_yoke','latch_coil'),('encoder_cover',)]
if w_=='l16': G=[('frame_tube','front_bush'),('nut','push_tube'),('screw',),('coupler',),('thrust_bearing','bearing_seat'),('gearbox_22to1',),('adapter',),('motor_shaft','stator','coils'),('bell','magnets'),('encoder_magnet','encoder_board')]
shift={}; pos=0.
if view=='exploded':
    for g in G:
        bb=[x.BoundingBox() for n in g for x in P[n][0].vals()]; a,b=min(x.zmin for x in bb),max(x.zmax for x in bb)
        for n in g: shift[n]=pos-a
        pos+=b-a+5
for n,(s,m,_) in P.items():
    if view=='exploded' and n not in shift: continue
    b=cq.Workplane(obj=cq.Compound.makeCompound(s.vals()))
    if view=='cutaway' and n not in keep: b=b.cut(box)
    for sh in b.vals():
        v,t=sh.tessellate(.015,.12)
        if not v: continue
        pd=vtk.vtkPolyData(); p=vtk.vtkPoints(); [p.InsertNextPoint(x.x,x.y,x.z+shift.get(n,0)) for x in v]; c=vtk.vtkCellArray()
        for q in t: c.InsertNextCell(3,q)
        pd.SetPoints(p); pd.SetPolys(c); nf=vtk.vtkPolyDataNormals(); nf.SetInputData(pd); nf.SetFeatureAngle(30); nf.SplittingOn(); nf.ConsistencyOn()
        mp=vtk.vtkPolyDataMapper(); mp.SetInputConnection(nf.GetOutputPort()); mp.ScalarVisibilityOff(); a=vtk.vtkActor(); a.SetMapper(mp)
        k=(.8,.25,.22) if n=='magnets_S' else next((x for y,x in col.items() if m.startswith(y)),(.68,.69,.72)); q=a.GetProperty(); q.SetColor(*k); q.SetSpecular(.35); q.SetSpecularPower(25); q.SetAmbient(.22); ren.AddActor(a)
w=vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetMultiSamples(8); w.SetSize(2000,700 if view=='exploded' else 1100); w.AddRenderer(ren); cam=ren.GetActiveCamera(); cam.SetViewUp(0,1,0)
L=pos if view=='exploded' else LT; d=np.array([70,42,-28.]); d=d/np.linalg.norm(d); f=np.array([0,0,L/2-(0 if view=='exploded' else 3)]); cam.SetFocalPoint(*f); cam.SetPosition(*(f+d*300)); cam.ParallelProjectionOn(); cam.SetParallelScale(L*.19 if view=='exploded' else 16*max(1,LT/41.5)); ren.ResetCameraClippingRange(); w.Render()
f=vtk.vtkWindowToImageFilter(); f.SetInput(w); f.Update(); o=vtk.vtkPNGWriter(); o.SetFileName(f'../results/fig/{w_}_{view}.png'); o.SetInputConnection(f.GetOutputPort()); o.Write()

# screen position (px, y down) of any model point, for dimension overlays (dims.py)
RAD=9 if w_=='l16' else 8
def scr(x,y,z): ren.SetWorldPoint(x,y,z,1); ren.WorldToDisplay(); q=ren.GetDisplayPoint(); return [q[0],w.GetSize()[1]-q[1]]
sd=np.cross([0,0,1],d); sd/=np.linalg.norm(sd); sd=sd if scr(*(RAD*sd))[1]<scr(*(-RAD*sd))[1] else -sd       # silhouette direction, up on screen
Z=np.arange(-10,L+30,.05); json.dump(dict(top=[scr(RAD*sd[0],RAD*sd[1],z) for z in Z],bot=[scr(-RAD*sd[0],-RAD*sd[1],z) for z in Z],axis=[scr(0,0,z) for z in Z],rtop=[scr(1.5*sd[0],1.5*sd[1],z) for z in Z],rbot=[scr(-1.5*sd[0],-1.5*sd[1],z) for z in Z],z0=-10,dz=.05,shift=shift,groups=[[g[0],pos_] for g,pos_ in zip(G,[shift.get(g[0]) for g in G])]),open(f'/tmp/{w_}_{view}.json','w'))
