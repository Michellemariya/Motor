"""Offscreen cutaway render of the cartridge."""
import vtk,numpy as np,cadquery as cq
from build import P,LT
from vtk.util.numpy_support import numpy_to_vtk
ren=vtk.vtkRenderer(); ren.SetBackground(1,1,1)
col=dict(Al=(.80,.82,.85),NO20=(.42,.47,.55),Cu=(.85,.47,.2),N45SH=(.2,.35,.75),AlNiCo=(.55,.25,.6),FR4=(.1,.5,.25))
keep={'screw','rod','rollers_x7'}
box=cq.Workplane('XY',origin=(0,0,-10)).rect(20,20,centered=False).extrude(70)
for n,(s,m,_) in P.items():
    b=cq.Workplane(obj=cq.Compound.makeCompound(s.vals()))
    if n not in keep: b=b.cut(box)
    for sh in b.vals():
        v,t=sh.tessellate(.02,.15); 
        if not v: continue
        pd=vtk.vtkPolyData(); p=vtk.vtkPoints(); [p.InsertNextPoint(*x.toTuple()) for x in v]; c=vtk.vtkCellArray()
        for q in t: c.InsertNextCell(3,q)
        pd.SetPoints(p); pd.SetPolys(c); nf=vtk.vtkPolyDataNormals(); nf.SetInputData(pd); nf.SetFeatureAngle(30); nf.SplittingOn()
        mp=vtk.vtkPolyDataMapper(); mp.SetInputConnection(nf.GetOutputPort()); a=vtk.vtkActor(); a.SetMapper(mp)
        k=(.8,.25,.22) if n=='magnets_S' else next((x for y,x in col.items() if m.startswith(y)),(.68,.69,.72)); a.GetProperty().SetColor(*k); a.GetProperty().SetSpecular(.25); a.GetProperty().SetAmbient(.25); ren.AddActor(a)
w=vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetMultiSamples(8); w.SetSize(1800,1000); w.AddRenderer(ren)
cam=ren.GetActiveCamera(); cam.SetFocalPoint(0,0,LT/2-3); cam.SetPosition(70,60,LT/2-25); cam.SetViewUp(0,1,0); cam.SetViewAngle(24); ren.ResetCameraClippingRange(); w.Render()
f=vtk.vtkWindowToImageFilter(); f.SetInput(w); f.Update(); o=vtk.vtkPNGWriter(); o.SetFileName('../results/fig/cutaway.png'); o.SetInputConnection(f.GetOutputPort()); o.Write()
