"""
Schematic figure: mechanism of magnetoconductance (MC) in a P(g2T-T)|BBL
heterojunction electrochemical transistor (recombination-mediated current).

Outputs mc_scheme.{pdf,svg,png}; text stays editable in the PDF/SVG.
All energy offsets and magnitudes are schematic, not to scale.
"""
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, Ellipse, FancyArrowPatch

plt.rcParams.update({
    "font.family": "Liberation Sans", "font.size": 7, "mathtext.fontset": "dejavusans",
    "pdf.fonttype": 42, "svg.fonttype": "none", "axes.linewidth": 0.6,
})

HOLE, ELEC = "#eb6834", "#2a78d6"            # P(g2T-T) holes, BBL electrons
SING, TRIP = "#1baf7a", "#6250d6"            # singlet, triplet
GOLD, ELYTE, SUB = "#d4a72c", "#e3f1f6", "#d9d8d4"
INK, INK2, MUTED = "#0b0b0b", "#52514e", "#8a8984"
P_FILL, N_FILL = "#fbe1d6", "#d8e6f8"


def arrow(ax, p0, p1, color=INK, lw=0.9, style="-|>", ms=6, rad=0.0, ls="-", z=3):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle=style, mutation_scale=ms, color=color, lw=lw,
                                 connectionstyle=f"arc3,rad={rad}", linestyle=ls, zorder=z,
                                 shrinkA=0, shrinkB=0))


def carrier(ax, xy, kind, r=0.2, spin=None):
    c = HOLE if kind == "h" else ELEC
    ax.add_patch(Circle(xy, r, fc=c, ec="white", lw=0.6, zorder=5))
    ax.text(*xy, "+" if kind == "h" else "−", color="white", ha="center", va="center",
            fontsize=7, fontweight="bold", zorder=6)
    if spin:
        x, y = xy[0] + r + 0.13, xy[1]
        dy = 0.22 if spin == "up" else -0.22
        arrow(ax, (x, y - dy), (x, y + dy), color=INK, lw=0.8, ms=4, z=6)


def box(ax, xy, w, h, text, fc, ec, tc=INK, fs=6.6, bold=False):
    ax.add_patch(FancyBboxPatch(xy, w, h, boxstyle="round,pad=0.02,rounding_size=0.18",
                                fc=fc, ec=ec, lw=0.8, zorder=3))
    ax.text(xy[0] + w / 2, xy[1] + h / 2, text, ha="center", va="center", color=tc, fontsize=fs,
            fontweight="bold" if bold else "normal", zorder=4, linespacing=1.25)


def label(ax, s):
    ax.text(-0.02, 1.0, s, transform=ax.transAxes, fontsize=9, fontweight="bold", va="top", ha="right")


fig = plt.figure(figsize=(7.2, 5.0))
gs = fig.add_gridspec(2, 6, height_ratios=[1, 1], hspace=0.16, wspace=0.9,
                      left=0.04, right=0.985, top=0.975, bottom=0.075)
axA = fig.add_subplot(gs[0, :4]); axB = fig.add_subplot(gs[0, 4:])
axC = fig.add_subplot(gs[1, :2]); axD = fig.add_subplot(gs[1, 2:4]); axE = fig.add_subplot(gs[1, 4:])

# ---------------------------------------------------------------- (a) device
ax = axA
ax.set(xlim=(0, 10), ylim=(-0.45, 4.8)); ax.axis("off"); label(ax, "a")
ax.add_patch(Rectangle((0.3, 0.35), 9.4, 0.35, fc=SUB, ec="none"))
ax.add_patch(Rectangle((0.3, 0.7), 1.4, 0.4, fc=GOLD, ec="none"))
ax.add_patch(Rectangle((8.3, 0.7), 1.4, 0.4, fc=GOLD, ec="none"))
ax.add_patch(Rectangle((1.7, 0.7), 3.3, 0.9, fc=P_FILL, ec=HOLE, lw=0.8))
ax.add_patch(Rectangle((5.0, 0.7), 3.3, 0.9, fc=N_FILL, ec=ELEC, lw=0.8))
ax.add_patch(FancyBboxPatch((1.7, 1.6), 6.6, 2.35, boxstyle="round,pad=0,rounding_size=0.25",
                            fc=ELYTE, ec="#9cc9d9", lw=0.8))
ax.add_patch(Rectangle((3.4, 3.95), 3.2, 0.32, fc=GOLD, ec="none"))
ax.text(5.0, 4.55, "Gate ($V_G$)", ha="center", va="center", fontsize=7)
ax.text(1.0, 0.9, "S", ha="center", va="center", fontsize=7, fontweight="bold")
ax.text(9.0, 0.9, "D", ha="center", va="center", fontsize=7, fontweight="bold")
ax.text(7.95, 3.65, "Electrolyte", ha="right", va="center", fontsize=6.6, color=INK2)
# ions compensating electrochemical doping
for x in (2.2, 2.9, 3.6, 4.3):
    ax.add_patch(Circle((x, 1.82), 0.1, fc="white", ec=HOLE, lw=0.6))
    ax.text(x, 1.82, "−", fontsize=5.5, ha="center", va="center", color=HOLE)
for x in (5.7, 6.4, 7.1, 7.8):
    ax.add_patch(Circle((x, 1.82), 0.1, fc="white", ec=ELEC, lw=0.6))
    ax.text(x, 1.82, "+", fontsize=5.5, ha="center", va="center", color=ELEC)
ax.text(3.35, 2.12, "anions (p-doping)", ha="center", fontsize=5.8, color=INK2)
ax.text(6.65, 2.12, "cations (n-doping)", ha="center", fontsize=5.8, color=INK2)
# carriers drifting toward the interface
for x in (2.2, 3.1, 4.0):
    carrier(ax, (x, 1.15), "h", r=0.17)
    arrow(ax, (x + 0.22, 1.15), (x + 0.62, 1.15), color=HOLE, lw=0.8, ms=5)
for x in (7.8, 6.9, 6.0):
    carrier(ax, (x, 1.15), "e", r=0.17)
    arrow(ax, (x - 0.22, 1.15), (x - 0.62, 1.15), color=ELEC, lw=0.8, ms=5)
ax.plot([5.0, 5.0], [0.7, 1.6], color=INK, lw=0.8, ls=(0, (2, 1.5)))
ax.add_patch(Ellipse((5.0, 1.15), 0.75, 0.85, fc="none", ec=SING, lw=1.1, ls=(0, (2, 1.2)), zorder=6))
box(ax, (3.55, 2.55), 2.9, 0.75,
    "interfacial e–h pair\nrecombination = $I_D$ path", "white", SING, fs=6.4)
arrow(ax, (5.0, 2.55), (5.0, 1.6), color=SING, lw=0.9, ms=5)
ax.text(3.35, 0.05, "P(g2T-T): holes (p)", ha="center", va="center", fontsize=6.6, color=HOLE)
ax.text(6.65, 0.05, "BBL: electrons (n)", ha="center", va="center", fontsize=6.6, color=ELEC)
arrow(ax, (1.0, -0.25), (9.0, -0.25), color=INK2, lw=0.7, style="<|-|>", ms=5)
ax.text(5.0, -0.25, "  $I_D$  ", ha="center", va="center", fontsize=6.6, color=INK2,
        bbox=dict(fc="white", ec="none", pad=0.5))

# ---------------------------------------------------------------- (b) energy scheme
ax = axB
ax.set(xlim=(0, 10), ylim=(0, 10)); ax.axis("off"); label(ax, "b")
ax.add_patch(Rectangle((0.6, 0.7), 4.3, 8.6, fc=P_FILL, ec="none", alpha=0.6))
ax.add_patch(Rectangle((5.1, 0.7), 4.3, 8.6, fc=N_FILL, ec="none", alpha=0.6))
ax.plot([5.0, 5.0], [0.7, 9.3], color=INK, lw=0.7, ls=(0, (2, 1.5)))
ax.plot([0.9, 4.8], [8.3, 8.3], color=INK2, lw=1.0); ax.text(0.9, 8.55, "LUMO", fontsize=6, color=INK2)
ax.plot([0.9, 4.8], [4.0, 4.0], color=HOLE, lw=1.4); ax.text(0.9, 3.45, "HOMO", fontsize=6, color=HOLE)
ax.plot([5.2, 9.1], [6.2, 6.2], color=ELEC, lw=1.4); ax.text(9.1, 6.45, "LUMO", fontsize=6, color=ELEC, ha="right")
ax.plot([5.2, 9.1], [1.6, 1.6], color=INK2, lw=1.0); ax.text(9.1, 1.05, "HOMO", fontsize=6, color=INK2, ha="right")
ax.text(2.75, 9.6, "P(g2T-T)", ha="center", fontsize=6.8, color=HOLE, fontweight="bold")
ax.text(7.25, 9.6, "BBL", ha="center", fontsize=6.8, color=ELEC, fontweight="bold")
carrier(ax, (4.25, 4.0), "h", r=0.32, spin="up")
carrier(ax, (5.75, 6.2), "e", r=0.32, spin="down")
arrow(ax, (1.6, 4.0), (3.65, 4.0), color=HOLE, lw=0.9, ms=6)
arrow(ax, (8.6, 6.2), (6.5, 6.2), color=ELEC, lw=0.9, ms=6)
arrow(ax, (5.55, 5.85), (4.55, 4.35), color=SING, lw=1.4, ms=8, rad=-0.35)
ax.text(2.75, 2.2, "spin-allowed only\nfrom the singlet pair\n($k_S \\gg k_T$)", ha="center", va="center",
        fontsize=6.0, color=SING, linespacing=1.2)
arrow(ax, (0.25, 1.0), (0.25, 8.8), color=INK2, lw=0.7, ms=5)
ax.text(0.05, 4.9, "Energy", rotation=90, ha="center", va="center", fontsize=6.2, color=INK2)

# ---------------------------------------------------------------- (c) spin kinetics
ax = axC
ax.set(xlim=(0, 10), ylim=(0, 10)); ax.axis("off"); label(ax, "c")
box(ax, (1.6, 8.3), 6.8, 1.2, "free e$^-$ (BBL) + h$^+$ (P(g2T-T))", "#f3f2ef", MUTED, fs=6.4)
box(ax, (0.2, 4.6), 3.2, 1.6, "$^1$(e–h)\nsinglet pair\n(1/4)", "#d6f0e6", SING, fs=6.4)
box(ax, (6.6, 4.6), 3.2, 1.6, "$^3$(e–h)\ntriplet pair\n(3/4)", "#e2defa", TRIP, fs=6.4)
box(ax, (2.6, 0.4), 4.8, 1.4, "recombination\n→ current ($I_D$)", "#d6f0e6", SING, fs=6.6, bold=True)
arrow(ax, (3.9, 8.3), (1.8, 6.2), color=MUTED, lw=0.8, ms=5)
arrow(ax, (6.1, 8.3), (8.2, 6.2), color=MUTED, lw=0.8, ms=5)
arrow(ax, (3.45, 5.4), (6.55, 5.4), color=INK, lw=1.0, style="<|-|>", ms=6)
ax.text(5.0, 6.15, "hyperfine\nS $\\leftrightarrow$ T mixing", ha="center", va="center", fontsize=6.0, linespacing=1.15)
ax.text(5.0, 4.45, "$B > B_{hf}$:\nS$\\leftrightarrow$T$_\\pm$ blocked", ha="center", va="center", fontsize=5.8,
        color="#c0392b", linespacing=1.15)
arrow(ax, (1.8, 4.6), (3.6, 1.8), color=SING, lw=1.8, ms=8)
ax.text(1.4, 3.0, "$k_S$\n(fast)", ha="center", va="center", fontsize=6.2, color=SING)
arrow(ax, (8.2, 4.6), (6.4, 1.8), color=TRIP, lw=0.8, ms=5, ls=(0, (2, 1.5)))
ax.text(8.7, 3.0, "$k_T$\n(slow)", ha="center", va="center", fontsize=6.2, color=TRIP)
arrow(ax, (0.6, 6.2), (1.5, 8.6), color=MUTED, lw=0.7, ms=5, rad=-0.4)
arrow(ax, (9.4, 6.2), (8.5, 8.6), color=MUTED, lw=0.7, ms=5, rad=0.4)
ax.text(-0.15, 7.4, "$k_d$", fontsize=6.2, color=MUTED, ha="right"); ax.text(10.15, 7.4, "$k_d$", fontsize=6.2, color=MUTED)

# ---------------------------------------------------------------- (d) Zeeman diagram
ax = axD
label(ax, "d")
B = np.linspace(0, 10, 200); z = 0.32
ax.axvspan(0, 2.0, color="#f3f2ef", lw=0)
ax.axhspan(-0.45, 0.45, color="#ece9fb", lw=0, alpha=0.7)
ax.plot(B, z * B, color=TRIP, lw=1.3); ax.plot(B, -z * B, color=TRIP, lw=1.3)
ax.plot(B, 0 * B + 0.05, color=SING, lw=1.5); ax.plot(B, 0 * B - 0.05, color=TRIP, lw=1.3, ls=(0, (3, 1.5)))
ax.text(10.15, z * 10, "T$_+$", va="center", fontsize=6.6, color=TRIP)
ax.text(10.15, -z * 10, "T$_-$", va="center", fontsize=6.6, color=TRIP)
ax.text(10.15, 0.25, "S", va="center", fontsize=6.6, color=SING)
ax.text(10.15, -0.25, "T$_0$", va="center", fontsize=6.6, color=TRIP)
ax.text(1.0, -2.9, "all 4\nmix", ha="center", fontsize=5.8, color=INK2, linespacing=1.15)
ax.text(4.6, 0.62, "only S$\\leftrightarrow$T$_0$ mixing", ha="center", fontsize=5.8, color=INK2)
ax.annotate("", xy=(7.5, z * 7.5), xytext=(7.5, 0.05),
            arrowprops=dict(arrowstyle="<|-|>", lw=0.6, color=INK2, mutation_scale=5))
ax.text(7.7, 1.3 * z * 4.2, "$g\\mu_B B$", fontsize=6.2, color=INK2)
ax.text(5.0, -0.85, "hyperfine width ($\\sim B_{hf}$)", ha="center", fontsize=5.6, color=TRIP)
ax.set(xlim=(0, 10), ylim=(-3.6, 3.6), xticks=[2.0], xticklabels=["$B_{hf}$"], yticks=[])
ax.set_xlabel("Magnetic field $B$", fontsize=6.6, labelpad=1)
ax.set_ylabel("Pair-state energy", fontsize=6.6, labelpad=2)
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.tick_params(length=2, width=0.6, labelsize=6.2, pad=1)

# ---------------------------------------------------------------- (e) MC line shape
ax = axE
label(ax, "e")
B = np.linspace(-10, 10, 400); B0 = 1.0
mc = -B**2 / (np.abs(B) + B0) ** 2
ax.axhline(0, color=MUTED, lw=0.6)
ax.plot(B, mc, color=SING, lw=1.6)
ax.axhline(-1, color=MUTED, lw=0.5, ls=(0, (2, 2)))
ax.text(-9.6, -0.93, "MC$_\\infty$", fontsize=6.2, color=INK2, va="bottom")
ax.annotate("", xy=(-B0, -0.62), xytext=(B0, -0.62),
            arrowprops=dict(arrowstyle="<|-|>", lw=0.6, color=INK2, mutation_scale=5))
ax.text(0, -0.55, "$\\sim B_0$", ha="center", fontsize=6.2, color=INK2)
ax.text(0, 0.42, "$\\mathrm{MC}\\approx\\mathrm{MC}_\\infty\\dfrac{B^2}{(|B|+B_0)^2}$", ha="center",
        fontsize=6.6)
ax.text(5.3, -0.28, "fewer pairs reach S\n→ less recombination\n→ lower $I_D$", ha="center",
        fontsize=5.8, color=INK2, linespacing=1.15)
ax.set(xlim=(-10, 10), ylim=(-1.25, 0.85), xticks=[0], yticks=[0])
ax.set_xlabel("Magnetic field $B$", fontsize=6.6, labelpad=1)
ax.set_ylabel("MC = $\\Delta I_D / I_D$", fontsize=6.6, labelpad=2)
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.tick_params(length=2, width=0.6, labelsize=6.2, pad=1)

for ext, kw in (("pdf", {}), ("svg", {}), ("png", {"dpi": 600})):
    fig.savefig(__file__.replace(".py", f".{ext}"), **kw)
