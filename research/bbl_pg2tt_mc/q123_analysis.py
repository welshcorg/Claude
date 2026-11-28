"""
Q1-Q3 for the submission: (1) why the junction current is comparable to single-polymer
devices, (2) a single central MC estimate with one-at-a-time sensitivity, (3) transfer
curves at several magnetic fields and the origin of the V_G dependence of MC.

The junction rate is calibrated so that the heterojunction peak current is 90 % of the
junction-free (series p + n channel) value, i.e. the situation where the measured hetero
current is comparable to what the single-polymer channels would carry.
"""
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import brentq
import device as d
from spin_pair import phi_rec, hyperfine_samples

VD = -0.3
VG = np.linspace(-0.2, 1.0, 241)
HF = hyperfine_samples()
CENTRAL = dict(J=1.0, ksr=1e8, ratio=10.0, q=0.75, fpol_e=0.3, fpol_h=0.3, hetero_ratio=0.9)
kS, kd = 1e8, 3e7


# ------------------------------------------------------------ junction calibration
def peak(z):
    I = np.array([d.solve_current(v, VD, z) for v in VG])
    k = I.argmax()
    return I[k], VG[k], I


ZFREE = 1e-3                                   # junction never limiting
I_free, VG_free, I_free_curve = peak(ZFREE)


def zeta_for(ratio):
    return 10 ** brentq(lambda lz: peak(10 ** lz)[0] / I_free - ratio, -14, -4, xtol=1e-4)


# ------------------------------------------------------------ spin / pair part
def beta_rel(B, J, ksr, ratio, q, fpp):
    """beta(B)/beta(0): pair yield -> effective rate (re-encounter) -> polaron-pair share.
    Pair separations vary, so J is log-uniformly distributed over +/- 1 decade around J."""
    Js = J * np.logspace(-1, 1, 21)

    def beff(B_):
        ph = np.array([phi_rec(B_, j, ksr, kS, kS / ratio, kd, HF) for j in Js])
        return np.mean(ph / (1 - q * (1 - ph)))
    return 1 + fpp * (beff(B) / beff(0.0) - 1)


def mc_device(B, VGv, zeta, **p):
    r = beta_rel(B, p["J"], p["ksr"], p["ratio"], p["q"], p["fpol_e"] * p["fpol_h"])
    return d.solve_current(VGv, VD, zeta * r) / d.solve_current(VGv, VD, zeta) - 1


if __name__ == "__main__":
    # ===== Q1 ===================================================================
    zetas = np.logspace(-13, -4, 37)
    ratio_z, S_z = [], []
    for z in zetas:
        Ip, vp, _ = peak(z)
        ratio_z.append(Ip / I_free); S_z.append(d.sensitivity(vp, VD, z))
    z_c = zeta_for(CENTRAL["hetero_ratio"])
    Ip_c, VGp_c, I_c = peak(z_c)
    z_jl = 1e-11
    _, _, I_jl = peak(z_jl)
    L = d.P["Lp"] + d.P["Ln"]
    I_ponly = np.array([d.single_channel(v, VD, "p", L) for v in VG])
    I_nonly = np.array([d.single_channel(v, VD, "n", L) for v in VG])
    S_c = d.sensitivity(VGp_c, VD, z_c)
    print(f"[Q1] junction-free peak {I_free:.3e} A @ {VG_free:.2f} V; P-only max {I_ponly.max():.2e} A, "
          f"BBL-only max {I_nonly.max():.2e} A")
    print(f"[Q1] calibrated zeta* = {z_c:.2e} (beta = {z_c * d.beta_langevin(d.P):.2e} cm3/s): "
          f"I_peak = {Ip_c:.3e} A @ {VGp_c:.2f} V, S_peak = {S_c:.3f}")
    # how much of its capacity the interface uses at the peak
    full = d.solve_current(VGp_c, VD, z_c, full=True)
    _, fj, pa, pb = full
    pa_d = d.P["p0"] / (1 + np.exp((VGp_c - pa - d.P["Vtp"]) / d.P["s"]))
    nb_d = d.P["n0"] / (1 + np.exp(-(VGp_c - pb - d.P["Vtn"]) / d.P["s"]))
    Vj = d.P["W"] * d.P["t"] * d.P["delta"]
    Npairs = min(pa_d, nb_d) * Vj
    print(f"[Q1] at peak: p_a={pa_d:.2e}, n_b={nb_d:.2e} cm^-3, carriers in reaction zone ~{Npairs:.2e}, "
          f"required transfer rate per carrier = {Ip_c / 1.602e-19 / Npairs:.2e} s^-1, V_j/V_D = {fj:.3f}")

    # ===== Q2 ===================================================================
    def central_mc(**over):
        p = {**CENTRAL, **over}
        z = z_c if p["hetero_ratio"] == CENTRAL["hetero_ratio"] else zeta_for(p["hetero_ratio"])
        Ip, vp, _ = peak(z)
        return mc_device(100.0, vp, z, **p)

    mc0 = central_mc()
    print(f"\n[Q2] central |MC|(100 mT, NDT peak) = {abs(mc0) * 100:.2e} %  ({mc0 * 1e6:+.2f} ppm)")
    tornado = [("J centre (mT)", "J", 0.1, 10.0), ("k_sr (s^-1)", "ksr", 1e7, 1e9), ("k_S/k_T", "ratio", 3.0, 100.0),
               ("re-encounter q", "q", 0.5, 0.95), ("f_pol (each)", None, 0.1, 0.5),
               ("I_hetero/I_series", "hetero_ratio", 0.5, 0.99)]
    for name, key, lo, hi in tornado:
        vals = []
        for v in (lo, hi):
            over = {"fpol_e": v, "fpol_h": v} if key is None else {key: v}
            vals.append(abs(central_mc(**over)) * 100)
        print(f"   {name:<18} {lo:>8g} -> {vals[0]:.1e} %   |   {hi:>8g} -> {vals[1]:.1e} %")
    best = central_mc(J=0.1, ksr=1e7, ratio=100.0, q=0.5, fpol_e=0.5, fpol_h=0.5, hetero_ratio=0.5)
    print(f"   all-favourable corner (still I_hetero/I_series = 0.5): {abs(best) * 100:.2e} %")
    jl = mc_device(100.0, VG[I_jl.argmax()], z_jl, **CENTRAL)
    print(f"   junction-limited device (zeta=1e-11, NOT consistent with comparable currents): {abs(jl) * 100:.2e} %")

    # ===== Q3 ===================================================================
    Bs = [0.0, 10.0, 100.0]
    r_B = {B: beta_rel(B, CENTRAL["J"], CENTRAL["ksr"], CENTRAL["ratio"], CENTRAL["q"],
                       CENTRAL["fpol_e"] * CENTRAL["fpol_h"]) for B in Bs}
    I_B = {B: np.array([d.solve_current(v, VD, z_c * r_B[B]) for v in VG]) for B in Bs}
    MC_B = {B: I_B[B] / I_B[0.0] - 1 for B in Bs[1:]}
    S_VG = np.array([d.sensitivity(v, VD, z_c) for v in VG])
    S_VG_jl = np.array([d.sensitivity(v, VD, z_jl) for v in VG])
    sol = np.array([d.solve_current(v, VD, z_c, full=True) for v in VG])
    MC_jl = np.array([d.solve_current(v, VD, z_jl * r_B[100.0]) / d.solve_current(v, VD, z_jl) - 1 for v in VG])
    for v in (0.2, VGp_c, 0.7):
        k = np.abs(VG - v).argmin()
        print(f"[Q3] VG={VG[k]:.2f}: I={I_B[0.0][k]:.2e} A  MC(100mT)={MC_B[100.0][k] * 1e6:+.3f} ppm  "
              f"S={S_VG[k]:.3f}  I/I_junction-free={I_B[0.0][k] / I_free_curve[k]:.2f}")
    Bscan = np.array([0, 0.5, 1, 1.5, 2, 3, 4, 5, 7, 10, 15, 20, 30, 50, 75, 100])
    VGsel = [(0.2, "rising edge"), (round(VGp_c, 3), "NDT peak"), (0.7, "falling edge (NDT)")]
    rel = np.array([beta_rel(B, CENTRAL["J"], CENTRAL["ksr"], CENTRAL["ratio"], CENTRAL["q"],
                             CENTRAL["fpol_e"] * CENTRAL["fpol_h"]) for B in Bscan])
    MCscan = {v: np.array([d.solve_current(v, VD, z_c * r) / d.solve_current(v, VD, z_c) - 1 for r in rel])
              for v, _ in VGsel}

    # ===== plots ================================================================
    C = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4"]
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#52514e", "xtick.color": "#52514e", "ytick.color": "#52514e"})

    def style(ax):
        ax.set_facecolor("#fcfcfb"); ax.grid(color="#e4e3df", lw=0.6)

    fig, ax = plt.subplots(1, 2, figsize=(11, 4.3), facecolor="#fcfcfb")
    for a in ax: style(a)
    ax[0].semilogy(VG, I_ponly, color=C[1], lw=1.6, ls="--", label="P(g2T-T) only (L = 50 µm)")
    ax[0].semilogy(VG, I_nonly, color=C[0], lw=1.6, ls="--", label="BBL only (L = 50 µm)")
    ax[0].semilogy(VG, I_free_curve, color="#52514e", lw=2.2, label="hetero, junction-free (series p+n)")
    ax[0].semilogy(VG, I_c, color=C[2], lw=1.6, label="hetero, $I_{peak}$ = 0.9 × junction-free")
    ax[0].semilogy(VG, I_jl, color=C[4], lw=1.6, label="hetero, recombination-limited")
    ax[0].set(xlabel="$V_G$ (V)", ylabel="$|I_D|$ (A)", ylim=(1e-12, 1e-4),
              title=f"(a) Single-polymer vs heterojunction devices, $V_D$ = {VD} V")
    ax[0].legend(frameon=False, fontsize=7.5, loc="lower center")
    ax[1].semilogx(zetas, ratio_z, color=C[2], lw=2, label="$I_{peak}$ / $I_{peak}$(junction-free)")
    ax[1].semilogx(zetas, S_z, color=C[1], lw=2, label="S = d ln$I_D$ / d ln β at peak")
    ax[1].axvline(z_c, color="#8a8984", lw=0.8, ls="--")
    ax[1].text(z_c * 1.3, 0.5, "calibrated\n(0.9)", fontsize=7.5, color="#52514e")
    ax[1].set(xlabel="interfacial recombination factor ζ = β/β$_L$", ylabel="fraction",
              title="(b) Current level vs junction sensitivity")
    ax[1].legend(frameon=False, fontsize=8)
    fig.tight_layout(); fig.savefig("q1_junction_vs_single.png", dpi=160, facecolor=fig.get_facecolor())

    fig, ax = plt.subplots(2, 2, figsize=(11, 8.2), facecolor="#fcfcfb")
    for a in ax.flat: style(a)
    for c, B in zip(C, Bs):
        ax[0, 0].plot(VG, I_B[B] * 1e6, color=c, lw=2.4 - 0.6 * Bs.index(B),
                      ls=["-", "--", ":"][Bs.index(B)], label=f"B = {B:g} mT")
    ax[0, 0].set(xlabel="$V_G$ (V)", ylabel="$|I_D|$ (µA)", title="(a) Transfer curves at different B (central estimate)")
    ax[0, 0].legend(frameon=False)
    ax[0, 1].semilogy(VG, np.abs(MC_B[10.0]) * 1e6, color=C[1], lw=2, label="B = 10 mT (central)")
    ax[0, 1].semilogy(VG, np.abs(MC_B[100.0]) * 1e6, color=C[2], lw=2, label="B = 100 mT (central)")
    ax[0, 1].semilogy(VG, np.abs(MC_jl) * 1e6, color=C[4], lw=1.6, ls="--",
                      label="B = 100 mT, if recombination-limited")
    ax[0, 1].set(xlabel="$V_G$ (V)", ylabel="|MC| (ppm)", title="(b) |MC| vs $V_G$ (all negative)")
    ax[0, 1].legend(frameon=False, fontsize=8)
    p_a = d.P["p0"] / (1 + np.exp((VG - sol[:, 2] - d.P["Vtp"]) / d.P["s"]))
    n_b = d.P["n0"] / (1 + np.exp(-(VG - sol[:, 3] - d.P["Vtn"]) / d.P["s"]))
    ax[1, 0].plot(VG, p_a / d.P["p0"], color=C[1], lw=1.8, label="hole density at interface $p_a/p_0$")
    ax[1, 0].plot(VG, n_b / d.P["n0"], color=C[0], lw=1.8, label="electron density at interface $n_b/n_0$")
    ax[1, 0].plot(VG, S_VG, color="#0b0b0b", lw=2.0, label="S = d ln$I_D$/d ln β (central)")
    ax[1, 0].set(xlabel="$V_G$ (V)", ylabel="fraction", ylim=(-0.02, 1.02),
                 title="(c) Why MC depends on $V_G$: junction sensitivity S")
    ax[1, 0].legend(frameon=False, fontsize=8)
    for c, (v, lab) in zip(C, VGsel):
        ax[1, 1].plot(Bscan, MCscan[v] * 1e6, "o-", color=c, lw=1.8, ms=4, label=f"$V_G$ = {v:.2f} V ({lab})")
    ax[1, 1].set(xlabel="B (mT)", ylabel="MC (ppm)", title="(d) MC(B) at three gate voltages")
    ax[1, 1].legend(frameon=False, fontsize=8)
    fig.tight_layout(); fig.savefig("q3_transfer_vs_B.png", dpi=160, facecolor=fig.get_facecolor())
