#!/usr/bin/env python3
"""Where the plan's profit comes from, day by day (26 Dec 2026; reports/2026-12-26_december_profit.md).

    git fetch origin logs && python3 research/december_ledger.py [FROM_DATE]

Rebuilds every daily state of the paper ledger from the logs branch's own history (the last commit of each run date),
checks each day's identity (equity change = rent + price - fees - transfers) and prints: the split by month and by ten
days, the money at work, the rent rate on it, each trade's promise against what it earned, and the share of slots held by
dead gaps (pairs that earned under 5% a year that day). Reads only; the monthly review can run it every month.
"""
import json, os, subprocess, sys, statistics as st, datetime as dt

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE = 'logs/c524_xvenue.json'
START = '2026-10-08'                                                # the plan on CoinDCX (C542)


def git(*a):
    return subprocess.run(['git', '-C', REPO, *a], capture_output=True, check=True).stdout


def history():
    seen = {}
    for h in git('log', 'origin/logs', '--format=%H', '--', FILE).decode().split():        # newest first
        try:
            d = json.loads(git('show', f'{h}:{FILE}'))
        except (ValueError, subprocess.CalledProcessError):
            continue
        if d.get('last_run') and d['last_run'] not in seen:
            seen[d['last_run']] = d
    return seen


def size(p):
    return (abs(p['d_qty']) * p['cv'] * p['d_px'] + abs(p['b_qty']) * p['b_px']) / 2


def rent(p, coin, later):
    q = later['pairs'].get(coin)
    if q and q['opened'] == p['opened']:
        return q['funding'] - p['funding'], False
    x = [z for z in (later.get('closed') or []) if z.get('coin') == coin]
    return (x[-1]['funding'] - p['funding']) if x else 0.0, True


def main(frm):
    M = history()
    ks = [k for k in sorted(M) if k >= START]
    rows, trades, bad = [], {}, 0
    for a, b in zip(ks, ks[1:]):
        A, B = M[a], M[b]
        v = {k: float(B.get(k) or 0) - float(A.get(k) or 0) for k in ('funding', 'price_pnl', 'fees', 'transfer_fees', 'eq')}
        bad += abs(v['eq'] - (v['funding'] + v['price_pnl'] - v['fees'] - v['transfer_fees'])) > 1e-6
        dead = 0
        for c, p in A['pairs'].items():
            r, gone = rent(p, c, B)
            t = trades.setdefault((c, p['opened']), dict(coin=c, s=abs(p['s_entry']), r=[], z=[], end=None))
            t['r'].append(r); t['z'].append(size(p)); dead += 365 * r / size(p) < 0.05
            if gone:
                t['end'] = b
        rows.append(dict(d=b, held=sum(size(p) for p in A['pairs'].values()), eq=A['eq'], n=len(A['pairs']), dead=dead,
                         swaps=sum(1 for c in A['pairs'] if c not in B['pairs']), **{'v_' + k: x for k, x in v.items()}))
    print(f"{len(rows)} days {rows[0]['d']} .. {rows[-1]['d']}; days whose identity fails: {bad}\n")
    print(f"{'period':22} {'days':>4} {'profit':>8} {'a day':>7} {'rent':>8} {'a day':>7} {'price':>7} {'fees':>6} {'moves':>6} "
          f"{'at work':>8} {'of eq.':>6} {'rent rate':>9} {'swaps':>5} {'dead slots':>10}")

    def line(name, r):
        if not r:
            return
        n = len(r); S = lambda k: sum(x['v_' + k] for x in r); h = sum(x['held'] for x in r) / n
        print(f"{name:22} {n:4d} {S('eq'):+8.2f} {S('eq') / n:+7.3f} {S('funding'):+8.2f} {S('funding') / n:+7.3f} "
              f"{S('price_pnl'):+7.2f} {-S('fees'):+6.2f} {-S('transfer_fees'):+6.2f} {h:8.0f} "
              f"{100 * h / (sum(x['eq'] for x in r) / n):5.0f}% {36500 * S('funding') / n / h:8.0f}% {sum(x['swaps'] for x in r):5d} "
              f"{100 * sum(x['dead'] for x in r) / sum(x['n'] for x in r):9.0f}%")
    for m in sorted({x['d'][:7] for x in rows}):
        line(m, [x for x in rows if x['d'][:7] == m])
        for lo, hi in ((1, 10), (11, 20), (21, 31)):
            line(f"   {m[5:]}-{lo:02d}..{hi:02d}", [x for x in rows if x['d'][:7] == m and lo <= int(x['d'][8:]) <= hi])
    print(f"\nTRADES opened since {frm}: the rate promised at entry (7-day gap), earned in the first 7 days, over its life; rent $")
    for (c, o), t in sorted(trades.items(), key=lambda kv: kv[0][1]):
        day = dt.datetime.fromtimestamp(o / 1000, dt.timezone.utc).strftime('%Y-%m-%d')
        if day >= frm:
            f = lambda n: 36500 * sum(t['r'][:n]) / sum(t['z'][:n])
            print(f"   {day} {c:11} {len(t['r']):3d} d {('closed ' + t['end']) if t['end'] else 'open':17} promised {100 * t['s']:4.0f}% "
                  f"-> {f(7):+5.0f}% / {f(None):+5.0f}%   ${sum(t['r']):+.2f}")
    print("\nTHE LAST 14 DAYS")
    for x in rows[-14:]:
        print(f"   {x['d']} profit {x['v_eq']:+.2f} = rent {x['v_funding']:+.2f} price {x['v_price_pnl']:+.2f} fees {-x['v_fees']:+.2f} | "
              f"at work ${x['held']:.0f} | swaps {x['swaps']} | dead slots {x['dead']} of {x['n']}")


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '2026-11-01')
