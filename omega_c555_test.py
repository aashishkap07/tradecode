#!/usr/bin/env python3
"""C555 (B3): phone alerts and the outside dead-man's switch -- the tests A1-A5 pre-registered in
reports/2026-12-15_b3_preregistration.md (pushed before the code). Telegram and the heartbeat service are mocked;
no real request is ever made.
"""
import os, io, sys, json, time, types, logging, tempfile, contextlib, importlib.util
REPO = os.path.dirname(os.path.abspath(__file__))
BASE = tempfile.mkdtemp(prefix='c555_test_')
os.environ['OMEGA_BASE_PATH'] = BASE
os.environ['OMEGA_CTRL_TOKEN'] = 'c555-test-token-0123456789abcdef'
fails = []


def ok(n, c, d=''):
    print(f"  {'PASS' if c else 'FAIL'}  {n}" + (f"   {d}" if d else ''))
    if not c:
        fails.append(n)


spec = importlib.util.spec_from_file_location('om555', os.path.join(REPO, 'omega_v60_reconstructed.py'))
om = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    spec.loader.exec_module(om)
LOG = []
class _H(logging.Handler):
    def emit(self, r): LOG.append((r.levelno, r.getMessage()))
lg = logging.getLogger('OmegaV60'); lg.handlers = [_H()]; lg.propagate = False; lg.setLevel(logging.INFO)
print("=" * 70); print("C555 (B3): PHONE ALERTS AND THE OUTSIDE DEAD-MAN'S SWITCH"); print("=" * 70)
ok("version C555 or later", int(om._OMEGA_VERSION[1:]) >= 555)
SRC = open(os.path.join(REPO, 'omega_v60_reconstructed.py')).read()

TOUCHED = []
def _no_net(*a, **k):
    TOUCHED.append((a, k))
    raise AssertionError('a real network call was attempted')
om.requests.get = om.requests.post = om.requests.request = om.requests.delete = _no_net
om._C550_HTTP = _no_net


class _R:
    def __init__(s, code): s.status_code = code
    def json(s): return {'ok': s.status_code == 200}


SENT, PINGS, MODE = [], [], {'send': 200, 'ping': 200}


def fake_send(url, data=None, timeout=None):
    if MODE['send'] == 'raise':
        raise ConnectionError('telegram down')
    if MODE['send'] == 200:
        SENT.append((url, dict(data or {})))
    return _R(MODE['send'])


def fake_ping(url, timeout=None):
    if MODE['ping'] == 'raise':
        raise ConnectionError('service down')
    PINGS.append(url)
    return _R(MODE['ping'])


om._C555_HTTP, om._C555_PING = fake_send, fake_ping
TOKEN = '7712345678:AAHtestTOKENvalue_shouldNEVERbeLOGGED-x9'
CHAT = '-1004455667788'
HB = 'https://hc-ping.com/0f1e2d3c-4b5a-6978-8796-a5b4c3d2e1f0'
cfg = om.Config()
bot = types.SimpleNamespace(cfg=cfg)


def fresh(name):
    d = os.path.join(BASE, name); os.makedirs(d, exist_ok=True)
    om.BASE_PATH = d
    return d


def write600(name, obj, mode=0o600):
    p = os.path.join(om.BASE_PATH, name)
    json.dump(obj, open(p, 'w'))
    os.chmod(p, mode)
    return p


def texts():
    return [d.get('text', '') for u, d in SENT]


def detach(a):
    logging.getLogger('OmegaV60').removeHandler(a._handler)


L_MOVE = ("🛑 C529 cross-venue (paper): the Delta side is at $240.00, 48% of its $500.00 (leverage 3.1x) -- no reserve: LIVE, "
          "move $130.00 from CoinDCX to Delta NOW (do not wait for the daily run)")
L_ALERT = "🚨 C550 ALERT: (dry) BBB: the CoinDCX leg is gone (liquidated) -- closing the twin at once"
L_TRIM = ("   \U0001f500 C524 cross-venue (paper, Delta vs CoinDCX) 2026-12-16: day +1.23 -> $1,081.76 (+8.18%) | 10 pairs, 31 "
          "of 60 coins with a 7-day spread >= 20%/yr | trimmed (1.5x the target): UP0 100->62 contracts ($160 > 1.5 x $100) "
          "| held back (6 already face that way): XYZ")
L_KILL = "🚨 C550 ALERT: (dry) THE KILL SWITCH: cancelling every order and closing every leg on both exchanges"
L_TRIM2 = "   \U0001f9fe C550 (dry) AAA: trimmed as the paper -- CoinDCX sell 16 (of 41), then Delta reduce-only 20 of 20 contracts"
L_PLAIN = "   \U0001f500 C524 cross-venue (paper, Delta vs CoinDCX) 2026-12-16: day +1.23 -> $1,081.76 (+8.18%) | 10 pairs"

# ═══ A1 ═════════════════════════════════════════════════════════════════════
print("\nA1. NO data/alerts.json: THE LOG ONLY, AND HOW TO SET IT UP")
fresh('a1')
a = om.C555Alerts(bot)
LOG.clear()
om.logger.warning(L_ALERT)
a.tick(now=1000.0)
log1 = ' | '.join(m for _, m in LOG)
ok("A1: nothing is sent; the alert line stays in the log", not SENT and L_ALERT in log1)
ok("A1: the log says how to set the channel up (Telegram bot, data/alerts.json, chmod 600)",
   'C555 phone alerts are off: data/alerts.json is not there' in log1 and '@BotFather' in log1 and 'chmod 600' in log1, log1[-260:])
detach(a)

# ═══ A2 ═════════════════════════════════════════════════════════════════════
print("\nA2. WITH IT: ONE MESSAGE EACH, DE-DUPLICATED, A FAILED SEND NEVER STOPS THE BOT")
fresh('a2')
write600('alerts.json', {'telegram': {'token': TOKEN, 'chat_id': CHAT}})
a = om.C555Alerts(bot)
SENT.clear(); LOG.clear()
t0 = 10000.0
a.tick(now=t0)
ok("A2: one test message on set-up, to the chat in the file, through the bot's sendMessage",
   len(SENT) == 1 and 'test message' in texts()[0] and SENT[0][1]['chat_id'] == CHAT
   and SENT[0][0].endswith('/sendMessage') and 'phone alerts are on: the test message was sent' in ' '.join(m for _, m in LOG))
a2 = om.C555Alerts(bot)                                 # a restart: the same set-up sends no second test message
a2.tick(now=t0 + 1)
ok("A2: the test message is sent once per set-up (not at every restart)", len(SENT) == 1)
detach(a2)
SENT.clear()
for line in (L_MOVE, L_ALERT, L_TRIM, L_KILL, L_TRIM2, L_PLAIN):
    (om.logger.warning if 'ALERT' in line or 'NOW' in line else om.logger.info)(line)
a.tick(now=t0 + 10)
tx = texts()
ok("A2: 'move money NOW', a C550 ALERT, a trim (paper), the kill switch and the order path's trim: one message each; a "
   "plain line none", len(SENT) == 5 and tx[0].startswith('OMEGA move money:') and tx[1].startswith('OMEGA order path:')
   and tx[2].startswith('OMEGA trim (paper): Paper: trimmed (1.5x the target): UP0 100->62') and 'held back' not in tx[2]
   and tx[3].startswith('OMEGA kill switch:') and tx[4].startswith('OMEGA trim:'), str(tx))
SENT.clear()
om.logger.warning(L_ALERT.replace('BBB', 'BBB'))
om.logger.warning("🚨 C550 ALERT: (dry) BBB: the CoinDCX leg is gone (liquidated) -- closing the twin at once")
a.tick(now=t0 + 70)
ok("A2: the same alert again within 10 minutes: not sent again", not SENT)
om.logger.warning(L_MOVE.replace('$130.00', '$131.50').replace('$240.00', '$238.10'))
a.tick(now=t0 + 80)
ok("A2: ... nor with its numbers changed (the numbers are masked for the comparison)", not SENT)
om.logger.warning(L_ALERT)
a.tick(now=t0 + 10 + 601)
ok("A2: after 10 minutes the same alert is sent again", len(SENT) == 1 and 'BBB' in texts()[0])
SENT.clear(); LOG.clear()
MODE['send'] = 401
om.logger.warning("🚨 C550 ALERT: (dry) CCC: the Delta leg is gone (emergency stop) -- closing the twin at once")
try:
    a.tick(now=t0 + 2000); raised = False
except Exception:
    raised = True
MODE['send'] = 'raise'
om.logger.warning("🚨 C550 ALERT: (dry) DDD: the Delta leg is gone (emergency stop) -- closing the twin at once")
try:
    a.tick(now=t0 + 2010); raised = raised or False
except Exception:
    raised = True
MODE['send'] = 200
lg_ = ' | '.join(m for _, m in LOG)
ok("A2: a send that fails (HTTP 401, or Telegram not reached) never stops the bot; it is said once an hour",
   not raised and 'C555 a phone alert could not be sent (HTTP 401)' in lg_ and lg_.count('could not be sent') == 1, lg_[-200:])

# ═══ A3 ═════════════════════════════════════════════════════════════════════
print("\nA3. THE TOKEN AND THE CHAT ID: NEVER IN A LOG LINE OR A PYTHON LINE; chmod 600 OR REFUSED")
all_log = ' | '.join(m for _, m in LOG)
ok("A3: neither the token nor the chat id is in any log line (sends, failures and set-up included)",
   TOKEN not in all_log and CHAT not in all_log and TOKEN.split(':')[1] not in all_log)
ok("A3: ... nor in any Python line", TOKEN not in SRC and CHAT not in SRC and 'hc-ping.com/0f1e' not in SRC)
detach(a)
fresh('a3')
write600('alerts.json', {'telegram': {'token': TOKEN, 'chat_id': CHAT}}, mode=0o644)
a = om.C555Alerts(bot)
SENT.clear(); LOG.clear()
om.logger.warning(L_ALERT)
a.tick(now=50000.0)
lg_ = ' | '.join(m for _, m in LOG)
ok("A3: a file readable by other users is refused: nothing is sent, and the log says to chmod 600 it",
   not SENT and 'is readable by other users -- refused; run: chmod 600' in lg_ and TOKEN not in lg_, lg_[-220:])
detach(a)

# ═══ A4 ═════════════════════════════════════════════════════════════════════
print("\nA4. THE DEAD-MAN'S SWITCH: A PING EVERY 5 MINUTES")
fresh('a4')
a = om.C555Alerts(bot)
PINGS.clear(); LOG.clear()
a.tick(now=1e6)
lg_ = ' | '.join(m for _, m in LOG)
ok("A4: no data/heartbeat.json: no ping, and the log says how (healthchecks.io, data/heartbeat.json, chmod 600)",
   not PINGS and "the dead-man's switch is off" in lg_ and 'healthchecks.io' in lg_ and 'chmod 600' in lg_)
write600('heartbeat.json', {'url': HB})
a._ping_at = 0.0
LOG.clear()
for t in (1e6, 1e6 + 120, 1e6 + 299, 1e6 + 300, 1e6 + 450, 1e6 + 600):
    a.tick(now=t)
ok("A4: pinged at 0, 300 and 600 seconds -- every 5 minutes, not more", len(PINGS) == 3 and set(PINGS) == {HB}, str(len(PINGS)))
lg_ = ' | '.join(m for _, m in LOG)
ok("A4: it says once that the switch is on, never its address", "the dead-man's switch is on" in lg_
   and lg_.count("switch is on") == 1 and 'hc-ping' not in lg_ and HB not in lg_)
LOG.clear()
MODE['ping'] = 'raise'
try:
    a.tick(now=1e6 + 900); a.tick(now=1e6 + 1200); raised = False
except Exception:
    raised = True
MODE['ping'] = 503
try:
    a.tick(now=1e6 + 1500); raised = raised or False
except Exception:
    raised = True
MODE['ping'] = 200
lg_ = ' | '.join(m for _, m in LOG)
ok("A4: a failed ping (not reached, or HTTP 503) never stops the bot, is said once an hour, without the address",
   not raised and 'C555 the heartbeat ping failed (not reached (ConnectionError))' in lg_ and lg_.count('ping failed') == 1
   and HB not in lg_ and 'hc-ping' not in lg_, lg_[-200:])
detach(a)
fresh('a4b')
write600('heartbeat.json', {'url': HB}, mode=0o640)
a = om.C555Alerts(bot)
PINGS.clear(); LOG.clear()
a.tick(now=2e6)
ok("A4: a heartbeat file readable by others is refused too", not PINGS and 'readable by other users' in ' '.join(m for _, m in LOG))
detach(a)

# ═══ A5 ═════════════════════════════════════════════════════════════════════
print("\nA5. THE DRY RUN'S ACCOUNT CHECK EVERY 5 MINUTES; THE PAPER'S STAYS HOURLY")
fresh('a5')
MARG = [240.0, 760.0]
xv = types.SimpleNamespace(pairs={}, last_run='', closed=[], prods={}, info={}, eq=1000.0,
                           margins=lambda: {'d': dict(eq=MARG[0], start=500.0), 'b': dict(eq=MARG[1], start=500.0)})
pbot = types.SimpleNamespace(cfg=cfg, c524x=xv, c488=None, _c462_state_settled=True, c521d=types.SimpleNamespace(marks={}),
                             c540=types.SimpleNamespace(snap={}))
om._C550_PUBLIC = lambda url, params=None, timeout=None: (_ for _ in ()).throw(OSError('no rates in this test'))
p = om.C550OrderPath(pbot)
p._booted = True
calls = []
_ac = p.account_check
p.account_check = lambda: (calls.append(1), _ac())[1]
for t in (5e6, 5e6 + 60, 5e6 + 299, 5e6 + 300, 5e6 + 400, 5e6 + 600):
    p.tick(now=t)
ok("A5: the order path's account check runs every 5 minutes (C555_ACCT_S 300)", len(calls) == 3 and cfg.C555_ACCT_S == 300,
   str(len(calls)))
LOG.clear(); p._said.clear()
r = _ac()
lg_ = ' | '.join(m for _, m in LOG)
ok("A5: Delta $240 against the CURRENT half $500 (48%): 'move money NOW' as an order-path alert -- which goes to the phone",
   r['d']['level'] == 'move' and any(l == logging.WARNING and 'C550 ALERT' in m and 'move $260.00 from CoinDCX to Delta India NOW'
                                     in m for l, m in LOG), lg_[-240:])
LOG.clear()
_ac()
ok("A5: ... once a day (the next check says nothing new)", not any('NOW' in m for _, m in LOG))
MARG[:] = [600.0, 400.0]
p._said.clear(); LOG.clear()
r = _ac()
ok("A5: CoinDCX at 80% of the half: no line; 60%: a warning line, not 'move money NOW'",
   r['b']['level'] == '' and r['d']['level'] == '')
MARG[:] = [700.0, 300.0]
LOG.clear(); r = _ac()
ok("A5: ... CoinDCX at 60% of the half: the warning line, not an alert", r['b']['level'] == 'warn'
   and any(l == logging.INFO and "CoinDCX account is at $300.00, 60%" in m for l, m in LOG)
   and not any(l == logging.WARNING for l, m in LOG))
ok("A5: the paper's own check (C529) stays hourly, called from C527's hourly read",
   "xv.margin_watch()                                # C529: each venue's side, once an hour" in SRC)

print("\nIN THE BOT")
i0 = SRC.index('class TradingBot:')
ok("the bot builds C555 after C550 and ticks it right after C550's tick, inside its own try",
   SRC.index('self.c555 = C555Alerts(self)', i0) > SRC.index('self.c550 = C550OrderPath(self)', i0)
   and SRC.index('self.c555.tick()', i0) > SRC.index('self.c550.tick()', i0))
ok("its secrets are read from data/ only (BASE_PATH), never from the Python file",
   "self.C555_ALERTS_FILE = 'alerts.json'" in SRC and "self.C555_HEARTBEAT_FILE = 'heartbeat.json'" in SRC
   and 'os.path.join(BASE_PATH, str(getattr(self.cfg, k, d)))' in SRC)
ok("C550_LIVE_OK and C488_LIVE_OK stay False", 'self.C550_LIVE_OK = False' in SRC and 'self.C488_LIVE_OK = False' in SRC)
ok("not one real network call", not TOUCHED, str(TOUCHED[:1]))
print("\n" + "=" * 70)
print(f"C555: {'ALL PASS' if not fails else str(len(fails)) + ' FAIL'}")
for f in fails:
    print("   -", f)
sys.exit(1 if fails else 0)
