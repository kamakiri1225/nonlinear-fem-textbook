"""ParaView：正解との温度の差の大きさを、3 本の丸棒に色で描く。先に kf_errcase.py を流す。  pvbatch pv_kf.py <出力フォルダ> <case.foam> <case.foam> <case.foam>"""
import sys, os
from paraview.simple import *
import paraview.simple
paraview.simple._DisableFirstRenderCameraReset()
out = sys.argv[1]; os.makedirs(out, exist_ok=True); SIZE = [1600, 600]; v = CreateRenderView(ViewSize=SIZE); v.UseColorPaletteForBackground = 0; v.Background = [1, 1, 1]; v.OrientationAxesVisibility = 0
v.CameraParallelProjection = 1; v.CameraFocalPoint = [.15, 0, 0]; v.CameraPosition = [-.03, -1.2, .5]; v.CameraViewUp = [0, 0, 1]; v.CameraParallelScale = .0685
c = GetColorTransferFunction("T"); c.ApplyPreset("Turbo", True); c.RescaleTransferFunction(0, 1)
def read(p): f = OpenFOAMReader(FileName=p); f.MeshRegions = ["internalMesh"]; f.CellArrays = ["T"]; f.Createcelltopointfiltereddata = 0; return MergeBlocks(Input=f)
for p, z in zip(sys.argv[2:], (.046, 0., -.046)):
    g = read(p)
    q = Transform(Input=g); q.Transform = "Transform"; q.Transform.Scale = [1, 2, 2]; q.Transform.Translate = [0, 0, z]
    d = Show(q, v); d.Representation = "Surface"; ColorBy(d, ("CELLS", "T")); d.LookupTable = c; d.SetScalarBarVisibility(v, False); d.Ambient = .65; d.Diffuse = .4
c.RescaleTransferFunction(0, 1)
for t in [5] + list(range(60, 901, 60)) + [450]: v.ViewTime = t; Render(v); SaveScreenshot(f"{out}/e{t:04d}.png", v, ImageResolution=SIZE)
