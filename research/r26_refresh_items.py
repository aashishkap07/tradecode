#!/usr/bin/env python3
"""The December 2026 refresh, items (a), (e: the page's history figures), (f), (g) and (h) -- fixed in
research/r26_preregistration.md before any of this ran. Data 2024-10-01 -> 2026-11-30, the coin list saved by Round 26
(research/r26_round26.json, Round 23's rule read 4 Dec 2026).

    C524_MARK=1 python3 research/r26_refresh_items.py XV_CACHE HL_CACHE
"""
import os, sys, io, json, math, contextlib, datetime as dt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault('C537_END', '2026-12-01')
os.environ.setdefault('C537_VENUE', 'coindcx')
import c524_xvenue as X
X.END = int(dt.datetime(2026, 12, 1, tzinfo=dt.timezone.utc).timestamp())
import c531_split_600 as S
import c542_pairs as P
import c542b_pairs as B
import r24_round24 as R
import r23_round23 as T
import r25_round25 as Q
import r26_round26 as Z
import c537_timing as TM

PAPER = {'2026-10': 0.0343, '2026-11': 0.0307}        # the paper ledger's months at real costs (reports/2026-12-01_monthly_review.md)


def main(cache, hcache):
    OUT = {}
    J = json.load(open(os.path.join(HERE, 'r26_round26.json')))
    allow = set(J['coins'])
    turn = J['turnover']

    def lst(floor):
        return {c for c, t_ in turn.items() if t_ >= floor}
    with contextlib.redirect_stdout(io.StringIO()):
        prods, res = X.load(cache)
    allm = X.matrices(prods, res, shift00=True, mark=True)
    cv = S.delta_cv()
    hl = T.hl_matrices(allm[0], allm[1], prods, lst(75000) | allow, hcache)
    print(f"THE DECEMBER REFRESH, ITEMS (a), (e), (f), (g), (h): {len(allow)} coins (research/r26_round26.json, read "
          f"{J['read']}); 2024-10-01 -> 2026-11-30\n")

    # ── (a) the plan's research (Round 23's engine, K6) on the new data ──
    r5 = T.run3(allm, cv, allow)
    r1 = T.run3(allm, cv, allow, cost_mult=1.0, with_sides=False)
    xq = Z.sides6(allm, 1000.0, cv, allow=allow, qbook=True, hl=hl)
    m1 = r1['months']
    ks = sorted(m1)
    v1 = np.array([m1[k] for k in ks])
    print("(a) THE PLAN'S RESEARCH (10 x 10%, K6; Round 23's engine)")
    print(f"   costs x5: average month {100 * r5['avg']:+.2f}% before tax, after tax {100 * r5['after1']:+.2f}%; worst "
          f"{100 * r5['worst']:+.2f}%; {r5['neg']} of {len(r5['mv'])} months negative; HAC t {r5['t']:.2f}; years "
          f"{100 * r5['y1']:+.1f}% / {100 * r5['y2']:+.1f}%")
    print(f"   costs x1: average month {100 * r1['avg']:+.2f}% before tax, after tax {100 * r1['after1']:+.2f}%; "
          f"months from {100 * v1.min():+.2f}% to {100 * v1.max():+.2f}% (median {100 * np.median(v1):+.2f}%)")
    print(f"   the poorer account's lowest point: {100 * r5['low']:.1f}% constant dollar (Round 23's booking), "
          f"{100 * xq['low_side']:.1f}% constant quantity (as real futures hold)")
    for m in ('2026-10', '2026-11'):
        pct = float((v1 < PAPER[m]).mean())
        print(f"   {m}: research x1 {100 * m1.get(m, float('nan')):+.2f}% (x5 {100 * r5['months'].get(m, float('nan')):+.2f}%), "
              f"the paper ledger {100 * PAPER[m]:+.2f}% -- inside the research's range "
              f"[{100 * v1.min():+.2f}%, {100 * v1.max():+.2f}%]: {'yes' if v1.min() <= PAPER[m] <= v1.max() else 'NO'}; "
              f"{100 * pct:.0f}th percentile of its months")
    print("   every month (x1): " + ', '.join(f"{k} {100 * m1[k]:+.1f}%" for k in ks))
    OUT['a'] = dict(avg5=r5['avg'], after5=r5['after1'], worst5=r5['worst'], neg5=r5['neg'], t5=r5['t'], y1=r5['y1'],
                    y2=r5['y2'], avg1=r1['avg'], after1_x1=r1['after1'], months_x1=m1, months_x5=r5['months'],
                    low_dollar=r5['low'], low_quantity=xq['low_side'], paper=PAPER)

    # (a) Round 24's part D: is the edge fading? (the plan, K6, costs x5)
    Dd, names, fD, fB = allm[0], allm[1], allm[2], allm[3]
    s7, am = R._s7(Dd, names, fD, fB, allow)
    top10 = {}
    for i in range(X.WIN, len(Dd)):
        m = dt.datetime.utcfromtimestamp(int(Dd[i])).strftime('%Y-%m')
        row = np.abs(s7[i][~np.isnan(s7[i])])
        if len(row) >= 10:
            top10.setdefault(m, []).append(float(np.sort(row)[-10:].mean()))
    ks2 = sorted(set(top10) & set(r5['months']))
    g = np.array([np.mean(top10[k]) for k in ks2]); n_ = np.array([r5['months'][k] for k in ks2])
    tt = np.arange(len(ks2)) / 12.0

    def slope(y):
        A_ = np.vstack([tt, np.ones_like(tt)]).T
        beta = np.linalg.lstsq(A_, y, rcond=None)[0]
        e = y - A_ @ beta
        xc = tt - tt.mean(); s = (xc ** 2 * e ** 2).sum()
        for l in range(1, 4):
            s += 2 * (1 - l / 4) * (xc[l:] * e[l:] * xc[:-l] * e[:-l]).sum()
        se = math.sqrt(s) / (xc ** 2).sum()
        return float(beta[0]), float(beta[0] / se) if se > 0 else float('nan')
    sg, tg = slope(g); sn, tn = slope(n_)
    print(f"\n(a) ROUND 24'S D -- IS THE EDGE FADING? widest-10 gap trend {100 * sg:+.0f} points a year (HAC t {tg:.2f}); "
          f"the plan's monthly net trend {100 * sn:+.2f} points a year (HAC t {tn:.2f})")
    print(f"   first 18 months vs the last 8: gap {100 * g[:18].mean():.0f}% -> {100 * g[-8:].mean():.0f}%/yr; net "
          f"{100 * n_[:18].mean():+.2f}% -> {100 * n_[-8:].mean():+.2f}% a month; Oct-Nov 2026: gap "
          f"{100 * g[-2:].mean():.0f}%/yr, net {100 * n_[-2:].mean():+.2f}% a month")
    OUT['D'] = dict(months=ks2, gap=g.tolist(), net=n_.tolist(), gap_slope=sg, gap_t=tg, net_slope=sn, net_t=tn)

    # (a) the one-coin jump that would empty an account (C547's line), on the base book: both bookings
    idx = {int(t): i for i, t in enumerate(Dd)}
    rec = set(int(t) for t in Dd[X.WIN:])
    bk_d = T.sides3(allm, 1000.0, cv, allow=allow, capK=T.K6, record=rec)['books']
    bk_q = Z.sides6(allm, 1000.0, cv, allow=allow, qbook=True, hl=hl, record=rec)['books']

    def empties(bk, qty):
        need = []
        for d_, b in sorted(bk.items()):
            for key, side in (('sd', 1), ('sb', -1)):
                legs = [L for L in b['legs'] if L['side'] == side]
                if not legs:
                    continue
                if qty:
                    sz = [(L['qd'] * L['pd_i']) if side > 0 else (L['qb'] * L['pb_i']) for L in legs]
                    sz = [x for x in sz if np.isfinite(x) and x > 0]
                else:
                    sz = [L['size'] for L in legs]
                if sz:
                    need.append(b[key] / max(sz))
        need = np.array(need)
        return dict(n=len(need), median=float(np.median(need)), p5=float(np.percentile(need, 5)), min=float(need.min()),
                    under300=float((need < 3.0).mean()), under530=float((need < 5.3).mean()))
    ed, eq = empties(bk_d, False), empties(bk_q, True)
    print(f"\n(a) C547'S LINE -- the jump on an account's largest short leg that would empty it (base book, cross):")
    for nm_, e_ in (('constant dollar', ed), ('constant quantity', eq)):
        print(f"   {nm_:17}: median +{100 * e_['median']:.0f}%, 5th percentile +{100 * e_['p5']:.0f}%, the worst day "
              f"+{100 * e_['min']:.0f}%; under +300% on {100 * e_['under300']:.1f}% of account-days, under +530% on "
              f"{100 * e_['under530']:.0f}%")
    OUT['empty'] = dict(dollar=ed, quantity=eq)

    # ── (e) the page's history figures for the two timing copies (rolling 30-day windows, rent - costs, x1) ──
    TMB = TM.build(cache, os.path.join(HERE, 'c532_pi42'))
    b0 = TM.simulate(TMB, cost_mult=1.0)
    print(f"\n(e) THE TIMING COPIES' HISTORY FIGURES (research/c537_timing.py, CoinDCX's {len(TMB['allow'])} coins, the C549 "
          f"rule, 2024-10 .. 2026-11; rolling 30-day windows on $1,000, costs x1)")
    OUT['e'] = {}
    for key, kw in (('f8', dict(freq=8)), ('w3', dict(win=3))):
        r = TM.simulate(TMB, cost_mult=1.0, **kw)
        d = (r['daily'] - b0['daily']) * 1000.0
        w = np.convolve(d, np.ones(30), 'valid')
        OUT['e'][key] = dict(month=float(w.mean()), ahead=float((w > 0).mean()), lo=float(w.min()), hi=float(w.max()))
        print(f"   {key}: ${w.mean():+.2f} a month vs the daily rule, ahead in {100 * (w > 0).mean():.0f}% of 30-day windows "
              f"(from ${w.min():+.2f} to ${w.max():+.2f}); Round 19 had {'$2.90, 82%' if key == 'f8' else '$6.40, 62%'}")

    # ── (f) the 15 x 12% copy: history on the new data (Round 22 Part B's measure: before tax, costs x5) ──
    rb = T.run3(allm, cv, allow, maxp=15, size=0.12, capK=9)
    rb1 = T.run3(allm, cv, allow, maxp=15, size=0.12, capK=9, cost_mult=1.0, with_sides=False)
    dm = [rb['months'][k] - r5['months'][k] for k in sorted(r5['months'])]
    OUT['f'] = dict(month=float(np.mean(dm)) * 1000, ahead=float(np.mean([x > 0 for x in dm])), n=len(dm),
                    avg=rb['avg'], after1=rb['after1'], low=rb['low'], worst=rb['worst'], x1_after1=rb1['after1'],
                    oos=sum(rb['months'][k] - r5['months'][k] for k in ('2026-10', '2026-11')) * 1000)
    f_ = OUT['f']
    print(f"\n(f) 15 PAIRS OF 12% (cap 9 of 15): before tax {100 * rb['avg']:+.2f}% a month (the plan {100 * r5['avg']:+.2f}%), "
          f"${f_['month']:+.2f} a month ahead, in {sum(1 for x in dm if x > 0)} of {len(dm)} months; after tax "
          f"{100 * rb['after1']:+.2f}% ({(rb['after1'] - r5['after1']) * 12000:+.0f} $/yr); worst month "
          f"{100 * rb['worst']:+.2f}%; the poorer account's lowest {100 * rb['low']:.1f}% (constant dollar); Oct-Nov 2026 "
          f"${f_['oos']:+.2f} vs the plan")

    # ── (g) S80, once, at Round 24's part-B bar (K6 on) ──
    rs = R.run2(allm, cv, allow, swap=0.80, capK=6)
    rs1 = R.run2(allm, cv, allow, swap=0.80, capK=6, cost_mult=1.0, with_sides=False)
    rbase = R.run2(allm, cv, allow, capK=6)
    rbase1 = R.run2(allm, cv, allow, capK=6, cost_mult=1.0, with_sides=False)
    wob = {}
    top = [c for c, _ in sorted(rs['per_coin'].items(), key=lambda kv: -kv[1])[:5]]
    for c in top:
        x = R.run2(allm, cv, allow - {c}, swap=0.80, capK=6)
        wob['without ' + c] = (x['worst'], x['low'])
    for fl in (75000, 150000):
        x = R.run2(allm, cv, lst(fl), swap=0.80, capK=6)
        wob[f'floor ${fl // 1000}k'] = (x['worst'], x['low'])
    diff = rs['daily'] - rbase['daily']
    hs = {}
    for d_, v in zip(rs['days'], diff):
        dd = dt.datetime.utcfromtimestamp(int(d_))
        hs.setdefault(f"{dd.year}{'H1' if dd.month <= 6 else 'H2'}", 0.0)
        hs[f"{dd.year}{'H1' if dd.month <= 6 else 'H2'}"] += v
    oos = sum(rs['months'][k] - rbase['months'][k] for k in ('2026-10', '2026-11'))
    bars = {'average month >= +1.5%': rs['avg'] >= 0.015, 'no month below -4%': rs['worst'] >= -0.04,
            'poorer account >= 40%': rs['low'] >= 0.40, 'HAC t >= 2': rs['t'] >= 2.0,
            'both years positive': rs['y1'] > 0 and rs['y2'] > 0,
            'list wobble holds': all(w_ >= -0.04 and lo >= 0.40 for w_, lo in wob.values()),
            '>= $50 a year more after tax': (rs['after1'] - rbase['after1']) * 12000 >= 50,
            'at most one more losing month': rs['neg'] <= rbase['neg'] + 1,
            'daily difference HAC t >= 2.5': X.hac_t(diff) >= 2.5,
            'ahead in >= 3 of the half-years': sum(1 for x in hs.values() if x > 0) >= 3,
            'ahead at costs x1 too': rs1['after1'] > rbase1['after1'],
            'ahead on Oct-Nov 2026 alone': oos > 0}
    OUT['g'] = dict(bars=bars, passed=all(bars.values()), gain_yr=(rs['after1'] - rbase['after1']) * 12000,
                    diff_t=float(X.hac_t(diff)), halves=hs, oos=oos * 1000, swaps=rs['swaps'])
    print(f"\n(g) S80 (swap the weakest pair for one >= 80%/yr wider; K6 on): after tax "
          f"{(rs['after1'] - rbase['after1']) * 12000:+.0f} $/yr vs the plan; difference HAC t {X.hac_t(diff):.2f}; "
          f"half-years " + ', '.join(f"{k} ${1000 * x:+.1f}" for k, x in sorted(hs.items())) + f"; Oct-Nov 2026 ${oos * 1000:+.2f}; "
          f"{rs['swaps']} swaps -> {'PASS' if all(bars.values()) else 'FAIL: ' + ', '.join(k for k, ok in bars.items() if not ok)}")

    # ── (h) the three after-tax readings on the new data (Round 22b's engine, no cap) and with the K6 cap ──
    row = {}
    for cm in (5.0, 1.0):
        a_ = B.run(allm, cv, allow, P.COST['coindcx'], cost_mult=cm)
        b_ = B.run(allm, cv, allow, P.COST['coindcx'], cost_mult=cm, both_vda=True)
        row[cm] = dict(t1=a_['after1'], t2=a_['after2'], both=b_['after2'], pre=a_['avg'])
    OUT['h'] = dict(nocap=row, cap=dict(t1=r5['after1'], t2=r5['after2'], t1_x1=r1['after1'], t2_x1=r1['after2']))
    print("\n(h) THE THREE AFTER-TAX READINGS, a month (costs x5; in brackets costs x1)")
    for k_, nm_ in (('pre', 'before tax'), ('t1', 'business income, both legs netted (the opinion)'),
                    ('t2', 'the CoinDCX leg alone a VDA'), ('both', 'both legs VDAs')):
        print(f"   no cap (Round 22b's engine)  {nm_:48} {100 * row[5.0][k_]:+.2f}% ({100 * row[1.0][k_]:+.2f}%)")
    print(f"   with the K6 cap (Round 23's)  business income {100 * r5['after1']:+.2f}% ({100 * r1['after1']:+.2f}%); "
          f"the CoinDCX leg a VDA {100 * r5['after2']:+.2f}% ({100 * r1['after2']:+.2f}%)")
    json.dump(OUT, open(os.path.join(HERE, 'r26_refresh_items.json'), 'w'), indent=1, default=float)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
