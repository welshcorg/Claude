"""
Bipolaron (2+) vs polaron (1+) recombination with a BBL electron at an electrolyte-gated junction.

Theory (standard, no fitted parameters):
  * Pair (hole species + electron) diffuses relatively with D = D_h + D_n in the screened Coulomb potential
        U(r)/kT = -Z (r_c/r) exp(-r/lambda_D),   r_c = e^2/(4 pi eps0 eps_r kT)  (Onsager radius)
  * Reaction at contact r = a with intrinsic surface rate kappa (Collins-Kimball / radiation boundary).
  * Steady-state rate constant (Debye-Smoluchowski-Collins-Kimball):
        k = 4 pi D / [ I(a) + D exp(U(a)/kT) / (a^2 kappa) ],   I(x) = int_x^inf exp(U/kT) r^-2 dr
  * Probability that a pair created at separation r0 recombines before escaping:
        P(r0) = I(r0) / [ I(a) + D exp(U(a)/kT) / (a^2 kappa) ]
Per-hole comparison: a bipolaron holds 2 holes, so the relevant ratio is
        R = k_b / (2 k_p)        (R < 1  <=>  bipolaron channel slower per hole  <=>  positive MC in mechanism A)
Validation: Brownian dynamics of the relative coordinate, compared with the analytic P(r0).
Lengths in nm. Only ratios of D and kappa matter.
"""
import numpy as np
from scipy.integrate import quad
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 8.5, "pdf.fonttype": 42})
E2_4PIEPS0 = 1.43996      # eV nm
KT = 0.02569              # eV (300 K)


def r_onsager(eps_r):
    return E2_4PIEPS0 / (eps_r * KT)


def U(r, Z, rc, lam):     # in units of kT
    return -Z * rc / r * (np.exp(-r / lam) if np.isfinite(lam) else 1.0)


def I(x, Z, rc, lam, rout=np.inf):
    # substitute u = 1/r for the infinite range
    lo = 0.0 if not np.isfinite(rout) else 1.0 / rout
    f = lambda u: np.exp(U(1.0 / u, Z, rc, lam)) if u > 0 else 1.0
    pts = [1.0 / x * k for k in (0.1, 0.3, 0.6, 0.9)]
    return quad(f, lo, 1.0 / x, points=[p for p in pts if lo < p < 1.0 / x], limit=400, epsabs=0, epsrel=1e-10)[0]


def rate(Z, D, a, kappa, rc, lam):
    """rate constant (nm^3 per time unit)."""
    contact = D * np.exp(U(a, Z, rc, lam)) / (a * a * kappa) if np.isfinite(kappa) else 0.0
    return 4 * np.pi * D / (I(a, Z, rc, lam) + contact)


def p_react(r0, Z, D, a, kappa, rc, lam, rout=np.inf):
    contact = D * np.exp(U(a, Z, rc, lam)) / (a * a * kappa) if np.isfinite(kappa) else 0.0
    return (I(r0, Z, rc, lam, rout) - (0 if np.isinf(rout) else 0)) / (I(a, Z, rc, lam, rout) + contact)


def ratio(mub_mup, lam, eps_r=4.0, mun_mup=1.0, chi=np.inf, kb_kp=1.0, ab_ap=1.0, a=1.0):
    """R = k_b / (2 k_p). chi = a*kappa_p/D_p-pair (reaction-control index; inf = diffusion-limited)."""
    rc = r_onsager(eps_r)
    Dp = 1.0 + mun_mup                 # D_p + D_n   (D_p = 1)
    Db = mub_mup + mun_mup             # D_b + D_n
    kap_p = chi * Dp / a if np.isfinite(chi) else np.inf
    kap_b = kap_p * kb_kp
    kp = rate(1, Dp, a, kap_p, rc, lam)
    kb = rate(2, Db, a * ab_ap, kap_b, rc, lam)
    return kb / (2 * kp)


# ---------------- Brownian dynamics validation ----------------
def bd_preact(r0, Z, rc, lam, a=1.0, rout=10.0, n=4000, seed=0, eps=0.01):
    rng = np.random.default_rng(seed)
    pos = np.zeros((n, 3)); pos[:, 0] = r0
    alive = np.ones(n, bool); hit = np.zeros(n, bool)
    D = 1.0
    while alive.any():
        p = pos[alive]
        r = np.linalg.norm(p, axis=1)
        e = np.exp(-r / lam) if np.isfinite(lam) else 1.0
        F = -Z * rc * e * (1 / r**2 + (1 / (lam * r) if np.isfinite(lam) else 0.0))   # radial force (kT/nm), attractive
        gap = r - (a + eps)
        dt = np.maximum(0.02 * np.minimum(np.minimum(gap**2, gap / (np.abs(F) + 1e-12)), (rout - r)**2), 1e-8)
        step = (D * F * dt)[:, None] * p / r[:, None] + np.sqrt(2 * D * dt)[:, None] * rng.standard_normal(p.shape)
        p = p + step
        r = np.linalg.norm(p, axis=1)
        idx = np.where(alive)[0]
        pos[idx] = p
        h = r <= a + eps
        o = r >= rout
        hit[idx[h]] = True
        alive[idx[h | o]] = False
    return hit.mean(), np.sqrt(hit.mean() * (1 - hit.mean()) / n)


def main():
    out = {}
    fig, ax = plt.subplots(2, 3, figsize=(10.5, 6.6))
    ax = ax.ravel()
    a = 1.0

    # (a) validation: analytic vs Brownian dynamics, P(recombination) for a pair born at r0
    eps_r, rout = 4.0, 10.0
    rc = r_onsager(eps_r)
    r0s = np.array([1.5, 2, 3, 5, 7])
    A = ax[0]
    print("BD validation (eps_r=4, a=1 nm, absorbing contact, escape at 10 nm)")
    for Z, lam, col, ls in [(1, np.inf, "C0", "-"), (2, np.inf, "C3", "-"), (1, 1.0, "C0", "--"), (2, 1.0, "C3", "--")]:
        rr = np.linspace(1.05, 9.5, 60)
        an = [I(x, Z, rc, lam, rout) / I(a + 0.01, Z, rc, lam, rout) for x in rr]
        A.plot(rr, an, ls, c=col, label=f"Z={Z}, λ_D={'∞' if np.isinf(lam) else '1 nm'}")
        for x in r0s:
            pb, se = bd_preact(x, Z, rc, lam, a, rout, n=2000, seed=int(10 * x) + Z)
            pa = I(x, Z, rc, lam, rout) / I(a + 0.01, Z, rc, lam, rout)
            A.errorbar(x, pb, yerr=2 * se, fmt="o", ms=3.5, c=col, mfc="white")
            print(f"  Z={Z} lam={lam}: r0={x}: BD {pb:.3f}±{se:.3f}  analytic {pa:.3f}")
    A.set(xlabel="initial separation r₀ (nm)", ylabel="P(recombine before escape)",
          title="(a) analytic theory vs Brownian dynamics", ylim=(0, 1.05))
    A.legend(fontsize=6.5, title="lines: theory, ○: simulation", title_fontsize=6.5)

    # (b) per-encounter probability vs screening for p and b (equal mobilities, diffusion-limited)
    B = ax[1]
    lams = np.logspace(-0.6, 2, 40)
    for Z, col in [(1, "C0"), (2, "C3")]:
        for r0, ls in [(2.0, "-"), (4.0, "--")]:
            B.semilogx(lams, [p_react(r0, Z, 2.0, a, np.inf, rc, l) for l in lams], ls, c=col,
                       label=f"{'polaron' if Z == 1 else 'bipolaron'}, r₀={r0:g} nm")
    B.axvspan(0.25, 3, color="0.9", zorder=0)
    B.text(0.27, 0.05, "electrolyte-swollen\nEGT film", fontsize=6.5)
    B.set(xlabel="screening length λ_D (nm)", ylabel="P(recombination | encounter)",
          title="(b) screening removes the 2+ advantage", ylim=(0, 1.02))
    B.legend(fontsize=6.5)

    # (c) R = k_b/(2k_p) vs lambda_D for several mobility ratios
    C = ax[2]
    for m, col in [(1.0, "k"), (0.3, "C1"), (0.1, "C3"), (0.01, "C4")]:
        C.semilogx(lams, [ratio(m, l) for l in lams], c=col, label=f"μ_b/μ_p = {m:g}")
    C.axhline(1, c="0.4", lw=0.8, ls=":")
    C.axvspan(0.25, 3, color="0.9", zorder=0)
    C.set(xlabel="screening length λ_D (nm)", ylabel="R = k_b / 2k_p  (per hole)",
          title="(c) per-hole rate ratio (μ_n = μ_p, ε_r = 4)", ylim=(0, 1.3))
    C.text(3, 1.04, "bipolaron faster per hole", fontsize=6.5); C.text(3, 0.12, "bipolaron slower per hole → MC > 0", fontsize=6.5)
    C.legend(fontsize=6.5, loc="center left")

    # (d) map R over (mu_b/mu_p, lambda_D)
    Dm = ax[3]
    mm = np.logspace(-2, np.log10(3), 45); ll = np.logspace(-0.6, 2, 45)
    M = np.array([[ratio(m, l) for m in mm] for l in ll])
    cs = Dm.contourf(mm, ll, M, levels=[0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 2], cmap="RdBu_r")
    Dm.contour(mm, ll, M, levels=[1], colors="k", linewidths=1.2)
    Dm.set(xscale="log", yscale="log", xlabel="μ_b / μ_p", ylabel="λ_D (nm)", title="(d) R map (diffusion-limited)")
    fig.colorbar(cs, ax=Dm, fraction=0.046)

    # (e) regime map: reaction control chi vs intrinsic ET ratio kappa_b/kappa_p (lambda_D = 1 nm, mu_b = 0.3 mu_p)
    E = ax[4]
    cc = np.logspace(-4, 2, 40); kk = np.logspace(-3, 1, 40)
    M2 = np.array([[ratio(0.3, 1.0, 4.0, 1.0, c, k) for c in cc] for k in kk])
    cs2 = E.contourf(cc, kk, np.log10(M2), levels=np.linspace(-1.5, 1.5, 13), cmap="RdBu_r", extend="both")
    E.contour(cc, kk, M2, levels=[1], colors="k", linewidths=1.2)
    E.set(xscale="log", yscale="log", xlabel="χ = aκ/D  ($\\gg$1 encounter-limited, $\\ll$1 reaction-limited)",
          ylabel="κ_b/κ_p  (intrinsic electron-transfer ratio)", title="(e) log₁₀R: encounter- vs reaction-limited")
    fig.colorbar(cs2, ax=E, fraction=0.046)
    E.text(3, 0.002, "R < 1", fontsize=7, color="w"); E.text(2e-4, 3, "R > 1", fontsize=7, color="w")
    for c in (1e-3, 1e-2, 1e-1, 1, 10):
        out[f"chi={c:g}"] = {k: round(ratio(0.3, 1.0, 4.0, 1.0, c, k), 3) for k in (0.01, 0.1, 1)}

    # (f) Monte Carlo over plausible EGT parameter ranges
    F = ax[5]
    rng = np.random.default_rng(7)
    def lu(lo, hi, n): return 10 ** rng.uniform(np.log10(lo), np.log10(hi), n)
    N = 2000
    priors = {
        "encounter-limited (χ 1–100), EGT λ_D 0.3–3 nm": dict(lam=(0.3, 3), mub=(0.1, 2), chi=(1, 100)),
        "encounter-limited (χ 1–100), dry λ_D 10–100 nm": dict(lam=(10, 100), mub=(0.1, 2), chi=(1, 100)),
        "reaction-limited (χ 1e-4–1e-2), EGT λ_D 0.3–3 nm": dict(lam=(0.3, 3), mub=(0.1, 2), chi=(1e-4, 1e-2)),
    }
    res = {}
    for j, (name, pr) in enumerate(priors.items()):
        lam = lu(*pr["lam"], N); mub = lu(*pr["mub"], N)
        eps = lu(3, 10, N); mun = lu(0.1, 10, N); chi = lu(*pr['chi'], N)
        kbkp = lu(0.1, 2, N); abap = rng.uniform(0.8, 1.5, N)
        R = np.array([ratio(*args) for args in zip(mub, lam, eps, mun, chi, kbkp, abap)])
        res[name] = R
        frac = (R < 1).mean()
        F.hist(np.log10(R), bins=50, histtype="step", lw=1.4, density=True,
               label=f"{name}\nP(R<1) = {frac:.2f}, median R = {np.median(R):.2f}")
        print(f"MC prior [{name}]: P(R<1)={frac:.3f}, median={np.median(R):.3f}, 5-95%={np.percentile(R,5):.3f}-{np.percentile(R,95):.3f}")
    F.axvline(0, c="0.4", ls=":", lw=0.8)
    F.set(xlabel="log₁₀ R", ylabel="density", title="(f) uncertainty propagation")
    F.legend(fontsize=5.8, loc="upper left")

    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(f"bipolaron_recomb.{ext}", dpi=200)

    print("\nLimits check:")
    for lam in (np.inf, 0.3):
        print(f"  lam={lam}: R(mu_b=mu_p)={ratio(1, lam):.3f}, R(mu_b=0.1)={ratio(0.1, lam):.3f}")
    print("  regime map samples (mu_b=0.3 mu_p, lam=1nm):", out)


if __name__ == "__main__":
    main()
