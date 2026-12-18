# Round 27: can 15 × 12% join your plan, and where should $500 more go?

Runs 4 Dec 2026, ~14:30-14:45 IST; written up by ~18:15 IST. Pre-registered first: `research/r27_preregistration.md`, pushed in commit b198be7
before any number was computed. Costs ×5 for every bar; tax at your 31.2%.
- Part A and B1: Round 26's data (2024-10-01 → 2026-11-30), coin list (60 coins), CoinDCX rules and 70 replay days.
- B2: the Binance archive re-fetched to 30 Nov 2026 (930 of 935 symbols; 5 with Chinese-character names have no
  archive), Delta India's live contract list (251 perpetuals, read today).

*I am not a registered CA; the tax lines are my reading, as before.*

## 0. In one minute

- **Your choice is recorded: the plan uses I5T-k1.5.** Routine B3 (15 Dec) builds it.
- **15 × 12% cannot join the plan. With real margin rules it earns less, not more.**
  - On paper, with no margin limits, it was ahead of your plan by $21.82 a month before tax. But its poorer account went
    below zero on BLESS's day (−61%).
  - With CoinDCX's real margin and your plan's protections, it earns **+0.13% a month after tax, against your +2.49%**.
    That is **$284 a year less**. CoinDCX closes its bets **57 times a year** (yours: 2.8), and on **156 days a year**
    it cannot open the bets it wants.
  - The two steps in between fail too (section 1). **Your 10 pairs × 10% stays.**
- **The $500: put it into your own plan, making it $1,500.**
  - **The same plan at $1,500 earns the same rate:** +2.50% a month after tax at cautious costs. That is about
    **₹1,060 a month more after tax** than at $1,000, or about ₹12,800 a year. Every safety bar holds.
  - **The book on Delta India at $500 fails the safety bar.** Its worst month was **−12.3%** (October 2022); the limit
    is −10%. Even if it passed, its cautious after-tax month (+1.79%) is below the plan's (+2.50%).
  - **Every other alternative was already ruled out.** Strategies on Binance would be taxed as crypto (30% + cess on
    every gain, losses not set off) and need money sent abroad (`reports/2026-10-04_plain_english_guide.md`). The
    other Indian exchanges either have no API for a bot or lost to CoinDCX when tested in October (Rounds 22-22c:
    `reports/2026-10-08_c542_best_pair.md`, `reports/2026-10-09_mudrex_coinswitch.md`), and ZebPay refused the
    research machine on 4 Dec (the December refresh, section 5).
- **Nothing changes in the bot until you say yes.** If you do, only the 1 March deposit changes: **₹63,750 on each
  exchange** instead of ₹42,500 (₹1,27,500 in all). The February pilot stays ₹8,500 each.

## 1. Part A: why 15 × 12% loses money once margin is real

**What was tested.** Your plan with I5T-k1.5's protections (CoinDCX isolated at 5× with top-ups from the spare balance,
Delta on cross, the emergency stops, the 1.5× trim). Only the number of pairs and the size of each bet change.

| design | bets per exchange | after tax a month | vs yours ($/yr after tax) | worst month | poorer account's low | forced closures a year | days a bet couldn't open | verdict |
|---|---|---|---|---|---|---|---|---|
| **yours: 10 × 10%** | $1,000 on a $500 half (2×) | **+2.49%** | 0 | −1.47% | **63.6%** | **2.8** | 0.5 | stays |
| 15 × 12% | $1,800 (3.6×) | +0.13% | **−284** | −17.49% | 21.7% | 56.9 | 156 | FAIL (12 of 13 bars) |
| 15 × 10% | $1,500 (3×) | +1.59% | −109 | −9.78% | 56.1% | 34.0 | 95 | FAIL (8 of 13 bars) |
| 10 × 12% | $1,200 (2.4×) | +2.91% | **+50** | −2.32% | 47.8% | 5.1 | 5.6 | FAIL (2 of 13 bars) |

**Why the bigger book breaks.** On CoinDCX each bet is isolated at 5×: the exchange locks one fifth of the bet as its
margin, and closes the bet after roughly a 20% move against it unless the bot tops it up from the spare balance.
- **Yours:** 10 bets of $100 lock $200 of the $500 half. That leaves **$300 spare, about $30 a bet.**
- **15 × 12%:** 15 bets of $120 lock $360. That leaves **$140 spare, about $9 a bet.**
- On the first big day the spare money runs out. The exchange then closes bets at a loss, and on 156 days a year there
  is not even enough spare money to open the bets the signal picks.

**Analogy:** a delivery van built for 100 kg. Ten 10 kg parcels ride safely with room to spare. Fifteen 12 kg parcels
(180 kg) look like more deliveries on paper, but the springs give way on every pothole, and some days parcels have to
be left at the depot. The heavier van ends the year with fewer deliveries.

**More money does not fix it.** Each bet is a share of the account (12% of it), so at $1,500 or $5,000 the bets grow
too, and the van is still 80% overloaded.

**The closest one, 10 × 12%,** earned $50 a year more after tax (HAC t 3.54) but failed two bars:
- on one of the robustness coin lists (coins trading at least $75k a day), its poorer account fell to **21.5%** of its
  half (the bar is 40%);
- it was behind yours in Oct–Nov 2026 (−0.57 points).
- $50 a year is about ₹4,250. It is not worth an account that can fall to a fifth.

**Result: none passes; 10 × 10% stays inside I5T-k1.5.** The 15 × 12% paper copy keeps running on the page as a copy.

**Check:** the base in this run equals Round 26's I5T-k1.5 to the 4th decimal (after tax 2.4929%, poorer account
63.637%).

## 2. Part B: where $500 more earns the most

### B1. Your plan at $1,500

| | at $1,000 (Round 26) | **at $1,500** | bar |
|---|---|---|---|
| before tax a month (costs ×5) | +3.62% | **+3.63%** | ≥ +1.5% |
| after tax a month (costs ×5) | +2.49% | **+2.50%** | |
| after tax a month (real costs) | +3.15% | **+3.14%** | |
| worst month | −1.47% | **−1.44%** | ≥ −4% |
| worst 12 months (sum) | +9.0% | **+9.2%** | |
| poorer account's lowest point | 63.6% | **54.7%** | ≥ 40% |
| forced closures a year | 2.8 | **2.3** | |
| minute replays: lowest, wiped | 47.7%, 0 | **41.5%, 0** | ≥ 25%, none |
| Oct + Nov 2026 | +2.44% | **+3.38%** | positive |
| robustness lists | all hold | **all hold** (worst month −1.98%, lows 52.8–54.7%) | |

**Every safety bar holds.** At the bigger size a few more coins fit Delta's whole contracts, so the pairs differ a
little and the lowest point differs (54.7% against 63.6%). Both are well above the bar.

**In rupees (cautious costs, after tax, history's average, not a promise):**
- $1,000: about ₹2,120 a month;
- **$1,500: about ₹3,190 a month**;
- **so the extra $500 adds about ₹1,060 a month** (about ₹1,330 at real costs).

### B2. The book on Delta India at $500

The same simulator as C531, unchanged: the traded rule (N2+N3, GK volatility, dial 20%, top 20), whole Delta contracts,
nothing under one contract or $6, Delta's fees and funding drag, no interest on idle cash.

| | the book at $500 |
|---|---|
| history | Jun 2020 → Nov 2026 (78 months) |
| before tax a month | +3.90% |
| the planning case (cut by a third) | +2.60% |
| **after tax a month, planning case** | **+1.79%** (uncut history: +2.68%) |
| losing months | 37% |
| **worst month** | **−12.3% (October 2022)** |
| worst 12 months | −16.3% (Aug 2022 → Jul 2023); 13% of all 12-month windows lost money |
| the last 24 months | +4.56% a month, 38% losing months, worst −6.0% |
| its paper record since 2 Oct | Oct +0.18% (37th percentile of its history), Nov +4.02% (55th); 1–4 Dec −6.0% |
| over the plan's 26 months | +4.61% a month before tax; correlation with the plan 0.05 (they move independently) |

**Check:** cut at August 2026, this run gives +4.02% a month, worst −12.3%, 37% losing. C531 gave +4.03%, −12.3%, 37%.
The 0.01 gap is Delta's contract list, which is read live and has changed since October.

**Two small errors found in older write-ups (numbers only in the text; nothing computed changes):**
- C531's printed header said "2020-02"; its months in fact began in June 2020, after the rule's warm-up.
- Round 26's pre-registration and the December refresh report (item (i)) gave the book's worst month as "about −15%".
  That was C531's $100 row (−15.8%); at $500 it is −12.3%. The refresh report is corrected; the pre-registration stays
  as it was pushed.

**Analogy:** your plan is a toll booth. It earns a small fee from the gap between two exchanges' rents, whichever way
prices go. The Delta book is a surfer. It rides price trends and has great months (+30.6% once), but it wipes out in
bad seasons: the 2022 crash cost it 12% in October 2022 alone, and 16% over the following twelve months.

### The rule (fixed before the runs) and the result

1. **Compare** B1's after-tax month at costs ×5 with B2's planning case after tax: **+2.50% against +1.79%**.
2. **Acceptable only if** the worst month is −10% or better and no 12-month window lost more than 20% (and, for B2, its
   paper record sits inside its history's range):
   - **B1: acceptable** (−1.44%; its worst 12 months still gained 9.2%);
   - **B2: not acceptable** (−12.3%), although its 12-month worst (−16.3%) and its paper record pass.
3. **Recommended: B1, the $500 into your plan.**
   - It would win even without the safety bar: B2's uncut history (+2.68%) is only 0.18 points above B1, and the rule
     needs 0.5 points to choose the riskier bet.

**What B1 does not give you:** a second, independent source of profit. Both halves of $1,500 depend on the same two
exchanges and the same rent gap. The Delta book would have been that second source, but its bad seasons are bigger
than the plan accepts. It keeps running on paper, and the 1 Jan review will look at it again.

## 3. What changes if you say yes

**The bot:** nothing now.
- The paper ledger stays at $1,000. Every gate is in percent, and keeping it unchanged keeps the record comparable.
- B3 (15 Dec) builds I5T-k1.5 with the capital read from the settings, so March can start at $1,500 without a code
  change.

**Your deposits:**
- **1 Feb, the pilot:** unchanged, ₹8,500 on each exchange.
- **1 Mar, the live start:** top up to **₹63,750 on each exchange** (₹1,27,500 in all), instead of ₹42,500 each. On
  Delta that is $750 at its ₹85; on CoinDCX it is 601.42 USDT at its ₹106.
- Equal rupees on each exchange, as before, so both accounts carry the same leverage.

**Exchange risk:** ₹63,750 sits on each exchange instead of ₹42,500. Keep only the plan's amount on each, as before.
Both exchanges had trouble this autumn: CoinDCX's futures went close-only for some hours on 30 Oct, and it disclosed
"wallet-sweeping" losses on 22 Oct, which it says it covered.

**Tax** (my reading as your stand-in CA, not a registered one):
- **The same treatment:** speculative business income in ITR-3 (Schedule BP), at your 31.2%. The extra $500 changes
  only the amounts.
- **Tax year 2026-27** (to 31 Mar 2027: the pilot and March): about ₹1,500–3,000 of tax. That is under ₹10,000, so no
  advance tax; pay it as self-assessment tax before filing.
- **Tax year 2027-28:** about 1.5 times the earlier estimate. Profit roughly **₹75,000–1,05,000** before tax; tax
  roughly **₹23,000–33,000**.
  - So advance tax is due (it already was at $1,000): **15 Jun 2027 (15%), 15 Sep (45%), 15 Dec (75%), 15 Mar 2028
    (100%)**.
  - The monthly habit covers it: move 31.2% of each month's net profit to a separate savings account.
- **No tax audit:** the turnover counted for speculative trades (the sum of the trades' profits and losses) stays far
  below the limits.

**Your answer (4 Dec, ~21:09 IST): "yes , go with 1500 usdt for March".** Recorded: March starts at $1,500, deposited as
**₹63,750 on each exchange** (₹1,27,500 in all). That is $750 on Delta and about 601 USDT on CoinDCX at its ₹106; the
plan counts in rupees, so it is not 1,500 USDT. The pilot stays ₹8,500 each, the paper record stays at $1,000, and a
partial pass at the go/no-go still means $500.

## 4. Also done today: the December refresh's item (b)

The Binance book's research (`research/c493_target_probability.py`, crypto only, descriptive) needed the full Binance
archive, which finished downloading today, so it was run now instead of on 1 Jan. Output:
`research/c493_target_probability_dec2026.txt` (the 26 Sep run stays in `research/c493_target_probability.txt`).

| the Binance book (crypto only) | the 26 Sep run | **the 4 Dec run (data to 30 Nov)** |
|---|---|---|
| top 40, dial 15%: a year / Sharpe / worst fall | +32.3% / 1.42 / 31% | **+30.2% / 1.34 / 31%** |
| its last 12 months, a month | +3.34% | **+1.33%** |
| its last 24 months, a month | +2.17% | **+1.72%** |
| the traded size (top 20 at $250, dial 20%): a month / worst month / worst 12 months | +3.66% / −18.6% / −33% | **+3.62% / −18.6% / −33%** |

**Reading:** the long history is unchanged. The last 12 months were weaker on Binance's wide list (+1.33% a month).
The Delta book (B2), with fewer coins and whole Delta contracts, had a better last 12 months (+4.81% a month, worst
−2.4%), but its 2022 month of −12.3% still decides the answer above. Nothing here changes the plan; the book is an
experiment and stays on paper.

## 5. Files

- `research/r27_preregistration.md` (b198be7, before the runs)
- `research/r27_round27.py` / `.txt` / `.json`: Part A and B1
- `research/r27_book_delta.py` / `.txt` / `.json`: B2 and the rule
- `research/c493_target_probability_dec2026.txt`: the refresh's item (b)
- this report; the Atlas; the timeline; routine B3's instructions
