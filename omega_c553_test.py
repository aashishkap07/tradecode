#!/usr/bin/env python3
"""C553: each month's % profit before and after tax, on the page.

The operator, 4 Dec 2026: "i would like the bot to show each months % profit before & after tax deduction".
1. C524CrossVenue.months(): the ledger's own daily record compounded by calendar month, with a one-off cost booked
   between runs (the 8 Oct 2026 change of the second exchange, $2.08) in its month, so the months chain to the equity
   exactly. Checked on the server's real ledger of 4 Dec 2026 (logs branch, 64 daily runs): October +3.22% before tax
   / +2.22% after, November +3.07% / +2.11%, December so far +0.41% / +0.28%, since the start +6.83% / +4.70%.
2. Tax: 31.2% (C528_TAX_RATE) of each Indian tax year's net (April-March). A profit month keeps 68.8% of its profit; a
   losing month in a year in profit lowers the year's tax; a year in loss pays none and carries the loss forward.
3. A rebase (a change of scale) leaves every month's % unchanged; a venue move records the share of equity it cost.
4. The page: a "Month by month, before and after tax" section with the table and the tax line; nothing overflows at
   412 px; no JavaScript error.
"""
import os, io, sys, json, time, glob, datetime as _dt, shutil, types, socket, logging, tempfile, contextlib, importlib.util
REPO = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.join(REPO, 'research', 'c527_snapshot')
BASE = tempfile.mkdtemp(prefix='c553_test_')
os.environ['OMEGA_BASE_PATH'] = BASE
TOKEN = 'c553-test-token-0123456789abcdef'
os.environ['OMEGA_CTRL_TOKEN'] = TOKEN
fails = []


def ok(n, c, d=''):
    print(f"  {'PASS' if c else 'FAIL'}  {n}" + (f"   {d}" if d else ''))
    if not c:
        fails.append(n)


spec = importlib.util.spec_from_file_location('om553', os.path.join(REPO, 'omega_v60_reconstructed.py'))
om = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    spec.loader.exec_module(om)
lg = logging.getLogger('OmegaV60'); lg.handlers = [logging.NullHandler()]; lg.propagate = False
print("=" * 66); print("C553: EACH MONTH BEFORE AND AFTER TAX"); print("=" * 66)
SRC = open(os.path.join(REPO, 'omega_v60_reconstructed.py')).read()
ok("version C553 or later", int(om._OMEGA_VERSION[1:]) >= 553)
cfg = om.Config(); cfg.PAPER_MODE = True; cfg.VENUE = 'binance'; om._c467_cfg_ref[0] = cfg
for _k, _v in om._C516_VENUE_DEFAULTS['binance'].items():
    setattr(cfg, _k, _v)
cfg.C524_XVENUE_EQUITY = 1000.0
ok("the tax rate is the plan's own setting (C528_TAX_RATE, 31.2%)", abs(cfg.C528_TAX_RATE - 0.312) < 1e-12)
DAY = 86400000
xb = types.SimpleNamespace(cfg=cfg, portfolio=om.Portfolio(cfg), _c462_state_settled=True, _c408_asset_class=lambda s: 'crypto',
                           exchange=types.SimpleNamespace(markets={}), _c482_risk_guard=lambda: {'pct': 20.0})

# the server's ledger, pushed 4 Dec 2026 20:17 IST (logs/c524_xvenue.json): runs 2 Oct .. 4 Dec, the 8 Oct move
D0 = 1790899200000
VALS = [
        -0.001481678681, 0.000174739311, 0.001184250699, -0.004664714043, 0.001097879913, 0.002110774615,
        0.001948529963, 0.001268652992, 0.001714135447, 0.001802091924, 0.001925622204, 0.00159123249,
        0.001300976991, 0.001615475117, 0.001408468314, 0.001000935633, 0.000938242795, 0.001436506046,
        0.00092160205, 0.001727008213, 0.000831457607, 0.001655032309, 0.001532739768, 0.002044329557,
        0.001901410174, 0.001045712689, 0.001181814478, 0.00220199377, 0.000583456375, 0.001816668703,
        0.000955483893, 0.000467021598, 0.001358687247, 0.00104477377, 0.00085356413, 0.001066627389, 0.000696135401,
        0.000908741728, 0.000793260851, 0.001009229484, 1.6563283e-05, 0.001291938656, 0.001110771878,
        0.001079526916, 0.000810011437, 0.000570602591, 0.001760500689, 0.001086039246, 0.000486528486,
        0.000766937524, 0.001116867228, 0.000794732493, 0.000919918704, 0.001039137746, 0.001668458957,
        0.00165541677, 0.001668498665, 0.00107945892, 0.001217201213, 0.000947724696, 0.000406467425, 0.001383186738,
        0.000722217512, 0.001615330737]
EQ = 1068.2712397036587
MOVES = [{'at': '2026-10-08 13:44', 'frm': 'Pi42', 'to': 'CoinDCX', 'pairs': 10, 'cost': 2.0761}]


def ledger(daily, eq, start=1000.0, moves=()):
    x = om.C524CrossVenue(xb); x.reset(save=False)
    x.start_equity, x.eq = float(start), float(eq)
    x.daily = {int(k): float(v) for k, v in daily.items()}
    x.venue_moves = [dict(m) for m in moves]
    return x


def row(M, m):
    return next((r for r in M['rows'] if r['m'] == m), None)


print("\n1. THE SERVER'S REAL LEDGER (4 Dec 2026)")
ok("the fixture: 64 runs, one a day from 2 Oct 2026", len(VALS) == 64 and
   _dt.datetime.utcfromtimestamp(D0 / 1000).strftime('%Y-%m-%d') == '2026-10-02')
real = ledger({D0 + i * DAY: v for i, v in enumerate(VALS)}, EQ, moves=MOVES)
M = real.months()
o, n, d = row(M, '2026-10'), row(M, '2026-11'), row(M, '2026-12')
ok("three months, 30 + 30 + 4 runs", [r['m'] for r in M['rows']] == ['2026-10', '2026-11', '2026-12']
   and (o['runs'], n['runs'], d['runs']) == (30, 30, 4), str([(r['m'], r['runs']) for r in M['rows']]))
ok("October +3.22% before tax: its runs (+3.43%, what the reviews quoted) and the 8 Oct exchange switch ($2.08)",
   o['pre'] == 3.22 and o['pnl'] == 32.2, str(o))
ok("November +3.07%, December so far +0.41% (the 1 Dec review's figures)", n['pre'] == 3.07 and d['pre'] == 0.41,
   f"{n['pre']} {d['pre']}")
ok("after 31.2% tax: October +2.22%, November +2.11%, December +0.28%", (o['post'], n['post'], d['post']) == (2.22, 2.11, 0.28),
   str((o['post'], n['post'], d['post'])))
ok("each month's tax is 31.2% of its profit while the year is in profit ($10.05, $9.88, $1.37)",
   (o['tax'], n['tax'], d['tax']) == (10.05, 9.88, 1.37), str((o['tax'], n['tax'], d['tax'])))
ok("each month starts where the last ended: $1,000.00, $1,032.20, $1,063.87 (the reviews' month-end equity)",
   (o['eq0'], n['eq0'], d['eq0']) == (1000.0, 1032.2, 1063.87), str((o['eq0'], n['eq0'], d['eq0'])))
ok("since the start +6.83% before tax, +4.70% after; the months add up to the ledger's $1,068.27 to the cent",
   M['pre'] == 6.83 and M['post'] == 4.7 and M['ties'] is True and abs(M['gap']) < 0.001 and M['eq'] == 1068.27,
   str({k: M[k] for k in ('pre', 'post', 'eq', 'gap', 'ties')}))
ok("all three in tax year 2026-27, nothing carried", {r['fy'] for r in M['rows']} == {'2026-27'} and M['carried'] == 0.0)
ok("the one-off cost is listed with its month and share (Oct 2026, 0.2075% of equity)",
   M['one_offs'] == [dict(m='2026-10', what='exchange change', pct=0.2075)], str(M['one_offs']))
noMove = ledger({D0 + i * DAY: v for i, v in enumerate(VALS)}, EQ).months()
ok("without the switch's cost October would read +3.43% and the months would miss the ledger by $2.22 (its $2.08, grown since)",
   row(noMove, '2026-10')['pre'] == 3.43 and noMove['ties'] is False and abs(noMove['gap'] + 2.2217) < 0.001,
   str((row(noMove, '2026-10')['pre'], noMove['gap'])))

print("\n2. TAX ON EACH TAX YEAR'S NET PROFIT")
day = lambda y, m, dd: int(_dt.datetime(y, m, dd, tzinfo=_dt.timezone.utc).timestamp() * 1000)
# April +10%, May -5% (the year still in profit), June -10% (the year falls into a loss), July +4%
dl = {day(2026, 4, 2): 0.10, day(2026, 5, 2): -0.05, day(2026, 6, 2): -0.10, day(2026, 7, 2): 0.04}
M2 = ledger(dl, 1000 * 1.10 * 0.95 * 0.90 * 1.04).months()
a, b, c, e_ = (row(M2, k) for k in ('2026-04', '2026-05', '2026-06', '2026-07'))
ok("a profit month keeps 68.8%: April +10% -> +6.88% ($31.20 of tax)", a['pre'] == 10.0 and a['post'] == 6.88 and a['tax'] == 31.2, str(a))
ok("a losing month while the year is in profit lowers the tax: May -5% -> -3.44% (tax -$17.16)",
   b['pre'] == -5.0 and b['post'] == -3.44 and b['tax'] == -17.16, str(b))
ok("the year falls into a loss: June's -10% gets back only the year's remaining tax ($14.04), so -8.66% after",
   c['pre'] == -10.0 and c['tax'] == -14.04 and c['post'] == -8.66, str(c))
ok("July +4% first fills the year's hole (no tax until the year is back in profit)",
   e_['pre'] == 4.0 and e_['tax'] == 0.0 and e_['post'] == 4.0, str(e_))
ok("the year's tax is 31.2% of its net profit, never below zero (here the year is still $21.88 down: $0)",
   abs(M2['tax']) < 0.005 and M2['ties'] is True and abs(M2['pnl'] + 21.88) < 0.01, str((M2['tax'], M2['pnl'])))
# a loss carried into the next tax year
dl3 = {day(2027, 2, 2): -0.05, day(2027, 3, 2): 0.01, day(2027, 4, 2): 0.06}
M3 = ledger(dl3, 1000 * 0.95 * 1.01 * 1.06).months()
f, g, h = (row(M3, k) for k in ('2027-02', '2027-03', '2027-04'))
ok("a tax year that ends in a loss carries it: 2026-27 ends at -$40.50; April 2027 is taxed only on its profit above that",
   f['fy'] == '2026-27' and h['fy'] == '2027-28' and f['tax'] == 0.0 and g['tax'] == 0.0
   and abs(h['tax'] - 0.312 * (h['pnl'] - 40.5)) < 0.011, str((f, g, h)))
ok("the loss still carried is shown (none left here)", M3['carried'] == 0.0)
M4 = ledger({day(2027, 2, 2): -0.05}, 950.0).months()
ok("a year in loss: no tax, the loss shown as carried forward (-$50)", M4['tax'] == 0.0 and M4['carried'] == -50.0, str(M4))

print("\n3. A REBASE, A MONTH IN PROGRESS, A VENUE MOVE")
rb = ledger({D0 + i * DAY: v for i, v in enumerate(VALS)}, EQ, moves=MOVES)
with contextlib.redirect_stdout(io.StringIO()):
    rb.rebase(1500.0)
Mr = rb.months()
ok("a rebase to $1,500 changes the scale only: every month's % is the same (the switch's cost is scaled too), the dollars x1.5, still tied",
   [(r['pre'], r['post']) for r in Mr['rows']] == [(r['pre'], r['post']) for r in M['rows']] and Mr['ties'] is True
   and abs(row(Mr, '2026-10')['pnl'] - 48.3) < 0.01, str([(r['pre'], r['post'], r['pnl']) for r in Mr['rows']]))
now = int(time.time() * 1000) // DAY * DAY
cur = ledger({now - 40 * DAY: 0.01, now: 0.002}, 1000 * 1.01 * 1.002).months()
ok("the current month is marked as in progress, with its number of runs", cur['rows'][-1]['part'] is True
   and cur['rows'][-1]['runs'] >= 1 and all(not r['part'] for r in cur['rows'][:-1]))
ok("no runs yet: no rows (the page says it appears after the first daily run)", ledger({}, 1000.0).months()['rows'] == [])
mvx = om.C524CrossVenue(xb); mvx.reset(save=False); mvx.start_equity = mvx.eq = 1000.0
mvx.pairs = {'AAA': dict(side=1, d_sym='AAAUSD', cv=1.0, d_qty=-100.0, b_qty=100.0, d_px=1.0, b_px=1.0, notional=100.0,
                         s_entry=0.3, s_now=0.3, opened=0, fund_from=0, pnl=0.0, funding=0.0, jx=dict(fee_b=0.0))}
cfg.C532_XV_VENUE = 'coindcx'
mvx.move_venue('pi42')
vm = mvx.venue_moves[-1]
ok("a venue move records the share of equity it cost (cost / equity before it)",
   'frac' in vm and vm['cost'] > 0 and abs(vm['frac'] - vm['cost'] / 1000.0) < 1e-7, str(vm))
ok("the status carries the months, and a failure cannot break the page (_months_safe)",
   'months=self._months_safe(),' in SRC and 'return dict(rows=[], error=f"{type(e).__name__}: {e}")' in SRC)

print("\n4. THE PAGE")
for f_ in glob.glob(os.path.join(SNAP, 'c*.json')):
    shutil.copy(f_, BASE)
cfg.C532_XV_VENUE = 'pi42'; cfg.C531_XV_REBALANCE = True
om._c532_pi42_coins = lambda: None
L = lambda f: json.load(open(os.path.join(SNAP, f + '.json')))
PX = L('prices'); bk0 = L('c488_book')
pf = om.Portfolio(cfg)
cash = bk0['born']['eq'] + sum(c_['pnl'] for c_ in bk0['closed']) + sum(p['funding'] - p['fees'] + p['realized'] for p in bk0['book'].values())
pf.equity = pf.available_balance = cash
bot = types.SimpleNamespace(cfg=cfg, portfolio=pf, _c462_state_settled=True, _c408_asset_class=lambda s: 'crypto',
                            exchange=types.SimpleNamespace(markets={}, get_current_price=lambda s: None),
                            _c482_risk_guard=lambda: {'pct': 20.0, 'month_eq0': 500.0, 'month_budget': 100.0, 'month_used': 0.0,
                                                      'day_cap': 25.0, 'day_used': 0.0, 'halt': ''},
                            _c504_data_health=lambda now=None: {'ok': True, 'bits': [], 'late': [], 'keys': []})
e = om.C488Engine(bot); bot.c488 = e; pf._c488 = e; e.load()
pf.get_live_equity = lambda ex: pf.equity + e.unrealized()
pf.session_start_equity = 500.0; pf.positions = om.PositionsManager()
for a_, k_ in (('c501v', 'C501Savings'), ('c501s', 'C501Spot'), ('c490', 'C490Carry'), ('c521d', 'C521Delta'), ('c521b', 'C521Bfusd'),
               ('c524x', 'C524CrossVenue'), ('c530p', 'C530Pendle'), ('c489', 'C489Shadow'), ('c501k', 'C501Allostatic'),
               ('c510t', 'C510Tournament')):
    setattr(bot, a_, getattr(om, k_)(bot))
bot.c538 = []
xv, de = bot.c524x, bot.c521d
NOWs = time.time()
e.marks = {om.C488Engine._ccxt(s): dict(bid=b_, ask=a2, last=(b_ + a2) / 2, fr=0.0, vol=1e9) for s, (b_, a2) in PX['perp'].items()}
e._marks_at = NOWs
bot.c501s.bk = {s: (b_, a2) for s, (b_, a2) in PX['spot'].items()}; bot.c501s._book_at = NOWs
de.marks = {s: dict(mark=m_, bid=b_ or m_, ask=a2 or m_, fr=0.0) for s, (m_, b_, a2) in PX['delta'].items()}
de._marks_at = NOWs
e.refresh_marks = lambda force=False: True
de.refresh_marks = lambda force=False: True
bot.c501s.book = lambda force=False: bot.c501s.bk
fbot = types.SimpleNamespace(cfg=cfg, portfolio=pf, c488=e, c501s=bot.c501s, c501v=bot.c501v, c501k=bot.c501k,
                             c489=bot.c489, c490=bot.c490, c510t=bot.c510t, c521b=bot.c521b, c521d=de, c524x=xv,
                             c530p=bot.c530p, c538=bot.c538,
                             mode_mgr=types.SimpleNamespace(mode=types.SimpleNamespace(value='normal')), exchange=bot.exchange,
                             _c467_day_barrier=lambda: {'pnl': 0.0, 'limit': 9.0, 'used': 0.0, 'frac': 0.0},
                             _c482_risk_guard=bot._c482_risk_guard, _c504_data_health=bot._c504_data_health)


def free_port():
    s_ = socket.socket(); s_.bind(('127.0.0.1', 0)); p_ = s_.getsockname()[1]; s_.close(); return p_


def page():
    port = free_port(); om.RemoteControl(fbot, port=port).start(); time.sleep(0.6)
    from playwright.sync_api import sync_playwright
    exe = (glob.glob('/opt/pw-browsers/chromium-*/chrome-linux/chrome') or [None])[0]
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=exe) if exe else pw.chromium.launch()
        pg = br.new_page(viewport={'width': 412, 'height': 900}); errs = []
        pg.on('pageerror', lambda e_: errs.append(str(e_)))
        pg.goto(f'http://127.0.0.1:{port}/?t={TOKEN}'); pg.wait_for_timeout(3000)
        G = dict(m=pg.inner_text('#s-months'), rows=pg.evaluate("document.querySelectorAll('#s-months table.pairs tr').length"),
                 title=pg.evaluate("document.getElementById('s-months').closest('section').querySelector('h2').textContent"),
                 order=pg.evaluate("Array.from(document.querySelectorAll('#simple section h2')).map(function(h){return h.textContent})"),
                 W=pg.evaluate('document.documentElement.scrollWidth'))
        br.close()
    return G, errs


try:
    allerr = []
    with xv._lock:
        xv.start_equity, xv.eq = 1000.0, EQ
        xv.daily = {D0 + i * DAY: v for i, v in enumerate(VALS)}
        xv.venue_moves = [dict(m) for m in MOVES]
    G, er = page(); allerr += er
    T = G['m']
    ok("a section 'Month by month, before and after tax', right under 'Your money (your plan)'",
       G['title'] == 'Month by month, before and after tax'
       and G['order'][:2] == ['Your money (your plan)', 'Month by month, before and after tax'], str(G['order']))
    ok("the table: a header, three months and the total", G['rows'] == 5, str(G['rows']))
    ok("  Oct 2026 +3.22% / +2.22% / +$32.20", 'Oct 2026' in T and '+3.22%' in T and '+2.22%' in T and '+$32.20' in T, T[:300])
    ok("  Nov 2026 +3.07% / +2.11% / +$31.67", 'Nov 2026' in T and '+3.07%' in T and '+2.11%' in T and '+$31.67' in T)
    ok("  Dec 2026 +0.41% / +0.28% / +$4.40", 'Dec 2026' in T and '+0.41%' in T and '+0.28%' in T and '+$4.40' in T)
    ok("  since you started +6.83% / +4.70% / +$68.27", 'since you started' in T and '+6.83%' in T and '+4.70%' in T and '+$68.27' in T)
    ok("the tax line in words: 31.2%, each tax year's net, a losing month lowers it, tax so far $21.30",
       'minus 31.2% (your slab + cess) of each tax year’s net profit (April to March)' in T
       and 'a losing month lowers the year’s tax' in T and 'Tax so far $21.30' in T, T[-480:])
    ok("it says the months add up exactly to the plan ($1,068.27)", 'The months add up exactly to your plan’s $1,068.27' in T)
    ok("it names the one-off cost it counted: changing exchange in Oct 2026", 'the one-off cost of changing exchange (Oct 2026)' in T)
    ok("no codes or jargon (C5xx, UTC, rebase, ledger)", not any(w in T for w in ('C55', 'C52', 'UTC', 'rebase', 'ledger')))
    ok("412 px wide (a phone): nothing overflows", G['W'] <= 412, str(G['W']))
    with xv._lock:
        xv.venue_moves = []
    G2, er = page(); allerr += er
    ok("if the months ever miss the ledger, the page says so plainly", 'The months differ from the plan’s ledger by' in G2['m'],
       G2['m'][-200:])
    ok("  and with no exchange change there is no mention of one", 'changing exchange' not in G2['m'])
    with xv._lock:
        xv.daily = {}
    G3, er = page(); allerr += er
    ok("before the first daily run: 'appears after the first daily run'", 'appears after the first daily run' in G3['m'], G3['m'])
    ok("no JavaScript errors", not allerr, '; '.join(allerr)[:300])
except Exception as ex:
    import traceback; traceback.print_exc()
    ok("page check ran", False, f"{type(ex).__name__}: {ex}")

print("\n" + "=" * 66)
print(f"C553 TEST: {'ALL PASS' if not fails else f'{len(fails)} FAIL'}")
shutil.rmtree(BASE, ignore_errors=True)
sys.exit(1 if fails else 0)
