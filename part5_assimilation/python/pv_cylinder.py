"""ParaView：中空円筒の正解と 5 本のメンバーの固体温度を、2 段 3 列に並べて描く。文字は en_movie.py で足す。
  pvbatch pv_cylinder.py <run_fem_enkf フォルダ> <出力フォルダ>"""
import sys, os
from paraview.simple import *
import paraview.simple
paraview.simple._DisableFirstRenderCameraReset()
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); SIZE = [1600, 1320]; v = CreateRenderView(ViewSize=SIZE); v.UseColorPaletteForBackground = 0; v.Background = [1, 1, 1]; v.OrientationAxesVisibility = 0
c = GetColorTransferFunction("T"); c.ApplyPreset("Turbo", True)
import numpy as np
d = np.array([.62, -.6, .5]); d /= np.linalg.norm(d); right = np.cross([0, 0, 1], d); right /= np.linalg.norm(right); up = np.cross(d, right); f = np.array([0, 0, .05]); v.CameraParallelProjection = 1; v.CameraFocalPoint = list(f); v.CameraPosition = list(f + d); v.CameraViewUp = [0, 0, 1]; v.CameraParallelScale = .152
cal, T0 = [], [20, 46.8, 25.4, 11.0, 17.5, 37.3]          # はじめの一様な温度 [℃]（計算の記録から）
for k, n in enumerate(["truth"] + [f"member_{i:02d}" for i in range(5)]):
    r = OpenFOAMReader(FileName=f"{sys.argv[3]}/{n}/{n}.foam"); r.SkipZeroTime = 0; r.MeshRegions = ["/solid/internalMesh"]; r.CellArrays = ["T"]; r.Createcelltopointfiltereddata = 0
    b = Calculator(Input=MergeBlocks(Input=r)); b.AttributeType = "Cell Data"; b.Function = "T"; b.ResultArrayName = "T"; cal.append(b); q = Transform(Input=b); q.Transform = "Transform"; q.Transform.Translate = list(right * (k % 3 - 1) * .122 + up * (.072 if k < 3 else -.08))
    s = Show(q, v); s.Representation = "Surface"; ColorBy(s, ("CELLS", "T")); s.LookupTable = c; s.SetScalarBarVisibility(v, False); s.Ambient = .6; s.Diffuse = .45
c.RescaleTransferFunction(293.15 - 5, 293.15 + 10)
for t in range(600, -1, -60):
    v.ViewTime = t
    if t == 0:
        for b, x in zip(cal, T0): b.Function = f"T*0+{x + 273.15}"
    Render(v); SaveScreenshot(f"{out}/c{t:04d}.png", v, ImageResolution=SIZE)
