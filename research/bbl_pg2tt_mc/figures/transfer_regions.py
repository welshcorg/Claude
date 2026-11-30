"""
Annotated heterojunction transfer curve: numbered operating points, interfacial doping of
each polymer, and the share of the total resistance in each element (which one limits I_D).
Small drain bias (-10 mV) so that voltage shares equal resistance shares.
Same compact model and calibrated interfacial rate as q123_analysis.py.
"""
import sys, os
import numpy as np
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import device as d

plt.rcParams.update({
    "font.family": "Liberation Sans", "font.size": 7.5, "mathtext.fontset": "dejavusans",
    "pdf.fonttype": 42, "svg.fonttype": "none", "axes.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False,
})
HOLE, ELEC, JUNC = "#eb6834", "#2a78d6", "#1baf7a"
INK, INK2, MUTED, GRID = "#0b0b0b", "#52514e", "#8a8984", "#e4e3df"

ZETA, VD = 6.0e-9, -0.01
VG = np.linspace(-0.2, 1.0, 481)
sol = np.array([d.solve_current(v, VD, ZETA, full=True) for v in VG])
I, pa, pb = sol[:, 0], sol[:, 2], sol[:, 3]
share_p = -pa / abs(VD)
share_j = (pa - pb) / abs(VD)
share_n = (pb - VD) / abs(VD)
p_int = 1 / (1 + np.exp((VG - pa - d.P["Vtp"]) / d.P["s"]))
n_int = 1 / (1 + np.exp(-(VG - pb - d.P["Vtn"]) / d.P["s"]))

kpk = I.argmax()
points = [(-0.12, "1", "OFF (left)"), (0.25, "2", "Rising edge"), (VG[kpk], "3", "Peak"),
          (0.70, "4", "NDT region"), (0.95, "5", "OFF (right)")]

fig, ax = plt.subplots(3, 1, figsize=(6.4, 7.2), sharex=True,
                       gridspec_kw=dict(height_ratios=[2.2, 1, 1], hspace=0.12),
                       facecolor="white")
fig.subplots_adjust(left=0.12, right=0.97, top=0.96, bottom=0.07)

# --- top: transfer curve
a = ax[0]
a.axvspan(VG[kpk], 1.0, color="#fdeee7", lw=0)
a.text(0.86, I.max() * 1e9 * 0.93, "NDT\n($dI_D/dV_G<0$)", ha="center", va="top", fontsize=7, color=HOLE)
a.plot(VG, I * 1e9, color=INK, lw=2.0)
for x, num, name in points:
    k = np.abs(VG - x).argmin()
    a.plot(VG[k], I[k] * 1e9, "o", ms=9, mfc="white", mec=INK, mew=1.0, zorder=5)
    a.text(VG[k], I[k] * 1e9, num, ha="center", va="center", fontsize=7.5, zorder=6)
    off, ha = {"1": ((0, 16), "center"), "2": ((-12, 0), "right"), "3": ((0, 14), "center"),
               "4": ((12, 0), "left"), "5": ((0, 16), "center")}[num]
    a.annotate(name, (VG[k], I[k] * 1e9), xytext=off, textcoords="offset points",
               ha=ha, va="center", fontsize=7, color=INK2)
a.set_ylabel("$|I_D|$ (nA)   [$V_D$ = −10 mV]")
a.set_ylim(-3, I.max() * 1e9 * 1.28)
a.set_title("Heterojunction transfer curve (simulated)", fontsize=8.5, loc="left")
a.grid(color=GRID, lw=0.5)

# --- middle: doping at the interface
a = ax[1]
a.plot(VG, p_int, color=HOLE, lw=1.8, label="P(g2T-T) holes at interface ($p/p_0$)")
a.plot(VG, n_int, color=ELEC, lw=1.8, label="BBL electrons at interface ($n/n_0$)")
a.set_ylabel("doping level")
a.set_ylim(-0.05, 1.12)
a.legend(frameon=False, fontsize=6.6, loc="center right", bbox_to_anchor=(1.0, 0.55))
a.grid(color=GRID, lw=0.5)

# --- bottom: who limits the current
a = ax[2]
a.stackplot(VG, share_p, share_j, share_n, colors=[HOLE, JUNC, ELEC], alpha=0.85, lw=0)
a.text(0.10, 0.55, "BBL channel limits", color="white", fontsize=7.5, fontweight="bold", ha="center")
a.text(0.86, 0.55, "junction limits", color="white", fontsize=7.5, fontweight="bold", ha="center")
a.text(0.10, 0.07, "junction", color="white", fontsize=6.5, ha="center")
a.set_ylabel("share of total\nresistance")
a.set_ylim(0, 1)
a.set_xlabel("$V_G$ (V)  [model axis]")
for a_ in ax:
    for x, num, _ in points:
        a_.axvline(VG[np.abs(VG - x).argmin()], color=MUTED, lw=0.6, ls=(0, (2, 2)), zorder=0)
for x, num, _ in points:
    ax[2].text(VG[np.abs(VG - x).argmin()], 1.03, num, ha="center", va="bottom", fontsize=7.5,
               transform=ax[2].get_xaxis_transform())

for k_, (x, num, name) in enumerate(points):
    k = np.abs(VG - x).argmin()
    print(f"{num} {name:<12} VG={VG[k]:+.2f}  I={I[k]*1e9:7.2f} nA  p/p0={p_int[k]:.3f}  n/n0={n_int[k]:.3f}  "
          f"shares p/j/n = {share_p[k]:.2f}/{share_j[k]:.2f}/{share_n[k]:.2f}")
for ext, kw in (("pdf", {}), ("svg", {}), ("png", {"dpi": 400})):
    fig.savefig(os.path.abspath(__file__).replace(".py", f".{ext}"), **kw)
