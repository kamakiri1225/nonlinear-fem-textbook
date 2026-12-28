"""第2章、第3章の冒頭の図。アニメーションの最初のコマから、計算を始める前の状態だけを取り出す。  python start_figs.py"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
FIG = Path(__file__).resolve().parents[1] / "fig"
FT = next(p for p in ("C:/Windows/Fonts/meiryob.ttc", "/mnt/c/Windows/Fonts/meiryob.ttc") if Path(p).exists())
first = lambda p: Image.open(FIG / p).convert("RGB")


def title(im, s, h):
    d = ImageDraw.Draw(im); d.rectangle([0, 0, im.width, h], fill="white"); d.text((20, h // 2 + 2), s, font=ImageFont.truetype(FT, 29), fill="#1e1e1e", anchor="lm"); return im


a = first("kalman/cycle.gif"); title(a, "計算を始めるとき（0 秒）", 50); a.save(FIG / "kalman/start.png")
b = first("ekf/rods.gif"); c = Image.new("RGB", (800, 260), "white"); c.paste(b.crop((0, 60, 800, 177)), (0, 56)); c.paste(b.crop((0, 420, 800, 480)), (0, 190)); title(c, "冷え始める前の棒（0 秒）", 52); c.save(FIG / "ekf/start.png")
