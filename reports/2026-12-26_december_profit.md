# December's profit: why it is lower, and what can be done

26 Dec 2026, ~16:30 IST. The operator: "this months profit seems too less compared to previously .. please analyse
everything in detail".

## 1. The short answer

- **You are right, and the whole drop is six days old.** Up to 20 December the plan was on course for about +3%, the
  same as October and November. From 21 to 26 December it made +$0.01.
- **The rent dried up. Nothing broke.** The market went quiet, and both exchanges now charge most coins the same
  default rate. With no difference between them, there is nothing to collect.
- **The bot is slow to notice.** It judges a 7-day average, so it kept pairs whose gap had already died.
- **The switch to G on 20 December did not cause it.** The copy still running your old rule lost $2.18 in the same six
  days.
- **I tested five faster rules (Round 29). None passed, so the plan stays as it is.** One of them, EX3, is worth
  watching as a paper copy (section 6).

## 2. The numbers

| | before tax | after tax (31.2%) | profit a day |
|---|---|---|---|
| October | +3.22% | +2.22% | +$1.48 (from 9 Oct) |
| November | +3.07% | +2.11% | +$1.06 |
| **December, 26 days** | **+1.97%** (+$20.97) | **+1.36%** | **+$0.81** |
| — 1 to 20 December | +1.97% | +1.36% | +$1.05 |
| — 21 to 26 December | +0.00% | +0.00% | +$0.00 |

**December should end between about +2.0% and +2.5% before tax.** The low end is five more days like this week; the
high end is a return to the earlier pace.

Where each day's money came from:

| | rent | price moves | fees | moving money | money at work | rent rate on it | swaps | slots on dead gaps* |
|---|---|---|---|---|---|---|---|---|
| October (9-31) | +$1.55 a day | +$0.22 | −$1.85 | — | 90% | 62% a year | 5 | 7% |
| November | +$1.15 | +$0.03 | −$1.73 | −$1.00 | 69% | 58% | 6 | 13% |
| 1-10 December | +$1.25 | +$0.44 | −$0.26 | −$1.00 | 58% | 73% | 1 | 11% |
| 11-20 December | +$0.90 | +$1.00 | −$0.76 | — | 62% | 49% | 3 | 23% |
| **21-26 December** | **+$0.23** | +$0.23 | **−$1.57** | — | 75% | **10%** | **5** | **53%** |

*Days on which a pair earned under 5% a year. Rent is per day; the other money columns are totals for the period.

## 3. Why

**Cause 1: the gaps closed across the market (most of it).**
- On 26 December at 15:00 IST, 167 of 198 coins on Delta charged exactly the default rate, and 113 of 198 on CoinDCX.
- From 24 to 26 December JCT, KAITO, ARIA, AIN, STRK, SOLV and GRAM all earned about nothing together.
- Several earned exactly −2% a year. That is what is left when both sides charge the default 10.95%: no gap, minus 18% GST
  on the side that pays.

**Cause 2: the 7-day average is slow in a sudden lull.**
- 43 coins had a live gap of 20% or more after GST at that moment. Only MEME and AKE, 2 of your 10, were among them.
- December's 8 new trades earned 33% of the rate they promised during their first week. Six of the eight have not yet
  covered their costs. October and November were carried by a few long trades worth $5 to $9 each (AUCTION, ARC, ALT,
  AIN, JCT, ARIA).

**Cause 3: more swaps.** Five in six days cost $1.57. Fees were $1.73 for the whole of November.

**A slower change underneath: less money at work.** October had 90% of the money working, December 64%, because pairs
shrink as coins fall. Against October, that explains about half the fall in rent. Round 28 showed why the shrinking
stays: it is the brake that protects you when a crashed coin suddenly jumps.

## 4. What it was not

- **Not the switch to G.** From 20 to 26 December:

  | | result | why |
  |---|---|---|
  | your plan (G) | +$0.01 | closed NOT on its first morning |
  | the old rule, as a copy | −$2.18 | kept NOT (−$0.90) and opened ARK (−$0.69) |
  | every 8 hours | +$0.24 | |
  | 15 pairs of 12% | −$0.42 | |
  | the 3-day average | +$3.91 | caught short bursts in SOLV, EVAA, ARK and TAC |

  My 20 December preview was wrong on one point: I said probably no pair would close on the 21st, and NOT did.
- **Not a price loss.** Price moves added $1.66 this month.
- **Not a booking error.**
  - The ledger adds up on all 79 days since 9 October.
  - Delta's side equals Delta's own records on all 122 pair-days checked (14-26 December).
  - CoinDCX's side, rebuilt from Binance's public archive, is within 5 cents on 52 of 55 pair-days. The other three are
    MEME in its wildest hours. The ledger booked less than my rebuild in total, so nothing is overstated. The January
    review can settle those three against Binance's December file.
- **Not a fault in the bot.** No errors since 20 December. The practice orders matched the paper every day: 9 clean days,
  0 unexplained differences. The two restarts at 03:34 on 25 December fell in the automatic-update window and came back
  cleanly.

## 5. Is this unusual?

**It is normal, but it is not harmless.** From the 26 months of history, on your current rule at real costs:

- **Flat spells happen.** There were 20 separate six-day stretches at or below zero, roughly one every six weeks.
- **They tend to be followed by a slower month.** The 30 days after one averaged +1.9% before tax, against +3.4% for an
  ordinary 30 days. 16 of 19 were still positive.
- **Months like this one are common.** 8 of the 26 months earned +1.97% or less.
- **The holidays give no clear rule.** Late December 2024 was a long lull that lasted into January. Late December 2025
  was not.

So plan for a below-average January. For March at $1,500, the $31 to $36 a month after tax I gave is an average: a
quiet month like this one would be nearer $20, a good one well above it, and the weakest months in the history earned
about nothing.

**The go/no-go is not in danger.** Gate G1 needs an average of +1.5% a month before tax with no month below −4%. You are
at about +2.75%.

## 6. Round 29: would a faster rule do better?

Written down before testing (`research/r29_preregistration.md`, 8d45d38a). The test history ends on 30 November, so the
week that raised the question is not in it. All variants are compared with your plan, in the real accounts:

| | at cautious costs (×5) | at real costs (×1) | swaps a year | poorer account's lowest | result |
|---|---|---|---|---|---|
| your plan (7 days, G) | — | — | 77 | 54% | stays |
| W3: a 3-day window | $0 a year | +$63 | 147 | **19%** | fails |
| W5: a 5-day window | +$13 | +$38 | 103 | **20%** | fails |
| X3: also leave on the 3-day gap | −$42 | +$35 | 110 | 56% | fails |
| E3: enter only if the 3-day gap agrees | +$2 | −$2 | 75 | 56% | fails |
| **EX3: both of the last two** | **+$26** | **+$58** | 115 | 63% | **fails** |

(Dollars after tax a year on $1,000.)

- **The bar was +$50 a year at cautious costs**, plus the safety checks. No variant reached it.
- **EX3 is the best of them.** It enters only when the last 3 days confirm the gap, and leaves when the last 3 days say
  it is dead.
  - At real costs its lead is steady: +$58 a year (t 5.0).
  - It also failed one safety check. With AIN removed from the list, its poorer account fell to 22% of the start (the
    limit is 40%). That was BLESS's jump, 15 October 2025.
  - Its lead stays near $50 a year only while real trading costs are under about twice what I assume. **The February
    pilot measures exactly that.**
- **E3 alone adds nothing.** So December's poor new trades were bad luck more than a bad entry rule.
- **X3 as I wrote it can reopen a pair it has just closed,** which is why it trades so much and loses. EX3 does not have
  that flaw.

## 7. What happens next

- **Nothing changes in the bot.** The plan keeps its rule.
- **Your decision: run EX3 as one more paper copy?** I recommend yes. It would cost nothing, change nothing in the plan,
  and give about 8 weeks of live evidence before the 20 February go/no-go, next to the pilot's cost measurement.
- **What would make me worry:** a month below zero, or the rent rate staying near 10% through January. The monthly review
  on 1 January checks both, with `research/december_ledger.py`.

## 8. Tax (I am not a registered CA; this is my best reading)

- The paper statement for tax year 2026-27, 26 December: net income ₹7,243, tax ₹2,260 at 31.2%, all checks OK.
- A quieter month lowers the tax in step. No action is needed: there is no real income until the pilot.

## 9. Files

- `research/december_ledger.py` and `.txt`: rebuilds every day of the ledger from the server's logs (reads only).
- `research/r29_preregistration.md`, `research/r29_round29.py`, `.txt`, `.json`.
