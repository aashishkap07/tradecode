# Monthly review for November 2026 (with the end-November checks)

Written 4 Dec 2026 (the review routines fired on 28 Nov and 1 Dec; this session was idle until today, so both are
done here, on the logs to **4 Dec 11:17 IST**). Times are IST unless marked UTC. Paper only: no real money moved.

## 0. In one minute

- **Your plan made +3.07% in November before tax (+2.11% after 31.2% tax).** Every one of the month's 30 daily runs was
  positive. Since 5 Oct: +3.41% per 30 days before tax. **G1 passes.**
- **Everything re-checked against the exchanges agrees to the cent:**
  - the ledger's own sum;
  - the rent of 28 Nov and 4 Dec, recomputed;
  - all 10 signals;
  - two emergency stops worked out by hand;
  - contract sizes, fees and both rupee rates.
- **One real change: CoinDCX raised its own rupee rate from ₹102 to ₹106 per USDT on 21 Nov.**
  - The bot reads it live and handled it.
  - The tax statement and the tax opinion said "fixed ₹102"; both are corrected.
  - One question stays open for the pilot: how CoinDCX converts a bet that is already open when the rate changes
    (section 2).
- **The biggest jump yet while held:** STRK, held short on CoinDCX, rose **+77% within 3 Dec** (both exchanges agree).
  - The CoinDCX account dipped to **90.7% of its half**, its lowest since 5 Oct.
  - The other half of the pair gained the same, so the pair as a whole lost nothing.
  - The C547 line (the jump that would empty that account) was about +810% for STRK, so the jump used about a tenth
    of the distance.
- **The bot restarted 5 times (27 Nov to 4 Dec)**, all clean, all in the 03:30 nightly update window, none near the
  06:00 run. Please run the two read-only commands in section 10, so I can see why it was so often.
- **Is March on track?** The paper record and the checks are. **The open question is the design for CoinDCX's
  isolated margin: Round 26**, in the December refresh, which I am running next in this session.

## 1. Your plan in November

**The trade, in one picture:** each pair is a coin rented out on one exchange and borrowed on the other. You collect
the difference in "rent" (funding), while the price moves cancel out. Analogy: subletting a flat for more than you
pay for it.

| | October | **November** | 1-4 Dec |
|---|---|---|---|
| return before tax | +3.43% | **+3.07%** (30 of 30 runs positive; worst day +0.002%) | +0.41% (4 of 4) |
| after 31.2% tax | +2.36% | **+2.11%** | +0.28% |
| equity at the end | $1,032.20 | **$1,063.87** | $1,068.27 (+6.83% on $1,000) |

**Week by week:**

| week | runs | before tax | after tax |
|---|---|---|---|
| 26 Oct-1 Nov | 7 | +0.97% | +0.67% |
| 2-8 Nov | 7 | +0.64% | +0.44% |
| 9-15 Nov | 7 | +0.61% | +0.42% |
| 16-22 Nov | 7 | +0.66% | +0.45% |
| 23-29 Nov | 7 | +0.93% | +0.64% |
| 30 Nov-4 Dec | 5 | +0.51% | +0.35% |

**Against the research** (Round 23's list, with the C549 correction of 1 Nov):
- the research averages +3.66% a month before tax at five times the real costs. At real costs that is about
  **+4.5% before tax, +3.13% after**. Before C549 it was +4.6% / +3.2% / +3.8%;
- **your paper record:** +3.43% and +3.07% before tax, at real costs. That is below the research's average, but well
  inside its range:
  - the research's worst month is −1.44%, and 6 of its 24 months were negative;
  - its months come in waves: July 2026 +16.7%, September +3.0%.
- **Analogy:** a shop that the books say averages ₹4,500 a month has made ₹3,400 and ₹3,100 in two quiet months.
  That is normal for a business whose good months are very good.

**Trades in November** (the rule: enter when the 7-day rent gap is at least 20% a year; leave below 10% or when it
changes sign):

| coin | opened | closed | why | result |
|---|---|---|---|---|
| BMT | 31 Oct | 2 Nov | the gap changed sign | −$1.01 |
| MEME | 17 Oct | 8 Nov | gap under 10%/yr | +$3.73 |
| 1MBABYDOGE | 8 Nov | 11 Nov | gap under 10%/yr (entered on a gap that was already turning) | −$1.32 |
| H | 5 Oct | 16 Nov | gap under 10%/yr | +$4.10 |
| BILL | 11 Nov | 20 Nov | gap under 10%/yr | +$0.38 |
| LIT | 5 Oct | 23 Nov | gap under 10%/yr | +$4.57 |
| ALT | 2 Nov | held | entered at −128%/yr (long Delta, short CoinDCX) | |
| AIN, JCT, ARIA | 16, 20, 23 Nov | held | entered at +135%, +143%, +148%/yr (short Delta, long CoinDCX) | |

**Since 23 Nov:** no trades. All 10 gaps are still above the 10% exit line (lowest ARC 38%/yr).

**The book's balance:**
- **Pairs each way:** 5 and 5 (the cap allows 6). The cap held nothing back all month.
- **Close-only:** CoinDCX's "close-only" status never refused an entry.
- **Rent and costs:** since the start, rent +$82.60 against fees $10.53 and transfer charges $3.00; the price
  differences net −$0.80. **Rent paid for the costs about six times over.**

**Each bet's size against its target** (10% of equity; new this review, because Round 25 found that bets grow with
their coin):
- **No bet passed 1.5×** at any daily run since 20 Nov.
- ARIA came closest, **1.23× on 28 Nov** (it rose 24% in its first five days). It is back to 0.82×.
- **Largest today:** ARIA $87 (0.82×), JCT $85 (0.79×), ALT $77 (0.72×).

**Each account's lowest point:**

| period | Delta | CoinDCX |
|---|---|---|
| since 5 Oct | **65% of its half on 5 Oct 05:33**, before the first even-out (still the lowest) | — |
| 1-20 Nov | no warning line at any check (the bot warns below 65%) | no warning line |
| 21-28 Nov, minute by minute | 110.0% (21 Nov 16:44) | 92.2% (25 Nov 15:30) |
| 28 Nov-4 Dec, minute by minute | 106.4% (1 Dec 06:02, just after the even-out) | **90.7% (3 Dec 19:15, STRK's jump)** |

The minute figures rebuild each account from 1-minute prices on both exchanges, with each bet at its worst point in
every minute (a strict reading).

**Even-outs** (the richer account sends half the difference on the 1st of the month, for a $1 fee):
- **1 Nov:** Delta → CoinDCX $58.11 (₹4,939).
- **1 Dec:** Delta → CoinDCX $52.68 (₹4,478). Afterwards Delta $531.65, CoinDCX $532.65.
- Live, each is a rupee bank transfer that you make; the log says how much and which way.
- No "move money NOW" lines and no "coin list did not load" lines.

**Days a held coin moved ≥ 30% within the day** (1-minute prices on both exchanges, from the day before's close):

| day | coin | held | move | the account at risk |
|---|---|---|---|---|
| 23 Nov | ARIA | short on Delta | **+35%** (its first day) | Delta: the line that would empty it was about +450-550%; used about 7% |
| 1 Dec | JCT | short on Delta | **+32.5%** | Delta: line +692%; used about 5% |
| 1 Dec | ARIA | short on Delta | −30.6% (in your favour on Delta) | — |
| 3 Dec | AIN | short on Delta | −32.6% (in your favour on Delta) | — |
| 3 Dec | **STRK** | **short on CoinDCX** | **+77.3%** (Delta's price +77.3%, Binance's +76.9%; above +30% for 12 hours) | CoinDCX: line about +810%; used about 10% |

**About STRK:**
- It fell 20% from 27 Nov to 2 Dec, then jumped 77% on 3 Dec, then gave half of it back by the 4 Dec run.
- The pair did its job: the Delta half gained what the CoinDCX half lost.
- **But it is a reminder of Round 25's lesson:** a jump hits one account, not the pair.
- The page's line today: a jump of **+674% (ARIA)** would empty the Delta account, **+624% (ALT)** the CoinDCX one.
- **Analogy:** two buckets joined by a pipe. Water sloshes from one to the other in a wave; the total stays the same,
  but one bucket can overflow. The even-out tops up the low bucket once a month.

**Coins that paid rent hourly on Delta in November** (Delta switches a coin to hourly in a squeeze; C549 counts
those right):
- BLUR, INIT (10-27 Nov), IRYS (20-24 Nov), ME, MOVE (26-30 Nov), SOPH (15-18 Nov) and VANA;
- MEME (2-3 Dec), a month after the plan left it;
- EVAA is on an hourly timetable now.
- **None was held while hourly.** All 10 held coins paid every 4 hours, 6 times a day, on both 28 Nov and 4 Dec.

## 2. CoinDCX's rupee rate: ₹102 → ₹106 per USDT (21 Nov)

**What happened:**
- CoinDCX's rupee futures are priced in USDT. CoinDCX turns USDT into rupees at a rate it sets itself, published on its
  public `conversions` page.
- That rate was ₹102 since 26 May 2026. **It became ₹106 at 16:54 IST on 21 Nov.**
- CoinDCX's documentation: the rate "may change periodically due to extreme market movements". Delta's rate stays ₹85
  per dollar.

**What it did to the plan:**
- **The paper ledger: nothing.**
  - It counts in Delta's ₹85 dollar.
  - Its two legs are equal in rupees, so a pair's result is a share of the same rupee amount on both exchanges.
- **The dry order path (C551): it reads the rate live, and worked as designed.**
  - **Every order since 21 Nov is sized at ₹106.** For example ALT on 27 Nov: CoinDCX sells 14,563 coins = ₹6,815,
    Delta buys ₹6,815.
  - **The stops follow the new rate.** I checked ALT's (28 Nov) and STRK's (4 Dec) CoinDCX stops by hand. Each leaves
    the CoinDCX account at **exactly 25.00% of its half** at ₹106, and the bot's price for that minute sits inside
    Binance's own range.
- **Deposits: still equal rupees** (₹8,500 each for the pilot, ₹42,500 each for March).
  - ₹42,500 on CoinDCX is now worth 400.9 USDT instead of 416.7.
  - But every bet is sized in rupees, so nothing else changes.

**What is not known yet:** what happens to a bet that is **already open** when CoinDCX changes the rate.
- **CoinDCX's documentation** (read today) says it "notionally converts INR to USDT & vice-versa at this conversion
  rate". Each open position carries its own average rate (`settlement_currency_avg_price`). But it does not say which
  rate turns the result into rupees.
- **Possibility 1: the bet keeps its own rate**, the rate at which it was opened. This is the likely one; ZebPay's
  similar product locks the rate when a position opens. A change then does nothing to open bets.
- **Possibility 2: the rate on the day it closes.**
  - The CoinDCX half's result would be scaled by 106/102.
  - If CoinDCX revalued the whole bet, it would also gain or lose about 3.9% of its size on a change like this one.
- **Today's exposure is tiny.** CoinDCX holds $332 of long bets against $307 of short ones, so even the worst case
  is about **$1**.
  - A 6-against-4 book (the cap's limit) could reach about $8, 0.8% of equity.
- **What I will do:**
  - in B3 (15 Dec), the bot books CoinDCX's own rupee result from CoinDCX's statement ("amount", in rupees for rupee
    futures), not a figure it works out itself;
  - the 1 Feb pilot settles the rule with real fills.
- **Optional for you:** one question to CoinDCX support: "for INR-margined futures, when the USDT/INR conversion
  price changes, are open positions settled at the position's own settlement_currency_avg_price, or at the new
  price?"

**Tax:** unchanged. Margin and results stay in rupees. "Notionally converts" means no USDT is ever credited to you
(section 8).

## 3. The checks (the standing rule)

| check | result |
|---|---|
| the ledger's own sum (4 Dec) | $1,000 + rent $82.5996 − fees $10.5298 + price −$0.7986 − transfers $3.00 = **$1,068.2712**, exactly the equity; the two accounts ($587.53 + $480.74) add up to it |
| rent of the 28 Nov run, recomputed from Delta's FUNDING records and Binance's fundingRate (the bot's own counting rule, GST 18% on rent paid) | **$1.3423** (ledger $1.34) |
| rent of the 4 Dec run, the same way | **$1.2889** (ledger $1.29) |
| the 7-day signal of all 10 held coins, recomputed | identical to the ledger on 28 Nov and 4 Dec (to 0.01%/yr) |
| emergency stops by hand (C551) | ALT 28 Nov and STRK 4 Dec: account at **25.00%** of its half at ₹106 |
| contract sizes | all 10 equal Delta's own list (e.g. JCT 1,000, AUCTION 0.1) |
| fees | Delta 0.05% taker on all 10; CoinDCX 0.059% (incl. GST) on 190 of the 191 shared coins |
| rupee rates | Delta ₹85 per $; **CoinDCX ₹106 per USDT since 21 Nov** (section 2) |
| G2: CoinDCX's rent = Binance's | **191 of 191** coins identical (rate and timetable), 4 Dec |
| the tax statement tied to the ledger | yes (section 8) |

**No error or discrepancy found in the ledger, the rent or the signals.**

**Two out-of-date sentences were found and fixed:** the tax statement and the tax opinion both called CoinDCX's
rate a "fixed ₹102".

## 4. The gates

| gate | status |
|---|---|
| **G1** paper record (≥ +1.5% a month before tax, no month below −4%, neither account below 40%) | **passing:** +3.41% per 30 days since 5 Oct (61 runs); October +3.43%, November +3.07%; lowest account 65% (5 Oct) |
| **G2** CoinDCX copies Binance's rent | **passing:** 191 of 191 (4 Dec) |
| **G6** jump protection (and tax) | **waits for Round 26.** CoinDCX's rupee futures are isolated-only (20 Nov), Round 25 found no isolated design that passes, and Round 26 is next (December refresh, section 9) |

## 5. The build steps and the server

- **Which version runs:** `OMEGA C551` (unchanged since 20 Nov).
- **B1, read-only:** still works. Your real CoinDCX key reads ₹0.07 at every check since 27 Nov (no failures); Delta
  shows no balance.
- **B2 / C551, the dry order path:**
  - a day line every day: 10 pairs, both exchanges, "would be blocked live: the lock C550_LIVE_OK is off; cross margin
    not confirmed";
  - the stops are re-set each morning.
- **The restarts:**

  | when | how long it had run | how it stopped |
  |---|---|---|
  | 27 Nov 03:42 | 160 h | clean (signal 15, state saved) |
  | 2 Dec 03:33 | 120 h | clean |
  | 3 Dec 03:37 | 24 h | clean |
  | 4 Dec 03:50 and 03:51 | 24 h, then 1 minute | clean |

  - **All five came from outside the bot, inside the nightly update window** (03:30-03:50 since 23 Oct; the last was
    one minute after it). Nothing runs then; the earliest job is 05:35.
  - **Five in eight days is more than usual.** The likely reason is a run of Ubuntu updates, each restarting the
    services that use the updated library. A pending reboot is also possible.
  - The two read-only commands in section 10 settle it.
  - **Analogy:** the building's maintenance crew came at 3:30 a.m. five nights running. Nothing broke, but I'd like
    to see their work orders.
- **After each restart, the dry book rebuilds its 10 pairs from the plan.** This is by design: its exchanges are
  pretend ones, kept in memory.
  - Live, B3's order path reads the real exchanges and matches what is there instead.
  - It already does this read: "both exchanges read; 0 pair(s) matched", because your real accounts are empty.
- **B3 (15 Dec):** builds whatever Round 26 passes (section 9).
- **B4 pilot:** 1 Feb.

## 6. The paper copies and the experiments

**The three copies of your plan with one rule changed** (score = each one's gain since its start, with the transfer
charges added back; the plan's own gain beside it):

| copy | since | its gain | your plan's | difference | November alone | history's monthly expectation |
|---|---|---|---|---|---|---|
| decide every 8 hours | 6 Oct | +$59.01 | +$73.97 | **−$14.96** | −$1.74 | +$2.90 |
| 3-day average | 6 Oct | +$72.67 | +$73.97 | **−$1.30** | +$2.69 | +$6.40 |
| 15 pairs of 12% | 8 Oct | +$98.06 | +$71.99 | **+$26.07** | +$17.64 | +$29.40 |

- **October's figures** were distorted by the hourly-rent bug fixed on 1 Nov (8 hours −$3.35, 3-day −$1.37, 15 × 12%
  −$1.43). **November is the first clean month.**
- **Pairs that differ from yours today:** 8 hours 5 of 10; 3-day 3 of 10; 15 × 12% 5 of 15.
- **The December refresh** (section 9) decides on the first two, at the pre-registered bar.
- **The 15 × 12% copy cannot replace the plan** unless a new jump-guard round passes. Round 26's trim rule is the
  first new idea for that.

**The experiments** (not your money):
- **The book on Delta India (C521):** November +4.0% ($500.91 → $521.06). December so far −6.0% ($489.70 on 4 Dec, a
  falling market). Since 2 Oct −2.1%. The December refresh reviews it.
- **The six switched off on 23 Oct** (intraday shadow, carry, spot pot, Savings, BFUSD, K4 shadow): **still quiet.**
  Their files last changed on 23 Oct, and no line from them appears in the logs.

## 7. The exchanges (venue watch)

- **CoinDCX:**
  - its rupee rate moved to ₹106 (section 2);
  - fees unchanged;
  - its rupee futures are isolated-margin only (your app, 20 Nov).
- **Delta India:** ₹85, the 0.05% fee and all contract sizes unchanged; cross margin.
- **No other Indian exchange has added a futures API with rent records:**
  - WazirX (rupee perpetuals since May 2026), Giottus, Cosmic, SunCrypto, Bitbns and KoinBX: still no API found;
  - Coinbase's rupee rails (May 2026) lead to its international, USDC-margined perpetuals. Buying USDC is a crypto
    purchase, so it is ruled out on tax grounds.
- **ZebPay** delayed rupee withdrawals on 11 Nov (its banking partner). A reminder to keep on each exchange only what
  the plan needs.

## 8. Tax (as your tax adviser, not a registered CA)

**The law:** no change since 15 Nov.
- No CBDT circular or notification on crypto derivatives.
- No court or ITAT ruling on rupee-settled crypto futures.
- No Finance Bill clause; the next one comes on 1 Feb 2027.
- **Proposals only:**
  - the Bharat Web3 Association's Budget 2027 requests (21-23 Nov): ease the 1% TDS, allow losses to be set off, review
    the 30% rate;
  - a 28 Nov think-tank report: a reformed regime could raise ₹1,80,814 crore over five years.
- **New reporting (CARF):** exchanges report from 31 May 2027. Your AIS may then show Delta and CoinDCX entries;
  section 13 of the statement already says what to do.

**My opinion holds: business income (speculative), at your slab rate, not VDA.**
- Neither isolated margin nor CoinDCX's new rate changes it.
- You still deposit rupees, hold contracts, and get rupees back. No coin and no USDT is ever credited to you.
- I added a dated note on the new rate to the opinion's facts.

**The three after-tax readings** (1 Nov list, corrected engine; re-run 28 Nov, identical):

| reading | after tax a month, costs ×5 | costs ×1 |
|---|---|---|
| business income, both legs netted (the opinion) | +2.66% | +3.31% |
| the CoinDCX leg alone taxed as crypto | −1.17% | −0.45% |
| both legs taxed as crypto | −4.90% | −4.12% |

The December refresh re-computes them on data through November.

**The income statement, edition 5** (`reports/tax/ITR_TY2026-27_rent_gap_PAPER.md`, cut-off 4 Dec; edition 4 was
1 Nov, net ₹2,827):

| | ₹ |
|---|---:|
| turnover (each leg's difference, + and −) | 38,925 |
| rent received | 7,751 |
| rent paid | −1,266 |
| GST on rent paid | −228 |
| price differences realised | 35 |
| modelled slippage | −77 |
| **gross profit** | **6,216** |
| fees + GST | −228 |
| transfer charges (1 Nov, 1 Dec) | −170 |
| **net income (speculative business)** | **5,818** |
| tax at 31.2% (paper) | 1,815 |

**What I checked, as a CA would:**
- **The same four numbers everywhere:** the summary box = section 3 = the filing sheet (section 12) = the .json:
  ₹38,925 / ₹6,216 / ₹397 / ₹5,818.
- **Tied to the ledger:** net ₹5,818 + open positions' unrealised ₹24 = **₹5,842 = the ledger's change since the
  journal began** (₹90,803 − ₹84,961). Exact.
- **Months:** October ₹2,874 (the same as in edition 4), November **₹2,660**, December so far ₹284. **No loss month.**
- **Balances at the cut-off** (the year-end form asks for them): Delta ₹49,088, CoinDCX ₹41,692, total ₹90,779.
  - These count settled money only.
  - Today the open bets are −₹3,587 on Delta and +₹3,590 on CoinDCX. That is why the split differs from the page's
    accounts.
- **Books and audit:** not required (income ₹5,818 against ₹2.5 lakh; turnover ₹38,925 against ₹25 lakh).
- **Nothing unusual:**
  - rent received far exceeds rent paid;
  - the largest position is H, +₹351;
  - no loss to carry forward.
- **Still open for filing (2 of 7 done):** your name and PAN (optional), the business code and due date (June), Delta's
  company details (live day). **Nothing new is mine to close today.**

**In plain words:** on paper, the business earned ₹2,660 in November after every cost. The tax on that at your rate
would be ₹830. Paper is not income, so nothing is due.

## 9. Next: the December refresh and Round 26

The refresh routine fired on 2 Dec. It is the next thing I do in this session:
- **Round 26, pre-registered and pushed before any run:** the plan as it would really run.
  - Constant-quantity bets.
  - CoinDCX's legs on isolated margin (5× or 3×, with top-ups).
  - C550's emergency stops on both exchanges.
  - **A new trim rule:** a pair whose bets grow past 1.5× or 2× the target is cut back to the target at the 06:00 run.
  - It must also be positive on Oct-Nov 2026 alone.
- **Also:** the copies' decision, the Delta India book, and the tax readings on data through November.
- **If Round 26 passes:** B3 (15 Dec) builds it, and March holds.
- **If not:** I will say plainly that March cannot use CoinDCX's rupee futures as tested, and set out the options.

## 10. Your part

1. **Two read-only commands** (Termius), to explain the five restarts:

   ```
   cat /var/run/reboot-required 2>/dev/null || echo "no reboot needed"
   grep -hE "^Start-Date|^Upgrade:" /var/log/apt/history.log | tail -16 | cut -c1-160
   ```

   - **If the first prints "System restart required":** reboot at a quiet hour (12:00 IST is good; never 05:30-06:30)
     with `sudo reboot`. About two minutes later, check the bot came back:

     ```
     sudo journalctl -u omega --since "5 min ago" | grep -m1 "OMEGA C5"
     ```

     Expect `OMEGA C551`.
   - **The second** lists the recent updates with their dates. Send me the output.
2. **Oracle:**
   - (i) does the budget alert `omega-zero-spend` exist, and has it stayed silent?
   - (ii) Pay As You Go was confirmed on 20 Nov;
   - (iii) has any "idle instance" e-mail arrived?
   - (iv) please log in to the Oracle console once this month. A free account stays active only if it is used within
     60 days.
3. **Deposits stay equal rupees:** ₹8,500 on each exchange for the pilot, ₹42,500 each for March, unless Round 26
   changes the split.
4. **By 15 Dec:** the phone-alert channel for B3. **Before 1 Feb:** the bank linked to both exchanges, and 2FA on.
5. **Optional:** the one-line question to CoinDCX support in section 2.

*Scripts used (re-runnable):* the ledger review, the rent recompute, the minute moves and lows, the hourly scan (kept
in this session's scratch area); `research/c541_coindcx_check.py` (G2); `omega_tax_statement.py --edition 5`.
