#!/usr/bin/env python3
"""Round 27 (pre-registered in research/r27_preregistration.md, pushed before this ran): Part A -- more and bigger
pairs (15 x 12%, 15 x 10%, 10 x 12%) inside I5T-k1.5, with its protections; Part B1 -- the plan at $1,500.

    C524_MARK=1 python3 research/r27_round27.py XV_CACHE MINUTE_CACHE HL_CACHE

Engine: Round 26's sides6 / legs6 / minute_day6, unchanged (research/r26_round26.py); the data, the coin list, CoinDCX's
rules, the wobble lists and the 70 replay days are Round 26's.
"""
import os, sys, io, json, time, contextlib, datetime as dt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r26_round26 as Z
X, S, T, Q, R = Z.X, Z.S, Z.T, Z.Q, Z.R
COSTB, K6 = Z.COSTB, Z.K6
ISO = dict(L=5.0, topup=True)
VAR = {'base (I5T-k1.5)': dict(maxp=10, size=0.10, capK=6), 'P15x12': dict(maxp=15, size=0.12, capK=9),
       'P15x10': dict(maxp=15, size=0.10, capK=9), 'P10x12': dict(maxp=10, size=0.12, capK=6)}


def run7(allm, cv, allow, hl, rules, maxp=10, size=0.10, capK=K6, cap=1000.0, cost_mult=5.0, k=1.5, iso=ISO, stops=True):
    sd = Z.sides6(allm, cap, cv, trigger=0.65, allow=allow, cost_mult=cost_mult, costB=COSTB, maxp=maxp, size=size,
                  capK=capK, iso=iso, qbook=True, hl=hl, rules=rules, stops=stops, k=k)
    r = Z.legs6(*allm, cv=cv, cap=cap, allow=allow, costB=COSTB, maxp=maxp, size=size, cost_mult=cost_mult, capK=capK,
                liqs=sd['liqs'], skipped=sd['skipped'], stops=sd['stops'] if stops else None,
                trims=sd['trims'] if k is not None else None)
    ks = sorted(r['months']); mv = np.array([r['months'][k_] for k_ in ks])
    nm = len(mv)
    r.update(mv=mv, avg=float(mv.mean()), worst=float(mv.min()), neg=int((mv < 0).sum()),
             after1=(r['pre'] - r['tax1']) / nm, after2=(r['pre'] - r['tax2']) / nm,
             y1=sum(v for k_, v in r['months'].items() if '2024-10' <= k_ <= '2025-09'),
             y2=sum(v for k_, v in r['months'].items() if '2025-10' <= k_ <= '2026-09'),
             oos=sum(v for k_, v in r['months'].items() if '2026-10' <= k_ <= '2026-11'))
    r.update(low=sd['low_side'], liq_yr=len(sd['liqs']) / sd['years'], stops_yr=len(sd['stops']) / sd['years'],
             trims_yr=len(sd['trims']) / sd['years'], skipped_yr=sd['skip_days'] / sd['years'], growth=sd['growth'],
             low_day=min(sd['daily_low'], key=sd['daily_low'].get), low_free=sd['low_free'])
    return r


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
    print("ROUND 27 (pre-registered: research/r27_preregistration.md): MORE AND BIGGER PAIRS INSIDE I5T-k1.5, AND $1,500\n")
    print(f"Round 26's data, list ({len(allow)} coins), CoinDCX rules and {len(days)} replay days\n")
    # the check: the base here == Round 26's I5T-k1.5
    b = run7(allm, cv, allow, hl, rules)
    p26 = J['R']['I5T-k1.5']
    chk = abs(b['after1'] - p26['after1']) < 1e-12 and abs(b['low'] - p26['low']) < 1e-12
    print(f"check: the base == Round 26's I5T-k1.5: {'OK' if chk else 'MISMATCH'} (after tax {100 * b['after1']:.4f}% / "
          f"{100 * p26['after1']:.4f}%, lowest {100 * b['low']:.3f}% / {100 * p26['low']:.3f}%)\n")
    if not chk:
        raise SystemExit(1)
    OUT = dict(check=chk)
    Rr, R1, W = {}, {}, {}
    for v, sp in VAR.items():
        Rr[v] = run7(allm, cv, allow, hl, rules, **sp)
        R1[v] = run7(allm, cv, allow, hl, rules, cost_mult=1.0, **sp)
        top = [c for c, _ in sorted(Rr[v]['per_coin'].items(), key=lambda kv: -kv[1])[:5]]
        W[v] = {}
        for c in top:
            x = run7(allm, cv, allow - {c}, hl, rules, **sp)
            W[v]['without ' + c] = (x['worst'], x['low'], x['after1'])
        for fl in (75000, 150000):
            x = run7(allm, cv, lst(fl), hl, rules, **sp)
            W[v][f'floor ${fl // 1000}k'] = (x['worst'], x['low'], x['after1'])
    # B1: the plan at $1,500
    RB = {'I5T-k1.5 at $1,500': run7(allm, cv, allow, hl, rules, cap=1500.0)}
    RB1 = {'I5T-k1.5 at $1,500': run7(allm, cv, allow, hl, rules, cap=1500.0, cost_mult=1.0)}
    WB = {}
    for c in [c for c, _ in sorted(RB['I5T-k1.5 at $1,500']['per_coin'].items(), key=lambda kv: -kv[1])[:5]]:
        x = run7(allm, cv, allow - {c}, hl, rules, cap=1500.0)
        WB['without ' + c] = (x['worst'], x['low'], x['after1'])
    for fl in (75000, 150000):
        x = run7(allm, cv, lst(fl), hl, rules, cap=1500.0)
        WB[f'floor ${fl // 1000}k'] = (x['worst'], x['low'], x['after1'])
    print(f"the 26 months done [{time.time() - t0:.0f}s]")

    # the minute replays: each variant's own book on Round 26's 70 days
    BKS = {}
    specs = dict(VAR)
    specs['I5T-k1.5 at $1,500'] = dict(maxp=10, size=0.10, capK=6, cap=1500.0)
    for v, sp in specs.items():
        sp_ = dict(sp); cap = sp_.pop('cap', 1000.0)
        BKS[v] = Z.sides6(allm, cap, cv, allow=allow, qbook=True, hl=hl, rules=rules, record=set(days), rec_pairs=set(days),
                          iso=ISO, stops=True, k=1.5, **sp_)
    allbk = {}
    for v in BKS:
        for d_, bk in BKS[v]['books'].items():
            allbk.setdefault(d_, dict(legs=[]))['legs'] += bk['legs']
    n = Q.prefetch(allbk, prods, mcache)
    print(f"minute data: {n} new series [{time.time() - t0:.0f}s]")
    REP, E = {}, {}
    for v in BKS:
        out, e_tot = [], 0.0
        for d_ in days:
            if d_ not in BKS[v]['books']:
                continue
            x = Z.minute_day6(BKS[v]['books'][d_], d_, prods, mcache, ISO, True, stops=True)
            out.append(x)
            for coin, rm in x['res'].items():
                dr = BKS[v]['dayres'].get((d_, coin))
                if dr is None or not isinstance(rm, dict):
                    continue
                if rm.get('liq') or rm.get('stop') or dr['liq'] or dr.get('stop'):
                    e_tot += dr['res'] - rm['res']
        REP[v], E[v] = out, e_tot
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

    base = 'base (I5T-k1.5)'
    adj = lambda v: Rr[v]['after1'] * 12000 - max(0.0, E[v]) / 2.0          # after tax $/yr on $1,000, calibrated
    print("\nPART A (costs x5; after tax per month; $/yr against the base after each one's calibration)")
    print(f"{'':16} | {'pre-tax':>8} {'t':>5} {'worst':>7} {'down':>5} {'poorer':>6} | {'after T1':>8} {'vs base':>8} "
          f"{'x1 T1':>6} {'Oct+Nov':>8} | {'liq/yr':>6} {'stop/yr':>7} {'trim/yr':>7} {'skip':>5} | {'replay low':>10} {'wiped':>5} {'E $':>7}")
    verdict = {}
    for v in VAR:
        r = Rr[v]
        print(f"{v:16} | {100 * r['avg']:+7.2f}% {r['t']:5.2f} {100 * r['worst']:+6.2f}% {r['neg']:2d}/{len(r['mv'])} "
              f"{100 * r['low']:5.1f}% | {100 * r['after1']:+7.2f}% {adj(v) - adj(base):+8.0f} {100 * R1[v]['after1']:+5.2f}% "
              f"{100 * r['oos']:+7.2f}% | {r['liq_yr']:6.1f} {r['stops_yr']:7.1f} {r['trims_yr']:7.1f} {r['skipped_yr']:5.1f} | "
              f"{100 * low_of[v]:9.1f}% {wiped[v]:5d} {E[v]:+7.1f}")
    for v in VAR:
        if v == base:
            continue
        r, b_ = Rr[v], Rr[base]
        diff = r['daily'] - b_['daily']
        hs = halves(diff, r['days'])
        wob = W[v]
        safety = {'average month >= +1.5%': r['avg'] >= 0.015, 'no month below -4%': r['worst'] >= -0.04,
                  'poorer account >= 40%': r['low'] >= 0.40, 'HAC t >= 2': r['t'] >= 2.0,
                  'both years positive': r['y1'] > 0 and r['y2'] > 0,
                  'list wobble holds': all(w_ >= -0.04 and lo >= 0.40 for w_, lo, _ in wob.values()),
                  'replays: no wipe, lowest >= 25% of the half': wiped[v] == 0 and low_of[v] >= 0.25,
                  'Oct-Nov 2026 positive': r['oos'] > 0}
        better = {'>= $50 a year more after tax (calibrated)': adj(v) - adj(base) >= 50,
                  'daily difference HAC t >= 2.5': X.hac_t(diff) >= 2.5,
                  'ahead in >= 3 of the half-years': sum(1 for x_ in hs.values() if x_ > 0) >= 3,
                  'ahead at costs x1': R1[v]['after1'] > R1[base]['after1'],
                  'ahead on Oct-Nov 2026 alone': r['oos'] > b_['oos']}
        ok = all(safety.values()) and all(better.values())
        verdict[v] = dict(safety=safety, better=better, passed=ok, gain_yr=adj(v) - adj(base), diff_t=float(X.hac_t(diff)),
                          halves=hs)
        print(f"\n{v}: {'PASS' if ok else 'FAIL'}"
              + ('' if ok else ' -- ' + '; '.join(k_ for k_, o in {**safety, **better}.items() if not o)))
        print(f"   difference vs the base: {adj(v) - adj(base):+.0f} $/yr after tax, HAC t {X.hac_t(diff):.2f}, half-years "
              + ', '.join(f"{k_} ${1000 * x_:+.0f}" for k_, x_ in sorted(hs.items())) + f"; Oct-Nov {100 * (r['oos'] - b_['oos']):+.2f} pts")
        print("   wobble: " + '; '.join(f"{k_} worst {100 * a_:+.2f}% low {100 * lo:.1f}%" for k_, (a_, lo, _af) in wob.items()))
        print(f"   the lowest replay day {lowday[v]}; the poorer account's lowest daily point on "
              f"{dt.datetime.utcfromtimestamp(r['low_day']).strftime('%Y-%m-%d')}")
    passed = [v for v in verdict if verdict[v]['passed']]
    pick = None
    if passed:
        best = max(passed, key=lambda v: adj(v))
        close_ = [v for v in passed if adj(best) - adj(v) <= 5]
        pick = min(close_, key=lambda v: Rr[v]['liq_yr'] + Rr[v]['stops_yr'])
    print(f"\nPART A RESULT: {('the pick is ' + pick) if pick else 'none passes -- 10 x 10% stays inside I5T-k1.5'}")

    v = 'I5T-k1.5 at $1,500'
    r = RB[v]
    sb = {'average month >= +1.5%': r['avg'] >= 0.015, 'no month below -4%': r['worst'] >= -0.04,
          'poorer account >= 40%': r['low'] >= 0.40, 'HAC t >= 2': r['t'] >= 2.0,
          'both years positive': r['y1'] > 0 and r['y2'] > 0,
          'list wobble holds': all(w_ >= -0.04 and lo >= 0.40 for w_, lo, _ in WB.values()),
          'replays: no wipe, lowest >= 25% of the half': wiped[v] == 0 and low_of[v] >= 0.25,
          'Oct-Nov 2026 positive': r['oos'] > 0}
    print(f"\nPART B1: THE PLAN AT $1,500 (I5T-k1.5): before tax {100 * r['avg']:+.2f}% a month, after tax "
          f"{100 * r['after1']:+.2f}% (x1 {100 * RB1[v]['after1']:+.2f}%); worst month {100 * r['worst']:+.2f}%; the poorer "
          f"account's lowest {100 * r['low']:.1f}%; {r['liq_yr']:.1f} liquidations and {r['stops_yr']:.1f} stops a year; "
          f"replays lowest {100 * low_of[v]:.1f}%, wiped {wiped[v]}; Oct-Nov {100 * r['oos']:+.2f}% -> safety bars "
          + ('ALL HOLD' if all(sb.values()) else 'FAIL: ' + ', '.join(k_ for k_, o in sb.items() if not o)))
    print("   wobble: " + '; '.join(f"{k_} worst {100 * a_:+.2f}% low {100 * lo:.1f}%" for k_, (a_, lo, _af) in WB.items()))
    worst12 = lambda mv: float(min(np.sum(mv[i:i + 12]) for i in range(len(mv) - 11)))
    OUT.update(R={v_: dict(avg=Rr[v_]['avg'], after1=Rr[v_]['after1'], x1_after1=R1[v_]['after1'], worst=Rr[v_]['worst'],
                           low=Rr[v_]['low'], oos=Rr[v_]['oos'], liq_yr=Rr[v_]['liq_yr'], stops_yr=Rr[v_]['stops_yr'],
                           trims_yr=Rr[v_]['trims_yr'], skipped_yr=Rr[v_]['skipped_yr'], t=Rr[v_]['t'], neg=Rr[v_]['neg'],
                           replay_low=low_of[v_], replay_wiped=wiped[v_], E=E[v_], adj_yr=adj(v_),
                           worst12=worst12(Rr[v_]['mv']), months=Rr[v_]['months'],
                           wobble={k_: dict(worst=a_, low=lo, after1=af) for k_, (a_, lo, af) in W[v_].items()})
                      for v_ in VAR},
               verdict=verdict, pick=pick,
               B1=dict(avg=r['avg'], after1=r['after1'], x1_after1=RB1[v]['after1'], worst=r['worst'], low=r['low'],
                       oos=r['oos'], liq_yr=r['liq_yr'], stops_yr=r['stops_yr'], replay_low=low_of[v], replay_wiped=wiped[v],
                       worst12=worst12(r['mv']), safety=sb, months=r['months'],
                       wobble={k_: dict(worst=a_, low=lo, after1=af) for k_, (a_, lo, af) in WB.items()}))
    json.dump(OUT, open(os.path.join(HERE, 'r27_round27.json'), 'w'), indent=1, default=float)
    print(f"\n[{time.time() - t0:.0f}s]")


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3])
