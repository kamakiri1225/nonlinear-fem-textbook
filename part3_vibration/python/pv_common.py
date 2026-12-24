"""ParaView の共通部品（第1部 第6章から使う）。pvbatch の中で読み込む"""
import os
import paraview.simple
from paraview.simple import *
paraview.simple._DisableFirstRenderCameraReset()
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def view(size, focal, pos, scale, up=(0, 0, 1)):
    v = CreateRenderView(ViewSize=list(size))
    v.UseColorPaletteForBackground = 0; v.Background = [1, 1, 1]; v.OrientationAxesVisibility = 0
    v.CameraParallelProjection = 1; v.CameraViewUp = list(up)
    v.CameraFocalPoint = list(focal); v.CameraPosition = list(pos); v.CameraParallelScale = scale
    SetActiveView(v)
    return v


def color(d, name, lo, hi, edges=True, preset="Cool to Warm"):
    d.Representation = "Surface With Edges" if edges else "Surface"; d.EdgeColor = [.25, .25, .25]
    d.Ambient = .55; d.Diffuse = .45
    ColorBy(d, ("POINTS", name))
    c = GetColorTransferFunction(name); c.ApplyPreset(preset, True); c.RescaleTransferFunction(lo, hi)
    d.LookupTable = c; d.SetScalarBarVisibility(GetActiveView(), False)


def warp(src, scale, vec="u"):
    w = WarpByVector(Input=src); w.Vectors = ["POINTS", vec]; w.ScaleFactor = scale
    return w


def shot(v, path, size):
    Render(v); SaveScreenshot(path, v, ImageResolution=list(size))
