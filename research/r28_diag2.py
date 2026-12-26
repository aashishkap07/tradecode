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
day = int(dt.datetime(2026, 4, 13, tzinfo=dt.timezone.utc).timestamp())
for v, sp in (('base', {}), ('F1.5', dict(refill=1.5)), ('F2', dict(refill=2.0)), ('G', dict(gst_gap=True))):
    r = M.run8(allm, cv, allow, hl, rules, record={day}, **sp)
    bk = r['books'][day]
    x = Z.minute_day6(bk, day, prods, mcache, M.ISO, True, stops=True)
    print(f"\n{v}: Delta ${bk['sd']:.0f}  CoinDCX ${bk['sb']:.0f}  half ${bk['half']:.0f}  CoinDCX free ${bk['free']:.0f}  "
          f"-> replay low Delta {100*x['low_dh']:.1f}% CoinDCX {100*x['low_bh']:.1f}% of the half")
    for L in sorted(bk['legs'], key=lambda L: -L['size']):
        print(f"   {L['coin']:7} side {L['side']:+d} size ${L['size']:6.1f} (vs target ${0.1*(bk['sd']+bk['sb']):.0f})  "
              f"CoinDCX margin ${L['m']:5.1f} lev {L['L']}  stop {L['stop_px']}")
    big = {c: v_ for c, v_ in x['res'].items() if isinstance(v_, dict) and (v_.get('liq') or v_.get('stop'))}
    print("   liquidated/stopped in the minute replay:", big if big else 'none')
