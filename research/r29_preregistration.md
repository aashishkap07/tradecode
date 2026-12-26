# Round 29 pre-registration: does reacting faster to dead gaps earn more?

Committed and pushed **before** any test below runs. 26 Dec 2026, ~15:30 IST.

## Why

The operator, 26 Dec: "this months profit seems too less compared to previously .. please analyse everything in detail".

**What the server's records show** (each day rebuilt from the ledger's own history, 2 Oct to 26 Dec):

| | profit a day | rent a day | rent rate on the money at work | slots on dead gaps* |
|---|---|---|---|---|
| October (9-31) | +$1.48 | +$1.55 | 62% a year | 7% |
| November | +$1.06 | +$1.15 | 58% | 13% |
| 1-20 December | +$1.05 | +$1.08 | about 61% | 17% |
| **21-26 December** | **+$0.00** | **+$0.23** | **10%** | **53%** |

*Pair-days on which the pair earned under 5% a year.

- The market went quiet: on 26 Dec, 167 of 198 coins on Delta charged exactly the default rate.
- The bot judges a 7-day average. It kept pairs whose gaps had already died, and opened new ones whose burst had
  passed. December's 8 new trades earned 33% of the rate they promised in their first week.
- At the same moment 43 coins had a live gap of 20% a year or more after GST. Only 2 of the 10 pairs held were among
  them.
- The copy that judges a 3-day average made +$3.91 from 20 to 26 Dec; the plan made +$0.01.

**Why this deserves a re-test.**
- Round 19 (re-run 4 Dec) tested a 3-day window. It earned +6.5% a year more (t 3.52) and failed only at costs ×5.
- That round used the old measure: every pair at full size forever, the gap before GST.
- Round 28 showed that measure to be wrong. In the real accounts, pairs shrink, and a pair that is swapped more often
  is also re-opened at full size more often. The old measure could not see that.

**The week that raised the question is not in the test.** The history ends on 30 Nov 2026.

## The candidates

All run inside the plan as it is since 20 Dec: I5T-k1.5, 10 pairs × 10%, at most 6 facing one way, the gap after GST (G),
one decision a day. "The N-day gap" is Round 28's G signal over N days instead of 7.

| | opens a pair when | closes a pair when |
|---|---|---|
| **base (G)** | the 7-day gap ≥ 20% a year | the 7-day gap < 10%, or it changes side |
| **W3** | the 3-day gap ≥ 20% | the 3-day gap < 10%, or it changes side |
| **W5** | the 5-day gap ≥ 20% | the 5-day gap < 10%, or it changes side |
| **X3** (faster out) | as the base | as the base, **or** the 3-day gap is under 10% or on the other side |
| **E3** (fresh in) | the 7-day **and** the 3-day gap ≥ 20%, the same side | as the base |
| **EX3** (both) | as E3 | as X3 |

- Ranking uses each variant's main window (3, 5 or 7 days).
- No position opens before day 7 for any variant, so all start together.

## The engine and the data

- **Round 28's `sides7` / `run8`**, with one more switch: the signal, an optional entry condition and an optional exit
  condition. With the base's 7-day signal it must reproduce Round 28's G exactly, or the round stops.
- **Profit in the real accounts:** a fixed number of coins per pair, 18% GST on funding paid.
- **Everything else is Round 28's:** 2024-10-01 to 2026-11-30; the 60-coin list; CoinDCX's rules; costs ×5 for the
  bars and ×1 reported; the wobble lists (each variant's five best coins removed one at a time; turnover floors $75k
  and $150k); the 70 replay days, each variant replaying its own book; the calibration E.
- **Minute prices** missing from the cache come from Binance's public archive (data.binance.vision, 1-minute mark
  prices) and Delta's own API.

## The bars: Round 27's, unchanged, against the base (G), costs ×5

1. **Safety:**
   - average month at least +1.5% before tax; no month below −4%; the poorer account at 40% or more; HAC t ≥ 2;
   - both years positive; October + November 2026 positive;
   - every wobble list keeps "no month below −4%" and "poorer account at 40% or more";
   - the replays: no account wiped, the poorer account at 25% or more of its half.
2. **Better than the base:**
   - at least $50 a year more after tax on $1,000, each after its own calibration;
   - the daily difference's HAC t ≥ 2.5;
   - ahead in at least 3 of the calendar half-years;
   - ahead at costs ×1; ahead on October–November 2026 alone.

**More than one passing:** the higher calibrated after-tax result; within $5 a year, fewer liquidations plus stops.
**None passing:** the plan stays as it is.

**Reported, not bars:** swaps a year, money at work, the 3-day copy's forward record since 20 Dec, and how each variant
did in the history's own flat spells.

## After

- Nothing changes in the bot until the operator chooses.
- Pushed after the runs: `research/r29_round29.py` / `.txt` / `.json`, the report
  `reports/2026-12-26_december_profit.md`, the Atlas and the timeline.
