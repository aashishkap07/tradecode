# December 2026 refresh and Round 26: pre-registration

Committed and pushed **before** any test below runs. 4 Dec 2026, ~13:30 IST. The routine fired on 2 Dec
(`trig_01UNB1hEcBW2pKAEadGSFswm`); this session was idle until 4 Dec.

## 0. Why this matters

March 2027 is planned on Delta India (cross margin) and CoinDCX's rupee futures.
- **On 20 Nov the operator's CoinDCX app showed its rupee futures are isolated-margin only.** Round 25
  (`research/r25_preregistration.md`, `reports/2026-11-20_round25_isolated.md`) found **no isolated design that
  passes**.
- **Round 25 also found that real accounts drift far more than the research had shown.**
  - Real futures hold a fixed quantity, so bets grow with their coin.
  - H on 24 Oct 2025 and AKE on 18-20 Sep 2026 emptied an account even under cross margin.
- **Round 26 tests the plan as it would really run.** It keeps Round 25's engine and adds two new things:
  - **emergency stops on both exchanges**, as the bot's C550 order path places them;
  - **a trim rule** that keeps bets from growing.
- Its result decides how March can use CoinDCX.

**Unit note:** the research counts in dollars, with each pair's two legs equal in dollars. CoinDCX's own rupee rate
(₹102, then ₹106 per USDT since 21 Nov 2026) therefore does not enter it. The bot sizes the legs equal in rupees,
which is the same thing.

## 1. Data and coin list (fixed now)

**Data:**
- Round 15's sources:
  - Delta's `FUNDING:<SYM>` hourly records with the C549 rule (`c524_xvenue.C549_HOURLY = True`);
  - Binance's per-settlement funding;
  - Delta's daily MARK closes and Binance's daily closes (`C524_MARK=1`);
  - daily mark highs and lows (Round 23's `hl_matrices`);
  - Delta's and Binance's 1-minute marks for the replays.
- **Window:** 2024-10-01 → 2026-11-30, i.e. `c524_xvenue.END = 2026-12-01`.
  - The session's earlier caches were lost when its container was reset while idle, so everything is fetched again.

**The coin list:** re-selected now by Round 23's rule, and saved before any result is read
(`research/r26_round26.json`, with the read time). A coin qualifies if it meets all of:
- listed live on Delta India;
- Delta's 24-hour turnover is at least **$100k**, read when the run starts;
- its Delta and Binance daily returns correlate at **0.9** or more over the window (the same asset);
- it is on CoinDCX's rupee list today: the 191 coins of `research/c541_coindcx/dcx_check.json`, written 4 Dec by
  the G2 check.

**The wobble lists:** as Round 23 and Round 25:
- the five largest-profit coins removed one at a time;
- Delta turnover floors of $75k and $150k, on today's turnover.

**Years:**
- y1 = Oct 2024 to Sep 2025;
- y2 = Oct 2025 to Sep 2026;
- **OOS = Oct and Nov 2026**, the two months no test has seen.

**Costs:** ×5 for every bar; ×1 is also reported. **Tax:** T1 at 31.2%, the two legs netted (the opinion).

## 2. Round 26: the plan as it would really run (item (j))

**Engine:** `research/r26_round26.py`. It copies Round 25's `sides5` / `legs5` / `minute_day5` as `sides6` /
`legs6` / `minute_day6`, with two new switches, `stops` and `k`.

**Kept from Round 25:**
- the constant-quantity booking of the accounts;
- CoinDCX's legs on isolated margin with top-ups, exactly as Round 25;
- CoinDCX's rules (maintenance, liquidation fee, maximum leverage) **re-read now** for every coin used, and saved in
  `research/r26_dcx_rules.json`;
- the profit and tax engine `legs6` keeps Round 23's booking. The accounts engine's events (liquidations, stops,
  skipped entries, trims) are applied to it, as in Round 25.

### 2.1 The emergency stops (C550's rule, on BOTH exchanges)

**Where the stop sits:**
- At each daily run, after the even-out, the exits, the trims and the entries, every falls bet (the short leg of
  each pair) gets a stop:
  - `a = (account − 0.25 × half) / n`; stop price = the run's price × (1 + a);
  - **account:** the account holding the short leg, at that moment;
  - **half:** (Delta's account + CoinDCX's account) ÷ 2, at that moment;
  - **n:** the short leg's notional at the run's price.
- So the stop sits where that account would be at 25% of its half if this coin alone moved.
- **The bot's C550 uses the start half** (start equity ÷ 2) where this uses the current half. The two differ by 7%
  today. If a design with these stops passes, B3 switches the bot to the current half.
- If `a ≤ 0`, the pair is closed at the run.

**When it fires and how it is booked** (Round 23's stop booking):
- **Trigger:** the short leg's day high, on its own exchange's mark (Delta's for a Delta short, Binance's for a CoinDCX
  short), reaches the stop price.
- **The short leg** is closed at the stop, plus a slip of 5% of its notional.
- **The twin** (the long leg on the other exchange) is closed at once. Its gain is capped at the smaller of the stop's
  move and its own day's move to its high.
- **Costs:** both exits' costs. The pair earns no rent that day.
- **Re-entry** is allowed from the next day under the normal rule.

**An isolated CoinDCX short:**
- Its top-ups are worked out exactly as in Round 25.
- If Round 25's rule would liquidate it that day, the liquidation happens instead of the stop only when the
  liquidation price is at or below the stop price (for a short, the lower trigger comes first).
- Otherwise the stop fires. The leg's margin, including top-ups, goes back to the free balance, less the loss.

### 2.2 The trim rule

**The rule:** at each daily run, after the exits and before the entries:
- **Target:** T = 10% of today's equity (Delta's account + CoinDCX's).
- **When:** a held pair's larger leg has a notional above **k × T** at the run's price.
- **What happens:** both legs are cut back to T:
  - Delta to the nearest whole contract, at least 1;
  - CoinDCX to the same dollar notional.

**What it costs and what changes:**
- The cut quantity pays the normal costs on both legs.
- The remaining quantity's entry prices are reset to the run's price.
- An isolated CoinDCX leg's margin is reset to (new notional ÷ L), with no top-ups left. The released margin returns
  to the free balance.
- In `legs6`, each trim's cost is charged as a fraction of the day's equity.

### 2.3 Variants

**The four candidates** (10 pairs of 10%, the K6 cap, costs ×5):

| | CoinDCX margin | stops | trim |
|---|---|---|---|
| **I5T-k1.5** | 1/5 (5×, or the coin's maximum) + top-ups | both exchanges | k = 1.5 |
| **I5T-k2** | the same | both exchanges | k = 2 |
| **I3T-k1.5** | 1/3 (3×) + top-ups | both exchanges | k = 1.5 |
| **I3T-k2** | the same | both exchanges | k = 2 |

**Information only** (not candidates):
- **XQS:** cross on both, with the stops, k = 2. This is what the plan would be if CoinDCX offered cross.
- **XQ:** Round 25's cross reference at constant quantity.
- **X:** `run3`, the original cross plan.
- **I5T and I3T without stops and trims**, on the new data.
- **XQ with stops only, and XQ with trims only (k = 2):** these show what each part does.

### 2.4 Checks before anything is read

1. **Round 25 reproduced on its own window** (END 2026-10-01, Round 23's 63 coins, `r25_dcx_rules.json` as saved,
   Round 25's code unchanged).
   - X, XQ, I2, I3T and I5T are compared with `r25_round25.json`.
   - The data are re-fetched, so small differences are possible (a coin delisted since, a contract size changed).
   - **Every difference is reported with its cause.** An unexplained difference stops the round.
2. **The code check, on the new data** (must pass, otherwise nothing is read): with `stops` off and `k` none,
   `sides6`, `legs6` and `minute_day6` equal `sides5`, `legs5` and `minute_day5` to 1e-12, for XQ, I3T and I5T.

### 2.5 The minute replays and the calibration

**Days:**
- **Round 23's 46 days** (`r23_round23.json`, `replay_days`).
- **Every day in Oct-Nov 2026** on which a coin held in the XQ book moved ≥ 30% within the day, by Round 23's
  measure: max(high ÷ previous close − 1, 1 − low ÷ previous close), on either exchange's daily marks.
- **The paper ledger's own ≥ 30% days in Oct-Nov:** 9, 10 and 12 Oct (STRK), 26 and 27 Oct (BEAT), 23 Nov (ARIA).

**Each variant replays its own book**, as it stood at the start of each day. Every minute:
- **Stops:** a short leg whose minute high reaches its stop is closed there; the twin closes at the next minute's
  close.
- **Isolated CoinDCX legs:** as in Round 25 (top-ups one minute late; liquidation at the minute's adverse extreme). If a
  stop and a liquidation fall in the same minute, the lower price comes first.

**The calibration** (as Round 25, extended to stops):
- **E** = the minute model's result minus the daily model's, on the replayed days, for the pairs that were
  liquidated or stopped in either model.
- If E shows the minute model losing more, half of that extra loss a year is added to the cost before bar 2 is read.

### 2.6 The bars (costs ×5; a PASS needs all five)

1. **Part A on every wobble list,** at constant quantity:
   - an average month of at least +1.5% before tax;
   - no month below −4%;
   - the poorer account at or above 40% (its lowest daily value ÷ its starting half);
   - HAC t ≥ 2;
   - y1 and y2 both positive.
2. **Cost:** after tax, at least the original cross plan (X, `run3`, on the same data and list) minus **$30 a year**,
   after the calibration.
3. **Accounts:** the poorer account's lowest daily point at or above 40%.
4. **Replays:** on every replayed day, no account wiped (at or below 0.5% of the notional it holds), and the poorer
   account's lowest minute value at or above **25% of its half**.
   - Here a stopped leg counts at its stop price; the 5% slip is charged in the profit figures, not in this measure.
   - Reason: the stop is placed at the 25% level by design. The bar asks whether the stops hold that line while the
     other bets also move.
5. **Out of sample:** Oct + Nov 2026 together positive after tax. Tax is 31.2% of a positive amount, so this is the
   same as positive before tax.

**What each result means:**
- **PASS:** all five bars hold.
- **USABLE AT A COST:** every bar except bar 2 holds. The cost is reported in dollars a year after tax, and the
  operator decides.
- **FAIL:** any other result.
- **More than one PASS (or, failing that, more than one USABLE):** the higher after-tax result wins. Within $5 a
  year, the one with fewer liquidations plus stops a year wins.

**Reported but not bars:**
- liquidations, stops and trims a year;
- entries refused for lack of free margin;
- top-ups;
- CoinDCX's lowest free balance;
- E;
- the variants at costs ×1;
- each bet's largest size against its target;
- the 10 Oct 2025 crash low.

### 2.7 What happens next

- **PASS:**
  - **B3 (15 Dec) builds it into C550:**
    - CoinDCX's legs isolated at the chosen leverage (`positions/update_leverage`);
    - the top-up watch (`positions/add_margin`), and margin returned at the daily run (`positions/remove_margin`);
    - the trim at the daily run;
    - the stops on both exchanges, at the current half.
  - The paper ledger adopts the trim and models liquidations and stops: a C-change with tests.
  - G6's jump part is scored on this design.
- **USABLE AT A COST:** the operator decides.
- **FAIL:** I say plainly that March cannot use CoinDCX's rupee futures as tested, and set out the options with my
  recommendation:
  - **(a)** USDT-margined futures, which have cross margin. Not recommended: it breaks the tax opinion's no-VDA basis.
  - **(c)** a census of every Indian exchange a bot can reach for rupee futures with cross margin, started at once.
  - **(d)** a smaller plan on isolated margin, under its own pre-registration.
- **Nothing touches real money:** `C488_LIVE_OK` and `C550_LIVE_OK` stay False.

## 3. The other refresh items (fixed now)

**(a) The plan's research on the new data:**
- **Engine:** Round 23's `legs3` / `sides3` with the K6 cap, which is Round 24's `legs2` / `sides2` with `capK=6`.
- **Reported:**
  - the average, worst and negative months;
  - HAC t;
  - after tax at ×5 and ×1;
  - the poorer account's lowest point **under both bookings**: constant dollar (`sides3`) and constant quantity
    (`sides5`, `qbook=True`).
- **The paper record's months** (October +3.43%, November +3.07%, at real costs) are set against the research's own
  October and November 2026 at ×1.
  - "Inside the range" means within the research's lowest and highest month at ×1; its percentile is also given.
- **Also:**
  - G2 is re-run;
  - ZebPay's live `upcomingFundingRate` is set against Binance's (the C542 census method: the share within 0.002%);
  - Round 24's part D (is the edge fading?) is re-run with the two new months;
  - `research/r23_descriptive.py`'s jump numbers (the one-day jump that would empty an account) are re-run on the new
    list, at constant quantity too.

**(b) The Binance book's research:** `research/c493_target_probability.py`, on data through November, crypto only.
Descriptive: the book is an experiment.

**(c) Forward re-tests, using data after 2026-08-31 only:** N2, N4a, the C494 maker-first rebalance, K2 and K4.
- Each is tested at its own pre-registered admission bar (`c507`, `c494`, `c500`).
- The data come from the rule tournament's records (`c510_tournament.json`) wherever it records them.
- A rule it does not record is reported as "no forward record". It is not rebuilt.

**(d) The spot pot:** one line from its frozen record (`c501_spot.json`).

**(e) Round 19's timing follow-up** (`research/c537_timing.py`):
- **First:** its own `delta_events` is switched to the C549 rule. What that changes on Round 19's own window is
  reported.
- **Then the re-run,** with END 2026-12-01, at **Round 19's bar** (`research/c537_preregistration.md`):
  - an improvement of at least +3% a year at ×1;
  - HAC t of the daily difference ≥ 2.5;
  - positive in at least 3 of the 4 half-years (Oct 2024 to Sep 2026), and in the last 6 months (Jun-Nov 2026);
  - at ×5, at least B0.
- **Variants:**
  - **F8:** decide every 8 hours;
  - **W3:** a 3-day window;
  - **new, L1:** enter only if the latest day's gap has the same sign as the 7-day average. This is the 1MBABYDOGE lag
    idea, tested only here.
- **Each variant is also set against B0 on Oct-Nov 2026 alone,** beside the bot's own paper copies:
  - 8 hours −$1.74 in November;
  - 3-day +$2.69 in November.
- **When a change is made:**
  - **F8 or W3 replaces B0** only if it passes the full bar AND is positive on Oct-Nov in both the replay and the bot's
    own copy.
  - **L1 passing** makes it a new paper copy first, never an immediate change.
- **Afterwards,** the page's copies card (`C538TestRule.RULES`, which still quotes Round 19's pre-C549 figures) is
  updated to the re-run's figures: a small code change with its test, the battery, and Termius deploy commands.

**(f) The 15 × 12% copy:** its forward result is reported.
- It cannot replace 10 × 10% unless a new jump-guard round passes.
- If a Round 26 trim variant passes, "15 × 12% with the trim" may be proposed as its own pre-registered round later.
  It is not tested now.

**(g) S80:** re-tested once, on the new data, at Round 24's part-B bar with the K6 cap. It is adopted only if it
passes AND is ahead on Oct-Nov 2026 alone.

**(h) The three after-tax readings** (business income; the CoinDCX leg a VDA; both legs VDAs):
- re-computed by `research/c549_tax_readings.py`'s method, on the new data and list;
- also with the K6 cap, through `legs3`'s T1/T2, for the first two;
- also on the Round 26 pick, if there is one.

**(i) The book on Delta India (C521):**
- its forward record since 2 Oct, against its research (C531: +4.03% a month backtested at $500, +2.69% in the
  planning case, worst month about −15%) and against the Binance book it copies;
- its rent step is checked: if `C521Delta`'s funding loop steps by Delta's current interval, `_c549_paid` is
  proposed for it;
- I say whether it deserves its own pre-registered test as a second India-only strategy **after** the plan is live.
  The operator decides.

## 4. What is pushed

- **Before the runs:** this file.
- **After the runs:**
  - `research/r26_round26.py`, `.txt`, `.json`;
  - `research/r26_dcx_rules.json`;
  - the refresh scripts' outputs;
  - the report `reports/2026-12-02_december_refresh.md`;
  - the Atlas and the timeline.
