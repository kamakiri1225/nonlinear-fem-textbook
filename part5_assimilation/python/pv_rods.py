"""ParaView：OpenFOAM で計算した 3 本の丸棒（正解・計算だけ・同化あり）を並べて描く。文字は rods_movie.py で足す。
  pvbatch pv_rods.py <results フォルダ> <出力フォルダ> [時刻 ...]"""
import sys, os
from paraview.simple import *
import paraview.simple
paraview.simple._DisableFirstRenderCameraReset()
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); times = [float(t) for t in sys.argv[3:]] or [30. * i for i in range(31)]
SIZE = [1600, 600]; v = CreateRenderView(ViewSize=SIZE); v.UseColorPaletteForBackground = 0; v.Background = [1, 1, 1]; v.OrientationAxesVisibility = 0
v.CameraParallelProjection = 1; v.CameraFocalPoint = [.15, 0, 0]; v.CameraPosition = [-.03, -1.2, .5]; v.CameraViewUp = [0, 0, 1]; v.CameraParallelScale = .0685
c = GetColorTransferFunction("T"); c.ApplyPreset("Turbo", True); c.RescaleTransferFunction(20, 46); shown = []
for k, z in (("truth", .046), ("model_only", 0.), ("with_da", -.046)):
    f = OpenFOAMReader(FileName=f"{src}/{k}/openfoam_time_dirs/case.foam"); f.MeshRegions = ["internalMesh"]; f.CellArrays = ["T"]; f.Createcelltopointfiltereddata = 0
    b = MergeBlocks(Input=f); q = Transform(Input=b); q.Transform = "Transform"; q.Transform.Scale = [1, 2, 2]; q.Transform.Translate = [0, 0, z]
    d = Show(q, v); d.Representation = "Surface" if out.endswith("plain") else "Surface With Edges"; d.EdgeColor = [.45, .45, .45]; d.LineWidth = 1; ColorBy(d, ("CELLS", "T")); d.LookupTable = c; d.SetScalarBarVisibility(v, False); d.Ambient = .65; d.Diffuse = .4; shown.append((k, f, b))
c.RescaleTransferFunction(20, 46)
for t in times:
    v.ViewTime = t; Render(v); SaveScreenshot(f"{out}/r{int(t):04d}.png", v, ImageResolution=SIZE)
