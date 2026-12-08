# Standing rules and open items (as of the 23–29 Nov 2026 pack, written 8 Dec)

These carry from week to week. After each pack, update this file from what the pack
decided: the gate state, spend ceiling, targets, open items and carry-forward counts.
When Yasir confirms a rule or target has changed, follow the new version and note the
change in the report.

## Business rules

**Re-scale gate.** Re-scaling paid spend is authorised only when Unit Session % is above
1.5% **and** click-to-order (PPC orders ÷ clicks) is above 1.5% in the same week, for
**two consecutive weeks**. `facts` §2 computes the counter.

| Week | Result | Counter |
|---|---|---|
| 21–27 Sep | Cleared | 1 |
| 28 Sep – 4 Oct | Failed | 0 |
| 5–11 Oct | Cleared, in the Prime Big Deal Days week | 1 |
| 12–18 Oct | Cleared at full price | **2: gate OPEN** |
| 19–25 Oct | Cleared (USP 2.11%, CTO 3.69%; backfilled 11 Nov) | 3 |
| 26 Oct – 1 Nov | Cleared at full price (USP 1.89%, CTO 3.00%, SP-only 2.50%) | 4 |
| 2–8 Nov | Cleared (USP 1.91%, CTO 4.16%, SP-only 3.75%) | 5 |
| 9–15 Nov | Cleared at full price (USP 2.23% derived, CTO 4.77%, SP-only 2.97%) | 6 |
| 16–22 Nov | Cleared at deal prices from Thu 19 Nov (USP 2.39% derived, CTO 4.84%, SP-only 3.43%) | 7 |
| 23–29 Nov | Cleared, Black Friday week, deal prices all week (USP 2.75% derived, CTO 4.21%, SP-only 2.91%) | **8: gate open** |

- **Keep checking both conditions every week.** If a reported week fails, say so, stop
  raises, and restart the count.
- When a week is missing, say "this week cleared/failed; the unreported week is unknown".
- 19–25 Oct was first left out, then backfilled on 11 Nov; it also passed the Stage 2 test (SP ACOS 21.9%).
- Show the SP-only click-to-order beside the gate figure, and say whether the week was
  discounted (the ingest price note).

**Spend level.** The staged scale-up (Stage 1 about $630/week, Stage 2 about $810/week,
planned 19 Oct) was overtaken: 19–25 Oct spent $1,009.67 at SP ACOS 21.9%, then 26 Oct – 1 Nov spent **$1,152.17** at 22.4%.
2–8 Nov spent $984.83, 9–15 Nov $992.12, 16–22 Nov $1,547.44 (deal week, SP 19.3%) and
23–29 Nov $1,717.09 (Black Friday week, SP 20.4%; ad sales flat on +11% spend). Enabled budgets as at 8 Dec total $346/day,
about $2,420/week of capacity, so budgets no longer limit spend; the ceiling is a decision.

The 11 Nov pack proposed a **$1,000–1,200/week band**; 9–15 Nov held it (SP ACOS 23.8%).
Budget proposals as at the 23–29 Nov pack (redirect, not add): pause Women's Moto Spanish
Exact 5 KW (two-week 64.1%) and Brown Exact 5 KW (52.5%, second reading in the pause band);
halve Brand-SB-NewStyles $21 → $10 (48.2%); raise Men's Bomber KW $34 → $44 (22.2%) and
Puffer Vest Auto $37 → $47 (13.2%); keep 4 Exact KW at $44 (17.6%). Net −$35/day. **Judge budgets on full-price weeks**, not the deal weeks of 19 Nov – early Dec. Black Friday / Cyber Monday spend was
not reported: ask whether the Director set a separate budget for 23 Nov – 6 Dec before
grading spend in those packs. The ceiling still needs the Director's sign-off.

**Returns are the main limit.** Returns cost 3.0x ad spend on 2–8 Nov ($2,949.94) and
1.74x on 9–15 Nov ($1,726.00), 1.33x on 16–22 Nov ($2,057.15) and 1.22x on 23–29 Nov
($2,097.17), all on earlier orders. The fully-loaded break-even moved 16.0% → 28.5% →
22.9% → 24.7% (the last two lowered by deal prices). At 7 Dec, 47 units from 9–29 Nov
orders were marked as returns but not yet refunded (about $3,400 at $72.32 a refund). Report return rates by order week from `cohorts`, never refunds ÷ units.

Return rates differ sharply by **colour**. **Black Women's Moto** is the persistent one:
8 of 22 (36%) of 9–15 Nov orders and 12 of 37 (32%) of 16–22 Nov orders, against Brown
1 of 3 and 0 of 10. Men's Bomber Black was 6 of 23 then 2 of 28; Brown 2 of 31 then 12 of 75.
Report the colour split every week from `cohorts` / `_colourway_split`.

| Orders placed | Returned (as of 11 Nov, all six exports) |
|---|---|
| 28 Sep – 4 Oct | 29.0% |
| 5–11 Oct | 29.9% |
| 12–18 Oct | 21.3% |
| 19–25 Oct | 23.6% |
| 26 Oct – 1 Nov | 20.6% |
| 2–8 Nov | 15.5% after three days |
| 9–15 Nov | 19.3% (20 refunded + 1 marked, as of 7 Dec) |
| 16–22 Nov | 17.1% (12 refunded + 25 marked, as of 7 Dec; deal-price week) |
| 23–29 Nov | 8.1% marked after eight days (Black Friday week); Black Men's Bomber 8 of 56 (14%) vs Brown 6 of 92 |

**Organic-share goal.** 60% is the floor and 65% the end-of-October target. 19–25 Oct 57.5%,
26 Oct – 1 Nov 57.7%, 2–8 Nov 47.1% (lowest since 3–9 Aug), 9–15 Nov 54.1%, 16–22 Nov 56.2%
(record 122 organic orders): five weeks under 60%. **23–29 Nov 65.1%** (record 170 organic
orders), the first week over 60% since 5–11 Oct (12–18 Oct was exactly 60.0%).
November (2–29 Nov, four full weeks): organic share 58.2% (goal missed), TACOS 5.90%, ROAS 7.03x.
The 11 Nov pack proposed a 60% floor for November; awaiting the Director.

**Break-even ACOS** is recalculated every week. Quote this week's figures from facts §3.
- *before returns*: 39.3%, 35.5%, 32.0%, 39.2%, 37.9%, 39.8%, 39.9%, 39.2%, 30.5%, 31.0% (21 Sep to 23 Nov packs; the last two are deal weeks).
- *fully loaded*: 25.0%, 30.5%, 24.2%, 23.5%, 30.7%, 28.3%, 16.0%, 28.5%, 22.9%, 24.7%. This is the true break-even.

**"Fully-loaded account ACOS ≤ X%" target.** This means account ACOS measured against
that number.

**Budget ladder.** Uses the two latest reported weeks' ACOS against this week's break-evens:
- Under the fully-loaded break-even: scale.
- Between the two break-evens: hold.
- Above the pre-return break-even, or no sales: halve or pause.

Judge prospecting on full-price weeks. **SD views remarketing is audience-limited, not
budget-limited.**

**Campaign Detail colours.** ROAS of 4x or better is a winner (green). Zero sales is red.
Utilisation of 100% or more is amber, but only when the export carries utilisation.

## Targets set for 30 Nov – 6 Dec and 7–13 Dec (grade these)

The 23–29 Nov pack graded: 4 met, 1 missed (zero-return spend $126.77, all Spanish Exact
5 KW), 3 unconfirmed (spend $1,717.09 against $1,200 unless a Black Friday budget was set;
reason codes; size chart). All packs from 9–15 Nov to 23–29 Nov were written on 8 Dec, after
the weeks they grade, so grade their recommendations as benchmarks, not as executed.

- Unit Session % ≥ 1.5% **and** click-to-order ≥ 1.5%
- SP ACOS ≤ 25%
- Account ACOS below that week's fully-loaded break-even
- Spend ≤ $1,200, unless the Director confirms a deal budget
- Zero-return spend below $50
- Net returns below 2x ad spend (1.22x on 23–29 Nov)
- Black Women's Moto Medium (WBikerJB-M) back in stock
- Black Women's Moto / Black Men's Bomber reason codes reported
- Size chart live

**December:** organic share ≥ 60%, TACOS ≤ 10%, ROAS ≥ 4.0x.

## Open action items carried into 30 Nov – 6 Dec

| # | Item | Owner | Status at 29 Nov (as seen 8 Dec) |
|---|---|---|---|
| 1 | **Report 30 Nov – 6 Dec (Cyber Monday)**, the last catch-up pack: Order Items, a campaign export run for that week, Business Report **by date** | Yasir | Not yet sent |
| 2 | **Redirect budgets** (see Spend level): pause Spanish Exact 5 KW and Brown Exact 5 KW, halve NewStyles SB, raise Men's Bomber KW and Puffer Vest Auto by $10 each | PPC | Proposed 8 Dec |
| 3 | **Deal / Black Friday budget**: was one set? It decides the spend target for 16–29 Nov | Director | Unconfirmed |
| 4 | **Black Women's Moto Medium stock**: 3 WBikerJB-M orders (26–28 Nov, $385.80) unshipped on 7 Dec, plus MBJB-L and W-BikerCognac-S | Brand | Urgent |
| 5 | **Cognac vest**: four L/M orders from 15–19 Nov ($618.80) still stuck on 7 Dec; 23–29 Nov Cognac orders shipped (L by FBM) | Brand | Open |
| 6 | **Return reason codes**: Black Women's Moto (32–36% of 9–22 Nov units), Black Men's Bomber (14% of 23–29 Nov units after 8 days) | Brand | Open |
| 7 | **Publish the STREGA size chart** | Needs a named owner | **Fifteenth carry-forward**, unconfirmed since 27 Sep |
| 8 | **Confirm labels and mappings**: Men's A2 Bomber (Cognac, Distressed Brown), Puffer Vest Antique Grey, Men's Zeg, Cropped Moto Capri Blue; Men's Quilted & Premium 6 Exact KW → Heritage Patchwork; Men's Zeg $76.47 price on 19–20 Nov | Yasir / Brand | Open |
| 9 | **Repeat refunds**: 7 orders ($463.52, 12–25 Oct), 111-2483020-2423434, 112-9147634-1952251 | Brand | Unconfirmed |
| 10 | **FBM use**: FBM now ships Men's Bomber Brown L, Classic Collar, Heritage Patchwork and Cognac vest from the 3PL. Planned channel for sizes out at FBA? | Brand | Open |
| 11 | **SDVI-NewStyles** ($8/day) has never spent since 19 Nov: check why | PPC | Open |

## Context worth knowing

- **Product lines:**
  - Men's Bomber: Black (MBJBL) and Brown (MBJB/MBJBN), plus FBM-MBJB-L.
  - Women's Moto: Black and Brown, judged separately.
  - Women's Cropped Moto: Dark Chocolate, Cognac, Antique Grey and Capri Blue.
  - Men's Puffer Vest: Black, Brown and Cognac.
  - Women's Bomber.
  - Women's Oversized Cropped.
  - Men's Classic Collar.
  - Men's Cafe Racer.
  - Men's Heritage Patchwork (FBM).
  - Men's Zeg, the stand-collar jacket (MZeg, $169.95, 50.1% margin; new 9–15 Nov).
  - Men's A2 Bomber, Cognac and Distressed Brown (MB-A2-…, new 24 Nov, $134.60 at deal price).
  - Men's Puffer Vest adds Antique Grey (MVestB-AGray, 28 Nov).
  - Men's Quilted, which has had no sales recently.
- **Campaign naming:** `TYPE | Product | Targeting | Builder`, sometimes with a launch date,
  e.g. "(28th Oct)". SDI is Sponsored Display views remarketing.
- **Mima** is the manufacturer: landed cost, pattern master and spec questions.
- **Campaign Detail gap:** 13 Jul – 13 Sep (nine weeks).
- **History:** weekly rows start at 1 Jun 2026. As of the 23–29 Nov pack:
  - 26 weeks, all reported.
  - Record sales week $33,215.26 on 261 units (23–29 Nov, Black Friday week; Black Friday itself 72 units, $9,154.05); before that $27,181.13 (16–22 Nov). Best full-price week $16,010.83 (9–15 Nov).
  - Record net profit $6,496.04 (23–29 Nov); then $4,682.34 (16–22 Nov), $3,788.23 (19–25 Oct).
  - Record organic orders 170 (23–29 Nov). Best ACOS 13.3% and ROAS 7.53x (16–22 Nov). Best TACOS 5.16% (5–11 Oct); 23–29 Nov 5.17%.
  - Deal-week high $13,759.29 (5–11 Oct).
  - Sales trough $1,154 in 13–19 Jul.
