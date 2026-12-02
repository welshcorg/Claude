"""
Mechanism A test: spin-selective hole-bipolaron formation at the P(g2T-T)|BBL interface.

Interface kinetics (holes in P(g2T-T) next to the junction, electrons n in BBL):
  p + p  <->  (pp) pair  -> b        formation yield Phi_f(B) per encounter   (spin: singlet only)
  b  -> (pp)_S pair -> p + p         dissociation k_b, escape yield Esc_S(B)  (pair born singlet)
  b + n -> p                         sink, k_rb (spin-independent: b has S = 0)
  p + n -> 0                         recombination, k_r (carries the current)
Gate fixes p + 2b = p_tot; junction-limited (S = 1) unless stated.

Steady state:  b = Keq p^2 * r/(r + theta),   r = Phi_f(B)/Phi_f(0) = Esc_S(B)/Esc_S(0),
               theta = k_rb n / (k_b Esc_S(0)),  rho = k_rb/k_r,   I ~ k_r n (p + rho b).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pp_pair import pair_yields, hf_pp
from spin_pair import phi_rec, hyperfine_samples

plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 9, "pdf.fonttype": 42})
PAIR = dict(kS=1e8, kd=1e7, ksr=1e7)          # central hole-hole pair rates (assumed)
hf = hf_pp(800)

# ---------------- spin part ----------------
Bs = np.r_[0, np.logspace(-1, 3, 33)]
Y = np.array([pair_yields(B, PAIR["kS"], PAIR["kd"], hf, PAIR["ksr"]) for B in Bs])
rB = Y[:, 0] / Y[0, 0]
eB = Y[:, 1] / Y[0, 1]
r100 = np.interp(100, Bs, rB)


def junction(A0, theta, rho, r, ptot=1.0):
    """A0 = Keq/(1+theta)*ptot-scaled at B=0. Returns (I_rel, b, p)."""
    Keq = A0 * (1 + theta)
    A = Keq * r / (r + theta)
    p = ptot if A == 0 else (-1 + np.sqrt(1 + 8 * A * ptot)) / (4 * A)
    b = A * p * p
    return p + rho * b, b, p


def mc_A(fb0, theta, rho, r):
    # choose A0 so that f_b(B=0) = fb0 at ptot = 1:  p = 1 - fb0, b = fb0/2
    A0 = (fb0 / 2) / (1 - fb0) ** 2
    I0 = junction(A0, theta, rho, 1.0)[0]
    I1 = junction(A0, theta, rho, r)[0]
    return I1 / I0 - 1


def main():
    fig, ax = plt.subplots(2, 3, figsize=(10.5, 6.6))
    ax = ax.ravel()

    # (a) detailed balance
    a = ax[0]
    a.semilogx(Bs[1:], rB[1:], "-", c="C0", label=r"formation yield $\Phi_f(B)$")
    a.semilogx(Bs[1:], eB[1:], "--", c="C1", label=r"escape after dissociation $E_S(B)$")
    a.semilogx(Bs[1:], (rB / eB)[1:], "-", c="k", lw=1.2, label=r"ratio $\to K_{eq}$")
    a.set(xlabel="B (mT)", ylabel="normalized to B = 0", ylim=(0.75, 1.05),
          title="(a) field changes both directions equally")
    a.legend(fontsize=7, loc="lower left")

    # (b) line shapes: A vs B
    b = ax[1]
    mcA = np.array([mc_A(0.3, 30, 0.1, r) for r in rB])
    hfe = hyperfine_samples(500, 0.5, 1.0, seed=2)
    Bb = np.r_[0, np.logspace(-1, np.log10(2000), 30)]
    out = {}
    for dg in (0.0, 1e-3, 3e-3):
        ph = np.array([phi_rec(B, 0.0, 1e7, 1e7, 1e8, 1e7, hfe, dg) for B in Bb])
        out[dg] = ph / ph[0] - 1
    b.semilogx(Bs[1:], 100 * mcA[1:] / mcA[np.argmin(abs(Bs - 100))], c="C3", lw=2,
               label="A: hole bipolarons (Δg = 0)")
    ref = out[0.0][np.argmin(abs(Bb - 100))]
    for dg, ls in zip(out, ["-", "--", ":"]):
        b.semilogx(Bb[1:], 100 * out[dg][1:] / ref, ls, c="C0",
                   label=f"e–h pair (shape only; sign is −), Δg = {dg:g}")
    b.axhline(0, c="0.6", lw=0.6)
    b.set(xlabel="B (mT)", ylabel="MC / MC(100 mT)  (%)", title="(b) line shape (normalized at 100 mT)",
          ylim=(-10, 115))
    b.legend(fontsize=7, loc="upper left")

    # (c) map theta x rho at fb0 = 0.3
    c = ax[2]
    th = np.logspace(-2, 3, 80); rh = np.logspace(-2, 1, 80)
    M = np.array([[mc_A(0.3, t, q, r100) for t in th] for q in rh]) * 100
    lv = np.array([-4, -2, -1, -0.3, 0.3, 1, 2, 3, 4])
    cs = c.contourf(th, rh, M, levels=np.r_[-6, lv, 6], cmap="RdBu_r", vmin=-6, vmax=6)
    c.contour(th, rh, M, levels=[0], colors="k", linewidths=1)
    c.contour(th, rh, M, levels=[2], colors="k", linewidths=0.8, linestyles="--")
    c.set(xscale="log", yscale="log", xlabel=r"$\theta = k_{rb}n/(k_bE_S)$  (sink / back-dissociation)",
          ylabel=r"$\rho = k_{rb}/k_r$", title=f"(c) MC$_{{junc}}$ at 100 mT (%), $f_b$=0.3, 1−r={1-r100:.2f}")
    fig.colorbar(cs, ax=c, fraction=0.046)
    c.text(0.012, 3, "negative (ρ > 2)", fontsize=7)
    c.text(0.012, 0.02, "≈ 0: equilibrium\n(no sink)", fontsize=7)
    c.text(40, 0.02, "positive", fontsize=7, color="w")

    # (d) MC vs fb0 at strong sink
    d = ax[3]
    fb = np.linspace(0.01, 0.9, 60)
    for t, rho, ls in [(1000, 0.0, "-"), (30, 0.1, "--"), (3, 0.1, "-."), (0.3, 0.1, ":")]:
        d.plot(fb, [100 * mc_A(f, t, rho, r100) for f in fb], ls, c="C3",
               label=f"θ = {t:g}, ρ = {rho:g}")
    d.plot(fb, 100 * (1 - r100) * fb / (1 - fb) / (1 + 2 * fb / (1 - fb)), c="k", lw=0.6,
           label="small-signal approx. (1−r)x/(1+2x)")
    d.axhspan(1, 5, color="C2", alpha=0.12)
    d.text(0.03, 3.9, "measured: few %", fontsize=7, color="C2")
    d.set(xlabel=r"bipolaron fraction $f_b = 2b/p_{tot}$ (B = 0)", ylabel="MC$_{junc}$ (100 mT, %)",
          title="(d) magnitude vs bipolaron fraction")
    d.legend(fontsize=7)

    # (e, f) gate dependence (illustrative junction-limited model; upturn below valley not modelled)
    VG = np.linspace(1.0, 0.0, 201)
    sig = lambda x: 1 / (1 + np.exp(-x))
    ptot = sig((0.70 - VG) / 0.06)          # P(g2T-T) doping grows as VG decreases
    nrel = sig((VG - 0.40) / 0.06)          # BBL de-doped as VG decreases (cause of NDT)
    kappa, rho = 3.0, 0.1
    e, f = ax[4], ax[5]
    for thm, col in [(1, "C1"), (10, "C3"), (100, "C4")]:
        I0, I1, MC = [], [], []
        for pt, nn in zip(ptot, nrel):
            t = thm * nn
            for rr, L in ((1.0, I0), (r100, I1)):
                Aeff = kappa * rr / (rr + t)
                p = (-1 + np.sqrt(1 + 8 * Aeff * pt)) / (4 * Aeff)
                L.append(nn * (p + rho * Aeff * p * p))
        I0, I1 = np.array(I0), np.array(I1)
        MC = 100 * (I1 / I0 - 1)
        if thm == 10:
            e.plot(VG, I0 / I0.max(), c="k", label="B = 0")
            e.plot(VG, I1 / I0.max(), "--", c="C3", label="B = 100 mT (θ$_{max}$=10)")
        f.plot(VG, MC, c=col, label=f"A, θ$_{{max}}$ = {thm}")
        ip = np.argmax(I0); iv = np.argmin(abs(VG - 0.30))
        print(f"theta_max={thm}: peak VG={VG[ip]:.3f} MC_peak={MC[ip]:.2f}%  MC(0.45)={MC[np.argmin(abs(VG-0.45))]:.2f}%  MC(0.30)={MC[iv]:.2f}%  I(0.30)/Ipk={I0[iv]/I0[ip]:.3f}  MC max={MC.max():.2f}% at {VG[MC.argmax()]:.2f} V")
    mcB = 100 * out[0.0][np.argmin(abs(Bb - 100))]
    f.axhline(mcB, c="C0", ls="--", label="e–h pair alone: negative, VG-flat")
    f.axhline(0, c="0.5", lw=0.8, label="single P(g2T-T) or BBL: 0 (no sink)")
    for a_ in (e, f):
        a_.axvspan(0.30, 0.565, color="0.85", zorder=0)
        a_.invert_xaxis(); a_.set_xlabel("$V_G$ (V)  (sweep 1 → 0 V)")
    e.text(0.43, 0.05, "NDT", ha="center", fontsize=8)
    e.set(ylabel="I (norm.)", title="(e) model transfer, junction-limited")
    e.legend(fontsize=7)
    f.set(ylabel="MC (100 mT, %)", title="(f) MC vs $V_G$: A depends on n and $p_{tot}$")
    f.legend(fontsize=6.5, loc="lower left", bbox_to_anchor=(0.0, 0.12))
    f.set_ylim(-1.6, 5.2)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(f"mech_a_verify.{ext}", dpi=200)

    # numbers for the text
    print(f"pair rates {PAIR}: 1-r(100 mT) = {1-r100:.3f}")
    print("max |K(B)/K(0)-1| =", np.abs(rB / eB - 1).max())
    for t in (0.1, 1, 10, 100):
        print(f"theta={t:5}: MC(fb=0.3,rho=0.1) = {100*mc_A(0.3,t,0.1,r100):.2f} %   rho=1: {100*mc_A(0.3,t,1,r100):.2f}  rho=3: {100*mc_A(0.3,t,3,r100):.2f}")
    print("B mechanism dPhi/Phi at 100 mT, dg=0:", mcB, "  at 2 T:", {k: 100*v[-1] for k, v in out.items()})
    print("A at 1 T / 100 mT:", mcA[np.argmin(abs(Bs-1000))] / mcA[np.argmin(abs(Bs-100))])
    i = np.argmin(abs(Bs - 100)); half = mcA[i] / 2
    print("A B_half (mT):", np.interp(half, mcA[1:], Bs[1:]))


if __name__ == "__main__":
    main()
