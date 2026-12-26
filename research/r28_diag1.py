#!/usr/bin/env python3
"""Round 28 double-check (reported, not a bar). Run: C524_MARK=1 python3 research/r28_diagN.py XV_CACHE MINUTE_CACHE HL_CACHE"""
import os, sys, io, json, contextlib, datetime as dt
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r28_round28 as M
Z, X, S, T, R, P = M.Z, M.X, M.S, M.T, M.R, M.P
cache, mcache, hcache = sys.argv[1:4]
J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'r26_round26.json')))
allow = set(J['coins']); turn = J['turnover']
rules = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'r26_dcx_rules.json')))['rules']
with contextlib.redirect_stdout(io.StringIO()):
    prods, res = X.load(cache)
allm = X.matrices(prods, res, shift00=True, mark=True)
cv = S.delta_cv()
hl = T.hl_matrices(allm[0], allm[1], prods, {c for c, t_ in turn.items() if t_ >= 75000} | allow, hcache)
D, names, fD, fB, pD, pB = allm
# (i) months Oct / Nov 2026 at costs x1 and x5, base and G, real accounts; and legs6 (Round 26 measure)
for cm in (1.0, 5.0):
    for v, sp in (('base', {}), ('G', dict(gst_gap=True)), ('F1.5', dict(refill=1.5))):
        r = M.run8(allm, cv, allow, hl, rules, cost_mult=cm, **sp)
        print(f"x{cm:.0f} {v:5} real accounts: Oct26 {100*r['months']['2026-10']:+.2f}% Nov26 {100*r['months']['2026-11']:+.2f}%  "
              f"avg {100*r['avg']:+.2f}%/mo  after T1 {100*r['after1']:+.2f}%")
    b7 = M.Y.run7(allm, cv, allow, hl, rules, cost_mult=cm)
    print(f"x{cm:.0f} base legs6 (R26 measure): Oct26 {100*b7['months']['2026-10']:+.2f}% Nov26 {100*b7['months']['2026-11']:+.2f}% "
          f"avg {100*b7['avg']:+.2f}%/mo after T1 {100*b7['after1']:+.2f}%")
# (ii) GST effect inside the accounts: base with gst 0
r0 = M.run8(allm, cv, allow, hl, rules, gst=0.0)
print(f"base real accounts, no GST: avg {100*r0['avg']:+.2f}%/mo (with GST {100*M.run8(allm, cv, allow, hl, rules)['avg']:+.2f}%)")
# (iv) the G signal by hand on 5 random (day, coin) points
s7g, _ = M._s7g(D, names, fD, fB, allow)
rng = np.random.default_rng(1)
pts = [(i, j) for i in range(10, len(D)) for j in range(len(names)) if np.isfinite(s7g[i, j]) and s7g[i, j] != 0]
for i, j in [pts[k] for k in rng.choice(len(pts), 5, replace=False)]:
    raw = np.mean(fD[i-6:i+1, j] - fB[i-6:i+1, j]) * 365
    s = np.sign(raw)
    g = lambda x: x * 1.18 if x < 0 else x
    net = np.mean([g(s*fD[k, j]) + g(-s*fB[k, j]) for k in range(i-6, i+1)]) * 365
    print(f"G check {names[j]:8} {dt.datetime.utcfromtimestamp(int(D[i])):%Y-%m-%d}: raw {100*raw:+7.1f}%/yr  hand {100*s*max(net,0):+7.1f}%  code {100*s7g[i,j]:+7.1f}%")
