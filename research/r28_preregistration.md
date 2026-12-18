# Round 28 pre-registration: refill shrunk pairs, and a gap that counts GST

Committed and pushed **before** any test below runs. 18 Dec 2026, ~21:30 IST.

## Why

The operator, 18 Dec, with five screenshots of the page and the server:
> "re analyse everything down to the bit logically and rationally to maximise profits"

**What the screenshots and the server's ledger show (18 Dec 06:00 run):**
- The plan is designed to hold 10 pairs at 10% of the equity each, so 100% of the equity on each exchange.
- It actually holds **$795.86 of $1,083.10 (73%)**. Each pair is sized at 10% of the equity on the day it opens, and
  its number of coins then stays fixed. When the coin's price falls, or the equity grows, the pair shrinks against its
  target. The trim (I5T-k1.5) cuts pairs that grow past 1.5× the target, but nothing refills pairs that shrink.
- Each pair against today's target ($108.31):

  | pair | size vs target | pair | size vs target |
  |---|---|---|---|
  | NMR | 1.26× | STRK | 0.64× |
  | DEEP | 1.05× | ARIA | 0.64× |
  | BEAT | 1.04× | NOT | 0.58× |
  | MEME | 0.90× | AIN | 0.52× |
  | | | JCT | 0.41× |
  | | | KAITO | 0.32× |

- The long-lived pairs are the most shrunk: KAITO (76.8 days held), STRK and NOT (74.6). These are the pairs whose
  gaps have lasted.
- The rent the book earns at today's gaps is about **$802 a year**. With every pair at its target it would be about
  **$1,016** (+27%), before the extra costs and risk of the bigger pairs.

**A second, smaller leak: GST.**
- The 18% GST is charged on funding **paid**, not on funding received.
- The plan's gap is the plain sum of the two legs' funding, so it ranks a pair with one leg paying heavily as if it
  were as good as a pair where both legs are paid.
- The fee and GST bill so far is about $57 a year of fees and about $25 a year of GST on rent paid, on $1,000.

**And a question about the research engine itself.**
- The profit side of Rounds 22–27 (`legs6`) holds each pair at a fixed share of the starting $1,000, every day. That
  is a pair that never shrinks.
- The accounts side (`sides6`) holds a fixed number of coins, as the paper ledger and the live bot do. That is a pair
  that shrinks.
- So the profit numbers the plan was accepted on assume full-size pairs. The bot runs shrinking ones.
- Round 28 measures profit in the real accounts, and reports how far the old measure was from them.

## The candidates

All of them run inside **I5T-k1.5**:
- the CoinDCX legs isolated at 5× with top-ups;
- Delta on cross;
- the stops at 25% of the current half;
- the trim at 1.5×;
- 10 pairs at 10%, at most 6 facing one way.

**F1.5: refill below 1/1.5 of the target.** At the daily run, after the exits, the trims, the entries and the
return of unneeded top-ups, every pair held is checked. A pair is refilled when all of these hold:
- its 7-day gap still clears the **entry** bar (20% a year), in the direction it is held;
- both legs are below 1/1.5 (two-thirds) of today's target (10% of today's equity);
- the whole Delta contracts needed to bring it back to the target round to at least one;
- CoinDCX's free balance can pay both the cost and the margin for the bigger leg. The margin is at the pair's
  leverage, the same check as a new entry. Otherwise the pair is not refilled that day; there is no partial refill.

How a refill is done:
- The pair goes back to the target, in whole Delta contracts. The CoinDCX leg grows by the same notional at
  CoinDCX's price.
- Both added notionals pay the entry costs.
- CoinDCX's isolated margin becomes the margin for the bigger leg. Any shortfall is drawn from the free balance. No
  profit is released from the leg (the cautious way; the trim keeps its own accepted rule).
- Pairs are refilled in order of their gap, biggest first, while the free balance lasts.

**F2: refill below 1/2 of the target.** The same rule, for pairs below half the target.

**G: the gap counted after GST.**
- Each day, each leg's funding is counted as received, or as paid × 1.18.
- The 7-day signal is the average of that daily net, for the direction the plain gap points, times 365. If the net
  is below zero, it counts as zero.
- That signal replaces the plain gap for everything: entry at 20%, exit below 10%, the ranking and the K6 count.

**F1.5+G and F2+G:** both changes together.

## The engine

**Round 26's `sides6`, copied as `sides7` with four switches, each off by default:**
- `refill` (None, 1.5 or 2.0);
- `gst` (GST on funding paid inside the accounts);
- `gst_gap` (the signal G);
- logs of each day's equity and each coin's daily result. These are records only.

**The code check.** With `refill` None, `gst` 0 and `gst_gap` off, `sides7` must reproduce `sides6` exactly on the
base: end equity, poorer-account low, every liquidation, stop and trim, transfers and daily lows. The equity log must
also tie to the end equity. If either fails, the round stops.

**Profit is measured in the real accounts.**
- For every variant, the base included: `sides7` with GST at 18% on funding paid.
- Each day's return is the change in the two accounts together over the day before. It is applied to a constant
  $1,000, as `legs6` reports.
- The months, the T1 tax and the HAC t are then computed exactly as `legs6` computes them:
  - T1 is 31.2% on each tax year's net, with a loss carried forward;
  - the live days start at day 7.
- **Reported, not a bar:** the base's profit in the real accounts next to its `legs6` profit (Round 26/27's number).
  The difference is what the shrinking, and the compounding, did to the plan's measured profit.

**Everything else is Round 26/27's:**
- the data 2024-10-01 → 2026-11-30, in the same caches;
- the 60-coin list (`research/r26_round26.json`);
- CoinDCX's rules (`research/r26_dcx_rules.json`);
- costs ×5 for the bars, ×1 reported;
- the wobble lists: each variant's five most profitable coins removed one at a time, from its own accounts' per-coin
  results, plus the turnover floors $75k and $150k;
- the 70 replay days, each variant replaying its own book with `minute_day6`;
- the calibration E: the daily model's result minus the minute model's, on the replay days' liquidations and stops.
  Half of any extra loss is added to the yearly cost.

## The bars: Round 27's, unchanged

**A variant replaces the base only if ALL of these hold (costs ×5).**

**1. The safety bars:**
- average month at least +1.5% before tax;
- no month below −4%;
- the poorer account at 40% or more;
- HAC t ≥ 2;
- both years positive;
- every wobble list keeps "no month below −4%" and "poorer account at 40% or more";
- the replays: no account wiped, and the poorer account at 25% or more of its half;
- Oct + Nov 2026 positive.

**2. Better than the base:**
- at least **$50 a year more after tax** than the base, each after its own calibration;
- the daily difference's HAC t ≥ **2.5**;
- ahead in at least 3 of the calendar half-years;
- ahead at costs ×1 too;
- ahead on Oct–Nov 2026 alone.

**More than one passing:** the higher calibrated after-tax result. Within $5 a year, fewer liquidations plus stops.

**If none passes:** the plan stays as it is. Round 28 is still reported, including the engine finding.

## What happens after

- Nothing changes in the bot until the operator chooses.
- A passing refill would be built as its own step (C550 and the paper together, the paper first), with its own
  tests, before the March live start.
- A passing G changes only the signal, in the same two places.

## What is pushed

- **Before the runs:** this file.
- **After them:**
  - `research/r28_round28.py` / `.txt` / `.json`;
  - the report `reports/2026-12-18_round28_refill_and_gst.md`;
  - the Atlas and the timeline.
