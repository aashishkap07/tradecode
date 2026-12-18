#!/usr/bin/env python3
"""C556 (B3): the tax statement written on the server after each daily run, the reconcile step (each exchange's own
records, read-only) and the statement's summary on the page -- the tests X1-X4 pre-registered in
reports/2026-12-15_b3_preregistration.md (pushed before the code). The exchanges are mocked; the paper ledger is the
server's own of 17 Dec 2026 (test_fixtures/c556_paper_ledger_20261217.json, the logs branch's copy).
"""
import os, io, sys, json, glob, time, stat, shutil, types, socket, logging, tempfile, subprocess, contextlib, importlib.util
REPO = os.path.dirname(os.path.abspath(__file__))
BASE = tempfile.mkdtemp(prefix='c556_test_')
os.environ['OMEGA_BASE_PATH'] = BASE
TOKEN = 'c556-test-token-0123456789abcdef'
os.environ['OMEGA_CTRL_TOKEN'] = TOKEN
fails = []


def ok(n, c, d=''):
    print(f"  {'PASS' if c else 'FAIL'}  {n}" + (f"   {d}" if d else ''))
    if not c:
        fails.append(n)


spec = importlib.util.spec_from_file_location('om556', os.path.join(REPO, 'omega_v60_reconstructed.py'))
om = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    spec.loader.exec_module(om)
LOG = []
class _H(logging.Handler):
    def emit(self, r): LOG.append((r.levelno, r.getMessage()))
lg = logging.getLogger('OmegaV60'); lg.handlers = [_H()]; lg.propagate = False; lg.setLevel(logging.INFO)
print("=" * 70); print("C556 (B3): THE TAX STATEMENT ON THE SERVER; THE RECONCILE STEP; THE PAGE"); print("=" * 70)
ok("version C556 or later", int(om._OMEGA_VERSION[1:]) >= 556)
SRC = open(os.path.join(REPO, 'omega_v60_reconstructed.py')).read()
FIX = os.path.join(REPO, 'test_fixtures', 'c556_paper_ledger_20261217.json')
tsp = importlib.util.spec_from_file_location('ts556', os.path.join(REPO, 'omega_tax_statement.py'))
ts = importlib.util.module_from_spec(tsp)
with contextlib.redirect_stdout(io.StringIO()):
    tsp.loader.exec_module(ts)
TY = om._c545_ty(time.time() * 1000)


def fresh(name):
    d = os.path.join(BASE, name); os.makedirs(d, exist_ok=True)
    om.BASE_PATH = d
    return d


def mode(p):
    return stat.S_IMODE(os.stat(p).st_mode)


def tree(p):
    out = {}
    for dp, dn, fn in os.walk(p):
        for f in fn:
            q = os.path.join(dp, f)
            out[q] = os.stat(q).st_mtime_ns
    return out


cfg = om.Config(); cfg.PAPER_MODE = True; cfg.VENUE = 'binance'; om._c467_cfg_ref[0] = cfg

# ═══ X1 ═════════════════════════════════════════════════════════════════════
print("\nX1. AFTER THE 06:00 RUN THE STATEMENT IS WRITTEN TO data/tax/ ONLY")
d1 = fresh('x1')
shutil.copy(FIX, os.path.join(d1, 'c524_xvenue.json'))
os.makedirs(os.path.join(d1, 'tax'), mode=0o700)
ID = {'name': 'Test Person Zeta', 'pan': 'ABCDE1234F'}                    # a made-up identity, as --setup would save it
json.dump(ID, open(os.path.join(d1, 'tax', 'taxpayer.json'), 'w')); os.chmod(os.path.join(d1, 'tax', 'taxpayer.json'), 0o600)
rt0 = tree(os.path.join(REPO, 'reports'))
good, line = om._c556_statement(os.path.join(d1, 'c524_xvenue.json'), '2026-12-17')
outd = os.path.join(d1, 'tax')
base = os.path.join(outd, f'ITR_TY{TY}_rent_gap_PAPER')
ok("X1: the statement runs on the server's own ledger (17 Dec) with every check passing; its one line says so",
   good and line.startswith(f'tax year {TY} (PAPER): net Rs') and 'checks OK' in line, line)
ok("X1: written into data/tax/ (the .md, .csv and .json), readable by its owner only (chmod 600)",
   all(os.path.exists(base + x) and mode(base + x) == 0o600 for x in ('.md', '.csv', '.json')),
   str({x: oct(mode(base + x)) for x in ('.md', '.csv', '.json') if os.path.exists(base + x)}))
ok("X1: nothing written under reports/ (reports/tax/ is the repository's, never the server's)",
   tree(os.path.join(REPO, 'reports')) == rt0)
js = json.load(open(base + '.json'))
mdt1 = open(base + '.md').read()
ok("X1: its edition is the day of the run; the server's .md carries the name and PAN in full, its .json figures only",
   js['edition'] == '2026-12-17' and js['checks_ok'] is True and ID['pan'] in mdt1 and ID['name'] in mdt1
   and ID['pan'] not in json.dumps(js) and ID['name'] not in json.dumps(js), str(list(js)))
CALLS = []


class _CP:
    def __init__(s, rc, out=''): s.returncode, s.stdout, s.stderr = rc, out, ''


def fake_run(args, **kw):
    CALLS.append((list(args), kw))
    return _CP(MODE_RUN[0], 'tax year 2026-27 (PAPER): net Rs 1 (gross Rs 1, expenditure Rs 0, turnover Rs 1); 1 closed, 0 open; checks OK\n')


MODE_RUN = [0]
om._C556_RUN = fake_run
bot = types.SimpleNamespace(cfg=cfg, _c462_state_settled=True, c540=None, c550=None)
xv = types.SimpleNamespace(cfg=cfg, bot=bot, STATE_FILE='c524_xvenue.json', last_run='2026-12-17')
LOG.clear()
om.C524CrossVenue._c556_after_run(xv)
a0 = CALLS[-1][0] if CALLS else []
ok("X1: after the daily run the bot runs omega_tax_statement.py on the plan's ledger with --out and --private data/tax/, "
   "--edition the day", bool(CALLS) and a0[1].endswith('omega_tax_statement.py') and a0[2] == os.path.join(d1, 'c524_xvenue.json')
   and a0[a0.index('--out') + 1] == os.path.join(d1, 'tax') and a0[a0.index('--private') + 1] == os.path.join(d1, 'tax')
   and a0[a0.index('--edition') + 1] == '2026-12-17' and '--live' not in a0 and not any('reports' in x for x in a0), str(a0))
ok("X1: ... and says so in the log", any('C556 tax statement (paper) written on the server to data/tax/: tax year' in m for _, m in LOG))
MODE_RUN[0] = 1
LOG.clear()
try:
    om.C524CrossVenue._c556_after_run(xv); raised = False
except Exception:
    raised = True
ok("X1: a statement whose checks fail is a warning, and never stops the bot", not raised
   and any(l == logging.WARNING and 'its checks did not pass: please tell me' in m for l, m in LOG))
MODE_RUN[0] = 0
n0 = len(CALLS); cfg.C556_TAX_DAILY = False
om.C524CrossVenue._c556_after_run(xv)
ok("X1: C556_TAX_DAILY False: no statement", len(CALLS) == n0)
cfg.C556_TAX_DAILY = True
i_t = SRC.index('            self._c556_after_run()                                                            # C556')
ok("X1: it runs right after the plan's daily run line (C524's tick), not in the test copies' (they have their own tick)",
   SRC.rindex("C524 cross-venue (paper, Delta vs {self.v2()})", 0, i_t) > SRC.rindex('class C524CrossVenue', 0, i_t)
   and SRC.index('class C538TestRule') > i_t and SRC.count('self._c556_after_run()') == 1)
om._C556_RUN = subprocess.run

# ═══ X2 ═════════════════════════════════════════════════════════════════════
print("\nX2. THE LOGS PUSH COPIES THE STATEMENT'S AND THE RECORDS' .json ONLY")
LP = open(os.path.join(REPO, 'deploy', 'omega-logpush.sh')).read()
blk = LP[LP.index('# >>> C556 copy'):LP.index('# <<< C556 copy')]
R2 = tempfile.mkdtemp(prefix='c556_repo_'); W2 = tempfile.mkdtemp(prefix='c556_wt_')
os.makedirs(os.path.join(R2, 'data', 'tax')); os.makedirs(os.path.join(W2, 'logs'))
for f in (f'ITR_TY{TY}_rent_gap_PAPER.md', f'ITR_TY{TY}_rent_gap_PAPER.csv', f'ITR_TY{TY}_rent_gap_PAPER.json',
          f'ITR_TY{TY}_rent_gap_LIVE.md', f'ITR_TY{TY}_rent_gap_LIVE.json', f'xrec_TY{TY}.json', 'taxpayer.json'):
    open(os.path.join(R2, 'data', 'tax', f), 'w').write('{}')
for f in ('c550_orders.json', 'c550_dry.json', 'api_keys.json', 'alerts.json', 'heartbeat.json'):
    open(os.path.join(R2, 'data', f), 'w').write('{}')
r = subprocess.run(['bash', '-c', blk], env=dict(os.environ, REPO=R2, WT=W2), capture_output=True, text=True)
got_tax = sorted(os.listdir(os.path.join(W2, 'logs', 'tax')))
got = sorted(x for x in os.listdir(os.path.join(W2, 'logs')) if x != 'tax')
ok("X2: from data/tax/ only the statements' .json and the records' .json are copied -- no .md, no .csv, no taxpayer.json",
   r.returncode == 0 and got_tax == sorted([f'ITR_TY{TY}_rent_gap_LIVE.json', f'ITR_TY{TY}_rent_gap_PAPER.json', f'xrec_TY{TY}.json']),
   str(got_tax) + r.stderr)
ok("X2: the dry order path's book goes too (c550_orders.json, c550_dry.json); no key file does",
   got == ['c550_dry.json', 'c550_orders.json'], str(got))
ok("X2: the script still parses, and its scrub covers taxpayer.json, alerts.json and heartbeat.json",
   subprocess.run(['bash', '-n', os.path.join(REPO, 'deploy', 'omega-logpush.sh')]).returncode == 0
   and '"$TAXP_JSON" "$WT/logs"' in LP and '/alerts.json" "${OMEGA_BASE_PATH:-$REPO/data}/heartbeat.json"' in LP)
S2 = tempfile.mkdtemp(prefix='c556_scrub_')
TOK = '7712345678:AAHtestTOKENvalue_shouldNEVERbeLOGGED-x9'
json.dump({'telegram': {'token': TOK, 'chat_id': '-1004455667788'}}, open(os.path.join(S2, 'alerts.json'), 'w'))
os.makedirs(os.path.join(S2, 'logs')); open(os.path.join(S2, 'logs', 'x.log'), 'w').write(f'oops {TOK} -1004455667788\n')
rr = subprocess.run([sys.executable, os.path.join(REPO, 'deploy', 'omega-scrub-keys.py'), os.path.join(S2, 'alerts.json'),
                     os.path.join(S2, 'logs')], capture_output=True, text=True)
body = open(os.path.join(S2, 'logs', 'x.log')).read()
ok("X2: the scrubber redacts an alerts.json token and chat id from a log line (C555's file format)",
   rr.returncode == 0 and TOK not in body and '-1004455667788' not in body and body.count('<KEY-REDACTED>') == 2, body)

# ═══ X3 ═════════════════════════════════════════════════════════════════════
print("\nX3. THE RECONCILE READER: EACH EXCHANGE'S OWN RECORDS, READ-ONLY, IN load_xrec's SCHEMA")
TOUCHED = []
def _no_net(*a, **k):
    TOUCHED.append((a, k))
    raise AssertionError('a real network call was attempted')
om.requests.get = om.requests.post = om.requests.request = om.requests.delete = _no_net


class _R:
    def __init__(s, js, code=200): s.status_code, s._js = code, js
    def json(s): return s._js


def public(url, params=None, timeout=None):
    if url.endswith('/v2/settings'):
        return _R({'result': {'fiat_to_usd': {'asset_to_fiat_value': 85}}})
    if url.endswith('/futures/data/conversions'):
        return _R([{'symbol': 'USDTINR', 'margin_currency_short_name': 'INR', 'conversion_price': 88.0}])
    raise AssertionError('unexpected public read ' + url)


om._C550_PUBLIC = public
t0, t1 = om._c556_ty_bounds(TY)
NOW = int(time.time() * 1000)
REQ = []
DROWS = {}                                     # the Delta rows, by page cursor
CROWS = {}                                     # CoinDCX's rows, by page


def http_get(url, data=None, headers=None, timeout=None):
    REQ.append(('GET', url))
    path = '/' + url.split('://', 1)[1].split('/', 1)[1].split('?', 1)[0]
    if 'delta.exchange' in url and path == '/v2/wallet/transactions':
        q = dict(x.split('=', 1) for x in url.split('?', 1)[1].split('&'))
        assert int(q['start_time']) == t0 * 1000 and int(q['end_time']) < t1 * 1000, q   # the tax year's window, never past it
        cur = q.get('after', 'p1')
        rows, nxt = DROWS.get(cur, ([], None))
        return _R({'success': True, 'result': rows, 'meta': {'after': nxt}})
    if 'coindcx' in url and path == '/exchange/v1/derivatives/futures/wallets':
        return _R([])
    return _R({'success': False, 'error': {'code': 'unexpected'}}, 404)


def http_post(url, data=None, headers=None, timeout=None):
    REQ.append(('POST', url))
    path = '/' + url.split('://', 1)[1].split('/', 1)[1].split('?', 1)[0]
    if path == '/exchange/v1/derivatives/futures/positions/transactions':
        b = json.loads(data)
        assert b['stage'] == 'all' and b['size'] == '100', b
        return _R(CROWS.get(int(b['page']), []))
    return _R({'status': 'error', 'message': 'unexpected'}, 404)


om._C540_HTTP_GET, om._C540_HTTP_POST = http_get, http_post
rbot = types.SimpleNamespace(cfg=cfg, c524x=None)
c = om.C540ReadOnly(rbot)
KEYS = ('DKEY-c556-zq', 'DSEC-c556-zq', 'BKEY-c556-zq', 'BSEC-c556-zq')
c.keys = {'delta_india': KEYS[:2], 'coindcx': KEYS[2:]}
ti = lambda k: t0 + 86400000 * (10 + k)        # dates inside the tax year (before now)
D = lambda typ, amt, k, bal=0.0, cur='USD': dict(transaction_type=typ, amount=str(amt), balance=str(bal), asset_symbol=cur,
                                                created_at=f"{om.datetime.utcfromtimestamp(ti(k) / 1000).isoformat()}Z")
DROWS = {'p1': ([D('cashflow', 2.00, 1), D('cashflow', -0.50, 2), D('funding', 0.30, 3), D('funding', -0.10, 4),
                 D('commission', -0.12, 5), D('commission_rebate', 0.02, 6)], 'p2'),
         'p2': ([D('deposit', 600, 0), D('withdrawal', -50, 7), D('liquidation_fee', -0.30, 8), D('conversion', 5, 9),
                 D('funding', 85.0, 9, cur='INR')], None)}
C = lambda stage, amt, fee, k, pin=1.0, when=None: dict(stage=stage, amount=amt, fee_amount=fee, price_in_inr=pin,
                                                        created_at=when if when is not None else ti(k), pair='B-AAA_USDT')
page1 = [C('funding', -0.20, 0.0, 1 + j % 5) for j in range(97)] + [C('exit', 150.0, 2.36, 2), C('default', 0.0, 2.36, 1),
                                                                   C('exit', 1.5, 0.02, 3, pin=88.0)]
CROWS = {1: page1, 2: [C('liquidation', -40.0, 5.0, 4), C('funding', 3.0, 0.0, 5), C('exit', 99.0, 1.0, 0, when=t0 - 86400000)]}
x = c.xrec(TY, now_ms=NOW)
dl, cx = x.get('Delta', {}), x.get('CoinDCX', {})
exp_d = dict(realised=round(1.5 * 85, 2), funding=round(0.2 * 85 + 85.0, 2), fees=round((-0.12 + 0.02 - 0.30) * 85, 2),
             deposits=600 * 85.0, withdrawals=-50 * 85.0)
exp_c = dict(funding=round(-0.20 * 97 + 3.0, 2), realised=round(150.0 + 0.0 + 1.5 * 88.0 - 40.0, 2),
             fees=round(-(2.36 + 2.36 + 0.02 * 88.0 + 5.0), 2))
ok("X3: Delta: cashflow = realised, funding, commission + liquidation fee + rebate = fees, deposits, withdrawals -- dollars "
   "x Rs 85, rupee rows as they are; a conversion row in none", all(abs(dl.get(k, 1e9) - v) < 1e-6 for k, v in exp_d.items())
   and dl.get('n') == 11 and dl.get('complete') is True, str({k: dl.get(k) for k in exp_d}))
ok("X3: CoinDCX: funding apart, the rest realised, fee_amount as the fees (negative); its rupees as they are and a "
   "USDT row x its price_in_inr (88), as C551 converts", all(abs(cx.get(k, 1e9) - v) < 1e-6 for k, v in exp_c.items())
   and cx.get('n') == 102 and cx.get('complete') is True, str({k: cx.get(k) for k in exp_c}))
ok("X3: every page read (Delta's cursor followed; CoinDCX's pages until a short one); last year's record left out",
   sum(1 for m, u in REQ if 'wallet/transactions' in u) == 2 and sum(1 for m, u in REQ if 'positions/transactions' in u) == 2)
ok("X3: load_xrec's schema: made, source; per exchange realised, funding, fees, deposits, withdrawals, balance_ye "
   "(none until the year is over)", {'made', 'source', 'Delta', 'CoinDCX'} <= set(x)
   and {'realised', 'funding', 'fees', 'deposits', 'withdrawals', 'balance_ye'} <= set(dl)
   and {'realised', 'funding', 'fees', 'deposits', 'withdrawals', 'balance_ye'} <= set(cx) and dl['balance_ye'] is None)
ok("X3: read-only: Delta by GET on its read list only; CoinDCX by POST to its read list only",
   all((m == 'GET' and 'delta.exchange' in u and '/v2/wallet/transactions' in u) or
       (m == 'POST' and 'coindcx' in u and u.endswith('/exchange/v1/derivatives/futures/positions/transactions')) for m, u in REQ)
   and all(p in om._C540_READ_PATHS['delta_india'] for p in ('/v2/wallet/transactions',))
   and '/exchange/v1/derivatives/futures/positions/transactions' in om._C540_READ_PATHS['coindcx'], str(REQ[:3]))
y_end = om.C540ReadOnly(rbot); y_end.keys = {'delta_india': ('dk', 'ds')}
DROWS = {'p1': ([D('deposit', 600, 0, bal=600.0), D('cashflow', 2.0, 300, bal=612.5)], None)}
NOW_SAVED = NOW; NOW = t1 + 5 * 86400000
xe = y_end.xrec(TY, now_ms=NOW)
ok("X3: once the year is over, Delta's balance after its last transaction of the year is the 31 March balance",
   xe['Delta']['balance_ye'] == round(612.5 * 85, 2) and xe['through'] == 'the year end', str(xe['Delta']))
NOW = NOW_SAVED
# section 10: the exchange's own figures beside the journal's -- within Rs 10 agrees, beyond it does not
fresh('x3')
LED = json.load(open(FIX))
LED['journal'] = [r_ for r_ in LED['journal'] if r_.get('t') == 'close'][:3]
for r_ in LED['journal']:
    r_['carry'] = None
LED['pairs'] = {}
o0 = ts.build(LED, TY, True, 85.0)
V = o0['venue']
mine = {v: dict(realised=V[v]['price'] * 85, funding=(V[v]['rent_in'] + V[v]['rent_out'] + V[v]['rent_gst']) * 85,
                fees=-(V[v]['fee'] + V[v]['fee_gst']) * 85) for v in ('Delta', 'CoinDCX')}
DROWS = {'p1': ([dict(transaction_type='cashflow', amount=str((mine['Delta']['realised'] + 4.0) / 85), balance='0',
                      asset_symbol='USD', created_at=ti(1)),
                 dict(transaction_type='funding', amount=str(mine['Delta']['funding'] / 85), balance='0', asset_symbol='USD',
                      created_at=ti(2)),
                 dict(transaction_type='commission', amount=str(mine['Delta']['fees'] / 85), balance='0', asset_symbol='USD',
                      created_at=ti(3))], None)}
CROWS = {1: [C('exit', mine['CoinDCX']['realised'] + 50.0, -mine['CoinDCX']['fees'], 1),
             C('funding', mine['CoinDCX']['funding'], 0.0, 2)]}
REQ.clear()
done = c.write_xrec(now_ms=int(time.time() * 1000))
xp = os.path.join(om.BASE_PATH, 'tax', f'xrec_TY{TY}.json')
ok("X3: written to data/tax/xrec_TY<year>.json, owner-only (chmod 600), where the live statement looks for it",
   os.path.exists(xp) and mode(xp) == 0o600 and ts.load_xrec(xp) == done[0][1] and done[0][0] == TY)
o1 = ts.build(LED, TY, True, 85.0, xrec=ts.load_xrec(xp))
rows = {(r_['venue'], r_['what']): r_ for r_ in o1['xrec']}
ok("X3: section 10: Delta's realised Rs 4 off -> agrees; CoinDCX's Rs 50 off -> does not; the rest agree",
   rows[('Delta', 'price differences realised')]['ok'] and not rows[('CoinDCX', 'price differences realised')]['ok']
   and sum(1 for r_ in o1['xrec'] if r_['ok']) == len(o1['xrec']) - 1 and len(o1['xrec']) == 6,
   str([(k, round(v['mine'] - v['theirs'], 2), v['ok']) for k, v in rows.items()]))
md, cv_, okc = ts.write(LED, o1, TY, True, 85.0, os.path.join(om.BASE_PATH, 'tax'), 'x3', 'now')
mdt = open(md).read()
ok("X3: ... and the statement prints them so: 'yes' where they agree, '**NO — explained below**' where they do not",
   '| Delta | price differences realised |' in mdt and '| CoinDCX | price differences realised |' in mdt
   and mdt.count('**NO — explained below**') == 1)
log_all = ' | '.join(m for _, m in LOG)
ok("X3: the log names each exchange's record count and figures, never a key", "C556 the exchanges' own records for" in log_all
   and not any(k in log_all for k in KEYS) and 'Delta 3 record(s)' in log_all and 'CoinDCX 2 record(s)' in log_all,
   log_all[-300:])
c0 = om.C540ReadOnly(rbot); c0.keys = {'delta_india': ('dk', 'ds'), 'coindcx': ('bk', 'bs')}
DROWS, CROWS = {'p1': ([], None)}, {1: []}
x0 = c0.xrec(TY, now_ms=int(time.time() * 1000))
ok("X3: the dry run reads the real (empty) accounts: no records, every figure 0",
   x0['Delta']['n'] == 0 and x0['CoinDCX']['n'] == 0 and all(x0['Delta'][k] == 0 for k in ('realised', 'funding', 'fees'))
   and all(x0['CoinDCX'][k] == 0 for k in ('realised', 'funding', 'fees')))
ok("X3: an exchange without keys is left out (not read)", 'CoinDCX' not in om.C540ReadOnly.xrec(
    types.SimpleNamespace(keys={'delta_india': ('a', 'b')}, cfg=cfg, _xrec_delta=lambda *a: dict(n=0), _xrec_dcx=None), TY))

# ═══ X4 ═════════════════════════════════════════════════════════════════════
print("\nX4. THE PAGE SHOWS SECTION 3'S SUMMARY")
om.requests.get = om.requests.post = om.requests.request = om.requests.delete = _no_net
SNAP = os.path.join(REPO, 'research', 'c527_snapshot')
d4 = fresh('x4')
for f_ in glob.glob(os.path.join(SNAP, 'c*.json')):
    shutil.copy(f_, d4)
cfg.C532_XV_VENUE = 'pi42'
om._c532_pi42_coins = lambda: None
L_ = lambda f: json.load(open(os.path.join(SNAP, f + '.json')))
PX = L_('prices'); bk0 = L_('c488_book')
pf = om.Portfolio(cfg)
cash = bk0['born']['eq'] + sum(c_['pnl'] for c_ in bk0['closed']) + sum(p['funding'] - p['fees'] + p['realized'] for p in bk0['book'].values())
pf.equity = pf.available_balance = cash
pbot = types.SimpleNamespace(cfg=cfg, portfolio=pf, _c462_state_settled=True, _c408_asset_class=lambda s: 'crypto',
                             exchange=types.SimpleNamespace(markets={}, get_current_price=lambda s: None),
                             _c482_risk_guard=lambda: {'pct': 20.0, 'month_eq0': 500.0, 'month_budget': 100.0, 'month_used': 0.0,
                                                       'day_cap': 25.0, 'day_used': 0.0, 'halt': ''},
                             _c504_data_health=lambda now=None: {'ok': True, 'bits': [], 'late': [], 'keys': []})
e = om.C488Engine(pbot); pbot.c488 = e; pf._c488 = e; e.load()
pf.get_live_equity = lambda ex: pf.equity + e.unrealized()
pf.session_start_equity = 500.0; pf.positions = om.PositionsManager()
for a_, k_ in (('c501v', 'C501Savings'), ('c501s', 'C501Spot'), ('c490', 'C490Carry'), ('c521d', 'C521Delta'), ('c521b', 'C521Bfusd'),
               ('c524x', 'C524CrossVenue'), ('c530p', 'C530Pendle'), ('c489', 'C489Shadow'), ('c501k', 'C501Allostatic'),
               ('c510t', 'C510Tournament')):
    setattr(pbot, a_, getattr(om, k_)(pbot))
pbot.c538 = []
NOWs = time.time()
e.marks = {om.C488Engine._ccxt(s): dict(bid=b_, ask=a2, last=(b_ + a2) / 2, fr=0.0, vol=1e9) for s, (b_, a2) in PX['perp'].items()}
e._marks_at = NOWs
pbot.c501s.bk = {s: (b_, a2) for s, (b_, a2) in PX['spot'].items()}; pbot.c501s._book_at = NOWs
de = pbot.c521d
de.marks = {s: dict(mark=m_, bid=b_ or m_, ask=a2 or m_, fr=0.0) for s, (m_, b_, a2) in PX['delta'].items()}
de._marks_at = NOWs
e.refresh_marks = lambda force=False: True
de.refresh_marks = lambda force=False: True
pbot.c501s.book = lambda force=False: pbot.c501s.bk
fbot = types.SimpleNamespace(cfg=cfg, portfolio=pf, c488=e, c501s=pbot.c501s, c501v=pbot.c501v, c501k=pbot.c501k,
                             c489=pbot.c489, c490=pbot.c490, c510t=pbot.c510t, c521b=pbot.c521b, c521d=de, c524x=pbot.c524x,
                             c530p=pbot.c530p, c538=pbot.c538,
                             mode_mgr=types.SimpleNamespace(mode=types.SimpleNamespace(value='normal')), exchange=pbot.exchange,
                             _c467_day_barrier=lambda: {'pnl': 0.0, 'limit': 9.0, 'used': 0.0, 'frac': 0.0},
                             _c482_risk_guard=pbot._c482_risk_guard, _c504_data_health=pbot._c504_data_health)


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
        G = dict(t=pg.inner_text('#s-tax'), m=pg.inner_text('#s-months'),
                 order=pg.evaluate("Array.from(document.querySelectorAll('#simple section h2')).map(function(h){return h.textContent})"),
                 W=pg.evaluate('document.documentElement.scrollWidth'))
        br.close()
    return G, errs


try:
    allerr = []
    G0, er = page(); allerr += er
    ok("X4: before the first statement: 'appears after the next 06:00 run'", 'appears after the next 06:00 run' in G0['t'], G0['t'])
    shutil.copy(FIX, os.path.join(d4, 'c524_xvenue_server.json'))
    good, line = om._c556_statement(os.path.join(d4, 'c524_xvenue_server.json'), '2026-12-17')
    J = json.load(open(os.path.join(d4, 'tax', f'ITR_TY{TY}_rent_gap_PAPER.json')))
    pl = J['itr']['pl_no_accounts_speculative']
    G, er = page(); allerr += er
    T = G['t']
    inr = lambda v: ('−' if round(v) < 0 else '') + '₹' + f"{abs(round(v)):,}"
    ok("X4: a section 'Your tax statement, this tax year', right after the months",
       G['order'][:3] == ['Your money (your plan)', 'Month by month, before and after tax', 'Your tax statement, this tax year'],
       str(G['order'][:4]))
    ok("X4: section 3's lines with the statement's own figures: A turnover, B gross profit, C costs, D net, and the tax",
       all(s_ in T for s_ in ('A. Turnover', 'B. Gross profit', 'C. Costs', 'D. Net income from the business', 'Tax on it at 31.2%'))
       and inr(pl['turnover']) in T and inr(pl['gross_profit']) in T and inr(pl['net']) in T and inr(J['tax']) in T
       and f"tax year {TY}" in T, f"{T[:420]} || {pl} tax {J['tax']}")
    ok("X4: it says every position agrees, that this is section 3 written this morning (17 Dec), and that the name and PAN "
       "stay on the server", 'Every position in it agrees' in T and '17 Dec' in T and 'stays on the server' in T, T[-300:])
    ok("X4: no codes or jargon (C55x, UTC, ledger, ITR field names)", not any(w in T for w in ('C55', 'UTC', 'ledger', 'Schedule BP')))
    ok("X4: 412 px wide (a phone): nothing overflows", G['W'] <= 412, str(G['W']))
    ok("X4: no JavaScript errors", not allerr, '; '.join(allerr)[:300])
except Exception as ex:
    import traceback; traceback.print_exc()
    ok("X4: page check ran", False, f"{type(ex).__name__}: {ex}")

ok("not one real network call (the statement runs locally; the exchanges are mocked)", not TOUCHED, str(TOUCHED[:1]))
print("\n" + "=" * 70)
print(f"C556: {'ALL PASS' if not fails else str(len(fails)) + ' FAIL'}")
for f in fails:
    print("   -", f)
shutil.rmtree(BASE, ignore_errors=True)
sys.exit(1 if fails else 0)
