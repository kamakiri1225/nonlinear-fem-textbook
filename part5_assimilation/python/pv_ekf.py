"""ParaView：熱い棒の温度を、3 本の丸棒に色で描く。先に ekf_calc.py と ekf_figs.py vtk を流す。  pvbatch pv_ekf.py <vtk フォルダ> <出力フォルダ>"""
import sys, os, glob
from paraview.simple import *
import paraview.simple
paraview.simple._DisableFirstRenderCameraReset()
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); SIZE = [1600, 600]; v = CreateRenderView(ViewSize=SIZE); v.UseColorPaletteForBackground = 0; v.Background = [1, 1, 1]; v.OrientationAxesVisibility = 0
v.CameraParallelProjection = 1; v.CameraFocalPoint = [.15, 0, 0]; v.CameraPosition = [-.03, -1.2, .5]; v.CameraViewUp = [0, 0, 1]; v.CameraParallelScale = .0685
c = GetColorTransferFunction("T"); c.ApplyPreset("Turbo", True)
for f in sorted(glob.glob(src + "/truth_*.vtk")):
    t = f[-8:-4]; shown = []
    for k, z in (("truth", .046), ("norad", 0.), ("ekf", -.046)):
        g = LegacyVTKReader(FileNames=[f"{src}/{k}_{t}.vtk"]); q = Transform(Input=g); q.Transform = "Transform"; q.Transform.Scale = [1, 2, 2]; q.Transform.Translate = [0, 0, z]
        d = Show(q, v); d.Representation = "Surface"; ColorBy(d, ("POINTS", "T")); d.LookupTable = c; d.SetScalarBarVisibility(v, False); d.Ambient = .65; d.Diffuse = .4; shown.append((d, q, g))
    c.RescaleTransferFunction(20, 700); Render(v); SaveScreenshot(f"{out}/r{t}.png", v, ImageResolution=SIZE)
    for d, q, g in shown: d.Visibility = 0
