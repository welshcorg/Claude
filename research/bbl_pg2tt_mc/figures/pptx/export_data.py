"""Export mechanism-A simulation curves to JSON for native (editable) PowerPoint charts."""
import json, sys, os
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from pp_pair import pair_yields, hf_pp
from spin_pair import phi_rec, hyperfine_samples
from mech_a_verify import mc_A, PAIR

hf = hf_pp(800)
Bs = np.logspace(-1, 3, 41)
Y0 = pair_yields(0, PAIR["kS"], PAIR["kd"], hf, PAIR["ksr"])
Y = np.array([pair_yields(B, PAIR["kS"], PAIR["kd"], hf, PAIR["ksr"]) for B in Bs])
rB, eB = Y[:, 0] / Y0[0], Y[:, 1] / Y0[1]
r100 = float(np.interp(100, Bs, rB))
mcA = np.array([mc_A(0.3, 30, 0.1, r) for r in rB]) * 100

hfe = hyperfine_samples(500, 0.5, 1.0, seed=2)
Bb = np.logspace(-1, np.log10(2000), 41)
eh = {}
for dg in (0.0, 3e-3):
    p0 = phi_rec(0, 0.0, 1e7, 1e7, 1e8, 1e7, hfe, dg)
    eh[dg] = [100 * (phi_rec(B, 0.0, 1e7, 1e7, 1e8, 1e7, hfe, dg) / p0 - 1) for B in Bb]

fb = np.linspace(0.02, 0.9, 45)
mag = {f"{t}": [100 * mc_A(f, t, 0.1, r100) for f in fb] for t in (100, 10, 1)}

VG = np.linspace(1.0, 0.0, 101)
sig = lambda x: 1 / (1 + np.exp(-x))
ptot, nrel = sig((0.70 - VG) / 0.06), sig((VG - 0.40) / 0.06)
vg = {}
for thm in (1, 10, 100):
    I0, I1 = [], []
    for pt, nn in zip(ptot, nrel):
        t = thm * nn
        for rr, L in ((1.0, I0), (r100, I1)):
            A = 3.0 * rr / (rr + t)
            p = (-1 + np.sqrt(1 + 8 * A * pt)) / (4 * A)
            L.append(nn * (p + 0.1 * A * p * p))
    I0, I1 = np.array(I0), np.array(I1)
    vg[thm] = dict(I0=(I0 / I0.max()).tolist(), I1=(I1 / I0.max()).tolist(), MC=(100 * (I1 / I0 - 1)).tolist())

out = dict(B=Bs.tolist(), r=rB.tolist(), e=eB.tolist(), ratio=(rB / eB).tolist(), mcA=mcA.tolist(),
           Bb=Bb.tolist(), eh0=eh[0.0], eh3=eh[3e-3], fb=fb.tolist(), mag=mag,
           VG=VG.tolist(), vg={str(k): v for k, v in vg.items()}, r100=r100)
json.dump(out, open(os.path.join(os.path.dirname(__file__), "mechA_data.json"), "w"))
print("ok", r100, max(mcA), min(eh[0.0]), min(eh[3e-3]))
