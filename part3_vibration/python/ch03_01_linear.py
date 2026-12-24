"""第3章 3.2〜3.9：モード、減衰、周波数応答、時刻歴応答、Ritz 法（線形）"""
import json
from pathlib import Path
import numpy as np
from ch03_models import *

OUT = Path(__file__).resolve().parents[1] / "results" / "ch03"
PI2 = 2 * np.pi
AL, BE = dy.rayleigh(PI2 * 800, PI2 * 5000, .02, .02)


def material_damping(b, wn, phi, betas):
    """要素ごとに違う β の C と、エネルギーの割合から見積もるモード減衰比"""
    C = fc.assemble(b.elems, [k * s for k, s in zip(b.ke, betas)], len(b.nodes), 2)[b.free][:, b.free]
    P = b.full(phi.T)
    z = []
    for w, p in zip(wn, P):
        U = np.array([0.5 * p[fe.element_dofs(c)] @ k @ p[fe.element_dofs(c)] for c, k in zip(b.elems, b.ke)])
        z.append(w / 2 * (betas * U).sum() / U.sum())          # ζ = ω/2 × (エネルギーで重みをつけた β)
    return C, np.array(z)


if __name__ == "__main__":
    b, res = Beam(), {}
    wn, phi = dy.modes(b.K, b.M, 40); fn = wn / PI2
    res["freq"] = dict(fem=fn[:6].tolist(), euler=euler_freq(b.L, b.H).tolist(), consistent=(dy.modes(Beam(lumped=False).K, Beam(lumped=False).M, 6)[0] / PI2).tolist())
    r = np.zeros(phi.shape[0]); r[b.free % 2 == 1] = 1         # 上下方向の有効質量
    res["eff_mass"] = ((phi.T @ (b.M @ r))**2 / (r @ (b.M @ r))).tolist()
    print("固有振動数", fn[:6].round(1), "有効質量", np.round(res["eff_mass"][:6], 3), "合計(40)", sum(res["eff_mass"]))
    ff = Beam(fix="none"); res["free"] = (dy.modes(ff.K, ff.M, 6, shift=-1e6)[0] / PI2).tolist(); print("自由", res["free"])
    np.savez(OUT / "modes2d.npz", nodes=b.nodes, elems=b.elems, phi=b.full(phi.T[:6]), f=fn[:6])

    # 周波数応答：先端を 100 N で揺らし、先端を見る
    F = b.load(b.L, 100.0)[b.free]; tip = b.at(b.L, b.H / 2)
    freq = np.unique(np.r_[np.linspace(10, 6000, 160), np.linspace(760, 890, 60), np.linspace(4500, 5400, 60)]); w = PI2 * freq
    C = AL * b.M + BE * b.K
    H = dict(rayleigh=dy.frf_direct(b.K, b.M, F, w, C=C)[:, tip], structural=dy.frf_direct(b.K, b.M, F, w, eta=.04)[:, tip],
             modal2=dy.frf_modal(wn[:2], phi[:, :2], F, w, zeta=AL/2/wn[:2] + BE*wn[:2]/2)[:, tip],
             modal1=dy.frf_modal(wn[:1], phi[:, :1], F, w, zeta=AL/2/wn[:1] + BE*wn[:1]/2)[:, tip])
    np.savez(OUT / "frf.npz", freq=freq, **H)
    st = -np.linalg.norm(0) + dy.spl.spsolve(b.K, F)[tip]; res["static"] = float(st)
    res["frf_peak"] = {k: float(abs(v).max() / abs(st)) for k, v in H.items()}; print("静たわみ", st, "共振の倍率", res["frf_peak"], "α, β", AL, BE)

    # 材料ごとの減衰
    x = np.array([b.nodes[c, 0].mean() for c in b.elems])
    Cm, z = material_damping(b, wn[:4], phi[:, :4], np.where(x < 50, 1e-6, 2e-5)); res["mat_zeta"] = z.tolist()
    G = np.array([phi[:, i] @ (Cm @ phi[:, j]) for i in range(4) for j in range(4)]).reshape(4, 4); res["mat_C"] = G.tolist()
    print("材料減衰 ζ", z, "\nφ^T C φ\n", G.round(1))

    # 時間刻み：先端に半周期の正弦波（0.5 ms）
    amp, T1 = half_sine(5e-4), 1 / fn[0]
    ref = dy.newmark(b.M, C, b.K, lambda t: F * amp(t), 1e-6, 6000)[:, tip]
    res["dt"] = []
    waves = {}
    for m in (100, 50, 20, 10, 5):
        dt = T1 / m; n = int(6e-3 / dt)
        u = dy.newmark(b.M, C, b.K, lambda t: F * amp(t), dt, n)[:, tip]
        e = abs(u - np.interp(np.arange(n+1)*dt, np.arange(6001)*1e-6, ref)).max() / abs(ref).max()
        res["dt"].append(dict(div=m, dt=dt, err=float(e))); waves[f"d{m}"] = u; print(res["dt"][-1])
    np.savez(OUT / "dt.npz", ref=ref, T1=T1, **waves)

    # Ritz 法：根元に近い x=30 mm を、押したままにする
    f = b.load(30.0, 100.0)[b.free]; i = b.at(30, 5); us = dy.spl.spsolve(b.K, f)[i]
    up, dt, n = ramp(1e-3), 5e-6, 6000
    U = dict(full=dy.newmark(b.M, C, b.K, lambda t: f * up(t), dt, n)[:, i])
    zt = lambda w: AL / 2 / w + BE * w / 2
    res["ritz"] = dict(static=float(us), rows=[])
    for m in (1, 2, 3, 5, 10, 20, 40):
        q = float((phi[:, :m] * (phi[:, :m].T @ f) / wn[:m]**2).sum(1)[i] / us)
        row = dict(m=m, modal=q)
        if m <= 5:
            wr, pr = dy.ritz(b.K, b.M, f, m); row["ritz"] = float((pr * (pr.T @ f) / wr**2).sum(1)[i] / us); row["fr"] = (wr / PI2).tolist()
        res["ritz"]["rows"].append(row); print(row)
    m = 2
    U["modal"] = dy.modal_newmark(wn[:m], phi[:, :m], zt(wn[:m]), f, up, dt, n)[:, i]
    wr, pr = dy.ritz(b.K, b.M, f, m); U["ritz"] = dy.modal_newmark(wr, pr, zt(wr), f, up, dt, n)[:, i]
    lack = us - (phi[:, :m] * (phi[:, :m].T @ f) / wn[:m]**2).sum(1)[i]
    U["corrected"] = U["modal"] + lack * np.array([up(k * dt) for k in range(n + 1)])      # 足りない静的な分を足す
    np.savez(OUT / "ritz.npz", dt=dt, us=us, **U)
    amp0 = {k: float(np.fft.rfft(v[2000:])[0].real / len(v[2000:]) / us) for k, v in U.items()}
    res["ritz"]["zeroHz"] = amp0; print("0 Hz の成分 / 静たわみ", amp0)
    for k in ("modal", "ritz", "corrected"): print(k, "波形の最大誤差 / 静たわみ", abs(U[k] - U["full"]).max() / abs(us))
    res["ritz"]["err"] = {k: float(abs(U[k] - U["full"]).max() / abs(us)) for k in ("modal", "ritz", "corrected")}
    (OUT / "linear.json").write_text(json.dumps(res, indent=1))
