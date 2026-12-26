#!/usr/bin/env python3
"""C558: the plan judges each coin's gap after GST (Round 28's G); the plain gap runs beside it as a copy.

Round 28 (research/r28_preregistration.md, pushed before it ran; research/r28_round28.txt) tested G, the 7-day gap
counted after the 18% GST on rent paid: for the direction the plain gap points, each day each leg's funding as
received, or as paid x 1.18; below zero it counts as zero. It passed every bar. The operator, 20 Dec 2026: "yes switch
now". So:
1. The rule: _c558_net / _c558_signal equal research/r28_round28.py's _s7g; with GST 0 they equal the plain gap exactly;
   the copies' _c538_signal gives the same at midnight on 7 days.
2. The plan (C524CrossVenue) uses it when C558_GST_GAP is on (the default): a coin whose gap clears 20% only when GST is
   ignored is not opened, and a held one closes; a pair whose legs are both paid is unchanged. The practice order path
   (C550) has no signal of its own: it copies the paper's book.
3. The copies: f8 / w3 / b15 count GST like the plan (each still differs in one thing); 'pg' is the rule before
   20 Dec (the plain gap), only while the plan counts GST; the log push carries c538_pg.json.
4. The daily log and the page say "gap after GST"; the page's copies card explains 'pg'.
"""
import os, io, sys, json, time, types, logging, tempfile, contextlib, importlib.util, subprocess, shutil, random
REPO = os.path.dirname(os.path.abspath(__file__))
BASE = tempfile.mkdtemp(prefix='c558_test_')
os.environ['OMEGA_BASE_PATH'] = BASE
os.environ['OMEGA_CTRL_TOKEN'] = 'c558-test-token-0123456789abcdef'
fails = []


def ok(n, c, d=''):
    print(f"  {'PASS' if c else 'FAIL'}  {n}" + (f"   {d}" if d else ''))
    if not c:
        fails.append(n)


spec = importlib.util.spec_from_file_location('om558', os.path.join(REPO, 'omega_v60_reconstructed.py'))
om = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    spec.loader.exec_module(om)
LOG = []
class _H(logging.Handler):
    def emit(self, r): LOG.append((r.levelno, r.getMessage()))
lg = logging.getLogger('OmegaV60'); lg.handlers = [_H()]; lg.propagate = False; lg.setLevel(logging.INFO)
print("=" * 66); print("C558: THE GAP AFTER GST (ROUND 28's G)"); print("=" * 66)
ok("version C558 or later", int(om._OMEGA_VERSION[1:]) >= 558)

cfg = om.Config(); cfg.PAPER_MODE = True; cfg.VENUE = 'binance'; om._c467_cfg_ref[0] = cfg
for _k, _v in om._C516_VENUE_DEFAULTS['binance'].items():
    setattr(cfg, _k, _v)
cfg.C524_XVENUE_EQUITY = 1000.0
DAY, H = 86400000, 3600000
D0 = (int(time.time() * 1000) // DAY - 6) * DAY
# Delta's FUNDING records are in percent a 4-hour settlement (6 a day); Binance's (CoinDCX's) are fractions every 8 hours
RATE = {'PAYX': 0.05, 'RECV': 0.01, 'NEGP': -0.05}           # Delta: 109.5%/yr, 21.9%/yr, -109.5%/yr
BRATE = {'PAYX': 0.0008, 'RECV': -0.0001, 'NEGP': -0.0008}  # CoinDCX: 87.6%/yr, -10.95%/yr, -87.6%/yr
PX = {c: 1.0 for c in list(RATE) + ['ZERA', 'ZERB']}
EXTRA = {f'ONLYD{j:02d}': 1.0 for j in range(20)}            # Delta-only coins (the product list needs a realistic size)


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


def fake_bn(base, path, params, tries=3):
    if path == '/fapi/v1/fundingRate' and 'symbol' in params:
        k, lo = params['symbol'][:-4], params['startTime']
        return [dict(fundingTime=t + 5, fundingRate=str(BRATE.get(k, 0.0)))
                for t in range(-(-lo // (8 * H)) * 8 * H, lo + 9 * DAY, 8 * H)]
    return None


om._c521_get = FakeDelta()
om._c516_bn_get = fake_bn
om._c541_coindcx_coins = lambda: set(PX)
om._c532_pi42_coins = lambda: set(PX)
om._c549_dcx_instr = lambda c, now=None: dict(exit_only=False, maxlev=5.0, mmr=0.015, liq_fee=0.015)
xb = types.SimpleNamespace(cfg=cfg, portfolio=om.Portfolio(cfg), _c462_state_settled=True, _c408_asset_class=lambda s: 'crypto',
                           exchange=types.SimpleNamespace(markets={}), _c482_risk_guard=lambda: {'pct': 20.0})
xe = om.C488Engine(xb); xb.c488 = xe
xe.marks = {k + '/USDT:USDT': dict(bid=v, ask=v, last=v, fr=0.0, vol=1e8) for k, v in PX.items()}
xe.refresh_marks = lambda force=False: True


def fresh():
    x = om.C524CrossVenue(xb); x.reset(); xb.c524x = x
    return x


print("\n1. THE RULE")
g = 0.18
a = om._c558_net([0.001] * 7, [-0.0005] * 7, g)
ok("both legs paid: no GST, the gap after GST = the plain gap", abs(a - 0.0015 * 365) < 1e-12, f"{a}")
a = om._c558_net([0.003] * 7, [0.0024] * 7, g)
ok("one leg pays: its rent counts x 1.18 (109.5% - 1.18 x 87.6% = 6.13%/yr)", abs(a - (0.003 - 1.18 * 0.0024) * 365) < 1e-12, f"{a}")
a = om._c558_net([0.001] * 7, [0.00095] * 7, g)
ok("the paid leg's GST outweighs the gap: it counts as zero (the pair closes)", a == 0.0, f"{a}")
a = om._c558_net([-0.003] * 7, [-0.0024] * 7, g)
ok("the mirror image (long Delta, short CoinDCX): the sign is kept, -6.13%/yr", abs(a + (0.003 - 1.18 * 0.0024) * 365) < 1e-12, f"{a}")
rng = random.Random(558)
same = True
for _ in range(300):
    days = list(range(7))
    fD = {d: rng.uniform(-0.004, 0.004) for d in days}
    fB = {d: rng.uniform(-0.004, 0.004) for d in days}
    same &= om._c558_signal(fD, fB, days, 0.0) == om._c524_signal(fD, fB, days)
ok("with GST 0 it equals the plain gap exactly (300 random weeks)", same)
ok("a missing day: None, as the plain gap", om._c558_signal({1: 0.001}, {1: 0.0, 2: 0.0}, [1, 2], g) is None)
sys.path.insert(0, os.path.join(REPO, 'research'))
import numpy as np
with contextlib.redirect_stdout(io.StringIO()):
    import r28_round28 as R28
nr = np.random.default_rng(28)
n, k = 40, 9
Dd = np.arange(n) * 86400.0 + 1.7e9
fDm, fBm = nr.normal(0, 0.002, (n, k)), nr.normal(0, 0.002, (n, k))
fDm[:, 0] = np.abs(fDm[:, 0]); fBm[:, 0] = np.abs(fBm[:, 0]) * 0.8     # a column where one leg pays every day
names = [f'C{j}' for j in range(k)]
s7g, _ = R28._s7g(Dd, names, fDm, fBm, set(names))
worst = 0.0
for j in range(k):
    dD = {float(Dd[i]): float(fDm[i, j]) for i in range(n)}
    dB = {float(Dd[i]): float(fBm[i, j]) for i in range(n)}
    for i in range(6, n):
        days = [float(Dd[r]) for r in range(i - 6, i + 1)]
        worst = max(worst, abs(om._c558_signal(dD, dB, days, 0.18) - float(s7g[i, j])))
ok("the bot's G equals the research's (research/r28_round28.py _s7g) on 306 coin-weeks", worst < 1e-12, f"largest difference {worst:.2e}")

print("\n2. THE PLAN USES IT")
x = fresh()
today = (D0 // DAY) * DAY
ok("on by default, at the books' GST on rent paid (C532_FUNDING_GST on CoinDCX)", x._c558_on() and x._c558_gst() == 0.18,
   f"{x._c558_on()} {x._c558_gst()}")
x.refresh_products(force=True)
coins, got, bm, dm, p42 = x._inputs(today)
sg = x._signals(got, coins, today)
cfg.C558_GST_GAP = False
sp = x._signals(got, coins, today)
cfg.C558_GST_GAP = True
ok("the scenario: all three clear 20%/yr on the plain gap", all(abs(sp[c]) >= 0.20 for c in RATE), str({c: round(sp[c], 4) for c in RATE}))
ok("after GST: RECV unchanged (both legs paid), PAYX and NEGP under 10% (their paid leg's GST)",
   abs(sg['RECV'] - sp['RECV']) < 1e-12 and abs(sg['PAYX']) < 0.10 and abs(sg['NEGP']) < 0.10 and sg['NEGP'] <= 0 <= sg['PAYX'],
   str({c: round(sg[c], 4) for c in RATE}))
ok("the copies' signal (records, midnight, 7 days) equals the plan's, with and without GST",
   all(abs(om._c538_signal(got[c][2], got[c][3], x.prods[c]['iv'], today // 1000, 7, x.prods[c].get('grid'), 0.18) - sg[c]) < 1e-12
       and abs(om._c538_signal(got[c][2], got[c][3], x.prods[c]['iv'], today // 1000, 7, x.prods[c].get('grid')) - sp[c]) < 1e-12
       for c in RATE))
x = fresh()
x.run(now_ms=D0 + 30 * 60000)
ok("the plan on G opens RECV only", set(x.pairs) == {'RECV'}, str(sorted(x.pairs)))
cfg.C558_GST_GAP = False
y = fresh()
y.run(now_ms=D0 + 30 * 60000)
ok("the plain gap (switch off) opens all three, as before C558", {'PAYX', 'RECV', 'NEGP'} <= set(y.pairs), str(sorted(y.pairs)))
cfg.C558_GST_GAP = True
y.last_run = ''
y.run(now_ms=D0 + DAY + 30 * 60000)
ok("switched on, the next run closes PAYX and NEGP (their gap after GST is under 10%) and keeps RECV",
   set(y.pairs) == {'RECV'} and 'PAYX (gap after GST under 10%/yr)' in (y.info.get('exited') or [])
   and 'NEGP (gap after GST under 10%/yr)' in (y.info.get('exited') or []), f"{sorted(y.pairs)} out {y.info.get('exited')}")
x2 = fresh()
LOG.clear()
x2._fail_at = 0; x2._tick_at = 0; x2.last_run = ''
x2.active = lambda: True
x2.due = lambda: True
x2.save = lambda: None
x2.tick()
msg = ' '.join(m for _, m in LOG)
ok("the daily log line says it: coins with a 7-day gap after GST >= 20%/yr", 'with a 7-day gap after GST >= 20%/yr' in msg, msg[:240])
st = x.status()
ok("the page's data says the plan counts GST (gst_gap)", st.get('gst_gap') is True)
SRC = open(os.path.join(REPO, 'omega_v60_reconstructed.py'), encoding='utf-8').read()
op = SRC.split('class C550OrderPath', 1)[1].split('\nclass ', 1)[0]
ok("the practice order path (C550) has no signal of its own: it copies the paper's book",
   '_c524_signal' not in op and '_c558_signal' not in op and '_signals(' not in op)

print("\n3. THE COPIES")
copies = {kk: om.C538TestRule(xb, kk) for kk in ('f8', 'w3', 'b15', 'pg')}
ok("the bot builds five copies, 'pg' among them", "for k in ('f8', 'w3', 'dx', 'b15', 'pg')]" in SRC)
ok("f8 / w3 / b15 count GST like the plan; 'pg' does not",
   all(copies[kk]._c558_on() for kk in ('f8', 'w3', 'b15')) and not copies['pg']._c558_on())
for t in copies.values():
    t.refresh_products(force=True)
spg, sb15 = copies['pg']._signals(got, coins, today), copies['b15']._signals(got, coins, today)
ok("'pg' judges by the plain gap, b15 by the gap after GST (the same records)",
   all(abs(spg[c] - sp[c]) < 1e-12 and abs(sb15[c] - sg[c]) < 1e-12 for c in RATE))
ok("'pg' runs exactly when the other copies do, while the plan counts GST", copies['pg'].active() == copies['f8'].active(),
   f"pg {copies['pg'].active()} f8 {copies['f8'].active()}")
cfg.C558_GST_GAP = False
f8_on = copies['f8'].active()
ok("switched off: every copy and the plan use the plain gap, and 'pg' alone is off",
   not any(t._c558_on() for t in copies.values()) and not x._c558_on() and not copies['pg'].active()
   and copies['f8'].active() == f8_on)
cfg.C558_GST_GAP = True
ts = copies['pg'].test_status()
ok("'pg' on the copies card: its name, its words, history's expectation (-$4.41 a month, ahead in 38% of months)",
   ts['name'] == 'Without the GST count' and 'GST on rent paid' in ts['plain'] and ts['month'] == -4.41 and ts['ahead'] == 38
   and copies['pg'].STATE_FILE == 'c538_pg.json', f"{ts['name']} | {ts['plain']} | {ts['month']} {ts['ahead']}")
x3 = fresh(); x3.run(now_ms=D0 + 30 * 60000)
p = copies['pg']; p.reset(save=False)
ok("'pg' starts as an exact copy of the plan's ledger as of its last run", p.copy_main() and set(p.pairs) == set(x3.pairs)
   and abs(p.eq - x3.eq) < 1e-9 and p.since == x3.last_run)
LP = open(os.path.join(REPO, 'deploy', 'omega-logpush.sh')).read()
ok("the log push carries c538_pg.json (so the monthly review can score it)", '"$REPO"/data/c538_pg.json' in LP)

print("\n4. THE PAGE")
ok("the rule's words: 'gap after GST on rent paid', and the pairs' legend",
   "'enter at a 7-day '+(xv.gst_gap?'gap after GST on rent paid':'spread')+' of 20%/yr" in SRC
   and "gap/yr = the 7-day rent gap after the 18% GST on rent paid (C558)." in SRC)
pg = SRC.split("_page473 = r" + "'" * 3, 1)[1].split("\n" + "'" * 3, 1)[0]
js = [s.split('</script>')[0] for s in pg.split('<script>')[1:]]
fn = os.path.join(BASE, 'page.js'); open(fn, 'w', encoding='utf-8').write('\n'.join(js))
nd = shutil.which('node') or '/opt/node22/bin/node'
if os.path.exists(nd):
    r = subprocess.run([nd, '--check', fn], capture_output=True, text=True)
    ok("the page's JavaScript parses (node --check)", r.returncode == 0, r.stderr[-300:])
    blk = SRC.split("  var pg=T.filter(function(t){return t.key==='pg'})[0];   /* C558 */", 1)[1].split("  var b15=", 1)[0]
    code = ("function m2(v){return '$'+Number(v).toFixed(2)};var h='',T=[{key:'pg',month:-4.41,ahead:38}];"
            "var pg=T.filter(function(t){return t.key==='pg'})[0];" + blk + "console.log(h);")
    open(fn, 'w', encoding='utf-8').write(code)
    r = subprocess.run([nd, fn], capture_output=True, text=True)
    ok("the copies card's note, run: behind by about $4.41 a month, ahead in only 4 months out of 10",
       'behind by about $4.41 a month before tax, and ahead in only 4 months out of 10' in r.stdout, r.stdout[-300:] + r.stderr[-200:])
else:
    print("  (node not found: the page's JavaScript was not run)")

print("\n" + "=" * 66)
print(f"C558: {'ALL PASS' if not fails else str(len(fails)) + ' FAILED: ' + '; '.join(fails)}")
sys.exit(1 if fails else 0)
