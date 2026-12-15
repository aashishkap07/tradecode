# B3 pre-registration: I5T-k1.5 in the order path, the dry run against paper, alerts, the tax statement

Build step B3 of `reports/2026-10-04_live_march_roadmap.md` (routine `trig_014fCVNMfi4FPxzJMkU69iDi`, fired 15 Dec 2026
04:17 UTC). Written and pushed **before** any of B3's code. Every test below is fixed here and is not loosened after a
result. A test that cannot pass is reported as failed, not rewritten.

## What was found first (15 Dec, before writing the tests)

- **The server, 5-15 Dec:** C553 ran throughout. Every daily run is in the logs, all positive: $1,068.27 on 4 Dec ->
  **$1,080.53 on 15 Dec** (+8.05% since the start; December +1.57% before tax so far). Restarts on 9, 10 and 12 Dec,
  each inside the 03:30 IST update window. No error lines.
- **The ledger's identity holds to the cent** on the 15 Dec file: 1,000 + rent 94.78 - price 0.19 - fees 11.06 -
  transfer fees 3.00 = 1,080.53 = Delta $667.01 + CoinDCX $413.52. The month table ties.
- **One CoinDCX stop by hand (STRK, 15 Dec 06:00:50 IST):** the dry short is 1,363.9 STRK, the stop 0.212852, the
  CoinDCX account $414.09, the half $500, CoinDCX's rate Rs 106:
  (414.09 x 85 - 1,363.9 x (0.212852 - 0.042886) x 106) / (500 x 85) = **25.00%**. The mark this implies (0.042886)
  lies inside CoinDCX's own 1-minute range at that minute (0.04269-0.04291, its public candles).
  - **This also shows today's stops use the STARTING half ($500).** I5T-k1.5 uses the CURRENT half ($540 today).
- **CoinDCX's API documentation (read today, docs.coindcx.com):**
  - `positions/update_leverage`: `pair` (or position `id`), `leverage` (string), `margin_currency_short_name` "INR".
  - `positions/add_margin` / `positions/remove_margin`: position `id`, `amount` **an integer, in rupees** for rupee
    futures. Errors include "Insufficient funds", "Liquidation will be triggered instantly", "Cannot remove margin
    more than available in position".
  - Create order: `position_margin_type` "isolated" or "crossed", and `leverage` ("422 Order leverage must be equal to
    position leverage").
  - **Positions:** the margin type is in the field **`margin_type`** ("crossed", "isolated"; NULL means isolated),
    not `position_margin_type` (that name is the ORDERS' field). B2's code reads `position_margin_type` on positions:
    **a B2 slip, fixed in B3.** Positions also carry `liquidation_price` (isolated only), `locked_margin`,
    `leverage`, `maintenance_margin` and a `mark_price` that "is not real-time". **All margin values are in USDT,
    even for rupee futures.**
  - `positions/transactions`, by `stage` (funding, default, exit, tpsl_exit, liquidation): each record's **`amount`
    is the trade's profit or loss and `fee_amount` its fee, both in rupees** for rupee futures, with `position_id`
    and `source` ("system" for liquidations). This is CoinDCX's own realised result, which B3 books.
- **CoinDCX's instrument data** gives `max_leverage_long` / `max_leverage_short` and the maintenance tiers
  (`dynamic_safety_margin_details`), as Round 25 read them: most of the plan's coins 5x and 1.5%; ARC, BMT, PIPPIN,
  TRUMP, VVV and a few others 4x.

## The design (fixed now)

### 1. C554: I5T-k1.5 in the order path (C550) and in the paper ledger (C524)

**The order path (dry now, live only behind the lock):**
1. **Isolated CoinDCX legs.** Before each CoinDCX entry, `positions/update_leverage` sets L = min(5, the coin's
   maximum, from its instrument data). The order carries `position_margin_type` "isolated" and `leverage` L. An order
   or position that comes back "crossed" halts new pairs (as B2 did for the opposite case). Delta stays on cross; a
   Delta position on isolated still halts.
2. **The top-up watch, every minute.** For each CoinDCX leg, its equity (posted margin + top-ups + its own price
   result, at the bot's mark) against its starting requirement (quantity x mark / L). Below **95%**, it is topped up
   (`positions/add_margin`, whole rupees, rounded up) back to **100%**, the most endangered first, as far as the free
   balance goes. Each top-up is recorded on the leg.
3. **Top-ups returned at the daily run** (`positions/remove_margin`): the part of a leg's recorded top-ups that its
   equity no longer needs above 100% (whole rupees, rounded down), as Round 26's engine returns them.
4. **The trim, mirroring the paper.** When the paper trims a pair at its daily run, the order path cuts the same pair
   at once: Delta with a reduce-only order, CoinDCX with a reducing market order whose size is checked against the
   position first (CoinDCX has no reduce-only flag), the CoinDCX leg re-matched in rupees to Delta's remaining
   contracts. A trim never adds to a position and never flips one.
5. **The stops at the CURRENT half** on both exchanges: half = (Delta account + CoinDCX account) / 2 at the run.
6. **A liquidation closes the twin** (B2's watch) and is journalled as a liquidation.
7. **CoinDCX's realised result from CoinDCX's own records.** At each close (exit, trim, stop, liquidation), the
   CoinDCX leg's price result and fees are the sum of `amount` and `fee_amount` (rupees) over that position's
   transactions since it opened (`positions/transactions`), converted at Delta's Rs 85. When the records cannot be
   read, the computed figure is used and the close is flagged "not CoinDCX's own figure".
8. **The lock and the flags.** `C550_CROSS_CONFIRMED` is replaced by **`C550_MARGIN_CONFIRMED`**: 'delta' once the
   operator confirms Delta's account is on cross, 'coindcx' once the pilot's first CoinDCX order shows isolated at the
   chosen leverage. Live needs `C550_LIVE_OK` **and** both. `C550_LIVE_OK` stays False.
9. **The capital, from data/ (never in the Python file).** `data/c550_capital.json`, e.g. `{"usd": 1500}` (ledger
   dollars, Rs 85 each), optionally `"max_pairs": 2` for the pilot. Each pair is sized as the paper's contracts x
   (the order path's equity / the paper's equity), at least one contract. The dry run's equity is the setting (or the
   paper's own when there is no file); live, the smaller of the setting and the real accounts' total. Live without the
   file is blocked.

**The paper ledger (a C-change, so that paper and the order path run the same rules):**
10. **The trim at the daily run**, after the exits and before the entries: a pair whose larger leg is above
    1.5 x the target (10% of today's equity) is cut to the target (max(1, round(target / (contract value x price)))
    contracts; the CoinDCX leg re-matched at today's prices), as Round 26's `sides6`. Both legs' cut costs are booked
    inside the run's day result. In the tax journal the cut part is closed (a "trim" close record: its share of the
    price result and entry fees, plus the cut's own costs); the rest stays open.
11. **Isolated CoinDCX legs in paper**, as `sides6`: each leg's margin is notional / L at entry; an entry is skipped when
    the CoinDCX side's free balance is below notional / L + its cost. At the daily run, before marking, each held pair
    is checked against **the day's extremes** (each exchange's hourly candles since the last run; the bot's own
    minute marks when a candle read fails): top-ups at the adverse extreme from the free balance (shared pro rata);
    a CoinDCX leg whose equity at the extreme is at or below its maintenance margin is liquidated (its isolated
    equity lost; the Delta twin closed at its own extreme's gain, less slippage); a short leg whose adverse move reached
    its stop (set at the last run at 25% of the current half) is stopped (the stop plus slippage; the twin at the
    smaller of the same move and its own extreme). Top-ups no longer needed are returned at the run. Everything is
    booked in the run's day result, so the month table still ties.

### 2. C554: the dry run against paper, every day

12. After each daily run, the dry book is compared with the paper ledger: the same pairs and sides; Delta contracts
    equal to the paper's x the scale (exactly when the scale is 1; within one contract or 5% otherwise); CoinDCX's leg
    within one quantity step of rupee parity; a resting stop on every short leg at the formula's price; today's trims;
    each CoinDCX leg isolated at its L. A difference with a stated cause (a CoinDCX gate: close-only, under its
    minimum, no instrument, no rate; a stop or liquidation seen by one side only within the day; a restart's fresh
    start) is **explained**; any other is **unexplained**. The log says the day's count and the run of clean days.
    Gate G3 needs 4 weeks with **0 unexplained**.
13. **The real accounts first.** At every start, the order path reads both REAL accounts (C540: balances and positions)
    before anything else and says what is there. Until the pilot both must hold nothing; a real position the bot did not
    place is an alert.

### 3. C555: phone alerts and the outside dead-man's switch

14. **Alerts to the phone** through a channel the operator chooses (proposed: a Telegram bot; its token and chat id
    only in `data/alerts.json`, chmod 600, never in the Python file, scrubbed from every log): "move money NOW", every
    "C550 ALERT" line (a one-leg liquidation or stop, a failed twin close), each trim, and the kill switch. One test
    message on setup; delivery within 5 minutes. The account-health check runs every 5 minutes in the dry run.
15. **The dead-man's switch:** the bot pings an outside heartbeat service (e.g. healthchecks.io; the ping URL only in
    `data/heartbeat.json`, scrubbed from logs) every 5 minutes; the service alerts the phone when pings stop for
    15 minutes. Tested once by stopping the bot.

### 4. C556: the tax statement on the server, daily, and the reconcile step

16. After each 06:00 run the bot writes the statement (omega_tax_statement.py's format, edition = the day) into
    `data/tax/` only, never `reports/tax/` on the server. The logs push copies the statement's and xrec's `.json`
    only. The page shows its section 3 summary.
17. **The reconcile step:** a read-only reader of each exchange's own records (Delta: wallet transactions -- fills,
    funding, commissions, balances; CoinDCX: positions/transactions and the wallet) writes
    `data/tax/xrec_TY<year>.json` in `omega_tax_statement.load_xrec`'s schema, so section 10 sets each exchange's
    figures beside the journal's (agree = within Rs 10 a line). In the dry run it reads the real (empty) accounts.

## The tests (mocked exchanges; no real request is ever made)

**C554 -- `omega_c554_test.py`**
- T1 a CoinDCX entry calls `update_leverage` with L = min(5, the coin's maximum) and "INR" BEFORE the order; the
  order carries "isolated" and that leverage; a 4x coin gets 4.
- T2 an order or position that comes back "crossed" halts new pairs; the position's `margin_type` field is the one read
  (NULL counts as isolated).
- T3 the top-up watch: a leg at 90% of its requirement gets `add_margin` in whole rupees, rounded up, back to 100%; a leg
  at 96% gets none; two legs short of margin are served most-endangered-first; with too little free balance, the most
  endangered is served and the rest is said in the log.
- T4 at the daily run a leg holding more top-ups than it needs gets `remove_margin` (whole rupees, rounded down); never
  more than its recorded top-ups.
- T5 the trim: the paper trims a pair -> Delta reduce-only for the cut contracts, CoinDCX a reducing order no larger than
  its position, both legs within one CoinDCX step of rupee parity afterwards; never a flip; journalled.
- T6 the stops use the current half: with Delta $666.04 and CoinDCX $414.09 the CoinDCX stop leaves the account at
  25.00% of $540.07 in rupees.
- T7 a liquidation (the in-memory exchange liquidates an isolated CoinDCX leg) -> the Delta twin closed within one watch,
  journalled "liquidated" with CoinDCX's own rupee `amount` and `fee_amount` as its result, and an alert.
- T8 a close books CoinDCX's own transaction records when present; when they cannot be read, the computed figure,
  flagged.
- T9 `C550_MARGIN_CONFIRMED` replaces `C550_CROSS_CONFIRMED`: live needs the lock and both flags; the log names what is
  missing; `C550_LIVE_OK` defaults to False.
- T10 the capital setting: no file -> the dry run sizes at the paper's own contracts; `{"usd": 1500}` -> contracts x
  (1500 / paper equity), at least one; `max_pairs` 2 -> two pairs; live without the file is blocked; the number is in
  no Python line.
- T11 the paper trim: a pair at 1.6x the target is cut to the target at the run, after the exits and before the entries;
  a pair at 1.4x is not; the costs are inside the run's day result; the ledger's identity holds to the cent; the month
  table ties; the tax journal gets a trim close for the cut part and the rest stays open; the statement still balances.
- T12 the paper's isolated legs: an entry with too little free balance on CoinDCX is skipped; a CoinDCX leg whose
  equity at the day's extreme falls to its maintenance is liquidated (its equity lost, the twin closed, both booked in
  the day); a top-up from the free balance saves a leg that would otherwise be liquidated; a stop fires at its level;
  the identity and the month table hold after each.
- T13 the daily comparison: identical books -> "0 unexplained"; a wrong contract count -> 1 unexplained, named; a pair
  refused for close-only -> explained; the clean-day count resets on an unexplained day only.
- T14 the boot reads both real accounts first and says what is there; a real position the bot did not place -> alert.
- T15 drills (the safety net, with mocks): a falls bet stopped; a CoinDCX isolated bet liquidated; two grown bets
  jumping together on one account; a trim on both exchanges -- each twin closed within one watch, journalled, alerted.
- B2's tests (`omega_c550_test.py`) stay green, adapted only where B3 changes a rule on purpose (cross -> isolated on
  CoinDCX, the current half, the flag's name); each such change is listed in the report.

**C555 -- `omega_c555_test.py`**
- A1 no `data/alerts.json` -> alerts go to the log only, and the log says how to set the channel up.
- A2 with it: "move money NOW", a C550 ALERT, a trim and the kill switch each send one message, de-duplicated within 10
  minutes; a send failure never stops the bot.
- A3 the token and the chat id appear in no log line and no Python line; a file readable by others is refused (chmod 600).
- A4 the heartbeat pings every 5 minutes, never logs its URL, and a failed ping never stops the bot.
- A5 the dry run's account check runs every 5 minutes; paper's stays hourly.

**C556 -- `omega_c556_test.py`**
- X1 after the 06:00 run the statement is written to `data/tax/` only; never to `reports/tax/` on the server.
- X2 the logs push copies the statement's and xrec's `.json` and never its `.md` or `.csv`.
- X3 the reconcile reader turns mocked Delta and CoinDCX records into the `load_xrec` schema; section 10 shows "agree"
  within Rs 10 and "differ" beyond it; CoinDCX's rupees and USDT are converted as C551 does.
- X4 the page shows section 3's summary.
- The battery stays green.

## What is pushed, and when

- **Now:** this file, before any code.
- **C554** first: once deployed, the four clean weeks of gate G3 start. C555 and C556 change no trading decision, so their
  deploys do not restart that count (a restart's fresh start of the dry book is explained by design).
- Each piece: code, its tests, the battery, the Atlas, the timeline, the report `reports/2026-12-15_b3_dry_run.md`, and
  the Termius commands to deploy it.
