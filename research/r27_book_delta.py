#!/usr/bin/env python3
"""Round 27 Part B2 (pre-registered in research/r27_preregistration.md): the book on Delta India at $500, refreshed to
30 Nov 2026 with C531's simulator unchanged (research/c531_split_600.py: book_on_delta -- the traded rule N2+N3, GK
volatility, dial 20%, top 20, whole Delta contracts, nothing under one contract or $6, Delta's costs and funding drag,
no interest on idle cash), and its forward record since 2 Oct set against the backtest; then the pre-registered
recommendation rule against Part B1 (the plan at $1,500, research/r27_round27.json).

    python3 research/r27_book_delta.py BNC_DIR
"""
import os, sys, io, json, contextlib, datetime as dt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import c531_split_600 as C31
P = C31.P
TAX = 0.312
FWD = {'2026-10': 500.91 / 500.0 - 1, '2026-11': 521.06 / 500.91 - 1}   # c521_delta.json's month starts: 2 Oct $500, 1 Nov
FWD_DEC = 489.70 / 521.06 - 1                                             # $500.91, 1 Dec $521.06; 4 Dec $489.70


def fy_of(k):
    y, m = int(k[:4]), int(k[5:7])
    return y if m >= 4 else y - 1


def main(bdir):
    with contextlib.redirect_stdout(io.StringIO()):
        D = P.B.prep(bdir)
    om = P.B.om
    sdg = om._c510_range_sd(D['o'], D['h'], D['l'], D['c'], kind='gk')
    sdgk = np.where(np.isnan(sdg), D['sd30'], sdg)
    P.B.EQ, P.B.TV = 1e9, 0.20 * 4 / 3
    W = P.B.sleeves(D, sd=sdgk, topn=20)
    _, Wc, _ = P.B.book(D, W)
    cv = C31.delta_cv()
    xs, Ts, held, nc = C31.book_on_delta(D, Wc, cv, 500.0)
    mm = P.months_of(Ts, xs)
    kk = sorted(mm)[1:]                                      # as C531: the first, partial month left out
    if kk and kk[-1] > '2026-11':
        kk = [k for k in kk if k <= '2026-11']
    mv = np.array([mm[k] for k in kk])
    last = dt.datetime.utcfromtimestamp(D['T'][-1] / 1000).strftime('%Y-%m-%d')
    print(f"ROUND 27 PART B2: THE BOOK ON DELTA INDIA AT $500 (C531's simulator), {kk[0]} -> {kk[-1]} (data to {last}); "
          f"{len(D['syms'])} Binance symbols\n")
    fy = {}
    for k, v in zip(kk, mv):
        fy[fy_of(k)] = fy.get(fy_of(k), 0.0) + v
    carry, tax = 0.0, 0.0
    for y in sorted(fy):
        net = fy[y] + carry
        if net > 0:
            tax += TAX * net; carry = 0.0
        else:
            carry = net
    after = (mv.sum() - tax) / len(mv)
    plan = mv.mean() * 2 / 3
    plan_after = plan * (1 - TAX) if plan > 0 else plan
    c12 = [float(np.prod(1 + mv[i:i + 12]) - 1) for i in range(len(mv) - 11)]
    lo, hi = float(mv.min()), float(mv.max())
    print(f"   plan held {100 * held:.1f}% of the book's weight, {nc:.1f} coins on average")
    print(f"   average month before tax {100 * mv.mean():+.2f}%; the planning case (x 2/3) {100 * plan:+.2f}%")
    print(f"   after tax at 31.2% on each tax year's net: {100 * after:+.2f}% a month backtested, {100 * plan_after:+.2f}% planning")
    print(f"   losing months {100 * (mv < 0).mean():.0f}%; worst month {100 * lo:+.1f}%; best {100 * hi:+.1f}%; the worst "
          f"12-month window {100 * min(c12):+.1f}%; 12-month windows losing {100 * np.mean([x < 0 for x in c12]):.0f}%")
    last24 = mv[-24:]
    print(f"   the last 24 months: {100 * last24.mean():+.2f}% a month, losing months {100 * (last24 < 0).mean():.0f}%, worst "
          f"{100 * last24.min():+.1f}%")
    print("   the backtest's own Oct and Nov 2026: " + ', '.join(f"{k} {100 * mm[k]:+.2f}%" for k in ('2026-10', '2026-11') if k in mm))
    pct = {k: float((mv < v).mean()) for k, v in FWD.items()}
    inside = all(lo <= v <= hi for v in list(FWD.values()) + [FWD_DEC])     # December to date counted too (stricter)
    print(f"   FORWARD (the bot's paper book since 2 Oct): Oct {100 * FWD['2026-10']:+.2f}% ({100 * pct['2026-10']:.0f}th "
          f"percentile of the backtest's months), Nov {100 * FWD['2026-11']:+.2f}% ({100 * pct['2026-11']:.0f}th), "
          f"1-4 Dec {100 * FWD_DEC:+.2f}%; inside the backtest's range: {'yes' if inside else 'NO'}")
    # the recommendation rule (fixed in the pre-registration)
    B1 = json.load(open(os.path.join(HERE, 'r27_round27.json')))['B1']
    acc_b1 = B1['worst'] >= -0.10 and B1['worst12'] >= -0.20
    acc_b2 = lo >= -0.10 and min(c12) >= -0.20 and inside
    print(f"\nTHE RULE: B1 (the plan at $1,500) after tax {100 * B1['after1']:+.2f}% a month at costs x5, worst month "
          f"{100 * B1['worst']:+.2f}%, worst 12 months {100 * B1['worst12']:+.1f}% (sum) -> acceptable: {acc_b1}")
    print(f"          B2 (the Delta India book at $500) after tax {100 * plan_after:+.2f}% a month (planning), worst month "
          f"{100 * lo:+.1f}%, worst 12 months {100 * min(c12):+.1f}%, forward inside its range: {inside} -> acceptable: {acc_b2}")
    if acc_b1 and acc_b2:
        rec = 'B2' if plan_after - B1['after1'] >= 0.005 else 'B1'
    elif acc_b1:
        rec = 'B1'
    elif acc_b2:
        rec = 'B2'
    else:
        rec = 'none'
    print(f"   -> RECOMMENDED: {dict(B1='B1, the $500 into the plan (I5T-k1.5 at $1,500)', B2='B2, the book on Delta India', none='no second plan: keep the $500 aside')[rec]}")
    json.dump(dict(months=kk, mv=mv.tolist(), mean=float(mv.mean()), planning=plan, after=after, planning_after=plan_after,
                   pneg=float((mv < 0).mean()), worst=lo, best=hi, worst12=min(c12), lose12=float(np.mean([x < 0 for x in c12])),
                   held=held, coins=nc, forward=FWD, forward_dec=FWD_DEC, forward_pct=pct, inside=inside,
                   acc_b1=acc_b1, acc_b2=acc_b2, rec=rec, data_to=last),
              open(os.path.join(HERE, 'r27_book_delta.json'), 'w'), indent=1, default=float)


if __name__ == '__main__':
    main(sys.argv[1])
