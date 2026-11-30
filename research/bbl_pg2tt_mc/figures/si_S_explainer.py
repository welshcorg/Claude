"""
SI figure: meaning and extraction of the junction sensitivity
    S = d ln I_D / d ln beta = R_j / (R_p + R_j + R_n) = 1 - I_het / I_series.
Uses the same compact device model and calibrated interfacial rate as q123_analysis.py.
Outputs si_S_explainer.{pdf,svg,png}.
"""
import sys, os
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import device as d

plt.rcParams.update({
    "font.family": "Liberation Sans", "font.size": 7, "mathtext.fontset": "dejavusans",
    "pdf.fonttype": 42, "svg.fonttype": "none", "axes.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.major.size": 2.5, "ytick.major.size": 2.5,
})
HOLE, ELEC, JUNC = "#eb6834", "#2a78d6", "#1baf7a"
INK, INK2, MUTED, GRID = "#0b0b0b", "#52514e", "#8a8984", "#e4e3df"

ZETA = 6.0e-9                     # calibrated: I_peak = 0.9 x junction-free at V_D = -0.3 V
VG = np.linspace(-0.2, 1.0, 241)


def i_series(VG_, VD):
    """Junction-free reference built the way an experimentalist would: single-polymer
    devices rescaled to the segment lengths, resistances added in series."""
    Rp = abs(VD) / d.single_channel(VG_, VD, "p", d.P["Lp"])
    Rn = abs(VD) / d.single_channel(VG_, VD, "n", d.P["Ln"])
    return abs(VD) / (Rp + Rn)


def zigzag(ax, x0, x1, y, color, n=6, h=0.28, lw=1.3):
    xs = np.linspace(x0, x1, 2 * n + 1)
    ys = y + h * np.array([0] + [(-1) ** k for k in range(2 * n - 1)] + [0])
    ax.plot(xs, ys, color=color, lw=lw, solid_joinstyle="miter", zorder=3)


def label(ax, s):
    ax.text(-0.02, 1.02, s, transform=ax.transAxes, fontsize=9, fontweight="bold", va="bottom", ha="right")


fig = plt.figure(figsize=(7.2, 5.3))
gs = fig.add_gridspec(2, 2, hspace=0.42, wspace=0.28, left=0.07, right=0.985, top=0.95, bottom=0.08)
axA, axB = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])
axC, axD = fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[1, 1])

# ---------------------------------------------------------------- (a) circuit + definition
ax = axA
ax.set(xlim=(0, 10), ylim=(0, 6)); ax.axis("off"); label(ax, "a")
y = 4.6
ax.plot([0.7, 1.4], [y, y], color=INK, lw=1.0)
zigzag(ax, 1.4, 3.2, y, HOLE)
ax.plot([3.2, 4.1], [y, y], color=INK, lw=1.0)
zigzag(ax, 4.1, 5.9, y, JUNC, lw=1.8)
ax.plot([5.9, 6.8], [y, y], color=INK, lw=1.0)
zigzag(ax, 6.8, 8.6, y, ELEC)
ax.plot([8.6, 9.3], [y, y], color=INK, lw=1.0)
for x, t in ((0.55, "S"), (9.45, "D")):
    ax.add_patch(Circle((x, y), 0.16, fc="white", ec=INK, lw=0.9, zorder=4))
    ax.text(x, y + 0.45, t, ha="center", fontsize=7, fontweight="bold")
ax.text(2.3, y + 0.55, "$R_p$", ha="center", fontsize=7.5, color=HOLE)
ax.text(2.3, y - 0.75, "P(g2T-T)\nchannel", ha="center", va="top", fontsize=6, color=HOLE, linespacing=1.1)
ax.text(5.0, y + 0.55, "$R_j\\propto 1/\\beta$", ha="center", fontsize=7.5, color=JUNC)
ax.text(5.0, y - 0.75, "p|n junction\n(recombination)", ha="center", va="top", fontsize=6, color=JUNC,
        linespacing=1.1)
ax.text(7.7, y + 0.55, "$R_n$", ha="center", fontsize=7.5, color=ELEC)
ax.text(7.7, y - 0.75, "BBL\nchannel", ha="center", va="top", fontsize=6, color=ELEC, linespacing=1.1)
ax.add_patch(FancyBboxPatch((0.4, 0.25), 9.2, 2.15, boxstyle="round,pad=0,rounding_size=0.25",
                            fc="#f3f2ef", ec="none"))
ax.text(5.0, 1.75, r"$S \equiv \dfrac{\partial\ln I_D}{\partial\ln\beta} = \dfrac{R_j}{R_p+R_j+R_n} = 1-\dfrac{I_{het}}{I_{series}}$",
        ha="center", va="center", fontsize=8)
ax.text(5.0, 0.62, "fraction of the device resistance located at the junction\n"
        "= fraction of a change in recombination that reaches $I_D$",
        ha="center", va="center", fontsize=6.2, color=INK2, linespacing=1.2)

# ---------------------------------------------------------------- (b) two limits
ax = axB
label(ax, "b")
cases = [("channel-limited", (0.02, 0.10, 0.88)), ("junction-limited", (0.01, 0.95, 0.04))]
for i, (name, (fp, fj, fn)) in enumerate(cases):
    yb = 1 - i
    left = 0
    for w, c in ((fp, HOLE), (fj, JUNC), (fn, ELEC)):
        ax.barh(yb, w, left=left, height=0.42, color=c, edgecolor="white", linewidth=1.0)
        left += w
    ax.text(0, yb + 0.33, f"{name}:  S = {fj:.2f}", fontsize=6.8, va="bottom")
    ax.text(1.02, yb, f"β −1 %  →  $I_D$ −{fj:.2f} %", fontsize=6.5, va="center", color=INK2)
ax.set(xlim=(0, 1.45), ylim=(-0.55, 1.75), yticks=[], xticks=[0, 0.25, 0.5, 0.75, 1.0])
ax.spines["left"].set_visible(False)
ax.set_xlabel("share of total resistance (= share of $V_D$, linear regime)", fontsize=6.6, labelpad=2)
for x, t, c in ((0.15, "$R_p$", HOLE), (0.42, "$R_j$", JUNC), (0.69, "$R_n$", ELEC)):
    ax.add_patch(plt.Rectangle((x - 0.07, 1.62), 0.035, 0.09, color=c, clip_on=False))
    ax.text(x - 0.025, 1.665, t, fontsize=6.4, va="center")
ax.tick_params(labelsize=6.2)

# ---------------------------------------------------------------- (c) extraction from data
ax = axC
label(ax, "c")
VDs = -0.01
I_het = np.array([d.solve_current(v, VDs, ZETA) for v in VG])
I_ser = np.array([i_series(v, VDs) for v in VG])
ax.fill_between(VG, I_het * 1e9, I_ser * 1e9, color=JUNC, alpha=0.15, lw=0)
ax.plot(VG, I_ser * 1e9, color=MUTED, lw=1.4, ls=(0, (4, 2)), label="$I_{series}$ (single devices, in series)")
ax.plot(VG, I_het * 1e9, color=INK, lw=1.6, label="$I_{het}$ (heterojunction)")
ax.set_yscale("log")
ax.set(xlim=(-0.2, 1.0), ylim=(2e-3, 5e2))
ax.set_xlabel("$V_G$ (V)", fontsize=6.8, labelpad=1)
ax.set_ylabel("$|I_D|$ (nA),  $V_D$ = −10 mV", fontsize=6.8, labelpad=1)
ax.text(0.80, 150, "shaded gap = junction\nresistance (S → 1)", fontsize=6.2, color=JUNC, ha="center",
        linespacing=1.15)
ax.legend(frameon=False, fontsize=6.2, loc="lower left")
ax.grid(color=GRID, lw=0.5); ax.tick_params(labelsize=6.2)

# ---------------------------------------------------------------- (d) formula check
ax = axD
label(ax, "d")
S_exact = np.array([d.sensitivity(v, VDs, ZETA) for v in VG])
S_est = 1 - I_het / I_ser
VDl = -0.3
I_het_l = np.array([d.solve_current(v, VDl, ZETA) for v in VG])
S_est_l = 1 - I_het_l / np.array([i_series(v, VDl) for v in VG])
ax.plot(VG, S_exact, color=INK, lw=2.2, label="exact $\\partial\\ln I_D/\\partial\\ln\\beta$ ($V_D$ = −10 mV)")
ax.plot(VG, S_est, color=JUNC, lw=1.4, ls=(0, (4, 2)), label="$1-I_{het}/I_{series}$ ($V_D$ = −10 mV)")
ax.plot(VG, S_est_l, color=HOLE, lw=1.2, ls=(0, (1, 1.5)), label="$1-I_{het}/I_{series}$ ($V_D$ = −300 mV)")
ax.set(xlim=(-0.2, 1.0), ylim=(-0.03, 1.05))
ax.set_xlabel("$V_G$ (V)", fontsize=6.8, labelpad=1)
ax.set_ylabel("junction sensitivity S", fontsize=6.8, labelpad=1)
ax.legend(frameon=False, fontsize=6.2, loc="center left")
ax.grid(color=GRID, lw=0.5); ax.tick_params(labelsize=6.2)

print("max |S_est - S_exact| at -10 mV:", np.abs(S_est - S_exact).max().round(3),
      "| at -300 mV vs exact(-300):",
      np.abs(S_est_l - np.array([d.sensitivity(v, VDl, ZETA) for v in VG])).max().round(3))
for ext, kw in (("pdf", {}), ("svg", {}), ("png", {"dpi": 600})):
    fig.savefig(os.path.abspath(__file__).replace(".py", f".{ext}"), **kw)
