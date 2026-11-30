"""
Simulated MC fingerprints of candidate mechanisms in the P(g2T-T)|BBL device (pair level,
before dilution by the junction sensitivity S).

(a) e-h pair at the junction: low-field line shape, well-separated pairs vs exchange-coupled pairs
(b) e-h pair at high field: Delta-g mixing (only possible for an e-h pair across two materials)
(c) like-charge (bipolaron-type) pair inside one polymer: same hyperfine width, sign set by
    whether bipolaron formation helps or blocks transport; no Delta-g component
(d) line width B0 vs pair recombination rate: lifetime broadening
"""
import sys, os
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from spin_pair import phi_rec, hyperfine_samples

plt.rcParams.update({
    "font.family": "Liberation Sans", "font.size": 7.5, "mathtext.fontset": "dejavusans",
    "pdf.fonttype": 42, "svg.fonttype": "none", "axes.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False,
})
C = ["#2a78d6", "#eb6834", "#1baf7a", "#6250d6"]
INK2, MUTED, GRID = "#52514e", "#8a8984", "#e4e3df"

HF_EH = hyperfine_samples(a_e=0.5, a_h=1.0)          # BBL electron, P(g2T-T) hole
HF_HH = hyperfine_samples(a_e=1.0, a_h=1.0, seed=2)  # two holes in P(g2T-T)
kS, kT, kd, ksr = 1e8, 1e7, 3e7, 1e7


def mc(Bs, hf, J=0.0, dg=0.0, kS_=kS, kT_=kT, kd_=kd, Jdist=False):
    Js = J * np.logspace(-1, 1, 41) if Jdist else [J]
    def phi(B):
        return np.mean([phi_rec(B, j, ksr, kS_, kT_, kd_, hf, dg) for j in Js])
    p0 = phi(0.0)
    return np.array([phi(B) / p0 - 1 for B in Bs])


def nonlorentz(B, A, B0):
    return A * B**2 / (np.abs(B) + B0) ** 2


out = {}
Blow = np.concatenate([np.linspace(0, 3, 13), np.linspace(3.5, 20, 23)])
out["a_free"] = mc(Blow, HF_EH)
out["a_J"] = mc(Blow, HF_EH, J=1.0, Jdist=True)
Bhigh = np.concatenate([[0, 2, 5, 10, 20, 50], np.linspace(100, 1000, 19)])
for dg in (0.0, 1e-3, 3e-3):
    out[f"b_{dg}"] = mc(Bhigh, HF_EH, dg=dg)
out["c_hh"] = mc(Blow, HF_HH, kT_=1e3)               # triplet pairs cannot form a bipolaron
ks = np.logspace(6.5, 9.5, 7)
B0s = []
Bfit = np.logspace(np.log10(0.25), 2, 24)          # one fit window for every case (MC is even in B)
for k in ks:
    m = mc(Bfit, HF_EH, kS_=k, kT_=0.1 * k, kd_=0.3 * k)
    (A, B0), _ = curve_fit(nonlorentz, Bfit, m, p0=(m[-1], 1.0), maxfev=20000)
    B0s.append(B0)
B0s = np.array(B0s)
m_ref = mc(Bfit, HF_EH)
(Af, B0f), _ = curve_fit(nonlorentz, Bfit, m_ref, p0=(m_ref[-1], 1.0), maxfev=20000)
print(f"(a) free pairs: MC(20mT)={out['a_free'][-1]*100:.2f}%  B0={B0f:.2f} mT;"
      f"  exchange-coupled: MC(20mT)={out['a_J'][-1]*100:.2f}%, max={out['a_J'].max()*100:+.2f}%")
for dg in (0.0, 1e-3, 3e-3):
    m = out[f"b_{dg}"]
    print(f"(b) dg={dg:g}: MC(100mT)={np.interp(100, Bhigh, m)*100:.2f}%  MC(1T)={m[-1]*100:.2f}%")
print(f"(c) like-charge pair: dPhi/Phi(20mT)={out['c_hh'][-1]*100:.2f}%")
print("(d) B0 vs kS:", " ".join(f"{k:.0e}:{b:.2f}" for k, b in zip(ks, B0s)))

fig, ax = plt.subplots(2, 2, figsize=(7.2, 5.6))
fig.subplots_adjust(left=0.08, right=0.98, top=0.95, bottom=0.08, hspace=0.42, wspace=0.28)
for a in ax.flat:
    a.grid(color=GRID, lw=0.5); a.axhline(0, color=MUTED, lw=0.6)

a = ax[0, 0]
a.plot(Blow, out["a_free"] * 100, color=C[0], lw=1.8, label="well-separated pairs ($J\\approx0$)")
a.plot(Blow, out["a_J"] * 100, color=C[1], lw=1.8, label="exchange-coupled ($J\\sim$1 mT, distributed)")
a.axvline(B0f, color=MUTED, lw=0.6, ls=(0, (2, 2)))
a.annotate(f"$B_0$ ≈ {B0f:.1f} mT", (B0f, -3.0), xytext=(5.5, -4.0), fontsize=6.8, color=INK2,
            arrowprops=dict(arrowstyle="-", lw=0.6, color=MUTED))
a.set(xlabel="B (mT)", ylabel="pair-level MC (%)", title="(a) Junction e–h pair: low field")
a.legend(frameon=False, fontsize=6.6, loc="upper right")

a = ax[0, 1]
for c, dg in zip(C, (0.0, 1e-3, 3e-3)):
    a.plot(Bhigh, out[f"b_{dg}"] * 100, color=c, lw=1.8, label=f"Δg = {dg:g}" if dg else "Δg = 0")
a.set(xlabel="B (mT)", ylabel="pair-level MC (%)", title="(b) Junction e–h pair: high field (Δg)")
a.legend(frameon=False, fontsize=6.6, loc="center left", bbox_to_anchor=(0.08, 0.55))

a = ax[1, 0]
norm = out["c_hh"] / abs(out["c_hh"][-1])
norm_eh = out["a_free"] / abs(out["a_free"][-1])
a.plot(Blow, norm_eh, color=C[0], lw=1.6, ls=(0, (4, 2)), label="junction e–h pair (− for $k_S>k_T$)")
a.plot(Blow, -norm, color=C[2], lw=1.8, label="bipolaron, formation blocks transport (+)")
a.plot(Blow, norm, color=C[3], lw=1.8, label="bipolaron, formation enables transport (−)")
a.set(xlabel="B (mT)", ylabel="normalized MC", ylim=(-1.25, 1.25),
      title="(c) Junction pair vs bipolaron in one channel")
a.legend(frameon=False, fontsize=6.4, loc="center right")

a = ax[1, 1]
a.semilogx(ks, B0s, "o-", color=C[0], lw=1.8, ms=4)
a.axhline(1.0, color=MUTED, lw=0.6, ls=(0, (2, 2)))
a.text(ks[0], 1.08, "rms hyperfine field (hole)", fontsize=6.5, color=INK2)
a.axvline(1.76e8, color=MUTED, lw=0.6, ls=(0, (2, 2)))
a.text(1.9e8, B0s.max() * 0.9, "$k=\\gamma B_{hf}$", fontsize=6.5, color=INK2)
a.set(xlabel="pair recombination rate $k_S$ (s$^{-1}$)", ylabel="fitted $B_0$ (mT)",
      title="(d) Line width vs pair lifetime")

for ext, kw in (("pdf", {}), ("svg", {}), ("png", {"dpi": 400})):
    fig.savefig(os.path.abspath(__file__).replace(".py", f".{ext}"), **kw)
