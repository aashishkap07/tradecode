#!/usr/bin/env python3
"""C554 (B3): Round 26's I5T-k1.5 in the order path (C550) and in the paper ledger (C524), and the dry run checked
against the paper every day -- the 15 tests pre-registered in reports/2026-12-15_b3_preregistration.md (pushed before
the code, commit 4988a41c). Every exchange is mocked: the dry run uses the bot's in-memory exchanges (_C550Sim), the
"live" tests route _C550_HTTP to two more of them, and the paper's prices and candles are fakes. No real request is
ever made: the real network functions are replaced by ones that raise.
"""
import os, io, sys, json, math, time, copy, types, logging, tempfile, contextlib, importlib.util
REPO = os.path.dirname(os.path.abspath(__file__))
BASE = tempfile.mkdtemp(prefix='c554_test_')
os.environ['OMEGA_BASE_PATH'] = BASE
os.environ['OMEGA_CTRL_TOKEN'] = 'c554-test-token-0123456789abcdef'
fails = []


def ok(n, c, d=''):
    print(f"  {'PASS' if c else 'FAIL'}  {n}" + (f"   {d}" if d else ''))
    if not c:
        fails.append(n)


spec = importlib.util.spec_from_file_location('om554', os.path.join(REPO, 'omega_v60_reconstructed.py'))
om = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    spec.loader.exec_module(om)
LOG = []
class _H(logging.Handler):
    def emit(self, r): LOG.append((r.levelno, r.getMessage()))
lg = logging.getLogger('OmegaV60'); lg.handlers = [_H()]; lg.propagate = False; lg.setLevel(logging.INFO)
print("=" * 70); print("C554 (B3): I5T-k1.5 IN THE ORDER PATH AND THE PAPER; DRY AGAINST PAPER"); print("=" * 70)
ok("version C554 or later", int(om._OMEGA_VERSION[1:]) >= 554)
SRC = open(os.path.join(REPO, 'omega_v60_reconstructed.py')).read()

# ── no real network, anywhere ────────────────────────────────────────────────
TOUCHED = []
def _no_net(*a, **k):
    TOUCHED.append((a, k))
    raise AssertionError('a real network call was attempted')
om._C550_HTTP = _no_net
om.requests.get = om.requests.post = om.requests.request = om.requests.delete = _no_net

# ── the market the order path's mocks see ────────────────────────────────────
MK = {'AAA': (2.0, 2.0), 'BBB': (0.5, 0.5), 'CCC': (10.0, 10.0), 'DDD': (1.0, 1.0), 'FFF': (4.0, 4.0),
      'GGG': (0.5, 0.5)}                                                    # coin -> (Delta mark, Binance mark)
RB = [102.0]
SHUT = set()
INS = {c: dict(quantity_increment=1.0, min_notional=6.0, taker_fee=0.059, maker_fee=0.0236, exit_only=False,
               status='active', max_leverage_long=10, max_leverage_short=10,
               dynamic_safety_margin_details={'5000': 2.5, '1000': 1.5}, liquidation_fee=1.5) for c in MK}
INS['CCC']['quantity_increment'] = 0.1
INS['FFF'].update(max_leverage_long=4, max_leverage_short=6)               # a 4x coin (the smaller of the two)


class _R:
    def __init__(s, js): s.status_code, s._js = 200, js
    def json(s): return s._js


def public(url, params=None, timeout=None):
    if url.endswith('/v2/settings'):
        return _R({'result': {'fiat_to_usd': {'asset_to_fiat_value': 85}}})
    if url.endswith('/futures/data/conversions'):
        return _R([{'symbol': 'USDTINR', 'margin_currency_short_name': 'INR', 'conversion_price': RB[0]}])
    if url == om._C549_DCX_ONE:
        c = params['pair'][2:-5]
        i = dict(INS[c]); i['exit_only'] = i['exit_only'] or c in SHUT
        return _R({'instrument': i})
    raise AssertionError('unexpected public read ' + url)


om._C550_PUBLIC = public
om._c549_dcx_exit_only = lambda c, now=None: c in SHUT
om._c549_dcx_instr = lambda c, now=None: dict(exit_only=c in SHUT, maxlev=5.0, mmr=0.015, liq_fee=0.015)
om._c540_keys = lambda: ({'delta_india': ('dkey', 'dsecret'), 'coindcx': ('bkey', 'bsecret')}, False)

cfg = om.Config(); cfg.PAPER_MODE = True; cfg.VENUE = 'binance'; om._c467_cfg_ref[0] = cfg


def snap_ok(now=None):
    now = now or time.time()
    return {'delta_india': dict(ok=True, at=now, wallets=[], positions=[], equity=0.0),
            'coindcx': dict(ok=True, at=now, wallets=[], positions=[])}


class FakeE:
    def mark(self, s):
        return MK.get(str(s).split('/')[0], (0, 0))[1]


PAIRS = {}
MARG = [500.0, 500.0]
xv = types.SimpleNamespace(pairs=PAIRS, last_run='', closed=[], prods={c: dict(sym=c + 'USD') for c in MK}, info={},
                           margins=lambda: {'d': dict(eq=MARG[0], start=500.0), 'b': dict(eq=MARG[1], start=500.0)})
bot = types.SimpleNamespace(cfg=cfg, c524x=xv, c488=FakeE(), _c462_state_settled=True,
                            c521d=types.SimpleNamespace(marks={}), c540=types.SimpleNamespace(snap=snap_ok()))


def sync_marks():
    bot.c521d.marks = {c + 'USD': dict(mark=v[0]) for c, v in MK.items()}


sync_marks()


def pair(side, k, coin):
    return dict(side=side, d_sym=coin + 'USD', cv=1.0, d_qty=float(-side * k), b_qty=side * k * MK[coin][0], d_px=MK[coin][0],
                b_px=MK[coin][1], notional=k * MK[coin][0], opened=0, fund_from=0, pnl=0.0, funding=0.0, s_now=0.3)


def fresh(name):
    d = os.path.join(BASE, name); os.makedirs(d, exist_ok=True)
    om.BASE_PATH = d
    return d


def say_text():
    return ' | '.join(m for _, m in LOG)


EX, SEQ = {}, []


def router(method, url, headers=None, data=None, timeout=None):
    v = 'delta' if 'delta.exchange' in url else 'coindcx'
    path = '/' + url.split('://', 1)[1].split('/', 1)[1].split('?', 1)[0]
    SEQ.append((v, method, path, json.loads(data) if data else None, dict(headers or {})))
    return EX[v].request(method, url, headers=headers, data=data)


def live_world(name, capital=1000):
    fresh(name)
    EX['delta'] = om._C550Sim('delta', lambda c: MK[c][0])
    EX['coindcx'] = om._C550Sim('coindcx', lambda c: MK[c][1])
    EX['coindcx'].maxlev.update({c: float(min(INS[c]['max_leverage_long'], INS[c]['max_leverage_short'])) for c in MK})
    EX['coindcx'].balance = 100000.0
    SEQ.clear(); LOG.clear()
    om._C550_HTTP = router
    cfg.C550_LIVE_OK = True
    cfg.C550_MARGIN_CONFIRMED = ('delta', 'coindcx')
    bot.c540.snap = snap_ok()
    if capital:
        json.dump({'usd': capital}, open(os.path.join(om.BASE_PATH, 'c550_capital.json'), 'w'))
    bot.c540.snap['delta_india'].update(equity=500.0, wallets=[dict(asset='USD', balance=500.0)])
    bot.c540.snap['coindcx']['wallets'] = [dict(asset='INR', balance=42500.0)]
    SHUT.clear(); RB[0] = 102.0
    q = om.C550OrderPath(bot)
    q._booted = True
    return q


def dry_world(name):
    fresh(name)
    om._C550_HTTP = _no_net
    cfg.C550_LIVE_OK = False
    cfg.C550_MARGIN_CONFIRMED = ()
    bot.c540.snap = snap_ok()
    LOG.clear(); SHUT.clear(); RB[0] = 102.0
    return om.C550OrderPath(bot)


def creates(v='coindcx'):
    return [s for s in SEQ if s[0] == v and ((v == 'coindcx' and s[2].endswith('/orders/create')) or
                                            (v == 'delta' and s[1] == 'POST' and s[2] == '/v2/orders'))]


def calls(tail):
    return [s for s in SEQ if s[2].endswith(tail)]


D = '2026-12-16'

# ═══ T1 ═════════════════════════════════════════════════════════════════════
print("\nT1. THE LEVERAGE FIRST, THEN AN ISOLATED ORDER AT THAT LEVERAGE")
q = live_world('t1')
leg = q.open_pair('AAA', 1, 50, 1.0, D)
ul, cr = calls('/positions/update_leverage'), creates()
o1 = cr[0][3]['order'] if cr else {}
ok("T1: update_leverage BEFORE the order: B-AAA_USDT, leverage '5' (a string), margin currency INR",
   bool(ul) and bool(cr) and SEQ.index(ul[0]) < SEQ.index(cr[0]) and ul[0][3]['pair'] == 'B-AAA_USDT'
   and ul[0][3]['leverage'] == '5' and ul[0][3]['margin_currency_short_name'] == 'INR', str(ul[:1]))
ok("T1: the order carries position_margin_type 'isolated' and leverage 5; the position is isolated at 5x",
   o1.get('position_margin_type') == 'isolated' and o1.get('leverage') == 5 and leg is not None
   and EX['coindcx'].pos['AAA']['mtype'] == 'isolated' and EX['coindcx'].pos['AAA']['lev'] == 5.0
   and leg['b']['L'] == 5.0, str(o1))
leg4 = q.open_pair('FFF', -1, 20, 1.0, D)
ul4 = [s for s in calls('/positions/update_leverage') if s[3]['pair'] == 'B-FFF_USDT']
o4 = [s for s in creates() if s[3]['order']['pair'] == 'B-FFF_USDT'][-1][3]['order']
ok("T1: a 4x coin (its long cap 4, short cap 6: the smaller) gets 4", bool(ul4) and ul4[-1][3]['leverage'] == '4'
   and o4['leverage'] == 4 and leg4 is not None and leg4['b']['L'] == 4.0, f"{ul4[-1][3] if ul4 else None}")
ok("T1: the log says isolated at the leverage", 'INR margin, isolated 5x' in say_text() and 'INR margin, isolated 4x' in say_text())
q = live_world('t1b')
EX['coindcx'].faults['/exchange/v1/derivatives/futures/positions/update_leverage'] = [('refuse', 400, 'Max allowed leverage for current position size = 3')]
r = q.open_pair('AAA', 1, 50, 1.0, D)
ok("T1: the leverage refused -> nothing is sent (no CoinDCX order, no Delta order), an alert", r is None and not creates()
   and not creates('delta') and any(l == logging.WARNING and 'did not set the leverage' in m for l, m in LOG))

# ═══ T2 ═════════════════════════════════════════════════════════════════════
print("\nT2. CROSSED HALTS; THE POSITION'S margin_type IS THE FIELD READ")
q = live_world('t2a')
EX['coindcx'].order_mtype = 'crossed'
q.open_pair('AAA', 1, 50, 1.0, D)
ok("T2: an order that comes back 'crossed' halts new pairs, with an alert", 'crossed' in q.halt
   and q.open_pair('BBB', -1, 200, 1.0, D) is None and any(l == logging.WARNING and 'not isolated' in m for l, m in LOG))
q = live_world('t2b')
EX['coindcx'].pos_mtype = 'crossed'                                     # the order says isolated, the POSITION crossed
q.open_pair('AAA', 1, 50, 1.0, D)
ok("T2: a POSITION whose margin_type is 'crossed' halts new pairs (the order said isolated)", 'crossed' in q.halt)
q = live_world('t2c')
EX['coindcx'].pos_mtype = 'null'                                        # margin_type NULL: isolated, per CoinDCX's docs
r = q.open_pair('AAA', 1, 50, 1.0, D)
ok("T2: margin_type NULL counts as isolated: opened, no halt", r is not None and q.halt == '')
q = live_world('t2d')
EX['coindcx'].pos_mtype = 'crossed'
EX['coindcx'].faults['/exchange/v1/derivatives/futures/orders/create'] = [('timeout_after',)]
q.open_pair('AAA', 1, 50, 1.0, D)
ok("T2: after a lost answer the read-back takes the POSITION's margin_type ('crossed' -> halt)", 'crossed' in q.halt)
ok("T2: B2's slip is gone -- no position is read for 'position_margin_type'",
   "p.get('position_margin_type')" not in SRC and "position_margin_type=p.get('margin_type')" in SRC)

# ═══ T3 ═════════════════════════════════════════════════════════════════════
print("\nT3. THE TOP-UP WATCH")


def need_rs(q_, avg, mk, L, m=None):
    """what back-to-100% costs in rupees, rounded up (independent of the code)"""
    m = abs(q_) * avg / L if m is None else m
    eq = m + q_ * (mk - avg)
    return math.ceil((abs(q_) * mk / L - eq) * 102.0 - 1e-9), eq / (abs(q_) * mk / L)


q = live_world('t3')
q.open_pair('AAA', 1, 50, 1.0, D)                     # CoinDCX LONG (side +1)
q.open_pair('BBB', -1, 200, 1.0, D)                   # CoinDCX SHORT (side -1)
qa, qb = EX['coindcx'].pos['AAA']['qty'], EX['coindcx'].pos['BBB']['qty']
mk_a96 = 2.0 * 4 / (5 - 0.96)                         # a long at 96% of its requirement
MK['AAA'] = (mk_a96, mk_a96); sync_marks()
n0 = len(calls('/positions/add_margin'))
q.watch(D)
ok("T3: a leg at 96% of its requirement gets no top-up", len(calls('/positions/add_margin')) == n0)
mk_a90 = 2.0 * 4 / (5 - 0.90)                         # 90%
mk_b85 = 0.5 * 6 / (5 + 0.85)                         # a short at 85%
MK['AAA'] = (mk_a90, mk_a90); MK['BBB'] = (mk_b85, mk_b85); sync_marks()
want_a, ra = need_rs(qa, 2.0, mk_a90, 5.0)
want_b, rb_ = need_rs(qb, 0.5, mk_b85, 5.0)
q.watch(D)
am = calls('/positions/add_margin')[n0:]
pid = {c: EX['coindcx'].pos[c]['id'] for c in ('AAA', 'BBB')}
ok(f"T3: two legs short (AAA {100 * ra:.0f}%, BBB {100 * rb_:.0f}%): the most endangered (BBB) first, each in whole "
   f"rupees rounded up back to 100% (Rs {want_b}, Rs {want_a})",
   len(am) == 2 and am[0][3]['id'] == pid['BBB'] and am[1][3]['id'] == pid['AAA'] and am[0][3]['amount'] == want_b
   and am[1][3]['amount'] == want_a and isinstance(am[0][3]['amount'], int), str([(a[3]['id'], a[3]['amount']) for a in am]))
h = q._leg_health('AAA', q.legs['AAA'], dict(EX['coindcx'].request('POST', 'https://api.coindcx.com/exchange/v1/derivatives/futures/positions', data='{}').json()[0]))
ok("T3: each top-up recorded on its leg; afterwards the leg is at 100% or just above (whole rupees)",
   q.legs['AAA']['b']['topup'] == want_a and q.legs['BBB']['b']['topup'] == want_b and h and 1.0 <= h[0] / h[1] < 1.001,
   f"{h[0] / h[1] if h else None}")
MK['AAA'] = (2.0, 2.0); MK['BBB'] = (0.5, 0.5); sync_marks()
q = live_world('t3b')
q.open_pair('AAA', 1, 50, 1.0, D); q.open_pair('BBB', -1, 200, 1.0, D)
MK['AAA'] = (mk_a90, mk_a90); MK['BBB'] = (mk_b85, mk_b85); sync_marks()
sim = EX['coindcx']
sim.balance = sim.locked_inr() + want_b + 10                            # room for BBB and Rs 10 more
LOG.clear()
q.watch(D)
am = calls('/positions/add_margin')
ok("T3: too little free balance: the most endangered (BBB) is served in full, AAA gets what is left (Rs 10), and the "
   "rest is said in the log as an alert", len(am) == 2 and am[0][3]['amount'] == want_b and am[1][3]['amount'] == 10
   and any(l == logging.WARNING and "free balance cannot top up" in m and 'AAA' in m for l, m in LOG), say_text()[-300:])
MK['AAA'] = (2.0, 2.0); MK['BBB'] = (0.5, 0.5); sync_marks()

# ═══ T4 ═════════════════════════════════════════════════════════════════════
print("\nT4. TOP-UPS RETURNED AT THE DAILY RUN")
q = live_world('t4')
q.open_pair('AAA', 1, 50, 1.0, D)
MK['AAA'] = (mk_a90, mk_a90); sync_marks()
q.watch(D)
top = q.legs['AAA']['b']['topup']
MK['AAA'] = (2.0, 2.0); sync_marks()                                    # back where it was: the top-up is not needed
q.return_topups(D)
rm = calls('/positions/remove_margin')
ok(f"T4: the price back: remove_margin returns the top-up (Rs {top}) in whole rupees, rounded down; none held after",
   len(rm) == 1 and rm[0][3]['amount'] == top and isinstance(rm[0][3]['amount'], int) and q.legs['AAA']['b']['topup'] == 0,
   str([r[3] for r in rm]))
MK['AAA'] = (mk_a90, mk_a90); sync_marks()
q.watch(D)
MK['AAA'] = (2.0, 2.0); sync_marks()
real_top = q.legs['AAA']['b']['topup']
q.legs['AAA']['b']['topup'] = 50                                        # the record holds less than was added
q.return_topups(D)
rm = calls('/positions/remove_margin')
ok("T4: never more than the leg's recorded top-ups (Rs 50 recorded, Rs %d spare): Rs 50 returned" % real_top,
   rm[-1][3]['amount'] == 50 and q.legs['AAA']['b']['topup'] == 0)
q = live_world('t4b')
PAIRS.clear(); PAIRS.update({'AAA': pair(1, 50, 'AAA')}); xv.last_run = D; xv.info = {}
q.plan()
MK['AAA'] = (mk_a90, mk_a90); sync_marks(); q.watch(D)
MK['AAA'] = (2.0, 2.0); sync_marks()
xv.last_run = '2026-12-17'
n0 = len(calls('/positions/remove_margin'))
q.plan()
ok("T4: the daily run (plan) returns them", len(calls('/positions/remove_margin')) == n0 + 1 and q.legs['AAA']['b']['topup'] == 0)

# ═══ T5 ═════════════════════════════════════════════════════════════════════
print("\nT5. THE TRIM, MIRRORED FROM THE PAPER")
q = live_world('t5')
PAIRS.clear(); PAIRS.update({'AAA': pair(1, 50, 'AAA'), 'BBB': pair(-1, 200, 'BBB')}); xv.last_run = D; xv.info = {}
q.plan()
qa0 = EX['coindcx'].pos['AAA']['qty']
PAIRS['AAA'] = pair(1, 30, 'AAA')                                        # the paper cut AAA to 30 contracts
xv.info = {'trim_coins': ['AAA']}; xv.last_run = '2026-12-17'
n0 = len(SEQ)
q.plan()
tail = SEQ[n0:]
tc = [s for s in tail if s[2].endswith('/orders/create')]
td = [s for s in tail if s[0] == 'delta' and s[1] == 'POST' and s[2] == '/v2/orders' and not s[3].get('stop_order_type')]
q2 = math.floor(30 * 1.0 * 2.0 * 85 / 102 / 2.0)
ok("T5: CoinDCX first -- a reducing SELL of the long leg, no larger than its position, isolated at the leg's leverage",
   len(tc) == 1 and tc[0][3]['order']['side'] == 'sell' and tc[0][3]['order']['total_quantity'] == qa0 - q2
   and tc[0][3]['order']['total_quantity'] < qa0 and tc[0][3]['order']['leverage'] == 5
   and tail.index(tc[0]) < tail.index(td[0]), str(tc[0][3] if tc else None))
ok("T5: then Delta reduce-only for the cut contracts (20), its own client order id", len(td) == 1 and td[0][3]['reduce_only'] is True
   and td[0][3]['size'] == 20 and td[0][3]['side'] == 'buy' and td[0][3]['client_order_id'].endswith('-d-trim'), str(td[0][3] if td else None))
pa, pd_ = EX['coindcx'].pos['AAA'], EX['delta'].pos['AAA']
ok("T5: afterwards Delta -30 and CoinDCX +%d: never a flip, both legs within one CoinDCX step of rupee parity" % q2,
   pd_['qty'] == -30 and pa['qty'] == q2 and abs(pa['qty'] * 2.0 * 102 - 30 * 2.0 * 85) <= 1.0 * 2.0 * 102
   and q.legs['AAA']['d']['k'] == -30 and q.legs['AAA']['b']['qty'] == q2)
jr = [r for r in q.led['journal'] if r.get('why') == 'trim']
ok("T5: journalled as a 'trim' close for the cut part (20 contracts); the rest stays open (30)",
   len(jr) == 1 and abs(jr[0]['d_qty'] + 20) < 1e-9 and abs(q.led['pairs']['AAA']['d_qty'] + 30) < 1e-9
   and jr[0]['b_src'] == 'CoinDCX', str(jr[0] if jr else None))
n1 = len(SEQ); q.plan_day = ''; q.plan()
ok("T5: a re-run of the same day trims nothing again", not [s for s in SEQ[n1:] if s[2].endswith('/orders/create')
                                                          or (s[0] == 'delta' and s[3] and s[3].get('reduce_only') and not s[3].get('stop_order_type'))])
q = live_world('t5b')
PAIRS.clear(); PAIRS.update({'AAA': pair(1, 50, 'AAA')}); xv.last_run = D; xv.info = {}
q.plan()
EX['coindcx'].faults['/exchange/v1/derivatives/futures/orders/create'] = [('refuse', 422, 'Market is in exit-only mode')]
PAIRS['AAA'] = pair(1, 30, 'AAA'); xv.info = {'trim_coins': ['AAA']}; xv.last_run = '2026-12-17'
LOG.clear(); q.plan()
ok("T5: CoinDCX refuses the trim -> Delta's leg is not cut (the pair stays matched), an alert",
   EX['delta'].pos['AAA']['qty'] == -50 and any(l == logging.WARNING and 'refused the trim' in m for l, m in LOG))

# ═══ T6 ═════════════════════════════════════════════════════════════════════
print("\nT6. THE STOPS AT THE CURRENT HALF")
p = dry_world('t6')
MARG[:] = [666.04, 414.09]
PAIRS.clear(); PAIRS.update({'BBB': pair(-1, 200, 'BBB'), 'AAA': pair(1, 50, 'AAA')}); xv.last_run = D; xv.info = {}
p.tick(now=time.time())
half = (666.04 + 414.09) / 2
tp = [b for m, pth, b in p.sims['coindcx'].log if pth.endswith('/positions/create_tpsl')][-1]
spb = float(tp['stop_loss']['stop_price'])
qbb = abs(p.sims['coindcx'].pos['BBB']['qty'])
left = (414.09 * 85 - qbb * (spb - 0.5) * 102) / (half * 85)
ok("T6: Delta $666.04, CoinDCX $414.09: at the CoinDCX stop that account in RUPEES is 25.00% of $540.07 (the CURRENT half)",
   abs(left - 0.25) < 1e-6 and abs(half - 540.065) < 1e-9, f"stop {spb:.6g}: {100 * left:.4f}% of ${half:.2f}")
ds = [b for m, pth, b in p.sims['delta'].log if pth == '/v2/orders' and b.get('stop_order_type')][-1]
spa = float(ds['stop_price'])
ok("T6: ... and Delta's stop on the short AAA leg the same way (25% of $540.07)",
   abs((666.04 - 50 * 1.0 * (spa - 2.0)) / half - 0.25) < 1e-6, f"stop {spa:.6g}")
ok("T6: the day line names the current half", f"the stops: 25% of the current half ${half:,.2f}" in say_text(),
   f"${half:,.2f}")
bot.c540.snap = snap_ok()
bot.c540.snap['delta_india'].update(equity=666.04, wallets=[dict(asset='USD', balance=666.04)])
bot.c540.snap['coindcx']['wallets'] = [dict(asset='INR', balance=414.09 * 85)]
ra = p._real_accts()
ok("T6: live, the real accounts give the same current half", abs(ra['b'][1] - 540.065) < 1e-9 and abs(ra['d'][1] - 540.065) < 1e-9, str(ra))
MARG[:] = [500.0, 500.0]

# ═══ T7 ═════════════════════════════════════════════════════════════════════
print("\nT7. A LIQUIDATION CLOSES THE TWIN")
q = live_world('t7')
q.open_pair('BBB', -1, 200, 1.0, D)                                       # long Delta / SHORT CoinDCX, isolated 5x
liq = EX['coindcx'].liq_px('BBB')
m0 = EX['coindcx'].pos['BBB']['margin']
ok("T7: the in-memory exchange's isolated liquidation price: (entry + margin / qty) / (1 + 1.5%)",
   abs(liq - (0.5 + m0 / abs(EX['coindcx'].pos['BBB']['qty'])) / 1.015) < 1e-12, f"{liq:.6f}")
MK['BBB'] = (0.6, 0.6); sync_marks()
r = EX['coindcx'].jump('BBB', 0.6)
LOG.clear()
q.watch(D, now_ms=int(time.time() * 1000))
J = q.led['journal']
lr = [x for x in EX['coindcx'].tx if x['stage'] == 'liquidation']
rec = next((x for x in J if x['coin'] == 'BBB'), None)
ok("T7: CoinDCX liquidates the leg; within one watch the Delta twin is closed and it is an alert",
   r == 'liquidation' and 'BBB' not in EX['delta'].pos and 'BBB' not in q.legs
   and any(l == logging.WARNING and 'BBB: the CoinDCX leg is gone (liquidated)' in m for l, m in LOG))
ok("T7: journalled 'liquidated' with CoinDCX's own rupee amount and fee_amount as its result (Rs 85 to the dollar)",
   rec is not None and rec['why'] == 'liquidated' and rec['b_src'] == 'CoinDCX' and len(lr) == 1
   and abs(rec['px_b'] - lr[0]['amount'] / 85) < 1e-9 and abs(rec['fee_b_out'] - lr[0]['fee_amount'] / 85) < 1e-9
   and abs((lr[0]['amount'] - lr[0]['fee_amount']) + m0 * 102) < 1e-6,
   f"amount Rs {lr[0]['amount']:.2f}, fee Rs {lr[0]['fee_amount']:.2f}" if lr else '')
MK['BBB'] = (0.5, 0.5); sync_marks()

# ═══ T8 ═════════════════════════════════════════════════════════════════════
print("\nT8. A CLOSE BOOKS COINDCX'S OWN RECORDS; FLAGGED WHEN THEY CANNOT BE READ")
q = live_world('t8')
q.open_pair('AAA', 1, 50, 1.0, D)
_orig = EX['coindcx']._dcx
def _plus17(method, path, body, params, part):                          # CoinDCX's own figure differs by Rs 17
    r_ = _orig(method, path, body, params, part)
    if path.endswith('/positions/transactions'):
        rows = [dict(x) for x in r_.json()]
        for x in rows:
            if x['stage'] == 'exit':
                x['amount'] = x['amount'] + 17.0
        return om._C550Resp(200, rows)
    return r_
EX['coindcx']._dcx = _plus17
MK['AAA'] = (2.2, 2.2); sync_marks()
q.close_pair('AAA', 'spread under 10%/yr', D)
ra_ = q.led['journal'][-1]
ex_ = [x for x in EX['coindcx'].tx if x['stage'] == 'exit'][-1]
ok("T8: the close's CoinDCX price result and fee are CoinDCX's own (amount + Rs 17 here, fee_amount) / 85",
   ra_['b_src'] == 'CoinDCX' and abs(ra_['px_b'] - (ex_['amount'] + 17) / 85) < 1e-9 and abs(ra_['fee_b_out'] - ex_['fee_amount'] / 85) < 1e-9,
   f"{ra_['px_b']:.6f} vs {(ex_['amount'] + 17) / 85:.6f}")
EX['coindcx']._dcx = _orig
MK['AAA'] = (2.0, 2.0); sync_marks()
q.open_pair('BBB', -1, 200, 1.0, D)
EX['coindcx'].faults['/exchange/v1/derivatives/futures/positions/transactions'] = [('refuse', 500, 'down')]
q.close_pair('BBB', 'spread under 10%/yr', D)
rb2 = q.led['journal'][-1]
ok("T8: the records cannot be read: the computed figure, flagged \"not CoinDCX's own figure\"",
   rb2['coin'] == 'BBB' and "not CoinDCX's own figure" in rb2['b_src'])

# ═══ T9 ═════════════════════════════════════════════════════════════════════
print("\nT9. THE LOCK AND THE MARGIN FLAGS")
c0 = om.Config()
ok("T9: C550_MARGIN_CONFIRMED replaces C550_CROSS_CONFIRMED (empty); C550_LIVE_OK defaults to False",
   not hasattr(c0, 'C550_CROSS_CONFIRMED') and tuple(c0.C550_MARGIN_CONFIRMED) == () and c0.C550_LIVE_OK is False
   and 'self.C550_LIVE_OK = False' in SRC and "getattr(self.cfg, 'C550_CROSS_CONFIRMED'" not in SRC)
q = live_world('t9')
res = []
for lock, flags in ((False, ('delta', 'coindcx')), (True, ()), (True, ('delta',)), (True, ('coindcx',)), (True, ('delta', 'coindcx'))):
    cfg.C550_LIVE_OK, cfg.C550_MARGIN_CONFIRMED = lock, flags
    res.append(q.live())
ok("T9: live needs the lock AND both flags", res == [False, False, False, False, True], str(res))
cfg.C550_LIVE_OK, cfg.C550_MARGIN_CONFIRMED = False, ('delta',)
bl = '; '.join(q.live_blockers())
ok("T9: the log names what is missing", 'the lock C550_LIVE_OK is off' in bl and 'not confirmed on CoinDCX' in bl
   and 'Delta India' not in bl.split('not confirmed on')[1].split(';')[0], bl)

# ═══ T10 ════════════════════════════════════════════════════════════════════
print("\nT10. THE CAPITAL SETTING (data/c550_capital.json)")
PAIRS.clear(); PAIRS.update({'AAA': pair(1, 50, 'AAA'), 'BBB': pair(-1, 200, 'BBB'), 'CCC': pair(1, 1, 'CCC')})
xv.last_run = D; xv.info = {}
p = dry_world('t10a')
p.tick(now=time.time())
ok("T10: no file -> the dry run sizes at the paper's own contracts", {c: abs(l['d']['k']) for c, l in p.legs.items()}
   == {'AAA': 50, 'BBB': 200, 'CCC': 1}, str({c: l['d']['k'] for c, l in p.legs.items()}))
p = dry_world('t10b')
json.dump({'usd': 1500}, open(os.path.join(om.BASE_PATH, 'c550_capital.json'), 'w'))
p.tick(now=time.time())
ok("T10: {\"usd\": 1500} -> contracts x 1500 / the paper's 1000 (75, 300, and CCC's 1 x 1.5 rounds to 2)",
   {c: abs(l['d']['k']) for c, l in p.legs.items()} == {'AAA': 75, 'BBB': 300, 'CCC': 2},
   str({c: l['d']['k'] for c, l in p.legs.items()}))
p = dry_world('t10c')
json.dump({'usd': 100}, open(os.path.join(om.BASE_PATH, 'c550_capital.json'), 'w'))
p.tick(now=time.time())
ok("T10: {\"usd\": 100} -> x 0.1, at least one contract (CCC's 1 x 0.1 -> 1)",
   {c: abs(l['d']['k']) for c, l in p.legs.items()} == {'AAA': 5, 'BBB': 20, 'CCC': 1},
   str({c: l['d']['k'] for c, l in p.legs.items()}))
p = dry_world('t10d')
json.dump({'usd': 1500, 'max_pairs': 2}, open(os.path.join(om.BASE_PATH, 'c550_capital.json'), 'w'))
p.tick(now=time.time())
ok("T10: \"max_pairs\": 2 -> two pairs (the rest explained, not missing)", len(p.legs) == 2
   and len(p.cmp.get('unexplained') or []) == 0 and sum('over max_pairs 2' in e for e in p.cmp.get('explained') or []) == 1,
   f"{sorted(p.legs)} {p.cmp}")
q = live_world('t10e', capital=None)
PAIRS.clear(); PAIRS.update({'AAA': pair(1, 50, 'AAA')}); xv.last_run = D
q.plan()
ok("T10: live without the file -> blocked: nothing opens; the gates and the blockers say why",
   not creates() and not q.legs and any('c550_capital.json' in g for g in q.open_gates('AAA'))
   and any('c550_capital.json' in b for b in q.live_blockers()))
import re
ok("T10: the amount is in no Python line (the file is read from data/ only)",
   not re.search(r'"usd"\s*:\s*\d', SRC) and "os.path.join(BASE_PATH, str(getattr(cfg, 'C550_CAPITAL_FILE'" in SRC)
cfg.C550_LIVE_OK = False; cfg.C550_MARGIN_CONFIRMED = ()

# ═══ T13 ════════════════════════════════════════════════════════════════════
print("\nT13. THE DAILY COMPARISON, DRY AGAINST PAPER")
p = dry_world('t13')
PAIRS.clear(); PAIRS.update({'AAA': pair(1, 50, 'AAA'), 'BBB': pair(-1, 200, 'BBB')}); xv.last_run = '2026-12-16'; xv.info = {}
p.tick(now=time.time())
c1 = dict(p.cmp)
ok("T13: identical books -> 0 unexplained (the day line says so)", c1['unexplained'] == [] and
   'dry vs paper: ' in say_text() and '0 unexplained' in say_text(), str(c1))
p.legs['AAA']['d']['k'] = -49
_keep = copy.deepcopy(p.cmp)
cw = copy.deepcopy(p.compare(xv, 1.0, '2026-12-16'))                     # a what-if: the day's record is put back
p.cmp = _keep
ok("T13: a wrong contract count -> 1 unexplained, named", len(cw['unexplained']) == 1 and 'AAA' in cw['unexplained'][0]
   and '49' in cw['unexplained'][0], str(cw['unexplained']))
p.legs['AAA']['d']['k'] = -50
SHUT.add('DDD'); PAIRS['DDD'] = pair(1, 10, 'DDD'); xv.last_run = '2026-12-17'
p.plan()
c2 = dict(p.cmp)
ok("T13: a pair refused for close-only -> explained (its stated cause), not unexplained",
   c2['unexplained'] == [] and any('DDD' in e and 'closing orders only' in e for e in c2['explained']), str(c2))
SHUT.clear()
p.legs['BBB']['d']['k'] = 199
xv.last_run = '2026-12-18'; p.plan()
c3 = dict(p.cmp)
p.legs['BBB']['d']['k'] = 200
xv.last_run = '2026-12-19'; p.plan()
c4 = dict(p.cmp)
ok("T13: the clean-day count: +1 a clean day, +1 a day with only explained differences, 0 on an unexplained day, then 1",
   (c1['clean'], c2['clean'], c3['clean'], c4['clean']) == (1, 2, 0, 1) and '2026-12-18' in c4.get('bad_days', []),
   str((c1['clean'], c2['clean'], c3['clean'], c4['clean'])))

# ═══ T14 ════════════════════════════════════════════════════════════════════
print("\nT14. THE BOOT READS THE REAL ACCOUNTS FIRST")
p = dry_world('t14')
bot.c540.snap = snap_ok()
bot.c540.snap['delta_india'].update(wallets=[dict(asset='USD', balance=0.0)])
bot.c540.snap['coindcx']['wallets'] = [dict(asset='INR', balance=0.0)]
LOG.clear()
p.tick(now=time.time())
c550_lines = [m for l, m in LOG if 'C550' in m]
ok("T14: the first thing the order path says is what the REAL accounts hold",
   bool(c550_lines) and 'boot: the real accounts first' in c550_lines[0] and 'Delta India USD 0.00, 0 position(s)' in c550_lines[0]
   and 'CoinDCX INR 0.00, 0 position(s)' in c550_lines[0], c550_lines[0] if c550_lines else '')
p = dry_world('t14b')
bot.c540.snap['coindcx']['positions'] = [dict(symbol='B-XYZ_USDT')]
LOG.clear()
p.tick(now=time.time())
ok("T14: a real position the bot did not place -> an alert at boot",
   any(l == logging.WARNING and 'the REAL accounts hold 1 position(s) the bot did not place' in m for l, m in LOG))
bot.c540.snap = snap_ok()

# ═══ T15 ════════════════════════════════════════════════════════════════════
print("\nT15. DRILLS (THE SAFETY NET, MOCKED)")
p = dry_world('t15')
PAIRS.clear(); PAIRS.update({'AAA': pair(1, 50, 'AAA'), 'BBB': pair(-1, 200, 'BBB'), 'GGG': pair(-1, 200, 'GGG')})
xv.last_run = '2026-12-16'; xv.info = {}
MARG[:] = [300.0, 700.0]                                                  # a poorer Delta account: a nearer Delta stop
p.tick(now=time.time())
sa = p.legs['AAA']['stop']['px']
MK['AAA'] = (sa * 1.01, sa * 1.01); sync_marks()                         # the falls bet's price passes its stop
LOG.clear(); p.watch('2026-12-16')
ok("T15 drill 1: a falls bet (Delta's short AAA) stopped by the exchange -> the twin closed within one watch, journalled, alerted",
   'AAA' not in p.legs and 'AAA' not in p.sims['coindcx'].pos and any(x['coin'] == 'AAA' and x['why'] == 'emergency stop'
                                                                       for x in p.led['journal'])
   and any(l == logging.WARNING and 'AAA: the Delta leg is gone (emergency stop)' in m for l, m in LOG))
MK['AAA'] = (2.0, 2.0); sync_marks()
lq = p.sims['coindcx'].liq_px('BBB')
MK['BBB'] = (lq * 1.01, lq * 1.01); sync_marks()                         # past the isolated liquidation, inside a minute
LOG.clear(); p.watch('2026-12-16')
ok("T15 drill 2: a CoinDCX isolated bet liquidated -> the twin closed within one watch, journalled 'liquidated', alerted",
   'BBB' not in p.legs and 'BBB' not in p.sims['delta'].pos and any(x['coin'] == 'BBB' and x['why'] == 'liquidated'
                                                                    for x in p.led['journal'])
   and any(l == logging.WARNING and 'BBB: the CoinDCX leg is gone (liquidated)' in m for l, m in LOG))
MK['BBB'] = (0.5, 0.5); sync_marks()
p = dry_world('t15b')
PAIRS.clear(); PAIRS.update({'BBB': pair(-1, 200, 'BBB'), 'GGG': pair(-1, 200, 'GGG')}); xv.last_run = '2026-12-16'
MARG[:] = [500.0, 500.0]
p.tick(now=time.time())
MK['BBB'] = (0.5 * 1.15, 0.5 * 1.15); MK['GGG'] = (0.5 * 1.15, 0.5 * 1.15); sync_marks()   # both +15% together
LOG.clear(); p.watch('2026-12-16')
tops = [b for m, pth, b in p.sims['coindcx'].log if pth.endswith('/positions/add_margin')]
ok("T15 drill 3: two grown bets jump +15% together on one account -> both topped up in the same watch, nothing liquidated",
   len(tops) == 2 and set(p.legs) == {'BBB', 'GGG'} and 'CoinDCX top-ups' in say_text())
MK['BBB'] = (0.5 * 1.5, 0.5 * 1.5); MK['GGG'] = (0.5 * 1.5, 0.5 * 1.5); sync_marks()       # then +50%: past both
LOG.clear(); p.watch('2026-12-16')
ok("T15 drill 3: ... then +50% together: both liquidated, both twins closed within one watch, both journalled and alerted",
   not p.legs and not p.sims['delta'].pos and sum(1 for x in p.led['journal'] if x['why'] == 'liquidated') == 2
   and sum(1 for l, m in LOG if l == logging.WARNING and 'is gone (liquidated)' in m) == 2)
MK['BBB'] = (0.5, 0.5); MK['GGG'] = (0.5, 0.5); sync_marks()
p = dry_world('t15c')
PAIRS.clear(); PAIRS.update({'AAA': pair(1, 50, 'AAA')}); xv.last_run = '2026-12-16'; xv.info = {}
p.tick(now=time.time())
PAIRS['AAA'] = pair(1, 30, 'AAA'); xv.info = {'trim_coins': ['AAA']}; xv.last_run = '2026-12-17'
LOG.clear(); p.plan()
ok("T15 drill 4: a trim on both exchanges -> Delta 30, CoinDCX re-matched, journalled 'trim', said (C555 sends it to the phone)",
   p.sims['delta'].pos['AAA']['qty'] == -30 and p.sims['coindcx'].pos['AAA']['qty'] == math.floor(30 * 2.0 * 85 / 102 / 2.0)
   and any(x['why'] == 'trim' for x in p.led['journal']) and 'AAA: trimmed as the paper' in say_text()
   and p.cmp['unexplained'] == [], str(p.cmp))
MARG[:] = [500.0, 500.0]

# ═══ T11 / T12: THE PAPER LEDGER ═════════════════════════════════════════════
print("\nT11/T12. THE PAPER LEDGER: THE TRIM AND THE ISOLATED LEGS")
fresh('paper')
for _k, _v in om._C516_VENUE_DEFAULTS['binance'].items():
    setattr(cfg, _k, _v)
cfg.C524_XVENUE_EQUITY = 1000.0
cfg.C532_XV_VENUE = 'coindcx'
cfg.C531_XV_REBALANCE = False                       # the transfers are tested elsewhere; here only I5T-k1.5's mechanics
DAY, H = 86400000, 3600000
D0 = (int(time.time() * 1000) // DAY - 6) * DAY
UP = [f'UP{j}' for j in range(8)]
DN = ['DNA', 'DNB']
RATE = {**{c: 0.10 - 0.005 * j for j, c in enumerate(UP)}, 'DNA': -0.08, 'DNB': -0.07}
PX = {c: 1.0 for c in UP + DN}
HL_D, HL_B = {}, {}                                 # coin -> (high, low): Delta's mark candles, Binance's klines
EXTRA = {f'ONLYD{j:02d}': 1.0 for j in range(20)}   # Delta's list must hold 20+ products (the bot's own sanity check)


def fake_delta(path, params, tries=3):
    if path == '/v2/products':
        return [dict(symbol=k + 'USD', contract_value='1.0', taker_commission_rate='0.0005',
                     product_specs=dict(rate_exchange_interval=14400, tags=['layer_1']), settling_asset={'symbol': 'USD'},
                     underlying_asset={'symbol': k}) for k in list(PX) + list(EXTRA)]
    if path == '/v2/tickers':
        return [dict(symbol=k + 'USD', mark_price=str(v)) for k, v in list(PX.items()) + list(EXTRA.items())]
    if path == '/v2/history/candles':
        sym = params['symbol']
        k = sym.split(':')[1][:-3]
        st, en = int(params['start']), int(params['end'])
        if sym.startswith('MARK:'):
            if k not in HL_D:
                return []
            return [dict(time=st + 3600, open=PX[k], high=HL_D[k][0], low=HL_D[k][1], close=PX[k])]
        first = -(-st // 14400) * 14400
        return [dict(time=t, close=RATE.get(k, 0.0)) for t in range(first, en + 1, 3600)]
    return None


def fake_bn(base, path, params, tries=3):
    if path == '/fapi/v1/fundingRate' and 'symbol' in params:
        lo = params['startTime']
        return [dict(fundingTime=t + 5, fundingRate='0.0000') for t in range(-(-lo // (8 * H)) * 8 * H, lo + 9 * DAY, 8 * H)]
    if path == '/fapi/v1/klines':
        k = params['symbol'][:-4]
        if k not in HL_B:
            return None
        return [[params['startTime'] + H, str(PX[k]), str(HL_B[k][0]), str(HL_B[k][1]), str(PX[k]), '0']]
    return None


om._c521_get = fake_delta
om._c516_bn_get = fake_bn
DCXC = {}                                           # coin -> (high, low): CoinDCX's own candles (the fallback)
om._c554_dcx_candles = lambda c, a, b: ([dict(high=DCXC[c][0], low=DCXC[c][1])] if c in DCXC else None)
om._c541_coindcx_coins = lambda: set(PX)
xb = types.SimpleNamespace(cfg=cfg, portfolio=om.Portfolio(cfg), _c462_state_settled=True, _c408_asset_class=lambda s: 'crypto',
                           exchange=types.SimpleNamespace(markets={}), _c482_risk_guard=lambda: {'pct': 20.0})
xe = om.C488Engine(xb); xb.c488 = xe
xe.refresh_marks = lambda force=False: True


def set_marks():
    xe.marks = {k + '/USDT:USDT': dict(bid=v, ask=v, last=v, fr=0.0, vol=1e8) for k, v in PX.items()}


set_marks()


def identity(x):
    a = x.start_equity + x.funding + x.price_pnl - x.fees - x.transfer_fees
    b = x.start_equity + x.side['d'] + x.side['b']
    return abs(x.eq - a) < 1e-9 and abs(x.eq - b) < 1e-9, f"eq {x.eq:.6f} vs {a:.6f} / {b:.6f}"


def statement_ok(x):
    x.save()
    tsp = importlib.util.spec_from_file_location('ts554', os.path.join(REPO, 'omega_tax_statement.py'))
    ts = importlib.util.module_from_spec(tsp)
    with contextlib.redirect_stdout(io.StringIO()):
        tsp.loader.exec_module(ts)
    d = ts.load(os.path.join(om.BASE_PATH, 'c524_xvenue.json'))
    dt0 = time.gmtime(D0 / 1000)
    y = dt0.tm_year if dt0.tm_mon >= 4 else dt0.tm_year - 1
    o = ts.build(d, f"{y}-{str(y + 1)[2:]}", False, 85.0)
    bad = [c for c in o['checks'] if not c[1]]
    return not bad and bool(o['checks']), f"{len(o['checks'])} checks, {len(bad)} off: {bad[:2]}"


x = om.C524CrossVenue(xb); x.reset(); xb.c524x = x
x.run(now_ms=D0 + 30 * 60000)
held1 = dict(x.pairs)
ok("T12: day 1 -- the 8 entries carry isolated margins (notional / 5), no top-ups, and each short leg a stop set at the run",
   len(held1) == 8 and all(abs(p_['m'] - abs(p_['b_qty']) * p_['b_px'] / 5.0) < 1e-9 and p_['u'] == 0 and p_['L'] == 5.0
                           and p_.get('stop_a') is not None for p_ in held1.values()), str(len(held1)))
x.save()
day1_file = open(os.path.join(om.BASE_PATH, 'c524_xvenue.json')).read()


def day1():
    open(os.path.join(om.BASE_PATH, 'c524_xvenue.json'), 'w').write(day1_file)
    y_ = om.C524CrossVenue(xb); xb.c524x = y_
    return y_


def run2(y_, extra=0):
    om._C554_HL.clear()
    set_marks()
    return y_.run(now_ms=D0 + (1 + extra) * DAY + 30 * 60000)


# T11: the trim
y = day1()
PX['UP0'] = 1.6; PX['UP1'] = 1.4                                         # two pairs grown: x1.6 and x1.4 of the target
r2 = run2(y)
tc = y.info.get('trim_coins') or []
k_up0 = abs(y.pairs['UP0']['d_qty'])
ok("T11: a pair at 1.6x the target is cut to the target at the run; a pair at 1.4x is not",
   tc == ['UP0'] and abs(k_up0 * 1.6 - 0.10 * y.eq) <= 1.6 and abs(y.pairs['UP1']['d_qty']) == 100,
   f"trimmed {tc}; UP0 {k_up0} contracts (${k_up0 * 1.6:.2f} vs target ${0.10 * y.eq:.2f}); UP1 {y.pairs['UP1']['d_qty']}")
tcost = (100 - k_up0) * 1.6 * (om._C524_COST_D + y.cost_b())
dk = max(y.daily)
ok("T11: the trim's costs are inside the run's day result (and its daily record)",
   abs(y.info['day_cost'] - round(tcost, 2)) <= 0.01 and abs(y.daily[dk] * (y.eq - r2) - r2) < 1e-9,
   f"cost {tcost:.4f} vs day_cost {y.info['day_cost']}")
ii = identity(y)
ok("T11: the ledger's identity holds to the cent (equity = start + rent + price - fees - transfer fees = start + both sides)", *ii)
mo = y.months()
ok("T11: the month table still ties to the ledger", bool(mo.get('ties')), f"gap {mo.get('gap')}")
jt = [r for r in y.journal if r.get('t') == 'close' and r.get('why') == 'trim']
ok("T11: the tax journal gets a 'trim' close for the cut part; the rest stays open",
   len(jt) == 1 and jt[0]['coin'] == 'UP0' and abs(jt[0]['d_qty'] + (100 - k_up0)) < 1e-9 and 'UP0' in y.pairs
   and abs(y.pairs['UP0']['jx']['n_in'] - 100 * k_up0 / 100) < 1e-6, str(jt[0] if jt else None))
so = statement_ok(y)
ok("T11: the tax statement still balances (each position's own sum = the ledger's)", *so)
PX['UP0'] = PX['UP1'] = 1.0

# T12 (a): an entry the CoinDCX free balance cannot carry is skipped
fresh('paper_a')
z = om.C524CrossVenue(xb); z.reset(); xb.c524x = z
z.start_equity = z.eq = 1000.0
z.side['b'] -= 430.0; z.side['d'] += 430.0                                # CoinDCX's account: $70
set_marks()
z.run(now_ms=D0 + 30 * 60000)
ok("T12: an entry with too little free balance on CoinDCX is skipped (3 fit in $70 at $20 each; the rest are not opened)",
   len(z.pairs) == 3 and len(z.info.get('nomargin') or []) >= 1 and z._c554_free() >= 0,
   f"{len(z.pairs)} held; not opened {z.info.get('nomargin')}; free ${z._c554_free():.2f}")
ok("T12: ... the identity holds", *identity(z))

# T12 (b) + (d): a liquidation (no free balance) and a stop, on the same day
fresh('paper')
y = day1()
fr0 = y._c554_free()
y.side['b'] -= fr0; y.side['d'] += fr0                                     # CoinDCX's free balance moved to Delta (equity kept)
a2 = y.pairs['UP2']['stop_a']                                               # UP2's Delta short: its stop, set at day 1's run
HL_B['UP0'] = (1.0, 0.78); HL_D['UP0'] = (1.0, 0.79)                      # UP0: CoinDCX's long falls 22% within the day
HL_D['UP2'] = (1.0 + a2 + 0.01, 1.0); HL_B['UP2'] = (1.0 + a2 + 0.05, 1.0)   # UP2: Delta's short passes its stop
r2 = run2(y)
cl = {c['coin']: c['why'] for c in y.closed[-5:]}
m_up0 = held1['UP0']['m']
pl = (1.0 - m_up0 / 100.0) / (1 - 0.015)
run_ms = D0 + DAY + 30 * 60000
ok("T12: CoinDCX's free balance at 0: the leg whose equity at the day's low falls to its maintenance is liquidated (a "
   "UP0 held afterwards is a NEW pair, opened at this run: its rent gap is still wide)",
   cl.get('UP0') == 'liquidated' and ('UP0' not in y.pairs or y.pairs['UP0']['opened'] == run_ms), f"closed {cl}")
jl = next(r for r in y.journal if r.get('t') == 'close' and r.get('coin') == 'UP0')
ok("T12: ... its isolated equity lost (CoinDCX: price result - what was left = -$%.2f, the margin); the Delta twin closed "
   "at its own extreme's gain (the smaller move) less 5 points of slippage" % m_up0,
   jl['why'] == 'liquidated' and abs(jl['px_b'] - jl['fee_b_out'] + m_up0) < 1e-6
   and abs(jl['px_d'] - 100 * (min(abs(pl - 1), 0.21) - 0.05)) < 1e-6, f"px_b {jl['px_b']:.4f}, fee {jl['fee_b_out']:.4f}, px_d {jl['px_d']:.4f}")
js = next(r for r in y.journal if r.get('t') == 'close' and r.get('coin') == 'UP2')
ok("T12: a short leg whose move reached its stop is stopped: the stop plus 5 points of slippage; the twin at the smaller "
   "of the same move and its own extreme", cl.get('UP2') == 'emergency stop'
   and abs(js['px_d'] + 100 * (a2 + 0.05)) < 1e-6 and abs(js['px_b'] - 100 * min(a2, a2 + 0.05)) < 1e-6,
   f"stop at +{100 * a2:.1f}%: px_d {js['px_d']:.4f}, px_b {js['px_b']:.4f}")
ok("T12: ... both booked in the day: the run's result includes them", abs(y.daily[max(y.daily)] * (y.eq - r2) - r2) < 1e-9
   and y.info.get('stopped') and len(y.info['stopped']) == 2, str(y.info.get('stopped')))
ok("T12: ... the identity holds after both", *identity(y))
mo = y.months()
ok("T12: ... and the month table ties", bool(mo.get('ties')), f"gap {mo.get('gap')}")
ok("T12: ... and the statement balances", *statement_ok(y))
HL_B.clear(); HL_D.clear()

# T12 (c): a top-up from the free balance saves the leg that would otherwise be liquidated
y = day1()
HL_B['UP0'] = (1.0, 0.78); HL_D['UP0'] = (1.0, 0.79)
fr0 = y._c554_free()
r2 = run2(y)
ok("T12: the same day with free balance on CoinDCX: the top-up at the low saves UP0 (held), and is returned at the run",
   'UP0' in y.pairs and abs(y.pairs['UP0']['u']) < 1e-9 and abs(y.pairs['UP0']['m'] - 100 * 1.0 / 5) < 1e-9
   and not y.info.get('stopped') and fr0 > 20, f"free before ${fr0:.2f}; UP0 m {y.pairs.get('UP0', {}).get('m')}")
ok("T12: ... the identity holds", *identity(y))
HL_B.clear(); HL_D.clear()

# T12 (e): where the candles come from -- Binance's unreadable: CoinDCX's own; both unreadable: the bot's minute marks
y = day1()
HL_D['UP0'] = (1.0, 0.79); DCXC['UP0'] = (1.0, 0.78)                       # no Binance klines for UP0; CoinDCX's own
y.side['b'] -= y._c554_free(); y.side['d'] += 0.0
y.side['d'] += y.eq - (y.start_equity + y.side['d'] + y.side['b'])
run2(y)
ok("T12: Binance's candles unreadable -> CoinDCX's own hourly candles give the low (UP0 liquidated the same way)",
   any(c['coin'] == 'UP0' and c['why'] == 'liquidated' for c in y.closed[-3:]))
HL_D.clear(); DCXC.clear()
y = day1()
y.side['b'] -= y._c554_free(); y.side['d'] += 0.0
y.side['d'] += y.eq - (y.start_equity + y.side['d'] + y.side['b'])
pw = om.C550OrderPath(types.SimpleNamespace(cfg=cfg, c524x=y, c488=xe, _c462_state_settled=True, c540=types.SimpleNamespace(snap={}),
                                            c521d=types.SimpleNamespace(marks={'UP0USD': dict(mark=1.0)})))
pw.live = lambda: True                                                   # (only the minute record is under test here)
pw.venue = lambda v: (_ for _ in ()).throw(RuntimeError('not reached'))
for bpx_ in (1.0, 0.9, 0.78, 0.95, 1.0):                                  # the bot's minute marks through the day
    PX['UP0'] = bpx_; set_marks()
    try:
        pw.watch('x')
    except Exception:
        pass
PX['UP0'] = 1.0
ok("T12: the order path's watch records each paper pair's minute extremes (UP0's CoinDCX low 0.78)",
   y._mx.get('UP0') and abs(y._mx['UP0'][3] - 0.78) < 1e-12 and abs(y._mx['UP0'][2] - 1.0) < 1e-12, str(y._mx.get('UP0')))
run2(y)
ok("T12: both exchanges' candles unreadable -> the minute marks give the low (UP0 liquidated); the record starts again",
   any(c['coin'] == 'UP0' and c['why'] == 'liquidated' for c in y.closed[-3:]) and y._mx == {})

ok("across every test above, not one real network call", not TOUCHED, str(TOUCHED[:1]))
print("\n" + "=" * 70)
print(f"C554: {'ALL PASS' if not fails else str(len(fails)) + ' FAIL'}")
for f in fails:
    print("   -", f)
sys.exit(1 if fails else 0)
