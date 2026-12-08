# Standing rules and open items (as of the 16–22 Nov 2026 pack, written 8 Dec)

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
| 16–22 Nov | Cleared at deal prices from Thu 19 Nov (USP 2.39% derived, CTO 4.84%, SP-only 3.43%) | **7: gate open** |

- **Keep checking both conditions every week.** If a reported week fails, say so, stop
  raises, and restart the count.
- When a week is missing, say "this week cleared/failed; the unreported week is unknown".
- 19–25 Oct was first left out, then backfilled on 11 Nov; it also passed the Stage 2 test (SP ACOS 21.9%).
- Show the SP-only click-to-order beside the gate figure, and say whether the week was
  discounted (the ingest price note).

**Spend level.** The staged scale-up (Stage 1 about $630/week, Stage 2 about $810/week,
planned 19 Oct) was overtaken: 19–25 Oct spent $1,009.67 at SP ACOS 21.9%, then 26 Oct – 1 Nov spent **$1,152.17** at 22.4%.
2–8 Nov spent $984.83, 9–15 Nov $992.12 and 16–22 Nov $1,547.44 (deal week, SP 19.3%). Enabled budgets as at 8 Dec total $346/day,
about $2,420/week of capacity, so budgets no longer limit spend; the ceiling is a decision.

The 11 Nov pack proposed a **$1,000–1,200/week band**; 9–15 Nov held it (SP ACOS 23.8%).
The 9–15 Nov pack asked to cut Men's Bomber 4 Exact KW from $44 to $20/day; the 16–22 Nov
pack withdrew that (it recovered to 10 orders at 6.35x; two-week 23.7%, hold) and asked to
halve Brown Women's Moto Exact 5 KW from $22 to $11 (two-week 70.2%). Hold Men's Bomber KW at
$34/day. **Judge budgets on full-price weeks**, not the deal weeks of 19 Nov – early Dec. Black Friday / Cyber Monday spend was
not reported: ask whether the Director set a separate budget for 23 Nov – 6 Dec before
grading spend in those packs. The ceiling still needs the Director's sign-off.

**Returns are the main limit.** Returns cost 3.0x ad spend on 2–8 Nov ($2,949.94) and
1.74x on 9–15 Nov ($1,726.00) and 1.33x on 16–22 Nov ($2,057.15), all on earlier orders.
The fully-loaded break-even moved 16.0% → 28.5% → 22.9% (the last lowered by deal prices).
At 7 Dec, 44 units from 9–22 Nov orders were marked as returns but not yet refunded
(about $3,200 at $73.47 a refund); expect refunds above ad spend for the rest of December. Report return rates by order week from `cohorts`, never refunds ÷ units.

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
| 9–15 Nov | 19.3% (14 refunded + 7 marked, as of 7 Dec) |
| 16–22 Nov | 17.1% marked as returns by 7 Dec, none yet refunded (deal-price week) |

**Organic-share goal.** 60% is the floor and 65% the end-of-October target. 19–25 Oct 57.5%,
26 Oct – 1 Nov 57.7%, 2–8 Nov 47.1% (lowest since 3–9 Aug), 9–15 Nov 54.1%, 16–22 Nov 56.2%
(record 122 organic orders): five weeks under 60%.
The 11 Nov pack proposed a 60% floor for November; awaiting the Director.

**Break-even ACOS** is recalculated every week. Quote this week's figures from facts §3.
- *before returns*: 39.3%, 35.5%, 32.0%, 39.2%, 37.9%, 39.8%, 39.9%, 39.2%, 30.5% (21 Sep to 16 Nov packs; 30.5% is the deal week).
- *fully loaded*: 25.0%, 30.5%, 24.2%, 23.5%, 30.7%, 28.3%, 16.0%, 28.5%, 22.9%. This is the true break-even.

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

## Targets set for 23–29 Nov and 30 Nov – 6 Dec (grade these)

The 16–22 Nov pack graded the first of the three: 5 met, none missed, 3 unconfirmed (spend
$1,547.44 above $1,200 unless a Black Friday budget was set; reason codes; size chart).
Both packs so far were written on 8 Dec, after the weeks they grade, so recommendations
from one could not be executed in the next: grade them as benchmarks.

- Unit Session % ≥ 1.5% **and** click-to-order ≥ 1.5%
- SP ACOS ≤ 25%
- Account ACOS below that week's fully-loaded break-even
- Spend ≤ $1,200, unless the Director confirms a Black Friday / Cyber Monday budget
- Zero-return spend below $50 ($48.83 on 16–22 Nov)
- Net returns below 2x ad spend (1.33x on 16–22 Nov)
- Black Women's Moto reason codes reported
- Size chart live

**November month-end:** organic share ≥ 60% (56.2% on 16–22 Nov, behind), TACOS ≤ 10%
(5.69%), ROAS ≥ 4.0x (7.53x). Grade on the 30 Nov – 6 Dec pack.

## Open action items carried into 23–29 Nov

| # | Item | Owner | Status at 22 Nov (as seen 8 Dec) |
|---|---|---|---|
| 1 | **Report 23–29 Nov (Black Friday 27 Nov) and 30 Nov – 6 Dec (Cyber Monday 30 Nov)**: Order Items, a campaign export run for that week's dates, Business Report **by date** | Yasir | Not yet sent |
| 2 | **Black Friday budget**: did the Director set one? It decides whether 16–22 Nov's $1,547.44 met the spend target | Director | Unconfirmed |
| 3 | **Budgets**: keep Men's Bomber 4 Exact KW at $44 (cut withdrawn); halve Brown Women's Moto Exact 5 KW $22 → $11; hold Men's Bomber KW $34 | PPC | Proposed 8 Dec |
| 4 | **Idle list revised**: keep Women's Bomber Auto and Spanish Exact 5 KW (both sold 16–22 Nov); pause Men's Bomber Phrase 1 KW ($16) and Men's Quilted & Premium 6 Exact KW ($22, no spend three reported weeks) | PPC | Proposed 8 Dec |
| 5 | **New Styles campaigns** (live 19 Nov): Brand-SB-NewStyles $45.83, 35 clicks, no sales in 4 days; SDVI-NewStyles has not spent. Pause SB if still zero in 23–29 Nov | PPC | Judge next pack |
| 6 | **Black Women's Moto returns**: reason codes first (36%, 32% of units two weeks running) | Brand | Open |
| 7 | **Publish the STREGA size chart** | Needs a named owner | **Fourteenth carry-forward**, unconfirmed since 27 Sep |
| 8 | **Cognac vest**: every order since 15 Nov (4 orders, $618.80) unshipped on 7 Dec, a fifth cancelled 21 Nov; check FBA stock | Brand | Urgent |
| 9 | **Men's Zeg price**: sold at $76.47 (55% below $169.95) on 19–20 Nov; deliberate? Confirm labels Men's Zeg and Cropped Moto Capri Blue | Brand / Yasir | Open |
| 10 | **Repeat refunds**: 7 orders ($463.52, 12–25 Oct), 111-2483020-2423434, and 112-9147634-1952251 (WBikerJB-S: +$22.78 credit 9–15 Nov, −$90.70 refund 16–22 Nov) | Brand | Unconfirmed |
| 11 | **FBM Men's Bomber Brown L**: deliberate channel or stock cover? | Brand | Open |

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
  - Men's Quilted, which has had no sales recently.
- **Campaign naming:** `TYPE | Product | Targeting | Builder`, sometimes with a launch date,
  e.g. "(28th Oct)". SDI is Sponsored Display views remarketing.
- **Mima** is the manufacturer: landed cost, pattern master and spec questions.
- **Campaign Detail gap:** 13 Jul – 13 Sep (nine weeks).
- **History:** weekly rows start at 1 Jun 2026. As of the 16–22 Nov pack:
  - 25 weeks, all reported.
  - Record sales week $27,181.13 on 217 units (16–22 Nov, deal prices from Thu 19 Nov); best full-price week $16,010.83 (9–15 Nov).
  - Record net profit $4,682.34 (16–22 Nov); before that $3,788.23 (19–25 Oct).
  - Records on 16–22 Nov also: ACOS 13.3%, ROAS 7.53x, organic orders 122.
  - Deal-week high $13,759.29 (5–11 Oct).
  - Sales trough $1,154 in 13–19 Jul.
