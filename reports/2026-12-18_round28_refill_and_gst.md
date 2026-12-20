# Round 28: refilling shrunk pairs, a gap counted after GST, and what the plan really earns

18 Dec 2026, ~22:30 IST.
- **The request:** the operator, with five screenshots: "re analyse everything down to the bit logically and
  rationally to maximise profits".
- **Pre-registered first:** `research/r28_preregistration.md`, pushed 281c3fbd before anything ran.
- **The code and its output:**
  - `research/r28_round28.py`, `research/r28_round28.txt` and `.json`;
  - the four double-checks: `research/r28_diag1.py` … `r28_diag4.py`, output in `research/r28_diagnostics.txt`.

## 1. The short answer

1. **Counting GST when choosing pairs (G) passed every bar.**
   - **On $1,000:**
     - **cautious costs (×5):** +$51 a year after tax;
     - **real costs (×1):** +0.30% a month after tax, about +$36 a year.
   - **Safer too:** liquidations fall from 3.3 a year to 2.3, and the worst month improves from −2.30% to −1.15%.
   - **Consistent:** it was ahead in all five half-years.
   - **Not switched on.** The pre-registration says the operator decides (section 7).
2. **Refilling shrunk pairs earns more and fails on safety.**
   - It adds +$64 to +$99 a year.
   - But on 13 Apr 2026, BLESS jumped +302% in a day. With the refill, the Delta account fell to **9% of its half** (the
     bar is 25%). Without it, 46%.
   - The shrinking is a brake: a coin that has crashed is the coin most likely to bounce violently. Shrinking leaves
     less money on it.
3. **The engine finding: the plan earns less than the research said, and the paper had already shown it.**

   The profit measure used in Rounds 22–27 held every pair at full size forever. The real accounts let pairs shrink.

   | per month, on $1,000 | before tax, cautious costs (×5) | after tax, ×5 | after tax, real costs (×1) |
   |---|---|---|---|
   | the old measure (Round 26, I5T-k1.5) | +3.62% | +2.49% | +3.15% |
   | **the real accounts (Round 28)** | **+1.97%** | **+1.36%** | **+2.08%** |
   | the real accounts with G | +2.59% | +1.79% | +2.38% |
   | **your paper, Oct and Nov** | — | — | **+2.22% and +2.11%** |

   - Your paper's real record sits on the real-accounts line, not the old one.
   - The page's months already show this (C553: +3.22% / +2.22% for October, +3.07% / +2.11% for November).
4. **For March at $1,500 (₹63,750 each exchange):**
   - expect about **$31 a month after tax**, or about **$36 with G**, at real costs;
   - the cautious case is about $20 (or $27 with G).
   - The old research said about $47.
5. **C557: the page's one-coin-jump sentence now describes I5T-k1.5.** It names the emergency stops and CoinDCX's own
   margin per bet, not "one shared balance". There are 18 tests, and the full battery passes, 74 of 74 (section 8).

## 2. What the screenshots showed, checked against the server and the exchanges

**The page at ~21:00 IST (C556, 4 min after the install):**
- **The equity:** $1,083.70 (+8.37%). The figures were re-checked at 21:04 IST from both exchanges' live prices:
  Delta $701.55 + CoinDCX $381.69 + $0.49 of rent waiting = $1,083.73.
- **The months:**
  - each one ties to the ledger ($1,083.10 at the 06:00 run);
  - the tax so far is $25.93.
- **The tax card:** "appears after the next 06:00 run", as designed. The first statement is written tomorrow.

**The pairs:**
- Ten pairs, 6 facing down on Delta and 4 up (the cap is 6).
- Rent +$97.40, fees $11.55, moving money $3.00, price +$0.25.

**The sizes are the starting point of this round:**
- only **$795.86 of $1,083.10** is at work (73%);
- KAITO is at 0.32× its target, JCT 0.41×, AIN 0.52×;
- NMR is at 1.26×.

**One stale sentence** ("each exchange keeps all its bets on one shared balance"): fixed by C557 (section 6).

**The terminal:**
- C556 installed at 20:56:49, both services active;
- the log push's check passed;
- "*** System restart required ***", 25 updates (10 of them security fixes): section 9.

**The server's own log (21:17 IST push):** the C550 dry run's boot read the real accounts first (no balance, no
positions), then rebuilt the ten pairs on CoinDCX's isolated 5×:
- rupees matched within ₹1 on 9 pairs; NMR's legs were ₹51 apart (CoinDCX ₹11,712 vs Delta ₹11,763);
- every falls bet got its stop;
- the day line: "dry vs paper: 1 explained, 0 unexplained";
- phone alerts: "off: data/alerts.json is not there"; the dead-man's switch: "off: data/heartbeat.json is not there".

## 3. The engine finding

**Two engines, one plan.**
- **The profit side (`legs6`)** booked each pair as a fixed share of the starting $1,000, every day. That is a pair
  that never shrinks and never grows.
- **The accounts side (`sides6`)** held a fixed number of coins, as the paper and the live bot do.
- The safety bars came from the accounts side; the profit came from the other. Round 28 measures profit in the
  accounts, with 18% GST on funding paid. The code check passed: with the new switches off, the copied engine
  reproduces Round 26's exactly.

**Where the difference comes from (costs ×5, before tax, a month):**

| | without GST | with GST |
|---|---|---|
| old measure (full-size pairs) | +4.26% | +3.62% |
| real accounts (pairs shrink) | +2.51% | +1.97% |

- **The shrinking costs about 1.75% a month.**
  - Pairs averaged 82% of their target.
  - The pairs that shrink most are the ones whose rent is highest. A coin pays a big rent because traders are crowded
    on it, and such coins tend to fall.
- **GST on funding paid costs about 0.54% a month in the real accounts**, ~$65 a year on $1,000.
  - My earlier rough figure (~$25 a year) was too low.
  - Each leg pays GST on the rent it pays, even while the pair as a whole is being paid. The other leg's receipts do
    not cancel the GST.

**The check against real data.** At real costs, the real-accounts measure gives:
- October 2026 **+3.06%** (your paper: **+3.22%**);
- an average month of +3.02% before tax.

The old measure gave October +4.27% and an average month of +4.58%. November differs more (the research's +0.84% vs
your +3.07%) because the paper trades the live coin list, not the research's 60.

## 4. The results (costs ×5; after tax per month; $ a year against the base after each one's calibration)

| | before tax | HAC t | worst month | down months | poorer account | after tax | vs base | ×1 after tax | Oct+Nov | liquidations / yr | refills / yr | size vs target | replay low |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base (I5T-k1.5) | +1.97% | 5.04 | −2.30% | 8/26 | 63.4% | +1.36% | — | +2.08% | −0.09% | 3.3 | — | 82% | 46.2% |
| F1.5 | +3.03% | 5.75 | −1.97% | 7/26 | 54.3% | +2.09% | +$87 | +2.69% | +1.41% | 6.5 | 49.9 | 98% | **9.2%** |
| F2 | +2.75% | 5.46 | −3.28% | 7/26 | 63.4% | +1.89% | +$64 | +2.71% | −0.87% | 4.2 | 21.0 | 91% | **10.1%** |
| **G** | **+2.59%** | **7.11** | **−1.15%** | **5/26** | **54.3%** | **+1.79%** | **+$51** | **+2.38%** | **+3.11%** | **2.3** | — | 85% | **46.7%** |
| F1.5+G | +3.17% | 6.82 | −1.15% | 5/26 | 54.3% | +2.18% | +$99 | +3.00% | +3.56% | 6.5 | 38.2 | 99% | **13.7%** |
| F2+G | +3.12% | 6.96 | −1.15% | 6/26 | 54.3% | +2.15% | +$95 | +2.85% | +3.37% | 2.8 | 14.0 | 92% | **7.5%** |

No emergency stop fired in the daily model for any variant.

**The verdicts:**
- **G: PASS.**
  - **Safety:** every safety bar holds.
  - **Wobble lists:** they hold too. The lowest is "without MEME", with the poorer account at 41.8% (bar 40%).
  - **Better than the base:** +$51 a year (bar $50); daily difference HAC t 3.88 (bar 2.5); ahead in 5 of 5
    half-years; ahead at ×1; ahead on Oct–Nov alone.
- **F1.5, F2, F1.5+G, F2+G: FAIL.**
  - All four fail the replays (the poorer account at 25% or more of its half).
  - F2 and F1.5+G also fail a wobble list. F2 also fails "Oct–Nov positive" and "ahead on Oct–Nov".

## 5. Why

**G picks better pairs, not only cheaper ones.**
- Without GST in the accounts, G still earns +2.94% a month against the base's +2.51%.
- So about 0.43 points come from choosing better pairs, and about 0.19 from paying less GST.
- **Which pairs a plain gap prefers:**
  - Take a pair where one leg pays 50% a year and the other receives 100%. The plain gap is 50%.
  - That pattern means the coin is crowded on both exchanges at once. Such coins jump.
  - After GST, that gap is 41%. G ranks such a pair lower, and liquidations fall by a third.
- **Checked by hand:** G's signal was re-computed by hand on 5 random coin-days, and it matches the code.

**The refill puts money where the jumps are.**

| BLESS on 13 Apr 2026 | coins held on Delta | at the run's price | its emergency stop |
|---|---|---|---|
| base | 2,500 | $21 | +2,936% away |
| F1.5 | 25,000 | $214 | +333% away |

- In F1.5, BLESS was refilled again and again as its price fell (among them 10 Dec 2025, 19 and 31 Jan 2026).
- **On 13 Apr 2026** it touched **+302%** within the day.
- Minute by minute, Delta's account went to 9.2% of its half, and the stop closed BLESS.
- In the base, the same jump moved about $64 between the two accounts (Delta's loss, CoinDCX's gain). Delta stayed at
  83% of its half.

Like a shop that keeps restocking the one item whose price just collapsed: when that item's price suddenly triples, the
shop that let its stock run down is the one still standing.

## 6. C557: the page and the log say what I5T-k1.5 does

**On the page:**
- **Before:** "No guard passed its test (Round 23); with real money, each exchange keeps all its bets on one shared
  balance". That was true for cross margin, before C554.
- **Now, for each account's biggest falls bet:**
  - the move at which its emergency stop closes it (its account then at a quarter of its half);
  - on CoinDCX, how far its own margin and the free balance carry it, and that no other bet is touched.
- **With today's numbers it will read about:**
  > the emergency stops would close Delta's biggest falls bet, BEAT, at +…%, and CoinDCX's biggest falls bet, NMR, at
  > +…%. … NMR's margin and the free balance carry it to +…%; no other bet is touched.

  The figures come from the 06:00 run.

**In the daily log:** "one-coin jump, the emergency stops (an account at 25% of its half): Delta +…% (…), CoinDCX +…%
(…; CoinDCX closes it itself at +…%)".

**Unchanged:**
- C547's numbers (`empty`, `after100`) stay as they were;
- a ledger without the stops keeps the old sentence;
- nothing is traded on it.

**Tests:** `omega_c557_test.py` has 18 checks. They include CoinDCX's close checked by brute force (+411.95% vs the
formula's +411.90%), the page's JavaScript parsed by node, and the sentence run in node. One check in
`omega_c547_test.py` was adapted on purpose (the log sentence).

## 7. Your decision: G

- **Recommended: switch the paper and the dry order path to G (C558), and keep today's rule running beside it as a
  copy on the page.**
  - Both stay paper.
  - You would have about 10 weeks of forward evidence before the 20 Feb go/no-go.
  - The change is one function, the signal, in two places, with tests.
- **The alternative:** run G only as a copy first, and switch later. It is safer for the record, but March would then
  start on a rule that has had less forward time as the main rule.

Either way, nothing changes until you say.

## 8. Checks

- **Before trusting the round:**
  - the data reproduce Round 26's number to 12 decimals;
  - the copied engine equals Round 26's on 11 measures, including every liquidation, trim, book and day result;
  - the equity log ties to the end.
- **Diagnostics (reported, not bars):**
  - the GST split;
  - October and November at ×1 and ×5;
  - G's signal by hand;
  - BLESS's sizes and stops on 13 Apr 2026.
- **The battery:** the full test battery was re-run after C557, on a copy of the repo with its git history: **74 of 74
  pass**, the boot test included.

## 9. Your server: the restart it asks for

The login screen says "*** System restart required ***" and lists 25 updates (10 security). These are routine Ubuntu
fixes. **Do it at a quiet hour, never 05:30–06:30 IST**, for example tomorrow at 12:00. The commands are in the chat
reply. Check the firewall service is active before and after.

## 10. Tax notes (I am not a registered CA; this is my best reading)

- **GST on funding paid is a real cost, and you cannot claim it back.**
  - You are not GST-registered, and trading is not a supply you charge GST on.
  - It still counts as an expense against your trading income. C556's statement already books it in the costs.
- **Expenses spent only on this trading business can be deducted from its income.** Examples:
  - a fair share of internet and phone;
  - a share of the laptop's depreciation;
  - subscriptions used to run the bot.

  Your server is on Oracle's free tier, so it has no cost to claim.
- **At your 31.2% slab, ₹1,000 of such expenses saves ₹312 of tax.**
  - Keep the invoices.
  - If you want, the statement can take them from a small file on the server (data/tax/expenses.json). Say so, and
    tell me the monthly amounts in rupees (no invoices in chat).
- **The tax estimate for a full year at $1,500 is lower now.** At real costs the plan's profit before tax is about
  +3.0% a month, about ₹46,000 a year. The tax at 31.2% is about ₹14,400 (about ₹16,500 with G). The go/no-go will
  re-state this on the latest figures.

## 11. C558: the plan switched to G (20 Dec 2026)

The operator, 20 Dec: "yes switch now".

**What changed:**
- **The paper plan** judges each coin's 7-day gap after the 18% GST on rent paid. That decides which coins it opens,
  which it keeps, how it ranks them and how it counts the 6-of-10 cap.
- **The GST rate is the books' own** (`C532_FUNDING_GST`, on both legs on CoinDCX's rupee futures). The paper already
  charges that GST on funding paid.
- **The practice order path (C550)** has no rule of its own: it copies the paper's book. So it follows G with no change.
- **Your old rule runs beside it** as the copy "Without the GST count".
  - It starts from your book as of the 20 Dec 06:00 run, so both branch from the same point at the 21 Dec run.
  - History expects it to trail by about $4.41 a month before tax on $1,000 at normal costs. But it was ahead in 10
    of 26 months, so a single month means little.
- **The other three copies** (every 8 hours, the 3-day average, 15 × 12%) count GST too. Each still differs from your
  rule in one thing only.
- **The words:**
  - the daily log reads "coins with a 7-day gap after GST >= 20%/yr";
  - a closed pair reads "gap after GST under 10%/yr";
  - the page's rule and legend say "gap after GST", and its copies card explains the new copy.

**Checks:**
- **`omega_c558_test.py`, 28 checks:**
  - the bot's rule equals the research's exactly (difference 0.0 on 306 coin-weeks);
  - with GST set to 0 it equals the old gap exactly (300 random weeks);
  - a coin that clears 20% only when GST is ignored is not opened, and a held one closes; a pair whose legs are both
    paid is unchanged;
  - the copies, the page's JavaScript (node) and the log push all check out.
- **The full battery: 75 of 75 pass.** Four older tests were adapted on purpose:
  - C538: a gap is now counted after GST;
  - C542 and C548: the list of copies now includes the new one;
  - C549: it checks the hourly rent booking on a held pair, so it runs on the plain gap. On G, the bot would close
    that pair (BMT, October's squeeze, when shorts paid on both exchanges). I checked that it does.

**A preview on your real book.** I used the 20 Dec run and Delta's own records; CoinDCX's side is backed out of the
stored plain gap, using 7-day averages, so this is approximate:

| pair | plain gap | Delta leg | CoinDCX leg | after GST |
|---|---|---|---|---|
| MEME | +160% | −460% (pays) | +620% | **~+78%** |
| BEAT | +123% | +147% | −24% (pays) | ~+119% |
| JCT | +115% | +154% | −38% (pays) | ~+108% |
| DEEP | −87% | +90% | −4% | ~−86% |
| KAITO | +85% | +96% | −10% | ~+83% |
| NOT | −74% | +416% | −342% (pays) | **~−13%** |
| NMR | −73% | +100% | −27% | ~−68% |
| ARIA | +55% | +81% | −26% | ~+50% |
| STRK | −41% | +109% | −68% | ~−28% |
| AIN | +36% | +60% | −24% | ~+32% |

The leg columns show the rent each bet earns in a year; a negative figure means that bet pays.

**What to expect tomorrow:**
- No pair is likely to close at 06:00.
- NOT sits close to the 10% line. A large share of its rent is paid on one side and received on the other, the
  crowded pattern G avoids. NOT touched +111% within the day on 18 Dec.
- When a slot opens, the next coin is chosen by the gap after GST.

**Install:** the same commands as C557, plus re-copying the log push (it now carries the new copy's file). Not between
05:30 and 06:30 IST.
