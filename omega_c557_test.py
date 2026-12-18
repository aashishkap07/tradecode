#!/usr/bin/env python3
"""C557: the one-coin-jump statement under I5T-k1.5 (paper; information only).

C547 (Round 23) said, for each account's biggest falls bet, the one-day jump that would empty the account, and that
"each exchange keeps all its bets on one shared balance". Since C554 (I5T-k1.5) that is out of date on CoinDCX: each
CoinDCX bet has its own (isolated) margin, topped up from the free balance, and both exchanges' falls bets carry an
emergency stop at 25% of the account's CURRENT half. C557 says that instead:
1. jump_risk(): `stop` (the move that trips the emergency stop) for each account's biggest falls bet; on CoinDCX's
   isolated margin also `liq` (where CoinDCX would close it, its own margin and the whole free balance used). C547's
   `empty` and `after100` are unchanged.
2. The daily log and the page say it in plain words; the old sentence stays only for a ledger without the stops.
3. Nothing is traded on it.
"""
import os, io, sys, json, time, types, logging, tempfile, contextlib, importlib.util
REPO = os.path.dirname(os.path.abspath(__file__))
BASE = tempfile.mkdtemp(prefix='c557_test_')
os.environ['OMEGA_BASE_PATH'] = BASE
os.environ['OMEGA_CTRL_TOKEN'] = 'c557-test-token-0123456789abcdef'
fails = []


def ok(n, c, d=''):
    print(f"  {'PASS' if c else 'FAIL'}  {n}" + (f"   {d}" if d else ''))
    if not c:
        fails.append(n)


spec = importlib.util.spec_from_file_location('om557', os.path.join(REPO, 'omega_v60_reconstructed.py'))
om = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    spec.loader.exec_module(om)
LOG = []
class _H(logging.Handler):
    def emit(self, r): LOG.append((r.levelno, r.getMessage()))
lg = logging.getLogger('OmegaV60'); lg.handlers = [_H()]; lg.propagate = False; lg.setLevel(logging.INFO)
print("=" * 66); print("C557: THE ONE-COIN JUMP UNDER I5T-k1.5"); print("=" * 66)
ok("version C557 or later", int(om._OMEGA_VERSION[1:]) >= 557)

cfg = om.Config(); cfg.PAPER_MODE = True; cfg.VENUE = 'binance'; om._c467_cfg_ref[0] = cfg
for _k, _v in om._C516_VENUE_DEFAULTS['binance'].items():
    setattr(cfg, _k, _v)
cfg.C524_XVENUE_EQUITY = 1000.0
DAY, H = 86400000, 3600000
D0 = (int(time.time() * 1000) // DAY - 6) * DAY
UP = ['UPA', 'UPB', 'UPC']                  # "short Delta / long CoinDCX" (side +1)
DN = ['DNA', 'DNB']                         # "long Delta / short CoinDCX" (side -1)
RATE = {'UPA': 0.10, 'UPB': 0.09, 'UPC': 0.08, 'DNA': -0.08, 'DNB': -0.07}
PX = {c: 1.0 for c in UP + DN}
EXTRA = {f'ONLYD{j:02d}': 1.0 for j in range(20)}   # Delta-only coins (the product list needs a realistic size)


class FakeDelta:
    def __call__(s, path, params, tries=3):
        if path == '/v2/products':
            return [dict(symbol=k + 'USD', contract_value='1.0', taker_commission_rate='0.0005',
                         product_specs=dict(rate_exchange_interval=14400, tags=['layer_1']), settling_asset={'symbol': 'USD'},
                         underlying_asset={'symbol': k}) for k in list(PX) + list(EXTRA)]
        if path == '/v2/tickers':
            return [dict(symbol=k + 'USD', mark_price=str(v)) for k, v in list(PX.items()) + list(EXTRA.items())]
        if path == '/v2/history/candles':
            k = params['symbol'].split(':')[1][:-3]
            st, en = int(params['start']), int(params['end'])
            first = -(-st // 14400) * 14400
            return [dict(time=t, close=RATE.get(k, 0.0)) for t in range(first, en + 1, 3600)]
        return None


om._c521_get = FakeDelta()


def fake_bn(base, path, params, tries=3):
    if path == '/fapi/v1/fundingRate' and 'symbol' in params:
        lo = params['startTime']
        return [dict(fundingTime=t + 5, fundingRate='0.0000') for t in range(-(-lo // (8 * H)) * 8 * H, lo + 9 * DAY, 8 * H)]
    return None


om._c516_bn_get = fake_bn
om._c549_dcx_instr = lambda c, now=None: dict(exit_only=False, maxlev=5.0, mmr=0.015, liq_fee=0.015)
om._c541_coindcx_coins = lambda: set(PX)
om._c532_pi42_coins = lambda: set(PX)
xb = types.SimpleNamespace(cfg=cfg, portfolio=om.Portfolio(cfg), _c462_state_settled=True, _c408_asset_class=lambda s: 'crypto',
                           exchange=types.SimpleNamespace(markets={}), _c482_risk_guard=lambda: {'pct': 20.0})
xe = om.C488Engine(xb); xb.c488 = xe
xe.marks = {k + '/USDT:USDT': dict(bid=v, ask=v, last=v, fr=0.0, vol=1e8) for k, v in PX.items()}
xe.refresh_marks = lambda force=False: True
x = om.C524CrossVenue(xb); x.reset(); xb.c524x = x

print("\n1. THE NUMBERS")
x.run(now_ms=D0 + 30 * 60000)
ok("the ledger is on I5T-k1.5 (CoinDCX isolated, the stops set at the run)",
   x._c554_on() and all(p.get('stop_a') is not None for p in x.pairs.values()), str({c: p.get('stop_a') for c, p in x.pairs.items()}))
j = x.jump_risk()
half0 = x.start_equity / 2.0
bd, bb = half0 + x.side['d'], half0 + x.side['b']
half = (bd + bb) / 2.0
ld = {c: abs(p['d_qty']) * p['cv'] * p['d_px'] for c, p in x.pairs.items() if p['side'] > 0}
lb = {c: abs(p['b_qty']) * p['b_px'] for c, p in x.pairs.items() if p['side'] < 0}
cd, cb = max(ld, key=ld.get), max(lb, key=lb.get)
ok("C547's numbers are unchanged (the biggest falls bets, empty = balance / leg, after100)",
   j['d']['coin'] == cd and j['b']['coin'] == cb and abs(j['d']['empty'] - round(bd / ld[cd], 3)) < 1e-9
   and abs(j['b']['empty'] - round(bb / lb[cb], 3)) < 1e-9 and abs(j['d']['after100'] - round((bd - ld[cd]) / half0, 3)) < 1e-9,
   f"{j}")
ok("each account's `stop` is that bet's emergency stop (the run's stop_a)",
   j['d']['stop'] == round(x.pairs[cd]['stop_a'], 3) and j['b']['stop'] == round(x.pairs[cb]['stop_a'], 3))
ok("at the stop's move, that account (this coin alone moving) is at 25% of the CURRENT half",
   abs((bd - ld[cd] * x.pairs[cd]['stop_a']) / half - 0.25) < 1e-9 and abs((bb - lb[cb] * x.pairs[cb]['stop_a']) / half - 0.25) < 1e-9)
ok("Delta is cross: no `liq` or `iso` on Delta's bet", 'liq' not in j['d'] and 'iso' not in j['d'])
ok("CoinDCX is isolated: `iso` and `liq` on its bet", j['b'].get('iso') is True and j['b'].get('liq') is not None, f"{j['b']}")
p = x.pairs[cb]
mmr = float(p.get('mmr') or 0.015)
e0, f0, px0 = x._c554_eqb(p), x._c554_free(), p['b_px']
a, step = 0.0, 0.0005
while True:                                                     # by brute force: the price rises, every top-up drawn
    px = px0 * (1 + a)
    eq = e0 + f0 + p['b_qty'] * (px - px0)                    # b_qty < 0: a short loses as the price rises
    if eq <= mmr * abs(p['b_qty']) * px:
        break
    a += step
ok("`liq` matches a brute-force rise (own margin + the whole free balance, then CoinDCX's 1.5% maintenance)",
   abs(a - j['b']['liq']) <= 2 * step, f"brute force +{100 * a:.2f}% vs liq +{100 * j['b']['liq']:.2f}%")

print("\n2. NOTHING IS TRADED ON IT")
before = {c: (p_['d_qty'], p_['b_qty'], p_.get('m')) for c, p_ in x.pairs.items()}
fb0 = x._c554_free()
x.jump_risk(); x.status()
ok("reading it changes no position, margin or free balance",
   before == {c: (p_['d_qty'], p_['b_qty'], p_.get('m')) for c, p_ in x.pairs.items()} and x._c554_free() == fb0)
ok("the run records it (info.jump with the stops)", (x.info.get('jump') or {}).get('d', {}).get('stop') is not None)
ok("the page's data carries it", (x.status().get('jump') or {}).get('b', {}).get('liq') is not None)

print("\n3. THE LOG AND THE PAGE")
x2 = om.C524CrossVenue(xb); x2.reset()
LOG.clear()
x2._fail_at = 0; x2._tick_at = 0; x2.last_run = ''
x2.active = lambda: True
x2.due = lambda: True
x2.save = lambda: None
x2.tick()
msg = ' '.join(m for _, m in LOG)
ok("the daily log names the move that trips each account's emergency stop, and where CoinDCX closes its bet itself",
   'one-coin jump, the emergency stops (an account at 25% of its half): Delta +' in msg and 'CoinDCX +' in msg
   and 'CoinDCX closes it itself at +' in msg, msg[-300:])
ok("no stops (a ledger from before C554): the log keeps C547's sentence",
   x._jump_text({'d': dict(coin='A', empty=5.0), 'b': dict(coin='B', empty=4.0)}) ==
   ' | a one-day jump that would empty an account: Delta +500% (A), CoinDCX +400% (B)')
SRC = open(os.path.join(REPO, 'omega_v60_reconstructed.py'), encoding='utf-8').read()
ok("the page says it in plain words (the stops, a quarter of its half, its own margin, no other bet touched)",
   "the emergency stops would close " in SRC and "That account is then at a quarter of its half" in SRC
   and "each bet has its own margin: " in SRC and "no other bet is touched." in SRC)
ok("the old sentence stays only as the fallback (a ledger without the stops)",
   "else if(jb.length)h+='<div class=\"s muted\">one-coin jump: in a day, it would take " in SRC)
Q3 = "'" * 3
pg = SRC.split("_page473 = r" + Q3, 1)[1].split("\n" + Q3, 1)[0]
js = [s.split('</script>')[0] for s in pg.split('<script>')[1:]]
fn = os.path.join(BASE, 'page.js'); open(fn, 'w', encoding='utf-8').write('\n'.join(js))
import subprocess, shutil
nd = shutil.which('node') or '/opt/node22/bin/node'
if os.path.exists(nd):
    r = subprocess.run([nd, '--check', fn], capture_output=True, text=True)
    ok("the page's JavaScript parses (node --check)", r.returncode == 0, r.stderr[-300:])
    blk = SRC.split("var js=[],ji='';", 1)[1].split("else if(jb.length)", 1)[0]
    code = ("var h='',v2='CoinDCX',jr={d:{coin:'BEAT',stop:6.16},b:{coin:'NMR',stop:1.88,iso:true,liq:1.5}};var js=[],ji='';"
            + blk + "console.log(h);")
    open(fn, 'w', encoding='utf-8').write(code)
    r = subprocess.run([nd, fn], capture_output=True, text=True)
    out = r.stdout
    ok("the page's sentence, run: both stops, then CoinDCX closing NMR first at +150%",
       'Delta\u2019s biggest falls bet, BEAT, at +616%' in out and 'CoinDCX\u2019s biggest falls bet, NMR, at +188%' in out
       and 'carry it to +150%, before its stop, so CoinDCX would close it first' in out, out[-400:] + r.stderr[-200:])
else:
    print("  (node not found: the page's JavaScript was not run)")

print("\n4. CROSS MARGIN (C524_ISOLATED off): no isolated numbers")
cfg.C524_ISOLATED = False
y = om.C524CrossVenue(xb); y.reset(); y.run(now_ms=D0 + 30 * 60000)
jy = y.jump_risk()
ok("no `liq` / `iso` when CoinDCX is not isolated", 'liq' not in (jy.get('b') or {}) and 'iso' not in (jy.get('b') or {}), f"{jy}")
cfg.C524_ISOLATED = True

print("\n" + "=" * 66)
print(f"C557: {'ALL PASS' if not fails else str(len(fails)) + ' FAILED: ' + '; '.join(fails)}")
sys.exit(1 if fails else 0)
