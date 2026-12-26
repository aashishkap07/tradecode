#!/usr/bin/env python3
"""Round 28 double-check (reported, not a bar). Run: C524_MARK=1 python3 research/r28_diagN.py XV_CACHE MINUTE_CACHE HL_CACHE"""
import os, sys, io, json, contextlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r28_round28 as M
Z, X, S, T = M.Z, M.X, M.S, M.T
cache, mcache, hcache = sys.argv[1:4]
J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'r26_round26.json')))
allow = set(J['coins']); turn = J['turnover']
rules = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'r26_dcx_rules.json')))['rules']
with contextlib.redirect_stdout(io.StringIO()):
    prods, res = X.load(cache)
allm = X.matrices(prods, res, shift00=True, mark=True)
cv = S.delta_cv()
hl = T.hl_matrices(allm[0], allm[1], prods, {c for c, t_ in turn.items() if t_ >= 75000} | allow, hcache)
sd = Z.sides6(allm, 1000.0, cv, trigger=0.65, allow=allow, cost_mult=5.0, costB=M.COSTB, iso=M.ISO, qbook=True, hl=hl,
              rules=rules, stops=True, k=1.5)
for g in (0.18, 0.0):
    r = Z.legs6(*allm, cv=cv, cap=1000.0, allow=allow, costB=M.COSTB, cost_mult=5.0, gst=g, liqs=sd['liqs'],
                skipped=sd['skipped'], stops=sd['stops'], trims=sd['trims'])
    print(f"legs6 (Round 26 measure) GST {g}: {100 * r['pre'] / 26:+.2f}% a month before tax")
for g in (0.18, 0.0):
    r = M.run8(allm, cv, allow, hl, rules, gst=g)
    print(f"real accounts GST {g}: {100 * r['avg']:+.2f}% a month before tax")
r = M.run8(allm, cv, allow, hl, rules, gst_gap=True, gst=0.0)
print(f"G, real accounts, GST 0: {100 * r['avg']:+.2f}%")
