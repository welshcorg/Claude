"""
Spin-dependent recombination yield of an electron-hole polaron pair.

Hyperfine (static Gaussian, semiclassical), Zeeman (optional Delta-g), isotropic exchange J,
Haberkorn recombination (k_S, k_T), spin-independent dissociation k_d and single-spin
depolarisation k_sr. Solved exactly in Liouville space and averaged over hyperfine samples.
Fields in mT, rates in s^-1.
"""
import numpy as np

GAMMA = 1.7609e8            # rad s^-1 mT^-1 (g = 2.0023)
G0 = 2.0023
sx = np.array([[0, 1], [1, 0]]) / 2
sy = np.array([[0, -1j], [1j, 0]]) / 2
sz = np.array([[1, 0], [0, -1]]) / 2
I2, I4 = np.eye(2), np.eye(4)
S1 = [np.kron(s, I2) for s in (sx, sy, sz)]
S2 = [np.kron(I2, s) for s in (sx, sy, sz)]
_sing = np.array([0, 1, -1, 0]) / np.sqrt(2)
PS = np.outer(_sing, _sing).astype(complex)
PT = I4 - PS
S1S2 = sum(a @ b for a, b in zip(S1, S2))


def _spre(A):  return np.kron(I4, A)         # vec(A rho), column stacking
def _spost(A): return np.kron(A.T, I4)       # vec(rho A)


D_RELAX = np.zeros((16, 16), complex)
for _Sg in (S1, S2):
    for _a in _Sg:
        D_RELAX += 0.25 * np.kron((2 * _a).T, 2 * _a)
    D_RELAX -= 0.75 * np.eye(16)


def hyperfine_samples(n=1500, a_e=0.5, a_h=1.0, seed=1):
    """rms hyperfine fields [mT]: BBL electron a_e, P(g2T-T) hole a_h (assumed values)."""
    rng = np.random.default_rng(seed)
    return rng.normal(0, a_e / np.sqrt(3), (n, 3)), rng.normal(0, a_h / np.sqrt(3), (n, 3))


def phi_rec(B, J, ksr, kS, kT, kd, hf, dg=0.0):
    """Hyperfine-averaged recombination yield Phi_S + Phi_T for pairs born with random spin."""
    h_e, h_h = hf
    n = len(h_e)
    kS_, kT_, kd_, ksr_ = kS / GAMMA, kT / GAMMA, kd / GAMMA, ksr / GAMMA
    f1, f2 = h_e.copy(), h_h.copy()
    f1[:, 2] += (1 + dg / (2 * G0)) * B
    f2[:, 2] += (1 - dg / (2 * G0)) * B
    H = sum(f1[:, i, None, None] * S1[i] + f2[:, i, None, None] * S2[i] for i in range(3))
    H = H - J * (2 * S1S2 + 0.5 * I4)
    K = kS_ * PS + kT_ * PT + kd_ * I4
    L = (-1j * np.stack([_spre(h) - _spost(h) for h in H])
         - 0.5 * (_spre(K) + _spost(K)) + ksr_ * D_RELAX)
    rho0 = (I4 / 4).reshape(-1, order="F")
    rint = np.linalg.solve(-L, np.broadcast_to(rho0, (n, 16))[..., None])[..., 0]
    rint = rint.reshape(n, 4, 4, order="F")
    Y = kS_ * np.einsum("ij,nji->n", PS, rint) + kT_ * np.einsum("ij,nji->n", PT, rint)
    return float(np.real(Y).mean())
