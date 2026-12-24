"""第5章の結果図（ParaView で形と色だけを描く。文字と色の目盛は ch05_09 で書き足す）
使い方: pvbatch ch05_08_paraview.py"""
import os
import paraview.simple
from paraview.simple import *
paraview.simple._DisableFirstRenderCameraReset()
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES, TMP = R + "/results/ch05/", R + "/results/ch05/_pv/"
os.makedirs(TMP, exist_ok=True)


def view(w, h, focal, pos, scale):
    v = CreateRenderView(ViewSize=[w, h])
    v.UseColorPaletteForBackground = 0; v.Background = [1, 1, 1]; v.OrientationAxesVisibility = 0
    v.CameraParallelProjection = 1; v.CameraViewUp = [0, 1, 0]
    v.CameraFocalPoint = focal; v.CameraPosition = pos; v.CameraParallelScale = scale
    return v


def color(d, name):
    d.Representation = "Surface With Edges"; d.EdgeColor = [.25, .25, .25]
    d.Ambient = .6; d.Diffuse = .4          # 陰で色が暗くなりすぎないように
    ColorBy(d, ("POINTS", name))
    c = GetColorTransferFunction(name); c.ApplyPreset("Cool to Warm", True); c.RescaleTransferFunction(-60, 60)
    d.LookupTable = c; d.SetScalarBarVisibility(GetActiveView(), False)


# 2次元：Python と FrontISTR
for key, f in (("py", "python_cantilever_40x4"), ("fi", "20261222_002_cantilever_q4_40x4")):
    v = view(1600, 400, [50, 0, 0], [50, 0, 100], 13.5); SetActiveView(v)
    w = WarpByVector(Input=XMLUnstructuredGridReader(FileName=[RES + f + ".vtu"]))
    w.Vectors = ["POINTS", "u"]; w.ScaleFactor = 50
    color(Show(w, v), "sx"); Render(v)
    SaveScreenshot(TMP + f"2d_{key}.png", v, ImageResolution=[1600, 400]); Delete(v)

# 立体：斜め上から。線形なので、結果を 0〜1 倍して力を増やす様子を見せる
v = view(1600, 800, [50, 0, 5], [-10, 60, 155], 31); SetActiveView(v)
r = XMLUnstructuredGridReader(FileName=[RES + "20261222_005_cantilever_3d_hex8.vtu"])
o = Show(r, v); o.Representation = "Outline"; o.AmbientColor = o.DiffuseColor = [.4, .4, .4]; o.LineWidth = 3
calc = Calculator(Input=r); calc.ResultArrayName = "sxs"; calc.Function = "sx*1.0"
w = WarpByVector(Input=calc); w.Vectors = ["POINTS", "u"]; w.ScaleFactor = 50
d = Show(w, v)
color(d, "sxs")
for t in range(11):
    calc.Function = f"sx*{t / 10}"; w.ScaleFactor = 5 * t
    Render(v); SaveScreenshot(TMP + f"3d_{t:02d}.png", v, ImageResolution=[1600, 800])
