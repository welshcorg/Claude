"""
Like-charge (hole-hole) pair on P(g2T-T): spin-selective bipolaron formation.

Pair (p,p) formed by encounter. Singlet channel -> bipolaron (rate kS), triplet cannot form
(kT = 0), spin-independent separation kd, spin relaxation ksr. Both spins on the same polymer,
so dg = 0 by default.

Returns, for each field B:
  Phi_f   : bipolaron formation yield of a pair born with random spin (encounter p + p)
  Esc_S   : separation (escape) yield of a pair born in the singlet (bipolaron dissociation)
These two set the effective forward/backward rates of p + p <-> b.
"""
import numpy as np
from spin_pair import GAMMA, G0, S1, S2, PS, PT, I4, S1S2, _spre, _spost, D_RELAX


def pair_yields(B, kS, kd, hf, ksr=0.0, J=0.0, dg=0.0):
    h1, h2 = hf
    n = len(h1)
    kS_, kd_, ksr_ = kS / GAMMA, kd / GAMMA, ksr / GAMMA
    f1, f2 = h1.copy(), h2.copy()
    f1[:, 2] += (1 + dg / (2 * G0)) * B
    f2[:, 2] += (1 - dg / (2 * G0)) * B
    H = sum(f1[:, i, None, None] * S1[i] + f2[:, i, None, None] * S2[i] for i in range(3))
    H = H - J * (2 * S1S2 + 0.5 * I4)
    K = kS_ * PS + kd_ * I4
    L = (-1j * np.stack([_spre(h) - _spost(h) for h in H])
         - 0.5 * (_spre(K) + _spost(K)) + ksr_ * D_RELAX)
    out = []
    for rho0 in (I4 / 4, PS):
        v = rho0.reshape(-1, order="F")
        r = np.linalg.solve(-L, np.broadcast_to(v, (n, 16))[..., None])[..., 0]
        r = r.reshape(n, 4, 4, order="F")
        yS = np.real(kS_ * np.einsum("ij,nji->n", PS, r)).mean()
        yE = np.real(kd_ * np.einsum("nii->n", r)).mean()
        out.append((yS, yE))
    (Phi_f, _), (_, Esc_S) = out
    return Phi_f, Esc_S


def hf_pp(n=1500, a=1.0, seed=3):
    """Two P(g2T-T) hole polarons, rms hyperfine a [mT] each (assumed)."""
    rng = np.random.default_rng(seed)
    return rng.normal(0, a / np.sqrt(3), (n, 3)), rng.normal(0, a / np.sqrt(3), (n, 3))
