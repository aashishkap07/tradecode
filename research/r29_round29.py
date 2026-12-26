#!/usr/bin/env python3
"""Round 29 (pre-registered in research/r29_preregistration.md, pushed before this ran): does reacting faster to dead
gaps earn more? W3 / W5 (a 3- or 5-day window), X3 (also out on the 3-day gap), E3 (in only when the 3-day gap agrees),
EX3 (both), against the plan (G, the 7-day gap after GST), in the real accounts.

    C524_MARK=1 python3 research/r29_round29.py XV_CACHE MINUTE_CACHE HL_CACHE

Engine: Round 28's sides7 with four exact text edits (each must apply exactly once) as sides8: the signal, an optional
entry condition, an optional exit condition. Round 28's run8 measures every variant, unchanged. Binance's 1-minute mark
prices missing from the cache come from its public archive (data.binance.vision).
"""
import os, sys, io, json, time, zipfile, warnings, contextlib, datetime as dt
from concurrent.futures import ThreadPoolExecutor
from multiprocessing import get_context
import numpy as np, requests

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
warnings.filterwarnings('ignore', category=DeprecationWarning)
import r28_round28 as M
Z, X, S, T, Q, R = M.Z, M.X, M.S, M.T, M.Q, M.R
GST = M.GST
BASE = 'base (G)'
VAR = {BASE: dict(w=7), 'W3': dict(w=3), 'W5': dict(w=5), 'X3': dict(w=7, ex=3), 'E3': dict(w=7, ent=3),
       'EX3': dict(w=7, ent=3, ex=3)}
ARCH = 'https://data.binance.vision/data/futures/um/daily/markPriceKlines/{s}/1m/{s}-1m-{d}.zip'

EDITS = [
    ("def sides7(", "def sides8("),
    ("eq_log=None, pc_log=None, dep_log=None):", "eq_log=None, pc_log=None, dep_log=None, sx=None):"),
    ("    s7, _am = (_s7g if gst_gap else R._s7)(Dd, names, fD, fB, allow if allow is not None else set(names))",
     "    s7, _am = (_s7g if gst_gap else R._s7)(Dd, names, fD, fB, allow if allow is not None else set(names))\n"
     "    if sx is not None:\n        s7 = sx['s']"),
    ("            if np.isnan(sig[j]) or abs(sig[j]) < X.EXIT_ or np.sign(sig[j]) != held[j]:",
     "            if np.isnan(sig[j]) or abs(sig[j]) < X.EXIT_ or np.sign(sig[j]) != held[j] or (\n"
     "                    sx is not None and sx.get('ex') is not None and sx['ex'][i, j] * held[j] < X.EXIT_):"),
    ("        cand = [j for j in range(kn) if j not in held and not np.isnan(sig[j]) and abs(sig[j]) >= X.ENTER and ok[i + 1, j]]",
     "        cand = [j for j in range(kn) if j not in held and not np.isnan(sig[j]) and abs(sig[j]) >= X.ENTER and ok[i + 1, j]\n"
     "                and (sx is None or sx.get('ent') is None or sx['ent'][i, j] * np.sign(sig[j]) >= X.ENTER)]"),
]


def _build():
    src = M.SIDES7_SRC
    for old, new in EDITS:
        n = src.count(old)
        if n != 1:
            raise SystemExit(f"sides8: an edit applies {n} times, not once: {old[:70]!r}")
        src = src.replace(old, new)
    ns = dict(vars(Z)); ns['_s7g'] = M._s7g
    exec(compile(src, 'sides8 (r29_round29.py: Round 28 sides7 + the edits above)', 'exec'), ns)
    return ns['sides8']


sides8 = _build()


def gap_net(D, fD, fB, win, g=GST):
    """Round 28's G over `win` days (win 7 == M._s7g before its coin mask); nothing before day 7 for any window"""
    sp = fD - fB
    out = np.full_like(sp, np.nan)
    with np.errstate(invalid='ignore'), warnings.catch_warnings():
        warnings.simplefilter('ignore', RuntimeWarning)
        for i in range(X.WIN - 1, len(D)):
            lo = i - win + 1
            blk = sp[lo:i + 1]
            n = (~np.isnan(blk)).sum(0)
            raw = np.where(n >= win, np.nanmean(blk, 0) * 365, np.nan)
            s = np.sign(raw)
            a, b = s[None, :] * fD[lo:i + 1], -s[None, :] * fB[lo:i + 1]
            net = np.where(a < 0, a * (1 + g), a) + np.where(b < 0, b * (1 + g), b)
            out[i] = np.where(np.isnan(raw), np.nan, s * np.maximum(np.nanmean(net, 0) * 365, 0.0))
    return out


W = {}                                                              # the shared data (forked to the workers)


def job(a):
    """one run of Round 28's run8 on a variant's signals; `keep`: books, day results and the held log too"""
    v, cm, allow, keep = a
    sp, G = VAR[v], W['G']
    mask = np.array([n in allow for n in W['allm'][1]])
    cut = lambda m: np.where(mask[None, :], m, np.nan)
    sx = dict(s=cut(G[sp['w']]), ex=cut(G[sp['ex']]) if sp.get('ex') else None, ent=cut(G[sp['ent']]) if sp.get('ent') else None)
    last = {}

    def sd_(*p, **k):
        last['sd'] = sides8(*p, sx=sx, log_held=True, **k)
        return last['sd']
    M.sides7 = sd_
    r = M.run8(W['allm'], W['cv'], allow, W['hl'], W['rules'], gst_gap=True, cost_mult=cm, record=W['days'] if keep else None)
    hl = last['sd']['held_log']; ks = sorted(hl)
    r['swaps_yr'] = sum(len({j for j, _ in hl[a_]} - {j for j, _ in hl[b_]}) for a_, b_ in zip(ks, ks[1:]) if b_ >= X.WIN) \
        / last['sd']['years']
    if not keep:
        r['books'] = r['dayres'] = None
    return r


def arch_1m(sym, t0, t1, mcache):
    """R.bn_1m's series, {second: (high, low, close)}: the cache, else Binance's public archive"""
    f = os.path.join(mcache, f"b1m_{sym}_{t0}.json")
    if os.path.exists(f):
        d = json.load(open(f))
        if d:
            return d
    out = {}
    for day in sorted({t0 // 86400, (t1 - 1) // 86400}):
        d_ = dt.datetime.fromtimestamp(day * 86400, dt.timezone.utc).strftime('%Y-%m-%d')
        for _ in range(3):
            try:
                r = requests.get(ARCH.format(s=sym, d=d_), timeout=25)
                if r.status_code == 200:
                    z = zipfile.ZipFile(io.BytesIO(r.content))
                    for ln in z.read(z.namelist()[0]).decode().splitlines():
                        p = ln.split(',')
                        if p[0].isdigit() and t0 <= int(p[0]) // 1000 < t1:
                            out[int(p[0]) // 1000] = (float(p[2]), float(p[3]), float(p[4]))
                if r.status_code in (200, 404):
                    break
            except requests.RequestException:
                time.sleep(1)
    out = {str(k): v for k, v in sorted(out.items())}
    if out:
        json.dump(out, open(f, 'w'))
    return out


def replay(v):
    """Round 28's minute replays of one variant's own books: the lowest point, wipes, the calibration E, missing legs"""
    r, out, e_tot, miss = W['Rr'][v], [], 0.0, 0
    for d_ in W['days_l']:
        bk = r['books'].get(d_)
        if bk is None:
            continue
        for L in bk['legs']:
            miss += int(not R.delta_1m(W['prods'][L['coin']]['sym'], d_ + 1800, d_ + 88200, W['mc'])
                        or not R.bn_1m(L['coin'] + 'USDT', d_ + 1800, d_ + 88200, W['mc']))
        x = Z.minute_day6(bk, d_, W['prods'], W['mc'], M.ISO, True, stops=True)
        out.append((min(x['low_dh'], x['low_bh']), x['day'], bool(x['wiped'])))
        for coin, rm in x['res'].items():
            dr = r['dayres'].get((d_, coin))
            if dr is None or not isinstance(rm, dict):
                continue
            if rm.get('liq') or rm.get('stop') or dr['liq'] or dr.get('stop'):
                e_tot += dr['res'] - rm['res']
    low = min(out)
    return v, dict(low=low[0], day=low[1], wiped=sum(o[2] for o in out), E=e_tot, miss=miss)


def main(cache, mcache, hcache):
    t0 = time.time()
    J = json.load(open(os.path.join(HERE, 'r26_round26.json')))
    P28 = json.load(open(os.path.join(HERE, 'r28_round28.json')))['R']['G']
    allow, turn = set(J['coins']), J['turnover']
    lst = lambda fl: {c for c, t_ in turn.items() if t_ >= fl}
    days = [int(dt.datetime.strptime(d_, '%Y-%m-%d').replace(tzinfo=dt.timezone.utc).timestamp()) for d_ in J['replay_days']]
    with contextlib.redirect_stdout(io.StringIO()):
        prods, res = X.load(cache)
    allm = X.matrices(prods, res, shift00=True, mark=True)
    W.update(allm=allm, cv=S.delta_cv(), rules=json.load(open(os.path.join(HERE, 'r26_dcx_rules.json')))['rules'],
             hl=T.hl_matrices(allm[0], allm[1], prods, lst(75000) | allow, hcache), days=set(days), days_l=days, prods=prods,
             mc=mcache, G={w: gap_net(allm[0], allm[2], allm[3], w) for w in (3, 5, 7)})
    print("ROUND 29 (pre-registered: research/r29_preregistration.md): DOES REACTING FASTER TO DEAD GAPS EARN MORE?\n")
    same = np.array_equal(np.where(np.array([n in allow for n in allm[1]])[None, :], W['G'][7], np.nan),
                          M._s7g(allm[0], allm[1], allm[2], allm[3], allow)[0], equal_nan=True)
    ctx = get_context('fork')
    V = list(VAR)
    with ctx.Pool(4) as pool:
        main_ = pool.map(job, [(v, cm, allow, cm == 5.0) for v in V for cm in (5.0, 1.0)], chunksize=1)
        Rr = {v: main_[2 * i] for i, v in enumerate(V)}
        R1 = {v: main_[2 * i + 1] for i, v in enumerate(V)}
        b = Rr[BASE]
        c2 = abs(b['after1'] - P28['after1']) < 1e-12 and abs(b['low'] - P28['low']) < 1e-12 and abs(b['oos'] - P28['oos']) < 1e-12
        print(f"check 1: the 7-day signal here == Round 28's G signal: {'OK' if same else 'MISMATCH'}")
        print(f"check 2: the base through sides8 == Round 28's G: {'OK' if c2 else 'MISMATCH'} (after tax {100 * b['after1']:.4f}% / "
              f"{100 * P28['after1']:.4f}% a month, x5)")
        if not (same and c2):
            raise SystemExit(1)
        wl = []
        for v in V:
            top = [c for c, _ in sorted(Rr[v]['per_coin'].items(), key=lambda kv: -kv[1])[:5]]
            wl += [(v, 'without ' + c, allow - {c}) for c in top] + [(v, f'floor ${fl // 1000}k', lst(fl)) for fl in (75000, 150000)]
        wr = pool.map(job, [(v, 5.0, al, False) for v, _n, al in wl], chunksize=1)
    WB = {v: {} for v in V}
    for (v, n_, _al), x in zip(wl, wr):
        WB[v][n_] = (x['worst'], x['low'], x['after1'])
    print(f"  the 26 months done [{time.time() - t0:.0f}s]")

    # the minute data: the archive's series checked against the cache's, then every missing one fetched
    R.bn_1m = arch_1m
    allbk = {}
    for v in V:
        for d_, bk in Rr[v]['books'].items():
            allbk.setdefault(d_, dict(legs=[]))['legs'] += bk['legs']
    probe = [(L['coin'] + 'USDT', d_ + 1800) for d_, bk in sorted(allbk.items())[-6:] for L in bk['legs'][:1]]
    worst = 0.0; np_ = 0
    for sym, t_ in probe:
        f = os.path.join(mcache, f"b1m_{sym}_{t_}.json")
        a_ = json.load(open(f)) if os.path.exists(f) else {}
        tmp = os.path.join(mcache, '_probe'); os.makedirs(tmp, exist_ok=True)
        g_ = arch_1m(sym, t_, t_ + 86400, tmp)
        ks = [k for k in a_ if k in g_]
        if ks:
            np_ += 1; worst = max(worst, max(abs(a_[k][i] / g_[k][i] - 1) for k in ks for i in range(3)))
    n = Q.prefetch(allbk, prods, mcache, threads=16)
    print(f"minute data: the archive equals the cache on {np_} probed coin-days (largest difference {100 * worst:.4f}%); "
          f"{n} series were missing and asked for [{time.time() - t0:.0f}s]")
    W['Rr'] = Rr
    with ctx.Pool(4) as pool:
        RP = dict(pool.map(replay, V, chunksize=1))

    def halves(x, days_):
        hs = {}
        for d_, v_ in zip(days_, x):
            dd = dt.datetime.fromtimestamp(int(d_), dt.timezone.utc)
            k_ = f"{dd.year}{'H1' if dd.month <= 6 else 'H2'}"
            hs[k_] = hs.get(k_, 0.0) + v_
        return hs
    adj = lambda v: Rr[v]['after1'] * 12000 - max(0.0, RP[v]['E']) / 2.0
    print("\nTHE RESULTS (costs x5; the real accounts; after tax per month; $/yr against the base after calibration)")
    print(f"{'':9} | {'pre-tax':>8} {'t':>5} {'worst':>7} {'down':>5} {'poorer':>6} | {'after T1':>8} {'vs base':>7} {'x1 T1':>6} "
          f"{'Oct+Nov':>8} | {'liq/yr':>6} {'swaps/yr':>8} {'pairs':>5} {'size':>5} | {'replay low':>10} {'wiped':>5} {'E $':>7} {'miss':>4}")
    for v in V:
        r, p = Rr[v], RP[v]
        print(f"{v:9} | {100 * r['avg']:+7.2f}% {r['t']:5.2f} {100 * r['worst']:+6.2f}% {r['neg']:2d}/{len(r['mv'])} {100 * r['low']:5.1f}% | "
              f"{100 * r['after1']:+7.2f}% {adj(v) - adj(BASE):+7.0f} {100 * R1[v]['after1']:+5.2f}% {100 * r['oos']:+7.2f}% | "
              f"{r['liq_yr']:6.1f} {r['swaps_yr']:8.0f} {r['avg_held']:5.1f} {100 * r['size_vs_target']:4.0f}% | "
              f"{100 * p['low']:9.1f}% {p['wiped']:5d} {p['E']:+7.1f} {p['miss']:4d}")
    verdict = {}
    for v in V:
        if v == BASE:
            continue
        r, p, b_ = Rr[v], RP[v], Rr[BASE]
        diff = r['daily'] - b_['daily']
        hs = halves(diff, r['days'])
        safety = {'average month >= +1.5%': r['avg'] >= 0.015, 'no month below -4%': r['worst'] >= -0.04,
                  'poorer account >= 40%': r['low'] >= 0.40, 'HAC t >= 2': r['t'] >= 2.0,
                  'both years positive': r['y1'] > 0 and r['y2'] > 0,
                  'list wobble holds': all(w_ >= -0.04 and lo >= 0.40 for w_, lo, _ in WB[v].values()),
                  'replays: no wipe, lowest >= 25% of the half': p['wiped'] == 0 and p['low'] >= 0.25,
                  'Oct-Nov 2026 positive': r['oos'] > 0}
        better = {'>= $50 a year more after tax (calibrated)': adj(v) - adj(BASE) >= 50,
                  'daily difference HAC t >= 2.5': X.hac_t(diff) >= 2.5,
                  'ahead in >= 3 of the half-years': sum(1 for x_ in hs.values() if x_ > 0) >= 3,
                  'ahead at costs x1': R1[v]['after1'] > R1[BASE]['after1'], 'ahead on Oct-Nov 2026 alone': r['oos'] > b_['oos']}
        ok = all(safety.values()) and all(better.values())
        d1 = R1[v]['daily'] - R1[BASE]['daily']
        verdict[v] = dict(safety=safety, better=better, passed=ok, gain_yr=adj(v) - adj(BASE), diff_t=float(X.hac_t(diff)),
                          x1_diff_t=float(X.hac_t(d1)), halves=hs)
        print(f"\n{v}: {'PASS' if ok else 'FAIL'}" + ('' if ok else ' -- ' + '; '.join(k_ for k_, o in {**safety, **better}.items() if not o)))
        print(f"   vs the base: {adj(v) - adj(BASE):+.0f} $/yr after tax at x5 (HAC t {X.hac_t(diff):.2f}); at x1 "
              f"{12000 * (R1[v]['after1'] - R1[BASE]['after1']):+.0f} $/yr (t {X.hac_t(d1):.2f}); half-years "
              + ', '.join(f"{k_} ${1000 * x_:+.0f}" for k_, x_ in sorted(hs.items())) + f"; Oct-Nov {100 * (r['oos'] - b_['oos']):+.2f} pts")
        print("   wobble: " + '; '.join(f"{k_} worst {100 * a_:+.2f}% low {100 * lo:.1f}%" for k_, (a_, lo, _af) in WB[v].items()))
        print(f"   the lowest replay day {p['day']}")
    passed = [v for v in verdict if verdict[v]['passed']]
    pick = None
    if passed:
        best = max(passed, key=adj)
        pick = min([v for v in passed if adj(best) - adj(v) <= 5], key=lambda v: Rr[v]['liq_yr'] + Rr[v]['stops_yr'])
    print(f"\nROUND 29 RESULT: {('the pick is ' + pick) if pick else 'none passes -- the plan (G, 7 days) stays as it is'}")

    # reported: the base's own flat spells (six days at or below zero, x1) and the 30 days after, for every variant
    d = R1[BASE]['daily']
    sp_, i = [], 0
    while i + 6 <= len(d):
        if d[i:i + 6].sum() <= 0:
            sp_.append(i); i += 6
        else:
            i += 1
    print(f"\nREPORTED: the plan's flat spells in history ({len(sp_)} separate 6-day stretches at or below zero, real costs)")
    fl = {}
    for v in V:
        x = R1[v]['daily']
        a_ = 100 * np.mean([x[i:i + 6].sum() for i in sp_]); b_ = 100 * np.mean([x[i + 6:i + 36].sum() for i in sp_ if i + 36 <= len(x)])
        fl[v] = (float(a_), float(b_))
        print(f"   {v:9} in the spell {a_:+.2f}%, the 30 days after {b_:+.2f}%, an ordinary 30 days {3000 * x.mean():+.2f}%")
    json.dump(dict(checks=dict(signal=bool(same), base=bool(c2)), pick=pick, verdict=verdict, spells=fl,
                   R={v: dict(avg=Rr[v]['avg'], after1=Rr[v]['after1'], x1_after1=R1[v]['after1'], x1_avg=R1[v]['avg'],
                              worst=Rr[v]['worst'], low=Rr[v]['low'], oos=Rr[v]['oos'], t=Rr[v]['t'], neg=Rr[v]['neg'],
                              liq_yr=Rr[v]['liq_yr'], swaps_yr=Rr[v]['swaps_yr'], size_vs_target=Rr[v]['size_vs_target'],
                              avg_held=Rr[v]['avg_held'], replay=RP[v], adj_yr=adj(v), months=Rr[v]['months'],
                              x1_months=R1[v]['months'],
                              wobble={k_: dict(worst=a_, low=lo, after1=af) for k_, (a_, lo, af) in WB[v].items()}) for v in V}),
              open(os.path.join(HERE, 'r29_round29.json'), 'w'), indent=1, default=float)
    print(f"\n[{time.time() - t0:.0f}s]")


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3])
