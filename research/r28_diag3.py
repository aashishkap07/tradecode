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
j = names.index('BLESS')
day = int(dt.datetime(2026, 4, 13, tzinfo=dt.timezone.utc).timestamp())
i = int(np.where(D == day)[0][0])
print("BLESS Delta price, the last 40 days to 13 Apr 2026 (every 5th) and the day's high:")
print('  ' + '  '.join(f"{dt.datetime.utcfromtimestamp(int(D[k])):%m-%d} {pD[k, j]:.4f}" for k in range(i - 40, i + 1, 5)))
hD = hl[0]
print(f"  13 Apr run price {pD[i-1, j]:.4f} -> next day's high {hD[i, j]:.4f} ({100*(hD[i, j]/pD[i-1, j]-1):+.0f}%), close {pD[i, j]:.4f}")
for v, sp in (('base', {}), ('F1.5', dict(refill=1.5))):
    r = M.run8(allm, cv, allow, hl, rules, record={day}, **sp)
    bk = r['books'][day]
    L = [L for L in bk['legs'] if L['coin'] == 'BLESS'][0]
    n_now = L['qd'] * L['pd_i']
    print(f"{v:5}: BLESS coins on Delta {L['qd']:.0f}, price at the run {L['pd_i']:.4f} -> notional now ${n_now:.1f} "
          f"(target ${0.1*(bk['sd']+bk['sb']):.0f}); stop {L['stop_px']:.4f} = {100*(L['stop_px']/L['pd_i']-1):+.0f}% above")
    ev = [(dt.datetime.utcfromtimestamp(int(D[i1 - 1])).strftime('%Y-%m-%d'), round(a_, 1)) for i1, c, a_, e_ in
          M.sides7(allm, 1000.0, cv, trigger=0.65, allow=allow, cost_mult=5.0, costB=M.COSTB, iso=M.ISO, qbook=True,
                   hl=hl, rules=rules, stops=True, k=1.5, refill=sp.get('refill'), gst=M.GST)['refills'] if c == 'BLESS'] if sp else []
    if ev:
        print(f"       BLESS refills (run date, $ added): {ev[-6:]}")
