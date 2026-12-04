# The December 2026 refresh and Round 26: how March can use CoinDCX

Run 4 Dec 2026. The routine fired on 2 Dec; this session was idle until 4 Dec. Everything was pre-registered first:
`research/r26_preregistration.md`, pushed in commit 64ff669 before any number was computed. Data 2024-10-01 →
2026-11-30, re-fetched from both exchanges. Costs ×5 for every bar; tax at your 31.2%.

## 0. In one minute

- **Round 26 found one design that works, at a small cost: "I5T-k1.5".**
  - CoinDCX's bets on isolated margin at 5×, with a shared top-up reserve.
  - Delta stays on cross.
  - **A new trim rule:** each morning, a pair whose bets have grown past 1.5 times their target is cut back to the
    target.
  - The emergency stops stay as the last line of defence.
- **It passes every safety bar.** The poorer account's lowest point is **63.6%** of its half, on every coin list.
  The plan as it runs today would have fallen **below zero** once real bets are allowed to grow.
- **Its one miss:** it earns about **$31 a year less after tax** than the original cross plan would, against a limit
  of $30. That plan cannot exist, because CoinDCX's rupee futures have no cross margin. So the pre-registered verdict
  is **"usable at a cost"**, and **the decision is yours** (section 2).
- **My recommendation: accept it.** It is $1 a year past a line drawn against a design we cannot have, and it fixes
  the biggest risk the research has found.
- **Everything else:**
  - **Your daily rule stays.** Neither "every 8 hours" nor "3-day average" passes. A new idea (wait until the latest
    day agrees) adds nothing.
  - **The 15 × 12% copy stays a copy.** Its poorer account would have gone below zero.
  - **The swap rule fails.**
  - **The edge is not fading.** The rent gaps have widened over the 26 months.
  - **The tax readings** are close to before.
  - **The page's copies card** gets corrected history figures (C552).
- **Checks:** Round 25 was reproduced exactly on freshly fetched data, and the new code equals the old with its
  switches off.

## 1. Why Round 26 was needed

**What we knew before:**
- **20 Nov:** your CoinDCX app showed its rupee futures are **isolated-margin only**. The plan had assumed cross margin
  on both exchanges.
- **Round 25 (20 Nov)** found two things:
  - none of the isolated designs passed;
  - real bets **grow with their coin**, because futures hold a fixed number of coins. When a coin trebles while held,
    its bet trebles too, and the next jump hits one account three times harder.

**On this month's coin list it is worse.** The list is re-picked by the same rule: Delta turnover of $100k or more,
the same asset on both exchanges, listed on CoinDCX. It is 60 coins today, and includes **BLESS**, which rose 530% in
one day on 15 Oct 2025. On it, the plan as it runs today (cross on both, no protection) has these lowest points for
the poorer account:

| booking | the poorer account's lowest point |
|---|---|
| each bet kept at its starting size (how all research before Round 25 counted) | 29.8% of its half |
| **real futures (fixed quantity)** | **−17.7%: below zero, an empty account** |

**Analogy:** a pair of see-saw seats that are balanced only while each child stays the same weight. If one child
quietly grows to three times the weight, the next bump throws the other off. The trim rule is a daily weigh-in that
puts the big child back on a diet.

## 2. Round 26: what was tested, and the result

**Each design is 10 pairs of 10% with the cap of 6 facing one way; only the protections change.**

| | CoinDCX margin | emergency stops (both exchanges) | trim when a bet passes |
|---|---|---|---|
| **I5T-k1.5** | isolated 5× + top-ups | yes | 1.5× its target |
| I5T-k2 | isolated 5× + top-ups | yes | 2× |
| I3T-k1.5 | isolated 3× + top-ups | yes | 1.5× |
| I3T-k2 | isolated 3× + top-ups | yes | 2× |

The emergency stops are C550's rule: each short bet is stopped where its account would be at 25% of its half.

**Results** (costs ×5, the cautious case; ×1 is the real-cost case):

| | before tax a month | after tax | vs the cross plan, $/yr | after tax at real costs | Oct + Nov 2026 | poorer account's lowest | worst replay day | CoinDCX liquidations a year | verdict |
|---|---|---|---|---|---|---|---|---|---|
| **I5T-k1.5** | +3.62% | +2.49% | **−31** | +3.15% | +2.44% | **63.6%** | 47.7% | 2.8 | **USABLE AT A COST** |
| I5T-k2 | +3.68% | +2.53% | −26 | +3.18% | +2.36% | 55.5% (20.8% on one list) | 32.2% | 3.3 | FAIL |
| I3T-k1.5 | +3.55% | +2.44% | −37 | +3.18% | +2.69% | 63.6% (10.5% on one list) | 52.4% | 6.5 | FAIL |
| I3T-k2 | +3.33% | +2.29% | −55 | +2.99% | +2.52% | 39.9% | 30.6% | 7.5 | FAIL |
| *the cross plan (X), as researched* | +4.00% | +2.75% | — | +3.36% | +4.64% | 29.8% (fixed size) | — | — | *reference* |

**For understanding** (information only; cross margin is not available on CoinDCX's rupee futures):

| cross on both | vs X, $/yr | poorer account's lowest | worst replay day |
|---|---|---|---|
| no protection (real booking) | 0 | **−17.7%** | −21.8%, 4 days wiped |
| stops only | −20 | −1.2% | — |
| **trim only (2×)** | **−6** | **59.7%** | — |
| stops + trim (2×) | −15 | 31.3% | 18.1% |

**What the tables say, in plain words:**
- **The trim rule does almost all the work.**
  - On its own it lifts the poorer account from below zero to about 60%, for $6 a year.
  - The stops rarely fire once bets are kept small: none in 26 months for I5T-k1.5. They stay as the last line.
- **Isolated margin costs money mainly through liquidations:** 2.8 a year for I5T-k1.5.
  - The 10 Oct 2025 crash took three CoinDCX long bets (SOLV, SWARMS, GRIFFAIN).
  - AKE, a wild coin, took the CoinDCX short three times (18 Sep, 6 Nov and 13 Nov 2026).
  - Each time, the other half of the pair on Delta gains, so the pair loses about the fee plus slippage, not the bet.
- **The k = 2 and 3× versions fail on the coin-list checks:**
  - with HANA or AIN removed from the list, or at the $150k turnover floor, the poorer account falls to 10-21%;
  - 1.5× holds above 56% on every list.
- **The minute replays** (70 days: Round 23's 46 worst days plus every big-move day in Oct-Nov 2026) found no account
  wiped for I5T-k1.5. Its lowest moment was 47.7% of the half.
  - The minute model lost *less* than the daily model on the liquidation days, so no extra cost was added.

**The verdict, as pre-registered:**

**I5T-k1.5 is "usable at a cost".** Every bar holds except the cost bar:
- **Part A on all 8 coin lists:**
  - average month +1.5% or more;
  - no month below −4%;
  - poorer account at 40% or more;
  - t ≥ 2;
  - both years positive.
- **The account bar:** 63.6%.
- **The replays:** no wipe, lowest 47.7% against a bar of 25%.
- **Positive on Oct-Nov 2026:** +2.44%.
- **The cost bar** is "after tax, no more than $30 a year below the cross plan". It is **$30.9 below**.

**What the cost means in money:**
- On ₹85,000, $31 a year is about **₹2,600 a year after tax**, about ₹220 a month.
- The design still earns about **+2.5% a month after tax** in the cautious case, and about +3.15% at real costs.

**Your decision.** Pre-registration says the verdict "usable at a cost" goes to you:

| choice | what happens |
|---|---|
| **(1) accept I5T-k1.5 (my recommendation)** | B3 (15 Dec) builds it (section 3) and the March timetable holds |
| (2) no | March cannot use CoinDCX's rupee futures as tested; the options in section 3 |

**My reasons, as your adviser:**
- **The $30 line was drawn against a design that cannot exist on CoinDCX's rupee futures.** The real comparison is
  this design or no March. The miss is $0.90 a year, well inside what the coin-list checks move.
- **The trim rule removes the biggest risk** the research has ever found (accounts emptied by grown bets), for a few
  dollars a year.
- **The alternatives are worse:**
  - (a) USDT-margined futures break the tax opinion;
  - (c) every other Indian venue a bot could reach either refuses us (Pi42, and ZebPay today) or has no API;
  - (d) a smaller isolated plan earns less for the same work.

## 3. If you accept: what B3 builds (15 Dec), and if not

**If you accept, C550's order path gains:**
1. **Isolated margin on CoinDCX at 5×**, or the coin's maximum if lower. The leverage is set before each order
   (`positions/update_leverage`). Delta stays on cross.
2. **A top-up watch:** every minute, a CoinDCX bet whose margin has fallen below 1/5 of its size is topped up from the
   free balance (`positions/add_margin`). Margin no longer needed is returned at the 06:00 run
   (`positions/remove_margin`).
3. **The trim:** at the 06:00 run, a pair whose larger bet is above 1.5 × 10% of equity is cut back to 10%, with
   reduce-only orders on both exchanges.
4. **The stops on both exchanges at the current half:** your account's present half, not its starting half. Today
   that is $534 against $500.
5. **CoinDCX's own rupee result.** The order path books CoinDCX's result as CoinDCX reports it in rupees, not a figure
   it works out itself. This settles the ₹102 → ₹106 question in `reports/2026-12-01_monthly_review.md` section 2.
6. **The paper ledger adopts the trim** and models isolated liquidations and the stops, so paper and real money keep
   the same rules (a C-change with tests).

**The deposits stay equal rupees:** ₹8,500 each for the pilot, ₹42,500 each for March.
- Isolated margin needs free balance on CoinDCX for top-ups. Round 26's design keeps it there (entries refused for
  lack of margin: half a day a year).

**If you say no:** March cannot use CoinDCX's rupee futures as tested. The options are:
- **(a)** USDT-margined futures, which have cross margin. Not recommended: buying USDT is a crypto purchase, and it
  breaks the tax opinion's "no crypto ever bought" basis.
- **(c)** a census of Indian exchanges with cross margin on rupee futures. I would start it at once, but the October
  census found none a bot can reach.
- **(d)** a smaller plan on isolated margin, under its own pre-registered test.

## 4. The checks behind the result

| check | result |
|---|---|
| Round 25 reproduced on its own window with re-fetched data | **exact**, all five designs to every digit (X, XQ, I2, I3T, I5T) |
| the new code with stops and trim switched off == Round 25's code, on the new data | **exact** (X, XQ, I3T, I5T: net, lowest account, transfers, liquidations) |
| the minute replays with stops off == Round 25's minute code | **exact** |
| CoinDCX's rules re-read for 64 coins | 60 of the list listed; most at 5× / 1.5% / 1.5%, majors 10-25× (`research/r26_dcx_rules.json`) |

## 5. The rest of the refresh

**(a) The plan's research on the new data** (60 coins, 26 months; Round 23's engine with the cap):

| | result |
|---|---|
| average month before tax | **+4.00%** at ×5 costs, +4.88% at real costs |
| after tax | **+2.75%** at ×5, **+3.36%** at real costs |
| worst month / losing months | −1.38% / 6 of 26 |
| the two years | +9.6% and +89.7% |
| **Oct 2026: research +4.32% (real costs), your paper +3.43%** | inside the research's range (−0.29% to +12.02%), at its 50th percentile |
| **Nov 2026: research +2.23%, your paper +3.07%** | inside, 46th percentile |
| the poorer account's lowest | 29.8% fixed size; −17.7% real booking (section 1) |

**Is the edge fading?** No:
- the widest gaps have grown by about 68 points a year (t 3.2);
- the plan's monthly result trends up (t 2.2);
- October-November were quieter than the spring (+2.3% a month before tax at ×5, against +4.5% over the last 8 months).

**The page's jump line (C547), on the new list:**
- the jump on an account's largest short bet that would empty it is **+499%** at the median with fixed-size bets, and
  **+446%** with real bets;
- the worst day with real bets: **+59%**;
- real bets fall under +300% on 17% of account-days, against 2% with fixed sizes.
- **With the trim rule** no bet stays above 1.5× its target for more than a day, so this line stays far away.

**G2:** CoinDCX's rent equals Binance's on 191 of 191 coins (4 Dec).

**ZebPay:** its futures interface answered every request today with a "403" refusal page, so its rent could not be
compared. On 8 Oct it copied Binance's. This changes nothing for the plan.

**(b) The Binance book's research** (an experiment): its source data is every Binance coin's full history. The
download was restarted after Round 26; the result goes in the 1 January review. The book's own forward record:
- −0.89% since 1 Oct (the book that trades);
- +5.79% for the tournament's base book.

**(c) Forward re-tests, 1 Oct to 3 Dec** (the rule tournament's own records):

| rule | against | result | verdict |
|---|---|---|---|
| N2 | the base book | −2.5 points (t −0.96) | not admitted |
| N2+N3 | the base book | −3.2 points | not admitted |
| K4 | N2+N3 | −1.8 points | not admitted |
| N4a, K2, the maker-first rebalance | — | not recorded by the tournament | no forward record |

**(d) The spot pot:** off since 23 Oct; frozen at −1.04%, with $1.14 of 1% TDS withheld.

**(e) When and how often to decide** (Round 19 re-run). First, Round 19's own code was switched to the corrected
hourly-rent rule:
- on its old window, the corrected rule takes the base's rent from an inflated +108% a year to +51%;
- coins that are hourly *now* had been counted hourly for their whole history.

**Then on CoinDCX's 60 coins to November** (Round 19's bar: +3% a year, t ≥ 2.5, ahead in 3 of 4 half-years and the
last 6 months, and at least as good at ×5):

| | vs the daily rule | t | half-years ahead | last 6 months | at ×5 costs | Oct-Nov 2026 | verdict |
|---|---|---|---|---|---|---|---|
| decide every 8 hours | +1.3% a year | 2.35 | 2 of 4 | +2.2% | as good | +$2.33 | fail |
| 3-day average | +6.5% a year | 3.52 | 3 of 4 | +6.0% | **worse** | −$7.14 | fail |
| latest day must agree (new) | 0.0% | −0.07 | 1 of 4 | −0.3% | as good | $0.00 | fail |

**Your daily rule at 06:00 IST stays; the two copies keep running.**
- Their own forward records since 6 Oct: 8 hours −$14.96, 3-day −$1.30. November alone: −$1.74 and +$2.69.
- **The page's "how to read it" figures were Round 19's, before the hourly-rent fix.** They are now the re-run's
  (C552):
  - 8 hours: about **$1.07 a month** ahead (was $2.90), in 65% of 30-day windows;
  - 3-day: about **$5.64 a month** (was $6.40), in 65%, swinging from −$9.84 to +$36.85.

**(f) The 15 × 12% copy:**
- **On history:** +$21.82 a month before tax over your plan, ahead in 22 of 26 months. But its poorer account would
  have gone **below zero (−61%)** on BLESS's day.
- **Forward:** +$26.07 since 8 Oct; +$49.30 over October-November in the replay.
- **It stays a copy.** If you accept I5T-k1.5, "15 × 12% with the trim" can be its own pre-registered test after
  March.

**(g) The swap rule (S80):** +$8 a year, t 0.74, behind on October-November. **Fails.**

**(h) The three after-tax readings (as your tax adviser, not a registered CA):**

| reading, after tax a month | new data (costs ×5; real costs in brackets) | the 1 Nov readings |
|---|---|---|
| business income, both legs netted (my opinion) | **+3.02% (+3.65%)** | +2.66% (+3.31%) |
| the CoinDCX leg alone taxed as crypto | −0.26% (+0.45%) | −1.17% (−0.45%) |
| both legs taxed as crypto | −3.99% (−3.23%) | −4.90% (−4.12%) |
| with the cap, business income | +2.75% (+3.36%) | — |
| the Round 26 design, business income | +2.49% (+3.15%) | — |

- The opinion holds: business income, at your slab rate.
- The risk reading (if the department treated a leg as crypto) is less bad than in November, but still a loss.

**(i) The book on Delta India (C521):**
- **Forward:** −2.1% since 2 Oct (October +0.2%, November +4.0%, December so far −6.0%).
- **Research:** +4.03% a month backtested, +2.69% in the planning case, worst month −12.3% (corrected 4 Dec: "about
  −15%" was C531's $100 row; at $500 it is −12.3%, `reports/2026-12-04_round27_more_pairs_and_500.md`).
- The Binance book it copies: −0.89% since 1 Oct.
- **Its rent:** counted live, at each exchange time, with the coin's interval read live. The 1 Nov hourly bug cannot
  happen there; at a switch to or from hourly it can miss up to three payments. Fixing that is worth doing only if
  the book ever becomes a strategy.
- **My view:** not before March. A pre-registered test as a second India-only strategy can come after the plan is live.
  Your call then.

## 6. What changes now

- **C552 (pushed; deploy below):** the page's copies card shows the corrected history figures, and says the December
  check found neither timing rule beats yours.
  - Three tests were written against the old wording and figures; they are updated (c538, c541, c542).
  - The boot test now makes its own folder.
  - **The full battery: 67 of 67.** The bot boots as `OMEGA C552`.
- **Waiting for your decision:** I5T-k1.5 (yes or no). B3 on 15 Dec builds it if yes.
- **Nothing touches real money:** `C488_LIVE_OK` and `C550_LIVE_OK` stay False.

## 7. Termius (deploy C552)

```
sudo -u omega git -C /home/omega/omega pull
sudo systemctl restart omega
sudo journalctl -u omega --since "3 min ago" | grep -m1 "OMEGA C55"
```

Expect `OMEGA C552`. Any time is fine except 05:30-06:30 IST.

*Files:*
- `research/r26_round26.py` / `.txt` / `.json`, `research/r26_dcx_rules.json`;
- `research/r26_refresh_items.py` / `.txt` / `.json`;
- `research/c537_timing.py` (C549 rule, CoinDCX option, L1) and `research/c537_timing_dec2026.txt` / `.json`.
