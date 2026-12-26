#!/usr/bin/env python3
"""Round 28 (pre-registered in research/r28_preregistration.md, pushed before this ran): refill shrunk pairs (F1.5,
F2), the gap counted after GST (G), and both together; profit measured in the real accounts (a fixed number of coins
per pair, GST on funding paid), for every variant, the base included.

    C524_MARK=1 python3 research/r28_round28.py XV_CACHE MINUTE_CACHE HL_CACHE

Engine: Round 26's sides6, copied below as sides7 by a short list of exact text edits (each must apply exactly once),
with switches that are off by default: refill, gst, gst_gap and three logs. The code check: with them off, sides7
reproduces sides6 exactly. minute_day6, the data, the coin list, CoinDCX's rules, the wobble lists and the 70 replay
days are Round 26's.
"""
import os, sys, io, json, time, inspect, warnings, contextlib, datetime as dt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r26_round26 as Z
import r27_round27 as Y
X, S, T, Q, R, C, P = Z.X, Z.S, Z.T, Z.Q, Z.R, Z.C, Z.P
COSTB, K6, GST, TAX = Z.COSTB, Z.K6, Z.C.GST, Z.TAX
ISO = dict(L=5.0, topup=True)
VAR = {'base (I5T-k1.5)': dict(), 'F1.5': dict(refill=1.5), 'F2': dict(refill=2.0), 'G': dict(gst_gap=True),
       'F1.5+G': dict(refill=1.5, gst_gap=True), 'F2+G': dict(refill=2.0, gst_gap=True)}
BASE = 'base (I5T-k1.5)'


# ── G: the 7-day gap counted after GST (each leg's funding as received, or as paid x 1.18), for the direction the
#    plain gap points; below zero it counts as zero ──
def _s7g(D, names, fD, fB, allow, g=GST):
    am = np.array([n in allow for n in names])
    sp = fD - fB
    s7 = np.full_like(sp, np.nan)
    with np.errstate(invalid='ignore'), warnings.catch_warnings():
        warnings.simplefilter('ignore', RuntimeWarning)
        for i in range(X.WIN - 1, len(D)):
            lo = i - X.WIN + 1
            blk = sp[lo:i + 1]
            n = (~np.isnan(blk)).sum(0)
            raw = np.where(n >= X.WIN, np.nanmean(blk, 0) * 365, np.nan)
            s = np.sign(raw)
            a = s[None, :] * fD[lo:i + 1]                    # the Delta leg's daily funding, + = received
            b = -s[None, :] * fB[lo:i + 1]                   # the CoinDCX leg's
            net = np.where(a < 0, a * (1 + g), a) + np.where(b < 0, b * (1 + g), b)
            nn = np.nanmean(net, 0) * 365
            s7[i] = np.where(np.isnan(raw), np.nan, s * np.maximum(nn, 0.0))
    s7[:, ~am] = np.nan
    return s7, am


# ── the refill (after the exits, the trims, the entries and the return of unneeded top-ups) ──
REFILL = '''        if refill is not None and qb_on and held:
            tgt_r = size * (sd + sb)
            for j in sorted(held, key=lambda j_: -abs(sig[j_]) if np.isfinite(sig[j_]) else 0.0):
                z = st[j]
                if not np.isfinite(sig[j]) or abs(sig[j]) < X.ENTER or np.sign(sig[j]) != held[j] or tgt_r <= 0:
                    continue
                if not (np.isfinite(pD[i, j]) and np.isfinite(pB[i, j])):
                    continue
                n_d, n_b = z['qd'] * pD[i, j], z['qb'] * pB[i, j]
                if max(n_d, n_b) >= tgt_r / refill:
                    continue
                c_ = cv.get(names[j])
                kq = int(round((tgt_r - n_d) / (c_ * pD[i, j])))
                if kq < 1:
                    continue
                add = kq * c_ * pD[i, j]
                qd2, qb2 = z['qd'] + kq * c_, z['qb'] + add / pB[i, j]
                e0 = eq_b(j, pB[i, j]) if iso is not None else 0.0
                if iso is not None:
                    want = qb2 * pB[i, j] / z['L']
                    if free_b(i) < max(0.0, want - e0) + add * cB:
                        continue                                   # no partial refill
                sd -= add * cD; sb -= add * cB
                z['cd'] = z.get('cd', -held[j] * z['qd'] * (pD[i, j] - z['p0d']))
                z['cb'] = z.get('cb', held[j] * z['qb'] * (pB[i, j] - z['p0b']))
                z.update(qd=qd2, qb=qb2, p0d=pD[i, j], p0b=pB[i, j], trimmed=True)
                if iso is not None:
                    z['m'] = max(want, e0)                         # no profit released from the leg
                    z['u'] = 0.0
                size_[j] = qd2 * pD[i, j]
                refills.append((i + 1, names[j], add, sd + sb))
'''
DEP = ('        if dep_log is not None:\n'
       '            dep_log[i + 1] = (sum(st[j][\'qd\'] * pD[i + 1, j] for j in held if j in st and np.isfinite(pD[i + 1, j])),\n'
       '                              len(held), sd + sb)\n')
EDITS = [
    ("def sides6(", "def sides7("),
    ("rec_pairs=None, stops=False, k=None, log_held=False):",
     "rec_pairs=None, stops=False, k=None, log_held=False,\n"
     "           refill=None, gst=0.0, gst_gap=False, eq_log=None, pc_log=None, dep_log=None):"),
    ("    s7, _am = R._s7(Dd, names, fD, fB, allow if allow is not None else set(names))",
     "    s7, _am = (_s7g if gst_gap else R._s7)(Dd, names, fD, fB, allow if allow is not None else set(names))"),
    ("    stoplist, trims, growth, held_log = [], [], [], {}",
     "    stoplist, trims, growth, held_log = [], [], [], {}\n    refills = []"),
    ("    qb_on = qbook or iso is not None",
     "    qb_on = qbook or iso is not None\n    _g = lambda x: x * (1.0 + gst) if x < 0 else x"),
    ("                    z['m'] -= r; z['u'] -= r\n        if log_held:",
     "                    z['m'] -= r; z['u'] -= r\n" + REFILL + "        if log_held:"),
    ("                sb += db - side * fB[i + 1, j] * z['qb'] * pB[i, j]\n"
     "                sd += dd + side * fD[i + 1, j] * z['qd'] * pD[i, j]",
     "                sb += db + _g(-side * fB[i + 1, j] * z['qb'] * pB[i, j])\n"
     "                sd += dd + _g(side * fD[i + 1, j] * z['qd'] * pD[i, j])"),
    ("            if rec_pairs is not None and int(Dd[i + 1]) in rec_pairs:",
     "            if pc_log is not None:\n"
     "                pc_log[names[j]] = pc_log.get(names[j], 0.0) + (sd - d0) + (sb - b0)\n"
     "            if rec_pairs is not None and int(Dd[i + 1]) in rec_pairs:"),
    ("                    fund = -side * fB[i + 1, j] * z['qb'] * pB[i, j] + side * fD[i + 1, j] * z['qd'] * pD[i, j]",
     "                    fund = _g(-side * fB[i + 1, j] * z['qb'] * pB[i, j]) + _g(side * fD[i + 1, j] * z['qd'] * pD[i, j])"),
    ("        if i + 1 >= X.WIN:\n            nheld.append(len(held))",
     "        if eq_log is not None:\n            eq_log[i + 1] = sd + sb\n" + DEP +
     "        if i + 1 >= X.WIN:\n            nheld.append(len(held))"),
    ("stops=stoplist, trims=trims, held_log=held_log,", "stops=stoplist, trims=trims, held_log=held_log, refills=refills,"),
]


def _build():
    src = inspect.getsource(Z.sides6)
    for old, new in EDITS:
        n = src.count(old)
        if n != 1:
            raise SystemExit(f"sides7: an edit applies {n} times, not once: {old[:70]!r}")
        src = src.replace(old, new)
    ns = dict(vars(Z)); ns['_s7g'] = _s7g
    exec(compile(src, 'sides7 (r28_round28.py: Round 26 sides6 + the edits above)', 'exec'), ns)
    return ns['sides7'], src


sides7, SIDES7_SRC = _build()


def fy_tax(fy):
    carry, tax = 0.0, 0.0
    for y in sorted(fy):
        net = fy[y] + carry
        if net > 0:
            tax += TAX * net; carry = 0.0
        else:
            carry = net
    return tax


def run8(allm, cv, allow, hl, rules, refill=None, gst_gap=False, cost_mult=5.0, gst=GST, record=None):
    """the real accounts: sides7 with the stops, the trim at 1.5, CoinDCX isolated at 5x with top-ups, GST on funding
    paid; each day's return (the two accounts together against the day before) applied to a constant $1,000"""
    eq, pc, dep = {}, {}, {}
    D = allm[0]
    sd = sides7(allm, 1000.0, cv, trigger=0.65, allow=allow, cost_mult=cost_mult, costB=COSTB, iso=ISO, qbook=True,
                hl=hl, rules=rules, stops=True, k=1.5, refill=refill, gst=gst, gst_gap=gst_gap, eq_log=eq, pc_log=pc,
                dep_log=dep, record=record, rec_pairs=record)
    E = np.array([1000.0] + [eq[i] for i in range(1, len(D))])
    r = np.zeros(len(D)); r[1:] = E[1:] / E[:-1] - 1
    live = np.arange(len(D)) >= X.WIN
    x, Dl = r[live], D[live]
    months, fy = {}, {}
    for d_, v in zip(Dl, x):
        mm = dt.datetime.utcfromtimestamp(int(d_)).strftime('%Y-%m')
        months[mm] = months.get(mm, 0.0) + v
        y = P.fy_of(d_)
        fy[y] = fy.get(y, 0.0) + v
    ks = sorted(months); mv = np.array([months[k_] for k_ in ks]); nm = len(mv)
    pre, tax = float(x.sum()), fy_tax(fy)
    depl = [(n_ / (e_ * 0.10 * h_)) for i_, (n_, h_, e_) in dep.items() if i_ >= X.WIN and h_ > 0 and e_ > 0]
    held = [h_ for i_, (n_, h_, e_) in dep.items() if i_ >= X.WIN]
    return dict(daily=x, days=Dl, months=months, mv=mv, avg=float(mv.mean()), worst=float(mv.min()),
                neg=int((mv < 0).sum()), t=float(X.hac_t(x)), pre=pre, tax1=tax, after1=(pre - tax) / nm,
                y1=sum(v for k_, v in months.items() if '2024-10' <= k_ <= '2025-09'),
                y2=sum(v for k_, v in months.items() if '2025-10' <= k_ <= '2026-09'),
                oos=sum(v for k_, v in months.items() if '2026-10' <= k_ <= '2026-11'),
                low=sd['low_side'], liq_yr=len(sd['liqs']) / sd['years'], stops_yr=len(sd['stops']) / sd['years'],
                trims_yr=len(sd['trims']) / sd['years'], refills_yr=len(sd['refills']) / sd['years'],
                refill_usd=float(sum(a_ for _i, _c, a_, _e in sd['refills'])),
                skipped_yr=sd['skip_days'] / sd['years'], low_day=min(sd['daily_low'], key=sd['daily_low'].get),
                low_free=sd['low_free'], end=sd['end'], eq_end=float(E[-1]), per_coin=pc,
                size_vs_target=float(np.mean(depl)) if depl else 0.0, avg_held=float(np.mean(held)) if held else 0.0,
                books=sd['books'], dayres=sd['dayres'])


def main(cache, mcache, hcache):
    t0 = time.time()
    J = json.load(open(os.path.join(HERE, 'r26_round26.json')))
    allow = set(J['coins'])
    turn = J['turnover']
    lst = lambda fl: {c for c, t_ in turn.items() if t_ >= fl}
    days = [int(dt.datetime.strptime(d_, '%Y-%m-%d').replace(tzinfo=dt.timezone.utc).timestamp()) for d_ in J['replay_days']]
    rules = json.load(open(os.path.join(HERE, 'r26_dcx_rules.json')))['rules']
    with contextlib.redirect_stdout(io.StringIO()):
        prods, res = X.load(cache)
    allm = X.matrices(prods, res, shift00=True, mark=True)
    cv = S.delta_cv()
    hl = T.hl_matrices(allm[0], allm[1], prods, lst(75000) | allow, hcache)
    print("ROUND 28 (pre-registered: research/r28_preregistration.md): REFILL SHRUNK PAIRS, A GAP COUNTED AFTER GST, "
          "PROFIT IN THE REAL ACCOUNTS\n")
    print(f"Round 26's data, list ({len(allow)} coins), CoinDCX rules and {len(days)} replay days\n")
    # ── check 1: the data and Round 26's measure reproduce Round 26's I5T-k1.5 ──
    b7 = Y.run7(allm, cv, allow, hl, rules)
    p26 = J['R']['I5T-k1.5']
    c1 = abs(b7['after1'] - p26['after1']) < 1e-12 and abs(b7['low'] - p26['low']) < 1e-12
    print(f"check 1: Round 26's measure on these caches == Round 26's I5T-k1.5: {'OK' if c1 else 'MISMATCH'} "
          f"(after tax {100 * b7['after1']:.4f}% / {100 * p26['after1']:.4f}% a month)")
    # ── check 2: the code (sides7 with every switch off == sides6) ──
    kw = dict(trigger=0.65, allow=allow, cost_mult=5.0, costB=COSTB, iso=ISO, qbook=True, hl=hl, rules=rules, stops=True,
              k=1.5, record=set(days), rec_pairs=set(days))
    a6 = Z.sides6(allm, 1000.0, cv, **kw)
    eq0 = {}
    a7 = sides7(allm, 1000.0, cv, eq_log=eq0, **kw)
    same = all(a6[k_] == a7[k_] for k_ in ('end', 'low_side', 'liqs', 'stops', 'trims', 'transfers_yr', 'daily_low',
                                            'skipped', 'topups', 'low_free', 'dayres'))
    same &= json.dumps(a6['books'], sort_keys=True, default=float) == json.dumps(a7['books'], sort_keys=True, default=float)
    tie = abs(eq0[len(allm[0]) - 1] / 1000.0 - a7['end']) < 1e-12 and a7['refills'] == []
    print(f"check 2: sides7 (switches off) == sides6 (end, low, liquidations, stops, trims, transfers, daily lows, skips, "
          f"top-ups, books, day results): {'OK' if same else 'MISMATCH'}; the equity log ties to the end: "
          f"{'OK' if tie else 'MISMATCH'}\n")
    if not (c1 and same and tie):
        raise SystemExit(1)
    OUT = dict(checks=dict(data=c1, code=same, eq_tie=tie))

    Rr, R1, W = {}, {}, {}
    for v, sp in VAR.items():
        Rr[v] = run8(allm, cv, allow, hl, rules, record=set(days), **sp)
        R1[v] = run8(allm, cv, allow, hl, rules, cost_mult=1.0, **sp)
        top = [c for c, _ in sorted(Rr[v]['per_coin'].items(), key=lambda kv: -kv[1])[:5]]
        W[v] = {}
        for c in top:
            x = run8(allm, cv, allow - {c}, hl, rules, **sp)
            W[v]['without ' + c] = (x['worst'], x['low'], x['after1'])
        for fl in (75000, 150000):
            x = run8(allm, cv, lst(fl), hl, rules, **sp)
            W[v][f'floor ${fl // 1000}k'] = (x['worst'], x['low'], x['after1'])
        print(f"  {v} done [{time.time() - t0:.0f}s]")
    b = Rr[BASE]
    print(f"\nTHE ENGINE FINDING (reported, not a bar), the base I5T-k1.5, costs x5:")
    print(f"  Round 26/27's measure (each pair held at a fixed share of $1,000): after tax {100 * b7['after1']:+.2f}% a "
          f"month, before tax {100 * b7['avg']:+.2f}%")
    print(f"  the real accounts (a fixed number of coins; GST on funding paid): after tax {100 * b['after1']:+.2f}% a "
          f"month, before tax {100 * b['avg']:+.2f}%")
    print(f"  the pairs held averaged {100 * b['size_vs_target']:.0f}% of their target (10% of the day's equity), "
          f"{b['avg_held']:.1f} pairs held on average")

    # ── the minute replays: each variant's own book on Round 26's 70 days ──
    allbk = {}
    for v in Rr:
        for d_, bk in Rr[v]['books'].items():
            allbk.setdefault(d_, dict(legs=[]))['legs'] += bk['legs']
    n = Q.prefetch(allbk, prods, mcache)
    print(f"\nminute data: {n} series not in the cache, asked for [{time.time() - t0:.0f}s]")
    REP, E, MISS = {}, {}, {}
    for v in Rr:
        out, e_tot, miss = [], 0.0, 0
        for d_ in days:
            if d_ not in Rr[v]['books']:
                continue
            bk = Rr[v]['books'][d_]
            for L in bk['legs']:
                dm = R.delta_1m(prods[L['coin']]['sym'], d_ + 1800, d_ + 86400 + 1800, mcache)
                bm = R.bn_1m(L['coin'] + 'USDT', d_ + 1800, d_ + 86400 + 1800, mcache)
                miss += int(not dm or not bm)
            x = Z.minute_day6(bk, d_, prods, mcache, ISO, True, stops=True)
            out.append(x)
            for coin, rm in x['res'].items():
                dr = Rr[v]['dayres'].get((d_, coin))
                if dr is None or not isinstance(rm, dict):
                    continue
                if rm.get('liq') or rm.get('stop') or dr['liq'] or dr.get('stop'):
                    e_tot += dr['res'] - rm['res']
        REP[v], E[v], MISS[v] = out, e_tot, miss
    low_of = {v: min(min(x['low_dh'], x['low_bh']) for x in REP[v]) for v in REP}
    lowday = {v: min(REP[v], key=lambda x: min(x['low_dh'], x['low_bh']))['day'] for v in REP}
    wiped = {v: sum(1 for x in REP[v] if x['wiped']) for v in REP}

    def halves(x, days_):
        hs = {}
        for d_, v_ in zip(days_, x):
            dd = dt.datetime.utcfromtimestamp(int(d_))
            k_ = f"{dd.year}{'H1' if dd.month <= 6 else 'H2'}"
            hs[k_] = hs.get(k_, 0.0) + v_
        return hs

    adj = lambda v: Rr[v]['after1'] * 12000 - max(0.0, E[v]) / 2.0          # after tax $/yr on $1,000, calibrated
    print("\nROUND 28 (costs x5; the real accounts; after tax per month; $/yr against the base after each one's calibration)")
    print(f"{'':16} | {'pre-tax':>8} {'t':>5} {'worst':>7} {'down':>5} {'poorer':>6} | {'after T1':>8} {'vs base':>8} "
          f"{'x1 T1':>6} {'Oct+Nov':>8} | {'liq/yr':>6} {'stop/yr':>7} {'trim/yr':>7} {'refill/yr':>9} {'skip':>5} "
          f"{'size':>5} | {'replay low':>10} {'wiped':>5} {'E $':>7} {'miss':>4}")
    verdict = {}
    for v in VAR:
        r = Rr[v]
        print(f"{v:16} | {100 * r['avg']:+7.2f}% {r['t']:5.2f} {100 * r['worst']:+6.2f}% {r['neg']:2d}/{len(r['mv'])} "
              f"{100 * r['low']:5.1f}% | {100 * r['after1']:+7.2f}% {adj(v) - adj(BASE):+8.0f} {100 * R1[v]['after1']:+5.2f}% "
              f"{100 * r['oos']:+7.2f}% | {r['liq_yr']:6.1f} {r['stops_yr']:7.1f} {r['trims_yr']:7.1f} {r['refills_yr']:9.1f} "
              f"{r['skipped_yr']:5.1f} {100 * r['size_vs_target']:4.0f}% | {100 * low_of[v]:9.1f}% {wiped[v]:5d} "
              f"{E[v]:+7.1f} {MISS[v]:4d}")
    for v in VAR:
        if v == BASE:
            continue
        r, b_ = Rr[v], Rr[BASE]
        diff = r['daily'] - b_['daily']
        hs = halves(diff, r['days'])
        wob = W[v]
        safety = {'average month >= +1.5%': r['avg'] >= 0.015, 'no month below -4%': r['worst'] >= -0.04,
                  'poorer account >= 40%': r['low'] >= 0.40, 'HAC t >= 2': r['t'] >= 2.0,
                  'both years positive': r['y1'] > 0 and r['y2'] > 0,
                  'list wobble holds': all(w_ >= -0.04 and lo >= 0.40 for w_, lo, _ in wob.values()),
                  'replays: no wipe, lowest >= 25% of the half': wiped[v] == 0 and low_of[v] >= 0.25,
                  'Oct-Nov 2026 positive': r['oos'] > 0}
        better = {'>= $50 a year more after tax (calibrated)': adj(v) - adj(BASE) >= 50,
                  'daily difference HAC t >= 2.5': X.hac_t(diff) >= 2.5,
                  'ahead in >= 3 of the half-years': sum(1 for x_ in hs.values() if x_ > 0) >= 3,
                  'ahead at costs x1': R1[v]['after1'] > R1[BASE]['after1'],
                  'ahead on Oct-Nov 2026 alone': r['oos'] > b_['oos']}
        ok = all(safety.values()) and all(better.values())
        verdict[v] = dict(safety=safety, better=better, passed=ok, gain_yr=adj(v) - adj(BASE),
                          diff_t=float(X.hac_t(diff)), halves=hs)
        print(f"\n{v}: {'PASS' if ok else 'FAIL'}"
              + ('' if ok else ' -- ' + '; '.join(k_ for k_, o in {**safety, **better}.items() if not o)))
        print(f"   difference vs the base: {adj(v) - adj(BASE):+.0f} $/yr after tax, HAC t {X.hac_t(diff):.2f}, half-years "
              + ', '.join(f"{k_} ${1000 * x_:+.0f}" for k_, x_ in sorted(hs.items()))
              + f"; Oct-Nov {100 * (r['oos'] - b_['oos']):+.2f} pts")
        print("   wobble: " + '; '.join(f"{k_} worst {100 * a_:+.2f}% low {100 * lo:.1f}%" for k_, (a_, lo, _af) in wob.items()))
        print(f"   the lowest replay day {lowday[v]}; the poorer account's lowest daily point on "
              f"{dt.datetime.utcfromtimestamp(r['low_day']).strftime('%Y-%m-%d')}")
    print("\n   the base's wobble: " + '; '.join(f"{k_} worst {100 * a_:+.2f}% low {100 * lo:.1f}%"
                                              for k_, (a_, lo, _af) in W[BASE].items()))
    passed = [v for v in verdict if verdict[v]['passed']]
    pick = None
    if passed:
        best = max(passed, key=lambda v: adj(v))
        close_ = [v for v in passed if adj(best) - adj(v) <= 5]
        pick = min(close_, key=lambda v: Rr[v]['liq_yr'] + Rr[v]['stops_yr'])
    print(f"\nROUND 28 RESULT: {('the pick is ' + pick) if pick else 'none passes -- the plan stays as it is'}")
    worst12 = lambda mv: float(min(np.sum(mv[i:i + 12]) for i in range(len(mv) - 11)))
    OUT.update(engine=dict(legs6_after1=b7['after1'], legs6_avg=b7['avg'], real_after1=b['after1'], real_avg=b['avg'],
                           size_vs_target=b['size_vs_target'], avg_held=b['avg_held']),
               R={v_: dict(avg=Rr[v_]['avg'], after1=Rr[v_]['after1'], x1_after1=R1[v_]['after1'], worst=Rr[v_]['worst'],
                           low=Rr[v_]['low'], oos=Rr[v_]['oos'], liq_yr=Rr[v_]['liq_yr'], stops_yr=Rr[v_]['stops_yr'],
                           trims_yr=Rr[v_]['trims_yr'], refills_yr=Rr[v_]['refills_yr'], refill_usd=Rr[v_]['refill_usd'],
                           skipped_yr=Rr[v_]['skipped_yr'], t=Rr[v_]['t'], neg=Rr[v_]['neg'], y1=Rr[v_]['y1'],
                           y2=Rr[v_]['y2'], size_vs_target=Rr[v_]['size_vs_target'], avg_held=Rr[v_]['avg_held'],
                           low_free=Rr[v_]['low_free'], replay_low=low_of[v_], replay_wiped=wiped[v_], E=E[v_],
                           missing_legs=MISS[v_], adj_yr=adj(v_), worst12=worst12(Rr[v_]['mv']), months=Rr[v_]['months'],
                           wobble={k_: dict(worst=a_, low=lo, after1=af) for k_, (a_, lo, af) in W[v_].items()})
                  for v_ in VAR},
               verdict=verdict, pick=pick)
    json.dump(OUT, open(os.path.join(HERE, 'r28_round28.json'), 'w'), indent=1, default=float)
    print(f"\n[{time.time() - t0:.0f}s]")


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3])
