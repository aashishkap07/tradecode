# Round 27 pre-registration: 15 × 12% inside I5T-k1.5, and the best use of $500 more

Committed and pushed **before** any test below runs. 4 Dec 2026, ~14:30 IST.

## Why

The operator, 4 Dec, after Round 26 (`reports/2026-12-02_december_refresh.md`):
> "yes go with i5t-k1.5.. but isn't the 15 pairs of 12% more profitable ? can it be integrated ? ... also i would like
> to pick up a profitable plan if any from the other alternatives with 500 usd investment"

**Decided:** the plan uses I5T-k1.5. That is:
- CoinDCX's legs isolated at 5×, with top-ups from the free balance;
- Delta on cross;
- C550's stops on both exchanges, at 25% of the current half;
- the trim at 1.5× the target.

**Two questions remain:**
- **A.** Does 15 × 12% (or a step towards it) beat 10 × 10% once it carries the same protections, without breaking any
  safety bar?
  - On history without protections it earned more ($21.82 a month before tax on $1,000, ahead in 22 of 26 months).
  - But its poorer account went below zero on BLESS's day (−61%; `research/r26_refresh_items.txt`).
- **B.** Where does $500 more earn the most after tax, at a risk the plan accepts? The two options:
  - the same plan, made $1,500;
  - the book on Delta India, the only other strategy a bot can run in rupees on an Indian exchange.
  - The Binance-based experiments stay out. They need crypto bought abroad: 30% VDA tax, 1% TDS, LRS. Every other
    Indian venue refuses a bot or publishes no rates (`reports/2026-12-02_december_refresh.md` section 5).

## Part A: more and bigger pairs, with I5T-k1.5's protections

**Engine:** Round 26's `sides6` / `legs6` / `minute_day6`, unchanged, with isolated 5× + top-ups, the stops, and the
trim at k = 1.5. The trim's target is the variant's own leg size × equity.

**Everything else is Round 26's:**
- the data (2024-10-01 → 2026-11-30);
- the 60-coin list saved in `research/r26_round26.json`;
- CoinDCX's rules (`research/r26_dcx_rules.json`);
- the wobble lists (the five largest-profit coins removed one at a time; turnover floors $75k and $150k);
- the 70 replay days (`research/r26_round26.json`, `replay_days`), each variant replaying its own book;
- costs ×5 for the bars, ×1 reported;
- T1 tax at 31.2%;
- the calibration E (half of any extra minute-model loss added to the yearly cost).

**The variants** (the cap is 60% of the pairs, as the 15 × 12% copy's 9 of 15):

| | pairs | each leg | cap |
|---|---|---|---|
| **P15x12** | 15 | 12% | 9 |
| **P15x10** | 15 | 10% | 9 |
| **P10x12** | 10 | 12% | 6 |
| *base: I5T-k1.5* | 10 | 10% | 6 |

**A variant replaces 10 × 10% inside I5T-k1.5 only if ALL of these hold (costs ×5):**
1. **Round 26's safety bars:**
   - Part A on every wobble list: average month at least +1.5% before tax, no month below −4%, the poorer account
     at 40% or more, HAC t ≥ 2, both years positive;
   - the poorer account's lowest daily point at 40% or more;
   - the minute replays with no account wiped and the poorer account at 25% or more of its half;
   - Oct + Nov 2026 positive.
2. **Better than I5T-k1.5** (Round 24 part B's paired bar, which already counts several variants tried):
   - at least **$50 a year more after tax** than I5T-k1.5, each after its own calibration;
   - the daily difference's HAC t ≥ **2.5**;
   - ahead in at least 3 of the calendar half-years;
   - ahead at costs ×1 too;
   - ahead on Oct-Nov 2026 alone.

**More than one passing:** the higher after-tax result. Within $5 a year, fewer liquidations plus stops.

**If none passes:** 10 × 10% stays, and the 15 × 12% copy stays a paper copy.

## Part B: $500 more

**B1. The plan at $1,500** instead of $1,000:
- **The design:** I5T-k1.5, or Part A's winner if there is one.
- **Engine:** the same, at a capital of $1,500. Whole Delta contracts at the larger size; CoinDCX's minimum order.
- **Reported:** after tax a month (×5 and ×1), the poorer account's lowest point, liquidations and stops a year, the
  replays.
- **Its bar:** Round 26's safety bars. It is the same design, so it needs no other bar.

**B2. The book on Delta India (C521) at $500:**
- **Simulator:** C531's `book_on_delta`, unchanged:
  - the traded rule (N2+N3, GK volatility, dial 20%, top 20);
  - whole Delta contracts at $500, nothing under one contract or under $6;
  - Delta's costs (0.05% + 18% GST + 0.02%) and Delta's funding drag (−3.72% a year);
  - no interest on idle cash.
- **Data:** the Binance archive re-fetched to 30 Nov 2026 (`research/c488_fetch_binance.py`). History 2020-02 →
  2026-11.
- **Reported:**
  - the average month before tax;
  - the planning case (the mean cut by a third, as C531);
  - after tax at 31.2% on each tax year's net profit;
  - the share of losing months, the worst month, the worst 12-month window;
  - its forward record since 2 Oct (`c521_delta.json`) against the backtest's months (its percentile).

**The recommendation rule (fixed now):**
1. **Compare** B1's after-tax month at costs ×5 with B2's planning case after tax. Both are cautious cases.
2. **A candidate is acceptable only if:**
   - its worst month is −10% or better;
   - no 12-month window in its history lost more than 20%;
   - for B2, its forward record also sits inside its backtest's range.
3. **The acceptable candidate with the higher after-tax month is recommended.**
4. **If B2 is higher by less than 0.5% a month, B1 is recommended.** B2 is a directional bet, and its forward record is
   two months long.
5. **If neither is acceptable,** the honest answer is "no second plan": keep the $500 aside.

**Either way:**
- nothing changes in the bot until the operator chooses;
- B1 changes only the deposits (equal rupees on each exchange);
- B2 would need its own build and pilot (the book already runs on paper).

## What is pushed

- **Before the runs:** this file.
- **After them:**
  - `research/r27_round27.py` / `.txt` / `.json` (Part A and B1);
  - `research/r27_book_delta.py` / `.txt` / `.json` (B2);
  - the report `reports/2026-12-04_round27_more_pairs_and_500.md`;
  - the Atlas, the timeline, and the B3 routine (it builds the chosen design).
