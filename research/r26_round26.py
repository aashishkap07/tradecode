#!/usr/bin/env python3
"""Round 26 (pre-registered in research/r26_preregistration.md, pushed before this ran): the plan as it would really
run -- constant-quantity accounts, CoinDCX's legs on ISOLATED margin with top-ups (I5T / I3T), C550's emergency stops
on BOTH exchanges (each falls bet stopped where its account would be at 25% of its half), and a TRIM RULE (a pair
grown past k x the target, 10% of today's equity, is cut back to the target at the daily run; k = 1.5 or 2).

    C524_MARK=1 python3 research/r26_round26.py XV_CACHE MINUTE_CACHE HL_CACHE

Engine: Round 25's sides5 / legs5 / minute_day5 copied as sides6 / legs6 / minute_day6 with two switches, `stops` and
`k`; with both off they must reproduce Round 25's functions exactly (the code check). Data 2024-10-01 -> 2026-11-30.
"""
import os, sys, io, json, time, contextlib, datetime as dt
import numpy as np, requests

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c524_xvenue as X
X.END = int(dt.datetime(2026, 12, 1, tzinfo=dt.timezone.utc).timestamp())          # Round 26: data through November
import c531_split_600 as S
import c532_india_only as C
import c542_pairs as P
import r24_round24 as R
import r23_round23 as T
import r25_round25 as Q

TAX, COSTB, MAINT, SLIP, K6, DAY = P.TAX, R.COSTB, R.MAINT, T.SLIP, T.K6, 86400
END25 = int(dt.datetime(2026, 10, 1, tzinfo=dt.timezone.utc).timestamp())
STOP_LVL = 0.25
CAND = {'I5T-k1.5': dict(iso=dict(L=5.0, topup=True), k=1.5), 'I5T-k2': dict(iso=dict(L=5.0, topup=True), k=2.0),
        'I3T-k1.5': dict(iso=dict(L=3.0, topup=True), k=1.5), 'I3T-k2': dict(iso=dict(L=3.0, topup=True), k=2.0)}
INFO = {'XQS': dict(iso=None, k=2.0), 'XQ': dict(iso=None, k=None, stops=False),
        'XQ-stops': dict(iso=None, k=None), 'XQ-k2': dict(iso=None, k=2.0, stops=False),
        'I5T': dict(iso=dict(L=5.0, topup=True), k=None, stops=False),
        'I3T': dict(iso=dict(L=3.0, topup=True), k=None, stops=False)}


# ── the accounts: sides5 + the stops (both exchanges) + the trim rule ───────────────────────────────────────────
def sides6(allm, cap, cv, trigger=0.65, cost_mult=5.0, allow=None, costB=COSTB, maxp=10, size=0.10, capK=K6,
           iso=None, qbook=False, hl=None, rules=None, record=None, rec_pairs=None, stops=False, k=None, log_held=False):
    """stops False and k None == Q.sides5 (the code check). stops: each short leg stopped where its account would be
    at 25% of its half (C550), re-set at each daily run; k: the trim rule. Needs qbook or iso for stops / trims."""
    Dd, names, fD, fB, pD, pB = allm
    hD, lD, hB, lB = hl if hl is not None else (None,) * 4
    kn = len(names)
    rD = np.full_like(pD, np.nan); rB = rD.copy()
    rD[1:] = pD[1:] / pD[:-1] - 1; rB[1:] = pB[1:] / pB[:-1] - 1
    ok = ~np.isnan(fD) & ~np.isnan(fB) & ~np.isnan(rD) & ~np.isnan(rB)
    if allow is not None:
        ok &= np.array([n in allow for n in names])[None, :]
    s7, _am = R._s7(Dd, names, fD, fB, allow if allow is not None else set(names))
    cB, cD = costB * cost_mult, X.COST_D * cost_mult
    held, size_, st = {}, {}, {}
    sd, sb = cap / 2.0, cap / 2.0
    cur, pend, transfers, low, lows_m = None, False, 0, 1.0, {}
    daily_low, books, liqs, skipped, dayres = {}, {}, [], set(), {}
    stoplist, trims, growth, held_log = [], [], [], {}
    topups = 0.0
    low_free = 1.0
    nheld = []
    qb_on = qbook or iso is not None

    def eq_b(j, px):
        z = st[j]
        if not np.isfinite(px):
            px = z.get('last', z['p0b'])
        return z['m'] + held[j] * z['qb'] * (px - z['p0b'])

    def free_b(i):
        return sb - sum(eq_b(j, pB[i, j]) for j in held) if iso is not None else sb

    for i in range(len(Dd) - 1):
        m = dt.datetime.utcfromtimestamp(int(Dd[i + 1])).strftime('%Y-%m')
        tot = sd + sb
        if i + 1 >= X.WIN and (m != cur or pend):
            if pend:
                transfers += 1
                tot -= 1.0
            if iso is None:
                sd = sb = tot / 2.0
            else:
                want_b = tot / 2.0
                fee = (sd + sb) - tot
                if sb - fee / 2.0 > want_b:
                    send = min(sb - fee / 2.0 - want_b, max(0.0, free_b(i) - fee / 2.0))
                    sb, sd = sb - fee / 2.0 - send, sd - fee / 2.0 + send
                else:
                    sd, sb = tot - want_b, want_b
            cur, pend = m, False
        sig = s7[i]
        for j in list(held):
            if np.isnan(sig[j]) or abs(sig[j]) < X.EXIT_ or np.sign(sig[j]) != held[j]:
                sb -= size_[j] * cB; sd -= size_[j] * cD
                del held[j], size_[j]
                st.pop(j, None)
        # ── each bet's size against its target (reported), and the trim rule (after the exits, before the entries) ──
        if qb_on and held:
            tgt = size * (sd + sb)
            for j in list(held):
                z = st[j]
                if not (np.isfinite(pD[i, j]) and np.isfinite(pB[i, j])) or tgt <= 0:
                    continue
                n_d, n_b = z['qd'] * pD[i, j], z['qb'] * pB[i, j]
                if i + 1 >= X.WIN:
                    growth.append(max(n_d, n_b) / tgt)
                if k is None or max(n_d, n_b) <= k * tgt:
                    continue
                c_ = cv.get(names[j])
                kq = max(1, int(round(tgt / (c_ * pD[i, j]))))
                qd2 = kq * c_
                if qd2 >= z['qd']:
                    continue
                qb2 = qd2 * pD[i, j] / pB[i, j]
                cut_d, cut_b = (z['qd'] - qd2) * pD[i, j], (z['qb'] - qb2) * pB[i, j]
                sd -= cut_d * cD; sb -= cut_b * cB
                e0 = eq_b(j, pB[i, j]) if iso is not None else 0.0
                fr0 = free_b(i) if iso is not None else 0.0
                z['cd'] = z.get('cd', -held[j] * z['qd'] * (pD[i, j] - z['p0d']))
                z['cb'] = z.get('cb', held[j] * z['qb'] * (pB[i, j] - z['p0b']))
                z.update(qd=qd2, qb=qb2, p0d=pD[i, j], p0b=pB[i, j], trimmed=True)
                if iso is not None:
                    want = qb2 * pB[i, j] / z['L']
                    z['m'] = want if fr0 + e0 >= want else e0 + max(0.0, fr0)
                    z['u'] = 0.0
                size_[j] = qd2 * pD[i, j]
                trims.append((i + 1, names[j], cut_d * cD, cut_b * cB, sd + sb))
        cand = [j for j in range(kn) if j not in held and not np.isnan(sig[j]) and abs(sig[j]) >= X.ENTER and ok[i + 1, j]]
        cand.sort(key=lambda j: -abs(sig[j]))
        cand = [(j, int(np.sign(sig[j]))) for j in cand]
        eqn = sd + sb

        def sizer(j, i=i):
            nonlocal sd, sb
            px = pD[i, j] if not np.isnan(pD[i, j]) else pD[i + 1, j]
            c_ = cv.get(names[j])
            if not c_ or not np.isfinite(px) or px <= 0:
                return False
            kq = int(round(size * eqn / (c_ * px)))
            if kq < 1:
                return False
            sz = kq * c_ * px
            if iso is not None:
                Lj = min(iso['L'], (rules.get(names[j]) or {}).get('maxlev', 5.0))
                if free_b(i) < sz / Lj + sz * cB:
                    skipped.add((i + 1, j))
                    return False
            size_[j] = sz
            sb -= sz * cB; sd -= sz * cD
            if qbook or iso is not None:
                pb0 = pB[i, j] if not np.isnan(pB[i, j]) else pB[i + 1, j]
                st[j] = dict(qd=kq * c_, p0d=px, qb=sz / pb0, p0b=pb0, m=0.0, u=0.0, L=None)
                if iso is not None:
                    st[j].update(m=sz / Lj, L=Lj)
            return True
        R._enter(i, cand, held, maxp - len(held), capK, sizer)
        if iso is not None and iso.get('topup'):
            for j in held:
                z = st[j]
                if z['u'] > 0 and not np.isnan(pB[i, j]):
                    up = held[j] * z['qb'] * (pB[i, j] - z['p0b'])
                    r = max(0.0, min(z['u'], z['m'] + min(0.0, up) - z['qb'] * pB[i, j] / z['L']))
                    z['m'] -= r; z['u'] -= r
        if log_held:
            held_log[i + 1] = list(held.items())
        # ── the stops, re-set at the run (C550: the account at 25% of its half if this coin alone moved) ──
        if stops and qb_on:
            half_ = (sd + sb) / 2.0
            for j, s in held.items():
                z = st[j]
                px = pD[i, j] if s > 0 else pB[i, j]
                n_ = (z['qd'] * pD[i, j]) if s > 0 else (z['qb'] * pB[i, j])
                acct = sd if s > 0 else sb
                z['stop_a'] = ((acct - STOP_LVL * half_) / n_) if (np.isfinite(px) and n_ > 0) else None
                z['stop_px'] = px * (1 + z['stop_a']) if z['stop_a'] is not None else None
        if iso is not None:
            fb_ = free_b(i)
            if i + 1 >= X.WIN and sb > 0:
                low_free = min(low_free, fb_ / (cap / 2.0))
        if record is not None and int(Dd[i + 1]) in record:
            books[int(Dd[i + 1])] = dict(
                sd=sd, sb=sb, half=(sd + sb) / 2.0, free=(free_b(i) if iso is not None else None),
                legs=[dict(coin=names[j], side=s, size=size_[j], **({k_: st[j][k_] for k_ in ('qd', 'p0d', 'qb', 'p0b', 'm', 'u', 'L')}
                                                                  if j in st else {}),
                           eb0=(eq_b(j, pB[i, j]) if iso is not None else None),
                           pd_i=float(pD[i, j]), pb_i=float(pB[i, j]),
                           stop_px=(st[j].get('stop_px') if (stops and j in st) else None),
                           mmr=(rules.get(names[j]) or {}).get('mmr', 0.015) if rules else 0.015) for j, s in held.items()])
        # ── the day's moves ──
        liq_today = {}
        if iso is not None:
            need = {}
            for j, s in held.items():
                if not ok[i + 1, j]:
                    continue
                z = st[j]
                xb = (lB[i + 1, j] if s > 0 else hB[i + 1, j])
                if np.isnan(xb):
                    xb = pB[i + 1, j]
                z['x'] = xb
                if iso.get('topup'):
                    need[j] = max(0.0, z['qb'] * xb / z['L'] - eq_b(j, xb))
            if need and sum(need.values()) > 0:
                fr = max(0.0, free_b(i))
                f = min(1.0, fr / sum(need.values()))
                for j, nd in need.items():
                    a = nd * f
                    st[j]['m'] += a; st[j]['u'] += a
                    topups += a
            for j, s in held.items():
                if not ok[i + 1, j]:
                    continue
                z = st[j]
                mmr = (rules.get(names[j]) or {}).get('mmr', 0.015)
                xb = z['x']
                if eq_b(j, xb) <= mmr * z['qb'] * xb:
                    pl = ((z['p0b'] - z['m'] / z['qb']) / (1 - mmr)) if s > 0 else ((z['p0b'] + z['m'] / z['qb']) / (1 + mmr))
                    liq_today[j] = pl
        stop_today = {}
        if stops and qb_on:
            for j, s in held.items():
                if not ok[i + 1, j]:
                    continue
                z = st[j]
                a = z.get('stop_a')
                if a is None:
                    continue
                hx = hD[i + 1, j] if s > 0 else hB[i + 1, j]
                p_ = pD[i, j] if s > 0 else pB[i, j]
                if a > 0 and (np.isnan(hx) or hx / p_ - 1 < a):
                    continue                                       # a <= 0: the account is already under 25%: closed at once
                # an isolated CoinDCX short: liquidated first when its liquidation price is at or below the stop (the
                # lower trigger); a Delta short whose CoinDCX long twin is liquidated the same day: the liquidation is
                # kept (the cautious order; the day's sequence is not known)
                if j in liq_today and (s > 0 or liq_today[j] <= z['stop_px']):
                    continue
                liq_today.pop(j, None)
                stop_today[j] = max(a, 0.0)
        gone = []
        for j, side in held.items():
            if not ok[i + 1, j]:
                continue
            d0, b0 = sd, sb
            if j in stop_today:
                z = st[j]
                a = stop_today[j]
                n_d, n_b = z['qd'] * pD[i, j], z['qb'] * pB[i, j]
                if side > 0:                                       # Delta's short stopped; CoinDCX's long closed at once
                    jb = hB[i + 1, j] / pB[i, j] - 1 if not np.isnan(hB[i + 1, j]) else 0.0
                    dd, db = -n_d * (a + SLIP), n_b * min(a, jb)
                else:                                              # CoinDCX's short stopped; Delta's long closed at once
                    jd = hD[i + 1, j] / pD[i, j] - 1 if not np.isnan(hD[i + 1, j]) else 0.0
                    dd, db = n_d * min(a, jd), -n_b * (a + SLIP)
                sd += dd; sb += db
                tot_d = z.get('cd', -side * z['qd'] * (pD[i, j] - z['p0d'])) + dd if z.get('trimmed') else \
                    -side * z['qd'] * (pD[i, j] - z['p0d']) + dd
                tot_b = z.get('cb', side * z['qb'] * (pB[i, j] - z['p0b'])) + db if z.get('trimmed') else \
                    side * z['qb'] * (pB[i, j] - z['p0b']) + db
                stoplist.append((i + 1, names[j], tot_d / z.get('size0', size_[j]), tot_b / z.get('size0', size_[j]), side))
                gone.append((j, 'stop'))
            elif j in liq_today:
                z = st[j]
                pl = liq_today[j]
                up_start = side * z['qb'] * (pB[i, j] - z['p0b'])
                sb -= z['m'] + up_start
                mvb = abs(pl / pB[i, j] - 1)
                dx = (lD[i + 1, j] if side > 0 else hD[i + 1, j])
                mvd = abs(dx / pD[i, j] - 1) if not np.isnan(dx) else mvb
                g = z['qd'] * pD[i, j] * min(mvb, mvd) - SLIP * size_[j]
                sd += g
                if z.get('trimmed'):
                    # since entry: the result to the start of this day (cd / cb), then this day's (the twin's gain;
                    # the CoinDCX leg's whole equity, margin and top-ups since the trim, lost)
                    s0 = z.get('size0', size_[j])
                    liqs.append((i + 1, names[j], (z['cd'] + g) / s0, (z['cb'] - z['m'] - up_start) / s0, side))
                else:
                    tot_d = -side * z['qd'] * (pD[i, j] - z['p0d']) + g
                    liqs.append((i + 1, names[j], tot_d / size_[j], -z['m'] / size_[j], side))
                gone.append((j, 'liq'))
            elif qbook or iso is not None:
                z = st[j]
                db = side * z['qb'] * (pB[i + 1, j] - pB[i, j])
                dd = -side * z['qd'] * (pD[i + 1, j] - pD[i, j])
                sb += db - side * fB[i + 1, j] * z['qb'] * pB[i, j]
                sd += dd + side * fD[i + 1, j] * z['qd'] * pD[i, j]
                if z.get('trimmed'):
                    z['cd'] += dd; z['cb'] += db
            else:
                sb += size_[j] * side * (rB[i + 1, j] - fB[i + 1, j])
                sd += size_[j] * side * (fD[i + 1, j] - rD[i + 1, j])
            if rec_pairs is not None and int(Dd[i + 1]) in rec_pairs:
                fund = 0.0
                if j not in liq_today and j not in stop_today and (qbook or iso is not None):
                    z = st[j]
                    fund = -side * fB[i + 1, j] * z['qb'] * pB[i, j] + side * fD[i + 1, j] * z['qd'] * pD[i, j]
                dayres[(int(Dd[i + 1]), names[j])] = dict(res=(sd - d0) + (sb - b0) - fund, liq=j in liq_today,
                                                         stop=j in stop_today)
        for j, why in gone:
            if why == 'stop':
                sd -= size_[j] * cD; sb -= size_[j] * cB             # both exits' costs
                if rec_pairs is not None and (int(Dd[i + 1]), names[j]) in dayres:
                    dayres[(int(Dd[i + 1]), names[j])]['res'] -= size_[j] * (cD + cB)
            else:
                sd -= size_[j] * cD
                if rec_pairs is not None and (int(Dd[i + 1]), names[j]) in dayres:
                    dayres[(int(Dd[i + 1]), names[j])]['res'] -= size_[j] * cD
            del held[j], size_[j]
            st.pop(j, None)
        for j in held:
            if j in st and np.isfinite(pB[i + 1, j]):
                st[j]['last'] = pB[i + 1, j]
            if j in st and 'size0' not in st[j]:
                st[j]['size0'] = size_[j]
        if i + 1 >= X.WIN:
            nheld.append(len(held))
            half = (sd + sb) / 2.0
            f = min(sd, sb) / half if half > 0 else 0.0
            low = min(low, min(sd, sb) / (cap / 2.0))
            lows_m[m] = min(lows_m.get(m, 9.0), f)
            daily_low[int(Dd[i + 1])] = f
            if trigger is not None and f < trigger:
                pend = True
    lm = np.array(list(lows_m.values()))
    yrs = (Dd[-1] - Dd[X.WIN]) / 86400 / 365
    g = np.array(growth) if growth else np.zeros(1)
    return dict(end=(sd + sb) / cap, low_side=float(low), months_lt50=float((lm < 0.50).mean()),
                transfers_yr=transfers / yrs, daily_low=daily_low, books=books, liqs=liqs, skipped=skipped,
                dayres=dayres, topups=topups, low_free=low_free, years=yrs, stops=stoplist, trims=trims, held_log=held_log,
                avg_held=float(np.mean(nheld)) if nheld else 0.0, skip_days=len({i1 for i1, _ in skipped}),
                growth=dict(max=float(g.max()), gt15=float((g > 1.5).mean()), gt2=float((g > 2).mean())))


# ── profit and tax: legs5, with sides6's stops (both exits' costs) and trims (their costs) applied ─────────────
def legs6(D, names, fD, fB, pD, pB, cv, cap, allow, costB, maxp=10, size=0.10, cost_mult=5.0, costD=None, gst=C.GST,
          capK=K6, liqs=None, skipped=None, stops=None, trims=None):
    """stops None and trims None == Q.legs5 (the code check)"""
    costD = X.COST_D if costD is None else costD
    kn = len(names)
    rD = np.full_like(pD, np.nan); rB = rD.copy()
    rD[1:] = pD[1:] / pD[:-1] - 1; rB[1:] = pB[1:] / pB[:-1] - 1
    ok = ~np.isnan(fD) & ~np.isnan(fB) & ~np.isnan(rD) & ~np.isnan(rB)
    s7, am = R._s7(D, names, fD, fB, allow)
    ok &= am[None, :]
    cB, cD = costB * cost_mult, costD * cost_mult
    held, size_, cum = {}, {}, {}
    pnl = np.zeros(len(D)); entered = nliq = nstop = 0
    live = np.arange(len(D)) >= X.WIN
    fyD, fyB, legB, closedB = {}, {}, {}, []
    pc = np.zeros(kn)
    LQ = {(i1, c): (fd_, fb_) for i1, c, fd_, fb_, _s in (liqs or [])}
    STP = {(i1, c): (fd_, fb_) for i1, c, fd_, fb_, _s in (stops or [])}
    TRM = {}
    for i1, c, cd_, cb_, eq_ in (trims or []):
        a_, b_ = TRM.get(i1, (0.0, 0.0))
        TRM[i1] = (a_ + cd_ / eq_, b_ + cb_ / eq_)
    SK = skipped or set()

    def book(i1, j, d_, b_):
        if not live[i1]:
            return
        y = P.fy_of(D[i1])
        fyD[y] = fyD.get(y, 0.0) + d_; fyB[y] = fyB.get(y, 0.0) + b_
        legB[j] = legB.get(j, 0.0) + b_
        pc[j] += d_ + b_

    def close(i, j):
        pnl[i + 1] -= size_[j] * (cB + cD)
        book(i + 1, j, -size_[j] * cD, -size_[j] * cB)
        closedB.append(legB.pop(j, 0.0))
        del held[j], size_[j]
        cum.pop(j, None)

    for i in range(len(D) - 1):
        sig = s7[i]
        for j in list(held):
            if np.isnan(sig[j]) or abs(sig[j]) < X.EXIT_ or np.sign(sig[j]) != held[j]:
                close(i, j)
        if (i + 1) in TRM:                                          # the day's trims: their costs (fractions of equity)
            td, tb = TRM[i + 1]
            pnl[i + 1] -= td + tb
            if live[i + 1]:
                y = P.fy_of(D[i + 1])
                fyD[y] = fyD.get(y, 0.0) - td; fyB[y] = fyB.get(y, 0.0) - tb
        cand = [j for j in range(kn) if j not in held and not np.isnan(sig[j]) and abs(sig[j]) >= X.ENTER and ok[i + 1, j]]
        cand.sort(key=lambda j: -abs(sig[j]))
        cand = [(j, int(np.sign(sig[j]))) for j in cand]

        def sizer(j, i=i):
            if (i + 1, j) in SK:
                return False
            px = pD[i, j] if not np.isnan(pD[i, j]) else pD[i + 1, j]
            c_ = cv.get(names[j])
            if not c_ or not np.isfinite(px) or px <= 0:
                return False
            kq = int(round(size * cap / (c_ * px)))
            if kq < 1:
                return False
            sz = kq * c_ * px / cap
            size_[j] = sz
            pnl[i + 1] -= sz * (cB + cD)
            legB[j] = 0.0
            cum[j] = [0.0, 0.0]
            book(i + 1, j, -sz * cD, -sz * cB)
            return True
        entered += len(R._enter(i, cand, held, maxp - len(held), capK, sizer))
        gone, gone_s = [], []
        for j, side in held.items():
            if not ok[i + 1, j]:
                continue
            if (i + 1, names[j]) in LQ:
                fd_, fb_ = LQ[(i + 1, names[j])]
                d_ = size_[j] * fd_ - cum[j][0]
                b_ = size_[j] * fb_ - cum[j][1]
                pnl[i + 1] += d_ + b_
                book(i + 1, j, d_, b_)
                gone.append(j)
                continue
            if (i + 1, names[j]) in STP:
                fd_, fb_ = STP[(i + 1, names[j])]
                d_ = size_[j] * fd_ - cum[j][0]
                b_ = size_[j] * fb_ - cum[j][1]
                pnl[i + 1] += d_ + b_
                book(i + 1, j, d_, b_)
                gone_s.append(j)
                continue
            fd_leg = side * fD[i + 1, j]
            fb_leg = -side * fB[i + 1, j]
            fd_leg = fd_leg * (1 + gst) if fd_leg < 0 else fd_leg
            fb_leg = fb_leg * (1 + gst) if fb_leg < 0 else fb_leg
            d_ = size_[j] * (fd_leg - side * rD[i + 1, j])
            b_ = size_[j] * (fb_leg + side * rB[i + 1, j])
            cum[j][0] += size_[j] * (-side * rD[i + 1, j])
            cum[j][1] += size_[j] * (side * rB[i + 1, j])
            pnl[i + 1] += d_ + b_
            book(i + 1, j, d_, b_)
        for j in gone:
            nliq += 1
            pnl[i + 1] -= size_[j] * cD
            book(i + 1, j, -size_[j] * cD, 0.0)
            closedB.append(legB.pop(j, 0.0))
            del held[j], size_[j]
            cum.pop(j, None)
        for j in gone_s:
            nstop += 1
            pnl[i + 1] -= size_[j] * (cB + cD)
            book(i + 1, j, -size_[j] * cD, -size_[j] * cB)
            closedB.append(legB.pop(j, 0.0))
            del held[j], size_[j]
            cum.pop(j, None)
    closedB += list(legB.values())
    x = pnl[live]; Dl = D[live]
    months = {}
    for d_, v in zip(Dl, x):
        mm = dt.datetime.utcfromtimestamp(int(d_)).strftime('%Y-%m')
        months[mm] = months.get(mm, 0.0) + v

    def fy_tax(fy):
        carry, tax = 0.0, 0.0
        for y in sorted(fy):
            net = fy[y] + carry
            if net > 0:
                tax += TAX * net; carry = 0.0
            else:
                carry = net
        return tax
    tot = {y: fyD.get(y, 0.0) + fyB.get(y, 0.0) for y in set(fyD) | set(fyB)}
    t1 = fy_tax(tot)
    t2 = fy_tax(fyD) + TAX * sum(v for v in closedB if v > 0)
    return dict(net=float(x.mean() * 365), t=float(X.hac_t(x)), months=months, entered=entered, liqs=nliq,
                stops=nstop, pre=float(x.sum()), tax1=float(t1), tax2=float(t2), daily=x, days=Dl,
                per_coin={names[j]: float(pc[j] / live.sum() * 365) for j in range(kn) if pc[j]})


def run6(allm, cv, allow, hl, rules, iso=None, qbook=True, k=None, stops=True, cost=COSTB, cost_mult=5.0):
    qb = qbook or iso is not None
    sd = sides6(allm, 1000.0, cv, trigger=0.65, allow=allow, cost_mult=cost_mult, costB=cost, iso=iso, qbook=qbook,
                hl=hl, rules=rules, stops=stops and qb, k=k)
    r = legs6(*allm, cv=cv, cap=1000.0, allow=allow, costB=cost, cost_mult=cost_mult,
              liqs=sd['liqs'] if iso is not None else None, skipped=sd['skipped'] if iso is not None else None,
              stops=sd['stops'] if (stops and qb) else None, trims=sd['trims'] if k is not None else None)
    ks = sorted(r['months']); mv = np.array([r['months'][k_] for k_ in ks])
    nm = len(mv)
    r.update(mv=mv, avg=float(mv.mean()), worst=float(mv.min()), neg=int((mv < 0).sum()), nm=nm,
             after1=(r['pre'] - r['tax1']) / nm, after2=(r['pre'] - r['tax2']) / nm,
             y1=sum(v for k_, v in r['months'].items() if '2024-10' <= k_ <= '2025-09'),
             y2=sum(v for k_, v in r['months'].items() if '2025-10' <= k_ <= '2026-09'),
             oos=sum(v for k_, v in r['months'].items() if '2026-10' <= k_ <= '2026-11'),
             oct26=r['months'].get('2026-10'), nov26=r['months'].get('2026-11'))
    r.update(low=sd['low_side'], transfers_yr=sd['transfers_yr'], liq_yr=len(sd['liqs']) / sd['years'],
             stops_yr=len(sd['stops']) / sd['years'], trims_yr=len(sd['trims']) / sd['years'],
             skipped_yr=sd['skip_days'] / sd['years'], topups=sd['topups'], low_free=sd['low_free'],
             liq_list=sd['liqs'], stop_list=sd['stops'], growth=sd['growth'], avg_held=sd['avg_held'],
             low_day=min(sd['daily_low'], key=sd['daily_low'].get))
    return r


# ── minute replays: minute_day5 + the stops (the short leg closed at its stop; the twin at the next minute's close) ──
def minute_day6(book, day0, prods, mcache, iso=None, qbook=True, cD=X.COST_D * 5.0, cB=COSTB * 5.0, stops=False):
    """stops False == Q.minute_day5 (the code check). Returns minute_day5's measures plus low_dh / low_bh: each account's
    lowest point as a share of the day's half, a stopped leg counted at its stop price (the slip left out, as
    pre-registered); `res` (for the calibration) carries the 5% slip, as the daily model does."""
    t0, t1 = day0 + 1800, day0 + 86400 + 1800
    legs = []
    for L in book['legs']:
        c = L['coin']
        dm = R.delta_1m(prods[c]['sym'], t0, t1, mcache)
        bm = R.bn_1m(c + 'USDT', t0, t1, mcache)
        legs.append(dict(L, missing=True) if (not dm or not bm) else dict(L, d=dm, b=bm, dead=None, eb=None, stopped=None))
    sd0, sb0 = book['sd'], book['sb']
    half0 = book.get('half') or (sd0 + sb0) / 2.0
    free = book.get('free') if iso is not None else None
    for L in legs:
        if L.get('missing'):
            continue
        L['dref'] = (L['d'].get(str(t0)) or next(iter(L['d'].values())))[2]
        L['bref'] = (L['b'].get(str(t0)) or next(iter(L['b'].values())))[2]
        if iso is not None:
            L['eb'] = L['eb0'] + L['side'] * L['qb'] * (L['bref'] - L['pb_i'])
    pd_, pb_, liq, res, stp = [], [], [], {}, []
    ts = list(range(t0, t1, 60))
    for n_, t in enumerate(ts):
        vd, vb = sd0, (free if iso is not None else sb0)
        for L in legs:
            if L.get('missing'):
                continue
            s = L['side']
            ks = str(t)
            dh, dl, dc = L['d'].get(ks, (None, None, None))
            bh, bl, bc = L['b'].get(ks, (None, None, None))
            nd_ = (L['qd'] * L['dref']) if qbook else L['size']
            nb_ = (L['qb'] * L['bref']) if qbook else L['size']
            if L['stopped'] is not None:                          # stopped: its short leg fixed; the twin at the next close
                st_ = L['stopped']
                if st_['twin'] is None:
                    cl = dc if s < 0 else bc
                    if cl is not None:
                        if s > 0:                                   # Delta short stopped; the CoinDCX long closes
                            st_['twin'] = ((L['eb'] + s * L['qb'] * (cl - L['bref'])) if iso is not None
                                           else s * nb_ * (cl / L['bref'] - 1)) - cB * L['size']
                        else:                                       # CoinDCX short stopped; the Delta long closes
                            st_['twin'] = -s * nd_ * (cl / L['dref'] - 1) - cD * L['size']
                tw = st_['twin'] if st_['twin'] is not None else (
                    (((L['eb'] + s * L['qb'] * (bl - L['bref'])) if iso is not None else s * nb_ * (bl / L['bref'] - 1))
                     if (s > 0 and bl is not None) else
                     (-s * nd_ * (dl / L['dref'] - 1) if (s < 0 and dl is not None) else 0.0)))
                if s > 0:
                    vd += st_['short']; vb += tw
                else:
                    vb += st_['short']; vd += tw
                continue
            if L['dead'] is not None:
                if L['dead'][1] is None and dc is not None:
                    gd = -s * nd_ * (dc / L['dref'] - 1) - cD * L['size']
                    L['dead'] = (L['dead'][0], gd)
                vd += L['dead'][1] if L['dead'][1] is not None else (-s * nd_ * ((dh if s > 0 else dl) / L['dref'] - 1) if dh is not None else 0.0)
                continue
            if dh is None or bh is None:
                if iso is not None:
                    vb += L['eb']
                continue
            # the stop: the short leg's minute high reaches its stop price
            sp = L.get('stop_px') if stops else None
            if sp is not None and ((s > 0 and dh >= sp) or (s < 0 and bh >= sp)):
                lq_first = False
                if iso is not None and s < 0:
                    pl = (L['eb'] + L['qb'] * L['bref']) / (L['qb'] * (1 + L['mmr']))
                    lq_first = bh >= pl and pl < sp
                if not lq_first:
                    sp = max(sp, L['dref'] if s > 0 else L['bref'])       # a stop already below the market fills there
                    if s > 0:
                        short_v = -nd_ * (sp / L['dref'] - 1) - cD * L['size']
                    else:
                        short_v = ((L['eb'] - L['qb'] * (sp - L['bref'])) if iso is not None
                                   else -nb_ * (sp / L['bref'] - 1)) - cB * L['size']
                    L['stopped'] = dict(t=t, short=short_v, twin=None, slip=SLIP * (nd_ if s > 0 else nb_))
                    stp.append(dict(coin=L['coin'], minute=dt.datetime.utcfromtimestamp(t).strftime('%H:%M'), side=s))
                    tw = ((L['eb'] + s * L['qb'] * (bl - L['bref'])) if iso is not None else s * nb_ * (bl / L['bref'] - 1)) \
                        if s > 0 else -s * nd_ * (dl / L['dref'] - 1)
                    if s > 0:
                        vd += short_v; vb += tw
                    else:
                        vb += short_v; vd += tw
                    continue
            d_adv = (dh if s > 0 else dl) / L['dref'] - 1
            b_adv = (bl if s > 0 else bh) / L['bref'] - 1
            vd += -s * nd_ * d_adv
            if iso is None:
                vb += s * nb_ * b_adv
                continue
            xb = bl if s > 0 else bh
            e_x = L['eb'] + s * L['qb'] * (xb - L['bref'])
            if e_x <= L['mmr'] * L['qb'] * xb:
                L['dead'] = (t, None)
                liq.append(dict(coin=L['coin'], minute=dt.datetime.utcfromtimestamp(t).strftime('%H:%M'),
                                side=s, margin=L['eb']))
                res[L['coin']] = -L['eb']
                L['eb'] = 0.0
                continue
            vb += e_x
        if iso is not None and iso.get('topup'):
            need = {}
            for L in legs:
                if L.get('missing') or L['dead'] is not None or L['stopped'] is not None:
                    continue
                bh, bl, bc = L['b'].get(str(t), (None, None, None))
                if bc is None:
                    continue
                need[id(L)] = (L, max(0.0, L['qb'] * bc / L['L'] - (L['eb'] + L['side'] * L['qb'] * (bc - L['bref']))))
            tn = sum(v for _, v in need.values())
            if tn > 0 and free > 0:
                f = min(1.0, free / tn)
                for L, v in need.values():
                    L['eb'] += v * f
                    free -= v * f
        pd_.append(vd); pb_.append(vb)
    for L in legs:
        if L.get('missing'):
            continue
        s = L['side']
        nd_ = (L['qd'] * L['dref']) if qbook else L['size']
        dcl = L['d'].get(str(ts[-1]), (None, None, None))[2]
        bcl = L['b'].get(str(ts[-1]), (None, None, None))[2]
        if L['stopped'] is not None:
            st_ = L['stopped']
            base_b = L['eb'] if iso is not None else 0.0              # an isolated leg's equity is not a result
            tw = st_['twin'] if st_['twin'] is not None else 0.0
            if s > 0:
                r_ = st_['short'] - st_['slip'] + (tw - base_b)
            else:
                r_ = (st_['short'] - base_b) - st_['slip'] + tw
            res[L['coin']] = dict(res=r_, liq=False, stop=True)             # both exits' costs and the slip included
        elif L['coin'] in res:
            res[L['coin']] = dict(res=res[L['coin']] + (L['dead'][1] if L['dead'] and L['dead'][1] is not None else 0.0), liq=True)
        elif dcl is not None and bcl is not None:
            res[L['coin']] = dict(res=-s * nd_ * (dcl / L['dref'] - 1) + s * L['qb'] * (bcl - L['bref']) if iso is not None
                                  else -s * nd_ * (dcl / L['dref'] - 1) + s * ((L['qb'] * L['bref']) if qbook else L['size']) * (bcl / L['bref'] - 1),
                                  liq=False)
    pd_, pb_ = np.array(pd_), np.array(pb_)
    nd = sum(L['size'] for L in book['legs'])
    return dict(day=dt.datetime.utcfromtimestamp(day0).strftime('%Y-%m-%d'), low_d=float(pd_.min() / sd0),
                low_b=float(pb_.min() / sb0), wiped=bool(pd_.min() <= MAINT * nd or pb_.min() <= MAINT * nd),
                low_dh=float(pd_.min() / half0), low_bh=float(pb_.min() / half0),
                liq=liq, stops=stp, res=res, missing=[L['coin'] for L in legs if L.get('missing')])


def filt(res, end):
    """the cache as a fetch ending at `end` would have returned it (Round 25's window)"""
    out = []
    for c, df, dp, dm, bf, bp in res:
        out.append((c, [r for r in df if r[0] <= end] if df else df, [r for r in dp if r[0] <= end] if dp else dp,
                    [r for r in dm if r[0] <= end] if dm else dm, [r for r in bf if r[0] <= end * 1000] if bf else bf, bp))
    return out


def main(cache, mcache, hcache):
    t_start = time.time()
    for d_ in (mcache, hcache):
        os.makedirs(d_, exist_ok=True)
    print("ROUND 26: THE PLAN AS IT WOULD REALLY RUN -- STOPS ON BOTH EXCHANGES + A TRIM RULE + COINDCX ISOLATED "
          "(pre-registered: research/r26_preregistration.md)\n")
    OUT = {}
    with contextlib.redirect_stdout(io.StringIO()):
        prods, res = X.load(cache)
    cv = S.delta_cv()
    R23 = json.load(open(os.path.join(HERE, 'r23_round23.json')))
    R25 = json.load(open(os.path.join(HERE, 'r25_round25.json')))

    # ── check 1: Round 25 reproduced on its own window, with its own code ──
    END26 = X.END
    X.END = END25
    allm25 = X.matrices(prods, filt(res, END25), shift00=True, mark=True)
    allow25 = set(R23['coins'])
    rules25 = json.load(open(os.path.join(HERE, 'r25_dcx_rules.json')))['rules']
    gone25 = sorted(c for c in allow25 if c not in prods)
    hl25 = T.hl_matrices(allm25[0], allm25[1], prods, set(rules25) & set(prods), hcache)
    V25 = {'X': dict(iso=None, qbook=False), 'XQ': dict(iso=None, qbook=True)}
    V25.update({k_: dict(iso=v, qbook=True) for k_, v in Q.VARIANTS.items()})
    rep = {}
    print(f"CHECK 1: Round 25 on its window (2024-10-01 -> 2026-09-30, Round 23's {len(allow25)} coins, its saved CoinDCX "
          f"rules, its own code); not on Delta's live list now: {gone25 or 'none'}")
    print(f"   {'':4} {'avg':>16} {'worst':>16} {'low':>16} {'after1':>16} {'liq/yr':>12} {'skip d/yr':>12}")
    for v, spec in V25.items():
        r = Q.run5(allm25, cv, allow25, hl25, rules25, **spec)
        pub = R25['R'][v]
        rep[v] = {f: (pub[f], r[f]) for f in ('avg', 't', 'worst', 'neg', 'low', 'after1', 'liq_yr', 'skipped_yr', 'transfers_yr')}
        print(f"   {v:4} " + ' '.join(f"{100 * pub[f]:+7.3f}/{100 * r[f]:+7.3f}" for f in ('avg', 'worst', 'low', 'after1'))
              + f" {pub['liq_yr']:5.1f}/{r['liq_yr']:5.1f} {pub['skipped_yr']:5.1f}/{r['skipped_yr']:5.1f}")
    OUT['check1'] = dict(gone=gone25, rows=rep, exact=all(abs(a_ - b_) < 1e-9 for v in rep.values() for a_, b_ in v.values()))
    print(f"   (published/reproduced) exact: {OUT['check1']['exact']}\n")
    X.END = END26

    # ── the new data and the coin list (saved before any result) ──
    allm = X.matrices(prods, res, shift00=True, mark=True)
    tk = {t_['symbol']: t_ for t_ in requests.get(X.DELTA + '/v2/tickers', params=dict(contract_types='perpetual_futures'),
                                                  timeout=30).json()['result']}
    turn = {c: float((tk.get(prods[c]['sym']) or {}).get('turnover_usd') or 0) for c in prods}
    base = X.matrices(prods, res)
    rD = np.full_like(base[4], np.nan); rB = rD.copy()
    rD[1:] = base[4][1:] / base[4][:-1] - 1; rB[1:] = base[5][1:] / base[5][:-1] - 1
    same = set()
    for j, c in enumerate(base[1]):
        m_ = ~np.isnan(rD[:, j]) & ~np.isnan(rB[:, j])
        if m_.sum() > 60 and np.corrcoef(rD[m_, j], rB[m_, j])[0, 1] >= 0.9:
            same.add(c)
    dcx = set(json.load(open(os.path.join(HERE, 'c541_coindcx', 'dcx_check.json'))))

    def lst(floor):
        return {c for c in prods if turn.get(c, 0) >= floor} & same & dcx
    allow = lst(100000)
    OUT.update(coins=sorted(allow), read=f"{dt.datetime.utcnow():%Y-%m-%d %H:%M} UTC", window='2024-10-01 -> 2026-11-30',
               turnover={c: round(turn.get(c, 0)) for c in sorted(lst(75000))})
    json.dump(OUT, open(os.path.join(HERE, 'r26_round26.json'), 'w'), indent=1, default=float)
    print(f"THE COIN LIST (Round 23's rule, read {OUT['read']}): {len(allow)} coins; vs Round 23's 63: "
          f"+{sorted(allow - allow25)} -{sorted(allow25 - allow)}\n")
    coins_all = lst(75000) | allow
    hl = T.hl_matrices(allm[0], allm[1], prods, coins_all, hcache)
    rules = Q.dcx_rules(coins_all, os.path.join(HERE, 'r26_dcx_rules.json'))
    lis = [c for c in sorted(allow) if rules[c]['listed']]
    mm = sorted({(rules[c]['mmr'], rules[c]['fee'], rules[c]['maxlev']) for c in allow if rules[c]['listed']})
    print(f"CoinDCX's rules re-read for {len(coins_all)} coins ({len(lis)} of the list listed); combinations: "
          + ', '.join(f"{100 * a_:.1f}%/{100 * b_:.1f}%/{c_:g}x" for a_, b_, c_ in mm))

    # ── check 2: the code (stops off, no trim == Round 25's functions, on the new data) ──
    chk = True
    for nm_, iso, qb in (('X', None, False), ('XQ', None, True), ('I3T', Q.VARIANTS['I3T'], True), ('I5T', Q.VARIANTS['I5T'], True)):
        a5 = Q.sides5(allm, 1000.0, cv, allow=allow, iso=iso, qbook=qb, hl=hl, rules=rules)
        a6 = sides6(allm, 1000.0, cv, allow=allow, iso=iso, qbook=qb, hl=hl, rules=rules)
        l5 = Q.legs5(*allm, cv=cv, cap=1000.0, allow=allow, costB=COSTB, liqs=a5['liqs'] if iso else None,
                     skipped=a5['skipped'] if iso else None)
        l6 = legs6(*allm, cv=cv, cap=1000.0, allow=allow, costB=COSTB, liqs=a6['liqs'] if iso else None,
                   skipped=a6['skipped'] if iso else None)
        ok_ = (abs(a5['low_side'] - a6['low_side']) < 1e-12 and abs(a5['end'] - a6['end']) < 1e-12
               and abs(a5['transfers_yr'] - a6['transfers_yr']) < 1e-12 and len(a5['liqs']) == len(a6['liqs'])
               and a5['skip_days'] == a6['skip_days'] and abs(l5['net'] - l6['net']) < 1e-12 and abs(l5['tax1'] - l6['tax1']) < 1e-12)
        chk = chk and ok_
        print(f"CHECK 2 {nm_}: sides6/legs6 (stops off, no trim) == sides5/legs5: {'OK' if ok_ else 'MISMATCH'} "
              f"(low {a5['low_side']:.6f}/{a6['low_side']:.6f}, net {l5['net']:.6f}/{l6['net']:.6f}, liqs {len(a5['liqs'])}/{len(a6['liqs'])})")
    OUT['check2'] = bool(chk)
    if not chk:
        json.dump(OUT, open(os.path.join(HERE, 'r26_round26.json'), 'w'), indent=1, default=float)
        raise SystemExit(1)
    print()

    # ── the variants ──
    SPEC = {}
    for v, s_ in CAND.items():
        SPEC[v] = dict(iso=s_['iso'], k=s_['k'], stops=True)
    for v, s_ in INFO.items():
        SPEC[v] = dict(iso=s_['iso'], k=s_['k'], stops=s_.get('stops', True))
    Rx = T.run3(allm, cv, allow)
    Rx1 = T.run3(allm, cv, allow, cost_mult=1.0, with_sides=False)
    Rx.update(oos=sum(v for k_, v in Rx['months'].items() if '2026-10' <= k_ <= '2026-11'))
    Rr, R1, W = {}, {}, {}
    for v, sp in SPEC.items():
        Rr[v] = run6(allm, cv, allow, hl, rules, **sp)
        R1[v] = run6(allm, cv, allow, hl, rules, cost_mult=1.0, **sp)

    def wobble(v):
        sp = SPEC[v]
        top = [c for c, _ in sorted(Rr[v]['per_coin'].items(), key=lambda kv: -kv[1])[:5]]
        out = {}
        for c in top:
            x = run6(allm, cv, allow - {c}, hl, rules, **sp)
            out['without ' + c] = (x['worst'], x['low'], x['after1'])
        for fl in (75000, 150000):
            x = run6(allm, cv, lst(fl), hl, rules, **sp)
            out[f'floor ${fl // 1000}k'] = (x['worst'], x['low'], x['after1'])
        return out
    for v in CAND:
        W[v] = wobble(v)
    print(f"the 26 months done [{time.time() - t_start:.0f}s]")

    # ── the replay days ──
    days = [int(dt.datetime.strptime(d_, '%Y-%m-%d').replace(tzinfo=dt.timezone.utc).timestamp()) for d_ in R23['replay_days']]
    Dd, names, _fD, _fB, pD, pB = allm
    hD, lD, hB, lB = hl
    xq = sides6(allm, 1000.0, cv, allow=allow, qbook=True, hl=hl, rules=rules, log_held=True)
    o1 = int(dt.datetime(2026, 10, 1, tzinfo=dt.timezone.utc).timestamp())
    big = {}
    for i1, hh in xq['held_log'].items():
        if Dd[i1] < o1:
            continue
        for j, _s in hh:
            mv = 0.0
            for h_, l_, p_ in ((hD, lD, pD), (hB, lB, pB)):
                if not np.isnan(h_[i1, j]) and not np.isnan(p_[i1 - 1, j]) and p_[i1 - 1, j] > 0:
                    mv = max(mv, h_[i1, j] / p_[i1 - 1, j] - 1, 1 - l_[i1, j] / p_[i1 - 1, j])
            if mv >= 0.30:
                big[int(Dd[i1])] = max(big.get(int(Dd[i1]), 0.0), mv)
    paper = [int(dt.datetime(2026, m_, d_, tzinfo=dt.timezone.utc).timestamp()) for m_, d_ in ((10, 9), (10, 10), (10, 12), (10, 26), (10, 27), (11, 23))]
    new_days = sorted(set(big) | set(paper))
    days_all = days + [d_ for d_ in new_days if d_ not in days]
    print(f"replay days: Round 23's {len(days)} + Oct-Nov 2026: {len(big)} with a held coin >= 30% in the XQ book "
          f"({', '.join(dt.datetime.utcfromtimestamp(d_).strftime('%d %b') for d_ in sorted(big))}) + the paper's 6 "
          f"-> {len(days_all)} days")
    OUT['replay_days'] = [dt.datetime.utcfromtimestamp(d_).strftime('%Y-%m-%d') for d_ in days_all]

    RV = list(CAND) + ['XQS', 'XQ', 'I5T', 'I3T']
    BK = {}
    for v in RV:
        sp = SPEC[v]
        BK[v] = sides6(allm, 1000.0, cv, allow=allow, qbook=True, hl=hl, rules=rules, record=set(days_all),
                       rec_pairs=set(days_all), iso=sp['iso'], stops=sp['stops'], k=sp['k'])
    allbk = {}
    for v in BK:
        for d_, bk in BK[v]['books'].items():
            allbk.setdefault(d_, dict(legs=[]))['legs'] += bk['legs']
    n = Q.prefetch(allbk, prods, mcache)
    print(f"minute data: {n} series fetched [{time.time() - t_start:.0f}s]")
    mchk = True
    for v in ('XQ', 'I5T'):
        for d_ in days_all[:6]:
            bk = BK[v]['books'].get(d_)
            if not bk:
                continue
            a_ = Q.minute_day5(bk, d_, prods, mcache, SPEC[v]['iso'], True)
            b_ = minute_day6(bk, d_, prods, mcache, SPEC[v]['iso'], True, stops=False)
            mchk = mchk and abs(a_['low_d'] - b_['low_d']) < 1e-12 and abs(a_['low_b'] - b_['low_b']) < 1e-12 \
                and a_['wiped'] == b_['wiped'] and len(a_['liq']) == len(b_['liq'])
    print(f"minute check (stops off == minute_day5, XQ and I5T, six days): {'OK' if mchk else 'MISMATCH'}\n")
    OUT['minute_check'] = bool(mchk)
    if not mchk:
        json.dump(OUT, open(os.path.join(HERE, 'r26_round26.json'), 'w'), indent=1, default=float)
        raise SystemExit(1)
    REP, E = {}, {}
    for v in RV:
        sp = SPEC[v]
        out, e_tot = [], 0.0
        for d_ in days_all:
            if d_ not in BK[v]['books']:
                continue
            x = minute_day6(BK[v]['books'][d_], d_, prods, mcache, sp['iso'], True, stops=sp['stops'])
            x['date'] = d_
            out.append(x)
            for coin, rm in x['res'].items():
                dr = BK[v]['dayres'].get((d_, coin))
                if dr is None or not isinstance(rm, dict):
                    continue
                if rm.get('liq') or rm.get('stop') or dr['liq'] or dr.get('stop'):
                    e_tot += dr['res'] - rm['res']
        REP[v], E[v] = out, e_tot
    low_of = {v: min(min(x['low_dh'], x['low_bh']) for x in REP[v]) for v in REP}
    lowday = {v: min(REP[v], key=lambda x: min(x['low_dh'], x['low_bh']))['day'] for v in REP}
    wiped_of = {v: sum(1 for x in REP[v] if x['wiped']) for v in REP}
    nliq_rep = {v: sum(len(x['liq']) for x in REP[v]) for v in REP}
    nstp_rep = {v: sum(len(x['stops']) for x in REP[v]) for v in REP}
    crash_of = {v: next((min(x['low_dh'], x['low_bh']) for x in REP[v] if x['day'] == '2025-10-10'), float('nan')) for v in REP}
    oosrep = {v: min((min(x['low_dh'], x['low_bh']) for x in REP[v] if x['date'] >= o1), default=float('nan')) for v in REP}

    print("THE VARIANTS (10 x 10% + K6, costs x5; x1 = the expected case; constant quantity except X)")
    print(f"{'':9} | {'pre-tax':>8} {'t':>5} {'worst':>7} {'down':>5} {'poorer':>6} | {'after T1':>8} {'$/yr':>6} {'x1 T1':>6} "
          f"{'Oct+Nov':>8} | {'liq/yr':>6} {'stop/yr':>7} {'trim/yr':>7} {'skip':>5} {'bet max':>7} {'>1.5x':>6} | "
          f"{'replay low':>10} {'wiped':>5} {'liqs':>4} {'stops':>5} {'10Oct25':>7} {'E $':>7}")
    rows = [('X', Rx, Rx1)] + [(v, Rr[v], R1[v]) for v in SPEC]
    for v, r, r1 in rows:
        g_ = r.get('growth') or {}
        print(f"{v:9} | {100 * r['avg']:+7.2f}% {r['t']:5.2f} {100 * r['worst']:+6.2f}% {r['neg']:2d}/{len(r['mv'])} "
              f"{100 * r['low']:5.1f}% | {100 * r['after1']:+7.2f}% {(r['after1'] - Rx['after1']) * 12000:+6.0f} "
              f"{100 * r1['after1']:+5.2f}% {100 * r['oos']:+7.2f}% | "
              + (f"{r['liq_yr']:6.1f} {r['stops_yr']:7.1f} {r['trims_yr']:7.1f} {r['skipped_yr']:5.1f} "
                 f"{g_.get('max', 0):6.2f}x {100 * g_.get('gt15', 0):5.1f}% | " if v != 'X' else f"{'(constant dollar: Round 23 booking)':>52} | ")
              + (f"{100 * low_of[v]:9.1f}% {wiped_of[v]:5d} {nliq_rep[v]:4d} {nstp_rep[v]:5d} {100 * crash_of[v]:6.1f}% {E[v]:+7.1f}"
                 if v in REP else ''))
    print("   ($/yr = after tax against X; Oct+Nov = the two out-of-sample months, before tax; bet max = the largest bet "
          "against its target at a daily run, >1.5x = the share of pair-days above 1.5x; replay low = the poorer "
          "account's lowest minute as a share of the day's half)\n")
    for v in RV:
        print(f"   {v}: lowest replay day {lowday[v]}; Oct-Nov replays' lowest {100 * oosrep[v]:.1f}%; poorer account's "
              f"lowest daily point on {dt.datetime.utcfromtimestamp(Rr[v]['low_day']).strftime('%Y-%m-%d')}")
    print()

    def partA(r, wob):
        return {'average month >= +1.5%': r['avg'] >= 0.015, 'no month below -4%': r['worst'] >= -0.04,
                'poorer account >= 40%': r['low'] >= 0.40, 'HAC t >= 2': r['t'] >= 2.0,
                'both years positive': r['y1'] > 0 and r['y2'] > 0,
                'list wobble holds': all(w_ >= -0.04 and lo >= 0.40 for w_, lo, _ in wob.values())}
    verdict = {}
    for v in CAND:
        r = Rr[v]
        cost_yr = (r['after1'] - Rx['after1']) * 12000 - max(0.0, E[v]) / 2.0
        bars = partA(r, W[v])
        b1 = all(bars.values())
        b2 = cost_yr >= -30
        b3 = r['low'] >= 0.40
        b4 = wiped_of[v] == 0 and low_of[v] >= 0.25
        b5 = r['oos'] > 0
        status = 'PASS' if (b1 and b2 and b3 and b4 and b5) else ('USABLE AT A COST' if (b1 and b3 and b4 and b5) else 'FAIL')
        verdict[v] = dict(partA=bars, cost_yr=cost_yr, bar2=b2, bar3=b3, bar4=b4, bar5=b5, status=status)
        fails = [k_ for k_, ok_ in bars.items() if not ok_] + ([] if b2 else [f'cost {cost_yr:+.0f} $/yr after calibration (bar -30)']) \
            + ([] if b3 else [f"poorer account {100 * r['low']:.1f}% (bar 40%)"]) \
            + ([] if b4 else [f"replays: wiped {wiped_of[v]}, lowest {100 * low_of[v]:.1f}% of the half (bar 25%)"]) \
            + ([] if b5 else [f"Oct-Nov 2026 {100 * r['oos']:+.2f}% (bar > 0)"])
        print(f"{v}: {status}" + (f" -- {'; '.join(fails)}" if fails else '') + f"  (cost after calibration {cost_yr:+.0f} $/yr)")
        if W.get(v):
            print("     wobble: " + '; '.join(f"{k_} worst {100 * a_:+.2f}% low {100 * lo:.1f}%" for k_, (a_, lo, _af) in W[v].items()))
    pick = None
    for tier in ('PASS', 'USABLE AT A COST'):
        c_ = [v for v in CAND if verdict[v]['status'] == tier]
        if c_:
            best = max(c_, key=lambda v: Rr[v]['after1'])
            close_ = [v for v in c_ if (Rr[best]['after1'] - Rr[v]['after1']) * 12000 <= 5]
            pick = min(close_, key=lambda v: Rr[v]['liq_yr'] + Rr[v]['stops_yr'])
            break
    print(f"\nRESULT: {('the pick is ' + pick + ' (' + verdict[pick]['status'] + ')') if pick else 'every candidate FAILS'}")
    OUT['pick'] = pick
    OUT['X'] = dict(avg=Rx['avg'], t=Rx['t'], worst=Rx['worst'], neg=Rx['neg'], low=Rx['low'], after1=Rx['after1'],
                    after2=Rx['after2'], x1_after1=Rx1['after1'], x1_after2=Rx1['after2'], oos=Rx['oos'],
                    y1=Rx['y1'], y2=Rx['y2'], transfers_yr=Rx['transfers_yr'],
                    months={k_: v for k_, v in Rx['months'].items()}, x1_months={k_: v for k_, v in Rx1['months'].items()})
    OUT['R'] = {v: dict(avg=Rr[v]['avg'], t=Rr[v]['t'], worst=Rr[v]['worst'], neg=Rr[v]['neg'], low=Rr[v]['low'],
                        after1=Rr[v]['after1'], after2=Rr[v]['after2'], x1_after1=R1[v]['after1'],
                        x1_after2=R1[v]['after2'], oos=Rr[v]['oos'], oct26=Rr[v]['oct26'], x1_months=R1[v]['months'],
                        nov26=Rr[v]['nov26'], liq_yr=Rr[v]['liq_yr'], stops_yr=Rr[v]['stops_yr'], trims_yr=Rr[v]['trims_yr'],
                        skipped_yr=Rr[v]['skipped_yr'], topups=Rr[v]['topups'], low_free=Rr[v]['low_free'], y1=Rr[v]['y1'],
                        y2=Rr[v]['y2'], transfers_yr=Rr[v]['transfers_yr'], growth=Rr[v]['growth'],
                        months={k_: x for k_, x in Rr[v]['months'].items()},
                        replay_low=low_of.get(v), replay_wiped=wiped_of.get(v), replay_liqs=nliq_rep.get(v),
                        replay_stops=nstp_rep.get(v), crash_low=crash_of.get(v), E=E.get(v),
                        low_day=dt.datetime.utcfromtimestamp(Rr[v]['low_day']).strftime('%Y-%m-%d'),
                        wobble={k_: dict(worst=a_, low=lo, after1=af) for k_, (a_, lo, af) in (W.get(v) or {}).items()})
                for v in SPEC}
    OUT['stops'] = {v: [dict(day=dt.datetime.utcfromtimestamp(int(Dd[i1])).strftime('%Y-%m-%d'), coin=c,
                             on=('Delta short' if s_ > 0 else 'CoinDCX short'), fd=fd_, fb=fb_)
                        for i1, c, fd_, fb_, s_ in Rr[v]['stop_list']] for v in SPEC}
    OUT['liquidations'] = {v: [dict(day=dt.datetime.utcfromtimestamp(int(Dd[i1])).strftime('%Y-%m-%d'), coin=c,
                                    on=('CoinDCX long' if s_ > 0 else 'CoinDCX short'), twin=fd_, lost=fb_)
                               for i1, c, fd_, fb_, s_ in Rr[v]['liq_list']] for v in SPEC if SPEC[v]['iso']}
    OUT['replays'] = {v: [dict(day=x['day'], low_dh=x['low_dh'], low_bh=x['low_bh'], wiped=x['wiped'], liq=x['liq'],
                               stops=x['stops'], missing=x['missing']) for x in REP[v]] for v in REP}
    OUT['verdict'] = verdict
    json.dump(OUT, open(os.path.join(HERE, 'r26_round26.json'), 'w'), indent=1, default=float)
    print(f"\n[{time.time() - t_start:.0f}s]")


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3])
