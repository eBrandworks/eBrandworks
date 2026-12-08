# Standing rules and open items (as of the 30 Nov – 6 Dec 2026 pack, written 8 Dec)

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
| 23–29 Nov | Cleared, Black Friday week, deal prices all week (USP 2.75% derived, CTO 4.21%, SP-only 2.91%) | 8 |
| 30 Nov – 6 Dec | Cleared; Cyber Monday prices Mon–Tue, smaller discount Wed, full price Thu–Sun at $154.69 (USP 2.43% derived, CTO 3.59%, SP-only 2.57%) | **9: gate open** |

- **Keep checking both conditions every week.** If a reported week fails, say so, stop
  raises, and restart the count.
- When a week is missing, say "this week cleared/failed; the unreported week is unknown".
- 19–25 Oct was first left out, then backfilled on 11 Nov; it also passed the Stage 2 test (SP ACOS 21.9%).
- Show the SP-only click-to-order beside the gate figure, and say whether the week was
  discounted (the ingest price note).

**Spend level.** The staged scale-up (Stage 1 about $630/week, Stage 2 about $810/week,
planned 19 Oct) was overtaken: 19–25 Oct spent $1,009.67 at SP ACOS 21.9%, then 26 Oct – 1 Nov spent **$1,152.17** at 22.4%.
2–8 Nov spent $984.83, 9–15 Nov $992.12, 16–22 Nov $1,547.44 (deal week, SP 19.3%) and
23–29 Nov $1,717.09 (Black Friday week, SP 20.4%; ad sales flat on +11% spend) and 30 Nov – 6 Dec
$1,654.14 (Cyber Monday week, SP 19.8%, account 15.0%). Enabled budgets as at 8 Dec total $346/day,
about $2,420/week of capacity, so budgets no longer limit spend; the ceiling is a decision.

The 11 Nov pack proposed a **$1,000–1,200/week band**; 9–15 Nov held it (SP ACOS 23.8%).
Budget proposals as at the 30 Nov – 6 Dec pack (they replace the 23–29 Nov proposals, written
the same day). Stage 1, redirect first: pause Women's Moto Spanish Exact 5 KW (two-week 172.4%,
one order on 695 clicks) and Brown Exact 5 KW (63.2%, third reading in the pause band); halve
Women's Bomber Auto $18 → $9 (53.3%); **hold** Brand-SB-NewStyles at $21 (31.6%, hold band;
the 23–29 Nov halving is dropped); raise Puffer Vest Auto $37 → $47 (14.6%) and Puffer Vest
SD views $10 → $15 (8.9%); hold Men's Bomber KW $34 (the 23–29 Nov raise is dropped: 3.70x this
week as 4 Exact KW took its orders), 4 Exact KW $44 and Phrase 1 KW $16 until FBA is restocked.
Net −$38/day, $346 → $308; expected spend about $1,400–1,500/week. Stage 2, after the FBA
restock: 4 Exact KW $44 → $54 if both gate conditions hold at full price, SP ACOS ≤ 22%, its
two-week ACOS stays under the fully-loaded break-even and no Men's Bomber FBA order is unshipped
for more than three days. **Judge budgets on full-price weeks**; 7–13 Dec is the first full one
since 9–15 Nov. A deal budget for 16 Nov – 6 Dec was never confirmed, so those weeks' spend stays
unconfirmed. The 30 Nov – 6 Dec pack proposed a **December ceiling of $1,500/week**; awaiting the Director.

**Returns are the main limit.** Returns cost 3.0x ad spend on 2–8 Nov ($2,949.94) and
1.74x on 9–15 Nov ($1,726.00), 1.33x on 16–22 Nov ($2,057.15), 1.22x on 23–29 Nov
($2,097.17) and 1.36x on 30 Nov – 6 Dec ($2,254.06), all on earlier orders. The fully-loaded
break-even moved 16.0% → 28.5% → 22.9% → 24.7% → 29.6% (deal prices lowered the middle two;
full prices lifted the last). The 47 units the 23–29 Nov pack expected to be refunded were
mostly refunded in 30 Nov – 6 Dec: 39 of them, and the 41 refunds on 9–29 Nov orders cost
$1,919.20 ($46.81 each, not the $72.32 assumed). 10 units are still marked (about $500).
Both the 23–29 Nov and 30 Nov – 6 Dec Order Items exports were pulled on 7 Dec, so the cohort
rates below did not move between those packs. Report return rates by order week from `cohorts`, never refunds ÷ units.

Return rates differ sharply by **colour**. **Black Women's Moto** is the persistent one:
8 of 22 (36%) of 9–15 Nov orders and 12 of 37 (32%) of 16–22 Nov orders, against Brown
1 of 3 and 0 of 10; on 23–29 Nov orders it is 2 of 41 (5%) after 8–14 days, a change to watch.
Men's Bomber Black was 6 of 23, 2 of 28, then 8 of 56 (14%); Brown 2 of 31, 12 of 75, then 6 of 92.
Report the colour split every week from `cohorts` / `_colourway_split`.

| Orders placed | Returned (as of 11 Nov, all six exports) |
|---|---|
| 28 Sep – 4 Oct | 29.0% |
| 5–11 Oct | 29.9% |
| 12–18 Oct | 21.3% |
| 19–25 Oct | 23.6% |
| 26 Oct – 1 Nov | 20.6% |
| 2–8 Nov | 15.5% after three days |
| 9–15 Nov | 19.3% (21 refunded, as of 7 Dec) |
| 16–22 Nov | 17.1% (34 refunded + 3 marked, as of 7 Dec; deal-price week) |
| 23–29 Nov | 8.1% (16 refunded + 5 marked after 8–14 days; Black Friday week); Black Men's Bomber 8 of 56 (14%) vs Brown 6 of 92 |
| 30 Nov – 6 Dec | 0.9% (2 marked after 1–7 days; Cyber Monday week) |

**Organic-share goal.** 60% is the floor and 65% the end-of-October target. 19–25 Oct 57.5%,
26 Oct – 1 Nov 57.7%, 2–8 Nov 47.1% (lowest since 3–9 Aug), 9–15 Nov 54.1%, 16–22 Nov 56.2%
(record 122 organic orders): five weeks under 60%. **23–29 Nov 65.1%** (record 170 organic
orders), the first week over 60% since 5–11 Oct (12–18 Oct was exactly 60.0%); **30 Nov – 6 Dec
66.4%** (152 organic orders, second-highest), a second week over the goal.
November (2–29 Nov, four full weeks): organic share 58.2% (goal missed), TACOS 5.90%, ROAS 7.03x.
December, first week (30 Nov – 6 Dec): organic share 66.4%, TACOS 5.01%, ROAS 6.65x, all on goal.
The 11 Nov pack proposed a 60% floor for November; awaiting the Director.

**Break-even ACOS** is recalculated every week. Quote this week's figures from facts §3.
- *before returns*: 39.3%, 35.5%, 32.0%, 39.2%, 37.9%, 39.8%, 39.9%, 39.2%, 30.5%, 31.0%, 36.4% (21 Sep to 30 Nov packs; 16–22 and 23–29 Nov are deal weeks, 30 Nov – 6 Dec part-deal at higher full prices).
- *fully loaded*: 25.0%, 30.5%, 24.2%, 23.5%, 30.7%, 28.3%, 16.0%, 28.5%, 22.9%, 24.7%, 29.6%. This is the true break-even.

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

## Targets set for 7–13 Dec and 14–20 Dec (grade these)

The 30 Nov – 6 Dec pack graded: 5 met, 1 partly met, 0 missed, 3 unconfirmed. Partly met:
Black Women's Moto Medium sold 10, but 7 shipped FBM from MUS Trading and 3 FBA orders (3–6 Dec)
were unshipped. Unconfirmed: spend $1,654.14 against $1,200 (no deal budget confirmed); reason
codes; size chart. From 7–13 Dec the packs are current, so recommendations can be graded as
executed or not, using the campaign export (paused campaigns, budgets as at the pull).

- Unit Session % ≥ 1.5% **and** click-to-order ≥ 1.5%, at full price
- SP ACOS ≤ 22%
- Account ACOS below that week's fully-loaded break-even (29.6% on 30 Nov – 6 Dec)
- Spend ≤ $1,500/week, unless the Director sets another figure
- Zero-return spend below $50
- Spanish Exact 5 KW and Brown Exact 5 KW paused, Women's Bomber Auto halved, by 9 Dec
- Net returns below 2x ad spend (1.36x on 30 Nov – 6 Dec)
- No Men's Bomber or Women's Moto FBA order older than three days unshipped at the pull
- Black Women's Moto / Black Men's Bomber reason codes reported
- Size chart live

**December:** organic share ≥ 60%, TACOS ≤ 10%, ROAS ≥ 4.0x (first week: 66.4%, 5.01%, 6.65x).

## Open action items carried into 7–13 Dec

| # | Item | Owner | Status at 6 Dec (as seen 8 Dec) |
|---|---|---|---|
| 1 | **Report 7–13 Dec on Mon 14 Dec**, the first fully current pack: Order Items, a campaign export run for that week, Business Report **by date** (the by-child view covered only 64.76% of sessions on 30 Nov – 6 Dec) | Yasir | Due 14 Dec |
| 2 | **Pause** Spanish Exact 5 KW and Brown Exact 5 KW; **halve** Women's Bomber Auto $18 → $9 | PPC | Due Wed 9 Dec |
| 3 | **Hold** Brand-SB-NewStyles at $21; fix or pause **SDVI-NewStyles** ($0.10 in total since 19 Nov, $8/day, $0.03 a click) | PPC | Due Fri 11 Dec |
| 4 | **Restock FBA from MUS Trading**: 12 FBA units from 30 Nov – 3 Dec unshipped on 7 Dec (Men's Bomber Brown M ×2, L ×2, Black M, XL; Women's Moto Black S, M; Cafe Racer Black M; Cognac vest L; A2 Distressed Brown S; Cropped Moto Antique Grey S). Check MBJB M/L/XL, MBJBL L/XL, WBikerJB S/M/L | Brand | Inbound due Thu 10 Dec |
| 5 | **Stage 1 vest raises**: Puffer Vest Auto $37 → $47, Puffer Vest SD views $10 → $15 | PPC | Due Thu 10 Dec |
| 6 | **December spend ceiling**: $1,500/week proposed | Director | Due Fri 11 Dec |
| 7 | **Confirm the $154.69 price** on Men's Bomber, vests and A2 Cognac from 3 Dec (November list $149.95) | Brand + Director | Due Thu 10 Dec |
| 8 | **Return reason codes**: Black Women's Moto (32–36% of 9–22 Nov units), Black Men's Bomber (14% of 23–29 Nov units) | Brand | Due Fri 11 Dec |
| 9 | **Publish the STREGA size chart** | Needs a named owner | **Sixteenth carry-forward**, unconfirmed since 27 Sep |
| 10 | **Cognac vest**: four L/M orders from 15–19 Nov ($618.80) with no newer status; a Cognac L FBA order from 3 Dec also unshipped | Brand | Open |
| 11 | **Confirm labels and mappings**: Men's A2 Bomber (Cognac, Distressed Brown), Puffer Vest Antique Grey, Men's Zeg, Cropped Moto Capri Blue; Men's Quilted & Premium 6 Exact KW → Heritage Patchwork; Men's Zeg $76.47 price on 19–20 Nov | Yasir / Brand | Open |
| 12 | **Repeat refunds**: 7 orders ($463.52, 12–25 Oct), 111-2483020-2423434, 112-9147634-1952251 | Brand | Unconfirmed |
| 13 | **FBM is now a real channel**: 45 units ($6,513.58, 19.7% of units) on 30 Nov – 6 Dec, from 7 and 4. Men's Bomber earns $48.44/unit FBM vs $52.54 FBA. Confirm MUS Trading dispatch through Christmas and that every FBM order is in the 3PL tracker | Brand | Open |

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
- **3PL:** MUS Trading (Chino, CA), called TEXPERTS until 30 Nov 2026. Use "MUS Trading" in the narrative.
- **Prices:** from Thu 3 Dec 2026 Men's Bomber, vests and the A2 Cognac sell at $154.69 (November list $149.95); Women's Moto $143.69; Women's Bomber $129.95.
- **Campaign naming:** `TYPE | Product | Targeting | Builder`, sometimes with a launch date,
  e.g. "(28th Oct)". SDI is Sponsored Display views remarketing.
- **Mima** is the manufacturer: landed cost, pattern master and spec questions.
- **Campaign Detail gap:** 13 Jul – 13 Sep (nine weeks).
- **History:** weekly rows start at 1 Jun 2026. As of the 30 Nov – 6 Dec pack:
  - 27 weeks, all reported.
  - Record sales week $33,215.26 on 261 units (23–29 Nov, Black Friday week; Black Friday itself 72 units, $9,154.05); second $33,020.57 on 229 units (30 Nov – 6 Dec; Cyber Monday 47 units, $6,257.66); then $27,181.13 (16–22 Nov). Best full-price week $16,010.83 (9–15 Nov); the full-price days Thu–Sun 3–6 Dec took $18,193.63 on 121 units.
  - Record net profit $8,114.36 (30 Nov – 6 Dec, 24.6% margin); then $6,496.04 (23–29 Nov), $4,682.34 (16–22 Nov).
  - Record organic orders 170 (23–29 Nov); 152 on 30 Nov – 6 Dec. Best ACOS 13.3% and ROAS 7.53x (16–22 Nov). Record TACOS 5.01% (30 Nov – 6 Dec); before that 5.16% (5–11 Oct).
  - Last four weeks (9 Nov – 6 Dec) $109,427.79, +104.7% on the four before.
  - Deal-week high $13,759.29 (5–11 Oct).
  - Sales trough $1,154 in 13–19 Jul.
