# Standing rules and open items (as of the 9–15 Nov 2026 pack, written 8 Dec)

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
| 9–15 Nov | Cleared at full price (USP 2.23% derived, CTO 4.77%, SP-only 2.97%) | **6: gate open** |

- **Keep checking both conditions every week.** If a reported week fails, say so, stop
  raises, and restart the count.
- When a week is missing, say "this week cleared/failed; the unreported week is unknown".
- 19–25 Oct was first left out, then backfilled on 11 Nov; it also passed the Stage 2 test (SP ACOS 21.9%).
- Show the SP-only click-to-order beside the gate figure, and say whether the week was
  discounted (the ingest price note).

**Spend level.** The staged scale-up (Stage 1 about $630/week, Stage 2 about $810/week,
planned 19 Oct) was overtaken: 19–25 Oct spent $1,009.67 at SP ACOS 21.9%, then 26 Oct – 1 Nov spent **$1,152.17** at 22.4%.
2–8 Nov spent $984.83 and 9–15 Nov $992.12. Enabled budgets as at 8 Dec total $346/day,
about $2,420/week of capacity, so budgets no longer limit spend; the ceiling is a decision.

The 11 Nov pack proposed a **$1,000–1,200/week band**; 9–15 Nov held it (SP ACOS 23.8%).
The 8 Dec pack asked to cut Men's Bomber 4 Exact KW from $44 to $20/day (it spent $99.01
for nothing) and hold Men's Bomber KW at $34/day. Black Friday / Cyber Monday spend was
not reported: ask whether the Director set a separate budget for 23 Nov – 6 Dec before
grading spend in those packs. The ceiling still needs the Director's sign-off.

**Returns are the main limit.** Returns cost 3.0x ad spend on 2–8 Nov ($2,949.94) and
1.74x on 9–15 Nov ($1,726.00, all on earlier orders). The fully-loaded break-even moved
16.0% → 28.5%. Report return rates by order week from `cohorts`, never refunds ÷ units.

Return rates now differ sharply by **colour**: of 9–15 Nov orders, by 7 Dec Women's Moto
Black 8 of 22 (36%) and Men's Bomber Black 6 of 23 (26%) were marked as returns, against
Men's Bomber Brown 2 of 31 (6%). Report the colour split every week from
`_colourway_split`, and check whether Black stays high.

| Orders placed | Returned (as of 11 Nov, all six exports) |
|---|---|
| 28 Sep – 4 Oct | 29.0% |
| 5–11 Oct | 29.9% |
| 12–18 Oct | 21.3% |
| 19–25 Oct | 23.6% |
| 26 Oct – 1 Nov | 20.6% |
| 2–8 Nov | 15.5% after three days |
| 9–15 Nov | 19.3% marked as returns by 7 Dec (only the 9–15 Nov export was available; rerun `cohorts` when the next exports arrive) |

**Organic-share goal.** 60% is the floor and 65% the end-of-October target. 19–25 Oct 57.5%,
26 Oct – 1 Nov 57.7%, 2–8 Nov 47.1% (lowest since 3–9 Aug), 9–15 Nov 54.1%: four weeks under 60%.
The 11 Nov pack proposed a 60% floor for November; awaiting the Director.

**Break-even ACOS** is recalculated every week. Quote this week's figures from facts §3.
- *before returns*: 39.3%, 35.5%, 32.0%, 39.2%, 37.9%, 39.8%, 39.9%, 39.2% (21 Sep to 9 Nov packs).
- *fully loaded*: 25.0%, 30.5%, 24.2%, 23.5%, 30.7%, 28.3%, 16.0%, 28.5%. This is the true break-even.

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

## Targets set for the next three packs, 16 Nov – 6 Dec (grade these)

The 9–15 Nov pack graded the 2–8 Nov targets: 6 met, 1 missed (zero-return spend $147.72),
2 unconfirmed (reason codes, size chart). MBJBL-M is back in stock (target met; dropped).

- Unit Session % ≥ 1.5% **and** click-to-order ≥ 1.5%
- SP ACOS ≤ 25%
- Account ACOS below that week's fully-loaded break-even (9–15 Nov: 14.0% against 28.5%)
- Spend ≤ $1,200, unless the Director set a separate Black Friday / Cyber Monday budget
- Zero-return spend below $50 (missed: $147.72 on 9–15 Nov)
- Net returns below 2x ad spend (1.74x on 9–15 Nov)
- Men's Bomber / Black-colourway reason codes reported
- Size chart live

**November month-end:** organic share ≥ 60% (54.1% on 9–15 Nov, behind), TACOS ≤ 10%
(6.20%), ROAS ≥ 4.0x (7.12x). Grade these on the 30 Nov – 6 Dec pack, or on the
November total once all of November is reported.

## Open action items carried into 16–22 Nov

| # | Item | Owner | Status at 15 Nov (as seen 8 Dec) |
|---|---|---|---|
| 1 | **Report the missing weeks**: 16–22 Nov, 23–29 Nov (Black Friday 27 Nov), 30 Nov – 6 Dec (Cyber Monday 30 Nov). Ask for each week's Order Items, a campaign export with that week's date range, and the Business Report **by date** | Yasir | Not yet sent |
| 2 | **Hold spend at $1,000–1,200**; cut Men's Bomber 4 Exact KW $44 → $20/day; hold Men's Bomber KW at $34 | PPC | $992.12; 4 Exact KW $99.01 for nothing |
| 3 | **Pause the idle campaigns, second time of asking**: Women's Bomber Auto (3 weeks no sales, $59.24, $18/day), Men's Bomber Phrase 1 KW ($16), Men's Quilted & Premium 6 Exact KW ($22), Women's Moto Spanish Exact 5 KW ($22). Their budgets went up between 11 Nov and 8 Dec | PPC | Open |
| 4 | **Black-colourway returns**: reason codes for Black Women's Moto (8 of 22) and Black Men's Bomber (6 of 23) first | Brand | Open |
| 5 | **Publish the STREGA size chart** | Needs a named owner | **Thirteenth carry-forward**, unconfirmed since 27 Sep |
| 6 | **Cognac vest**: 2 ordered 15 Nov (L, M, $309.40) still unshipped on 7 Dec; fate of the 13 Cognac / Antique Grey orders unshipped on 11 Nov unknown | Brand | Open |
| 7 | **Repeat refunds**: 7 orders, $463.52 in 12–25 Oct, plus one ambiguous (111-2483020-2423434) | Brand | Unconfirmed |
| 8 | **FBM Men's Bomber Brown L**: deliberate channel or stock cover? | Brand | Open |
| 9 | **Confirm new labels**: Men's Zeg (MZeg), Women's Cropped Moto Capri Blue, plus the earlier Cafe Racer, Classic Collar, Cropped Moto colours and Heritage Patchwork | Yasir | Open |
| 10 | **New campaigns launched 19 Nov**: Brand-SB-NewStyles ($21/day) and SDVI-NewStyles ($8/day); grade them on the two-week ladder from 16–22 Nov | PPC | First data due in 16–22 Nov |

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
- **History:** weekly rows start at 1 Jun 2026. As of the 9–15 Nov pack:
  - 24 weeks, all reported.
  - Record sales week $16,010.83 on 109 units (9–15 Nov, full price); previous record $15,608.08 (19–25 Oct).
  - Record net profit $3,788.23 (19–25 Oct); 9–15 Nov second at $3,563.45.
  - Deal-week high $13,759.29 (5–11 Oct).
  - Sales trough $1,154 in 13–19 Jul.
