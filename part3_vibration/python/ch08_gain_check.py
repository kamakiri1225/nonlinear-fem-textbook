"""第8章 位置・積分・ノッチを固定し、速度比例ゲインだけを変える。"""
import numpy as np
from servo import Axis, TS, Servo, modes, notch, resp, margins, limit

def check():
    axis = Axis()
    f = np.arange(1, 1999, .02)
    nf = notch(modes()[0][2] / (2*np.pi), .5, .1)
    z = np.exp(2j*np.pi*f*TS)
    velocity = axis.plant(f)
    position = velocity * TS/2 * (z+1)/(z-1)
    base = (1 + TS/.02*z/(z-1)) * (velocity + 100*position) * resp(nf, f)
    upper = limit(lambda k: Servo(axis, k, 100, .02, [nf]), .5, 20)
    print("Kv, spectral radius, upper limit / Kv, phase clearance [deg], crossover [Hz], peak table motion [um]")
    for kv in (.8, 1, 1.2, 1.4, 1.6, 2, 3, 4.7):
        s = Servo(axis, kv, 100, .02, [nf])
        r = s.radius()[0]
        _, _, pm, fc = margins(kv*base, f)
        peak = abs(s.run(.3, force=lambda t: -1000.*(t>.02))[3]).max()*1e6 if r<1 else np.nan
        print(f"{kv:.1f} {r:.7f} {upper/kv:.3f} {pm:.2f} {fc:.2f} {peak:.2f}")

if __name__ == "__main__":
    check()

