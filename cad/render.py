"""Offscreen renders. usage: render.py p16|g16 cutaway|exploded|outside"""
import sys,importlib,vtk,numpy as np,cadquery as cq
w_,view=sys.argv[1:3]; B=importlib.import_module('build' if w_=='p16' else 'build_g16'); P,LT=B.P,B.LT
ren=vtk.vtkRenderer(); ren.SetBackground(1,1,1);
col=dict(Al=(.80,.82,.85),NO20=(.42,.47,.55),Cu=(.85,.47,.2),N45SH=(.2,.35,.75),AlNiCo=(.55,.25,.6),FR4=(.1,.5,.25),hardened=(.88,.72,.30))
keep={'screw','rod','rollers_x7','sun_gear','planets_x3'}; box=cq.Workplane('XY',origin=(0,0,-10)).rect(20,20,centered=False).extrude(80)
# exploded groups along the axis, front to back
G=[('front_cap_loadcell',),('screw','rod','nut_carrier','rollers_x7'),('thrust_pair','nut_radial_bearing','nut_bearing_carrier'),('planets_x3','ring_gear'),('front_bulkhead','rotor_bearing_front'),('sun_gear','rotor_tube','magnets_N','magnets_S'),('stator','coils'),('rear_bulkhead','rotor_bearing_rear'),('latch_disc',),('latch_magnet','latch_pole','latch_yoke','latch_coil'),('encoder_cover',)]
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
L=pos if view=='exploded' else LT; d=np.array([70,42,-28.]); d=d/np.linalg.norm(d); f=np.array([0,0,L/2-(0 if view=='exploded' else 3)]); cam.SetFocalPoint(*f); cam.SetPosition(*(f+d*300)); cam.ParallelProjectionOn(); cam.SetParallelScale(L*.19 if view=='exploded' else 16); ren.ResetCameraClippingRange(); w.Render()
f=vtk.vtkWindowToImageFilter(); f.SetInput(w); f.Update(); o=vtk.vtkPNGWriter(); o.SetFileName(f'../results/fig/{w_}_{view}.png'); o.SetInputConnection(f.GetOutputPort()); o.Write()
