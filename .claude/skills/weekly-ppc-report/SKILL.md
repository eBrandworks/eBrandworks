---
name: "weekly-ppc-report"
description: Build STREGA's standing Weekly PPC Report for the Director. It is a three-tab .xlsx (Weekly PPC Report trend + Summary + Recommendations, Profitability & Returns by product line with the account P&L and break-even ACOS, and Campaign Detail) built from the Sellerboard Order Items export, the Amazon Ads console or Sellerboard campaign export, an Amazon Business Report, and last week's report. Use this skill whenever Yasir asks for the weekly PPC report, PPC review, ad performance report, ACOS/TACOS/ROAS weekly update or "this week's report". Also use it when he uploads a Sellerboard Order Items CSV, a Campaign_*.csv or a BusinessReport-*.csv for a Mon–Sun week, uploads last week's STREGA_Weekly_PPC_Report_*.xlsx and asks to roll it forward, or wants a past week rebuilt or corrected, even if he doesn't say "PPC". Not for the keyword *ranking* report, which is built from Helium 10/SoldScope tracker CSVs.
---

# STREGA Weekly PPC Report

This skill produces the weekly pack Yasir (Brand Manager) sends to the Director. The
approved format is the 21–27 Sep 2026 pack in `assets/`. Keep its layout and don't
redesign it.

The work each week has five parts:
1. **ingest**: turn the exports into `week.json`.
2. **facts**: the script computes every number.
3. **write**: you write the narrative from those facts.
4. **build**: the script creates the workbook.
5. **verify**: recalculate and read the workbook back.

`scripts/ppc_report.py` does all parsing, formatting, formulas, history carry-forward and
arithmetic. Your judgment goes into the narrative, the Summary and the Recommendations,
because the Director acts on those.

## What you need each week

| Input | Typical file | Gives |
|---|---|---|
| **Last week's report** | `STREGA_Weekly_PPC_Report_<dates>.xlsx` | All history: weekly rows, campaign blocks, last week's P&L and recommendations. It is the only source of history. |
| **Sellerboard Order Items** (Mon–Sun) | `STREGA_Dashboard_Order_Items_<dd_mm_yyyy>-<dd_mm_yyyy>_…csv` | Units, sales, COGS, fees and refunds by product line and colourway. The Sellerboard **Products** export (`STREGA_Dashboard_Products_…csv`) also works, but has no order dates or statuses; ask for Order Items |
| **Campaign export** (Mon–Sun) | `Campaign_<Mon_DD_YYYY>.csv` (Amazon Ads console) or the Sellerboard Campaigns export | Per-campaign type, budget, spend, clicks, orders, sales |
| **Business Report** (by week, by day or by child ASIN) | `BusinessReport-<mm-dd-yy>.csv` | Sessions, plus page views and Unit Session % when present |

If last week's report wasn't uploaded, use the newest pack in `assets/`, but only when
the new week directly follows it. At 21 Dec 2026 that pack is 14–20 Dec, so it seeds
21–27 Dec. If the newest pack you have is older than last week, there are two cases:
- **A pack exists but you don't have it.** Ask for it, because history can't be rebuilt without it.
- **A week was simply never reported.** For example, nobody made a 19–25 Oct pack. Build
  the new week on the latest pack. The script inserts a red **NOT REPORTED** row (and a
  Campaign Detail placeholder), and labels the totals with the missing week. `facts`
  compares against the last *reported* week and tells you so. Say this in the DATA NOTE
  and the Summary, state the gate as unconfirmed for the missing week, and offer to fill
  it in. If its exports arrive later, rebuild that week with the same pack as
  `--previous`; it replaces the placeholder.
`reference/data_sources.md` describes every export format and its traps.

## Workflow

### 1. Ingest and profile
```bash
python3 <skill>/scripts/ppc_report.py ingest --week-start YYYY-MM-DD \
    --order-items <order_items>.csv --campaigns <campaigns>.csv \
    --business-report <business_report>.csv --out week.json
```
The week is the Monday–Sunday that the Sellerboard export covers. Its file name carries
the dates, so take the week from the data, not from today's date.

Read every ingest note. Each limitation it reports goes in the DATA NOTE, for example a
missing column, an enabled-only campaign export, budgets as at the pull date, no date
range in the file, or sales rows dated outside the week.

The Amazon Ads campaign export doesn't state its date range. If the user didn't say which
week it covers, ask before going on.

### 2. Compute the facts
```bash
python3 <skill>/scripts/ppc_report.py facts --week week.json --previous last_report.xlsx --out facts.md
```
Resolve every warning in section 0. A warning means wrong or missing data, so don't build
on it. Common ones:
- A campaign that matches no line needs `"product_line"` (see `reference/week_json.md`).
- A line with ad spend but no sales needs a zero-sales `product_lines` entry.
- If campaigns repeat last week's numbers exactly, the export is stale. Get the right file.

Explained data gaps are not warnings. Page views set to `null` because the export lacks
the column is an example.

The facts sheet covers:
- headline KPIs with week-on-week change, records and streaks
- the re-scale gate counter
- the product-line P&L, break-evens, net profit, and ACOS excluding the worst line
- **SP against SD** by ad type, and SP-only ACOS by line
- the campaign lists (zero-return, winners, budget-capped, reversals, a two-week view by colourway, budget-ladder bands)
- last week's Summary and Recommendations, quoted in full

If you need a figure that isn't on the sheet, compute it in a script from week.json, and
consider adding it to `facts`.

**Return rates by order week.** A week's refund count mixes orders from earlier weeks, so
it can't tell the Director whether returns are getting better or worse. Run `cohorts`
over every weekly Order Items export you have, oldest to newest. Each upload holds one
week, so ask for earlier ones if they are missing:
```bash
python3 <skill>/scripts/ppc_report.py cohorts --order-items <wk1>.csv <wk2>.csv <wk3>.csv
```
It also lists orders refunded in more than one export, which are possible double
counts; two appeared on 12–18 Oct.

**Earlier weeks' gaps.** When a later Business Report supplies a figure that an earlier
week lacked, such as page views, add it under `history_updates` in week.json. The build
rewrites that history row. See `reference/week_json.md`.

### 3. Write the narrative into `week.json`
Add `data_note`, `summary` (about 10–12 points), `recommendations` (about 8–10) and
`what_this_means` (6–8 bullets). Add optional overrides as needed: `verdict` for a new
line, `pl_note`, and `campaign_subtitle` when the export lacks utilisation.

Follow `reference/narrative_guide.md` for the structure, the voice and the accuracy
checklist. Apply `reference/standing_rules.md` for the gate, break-evens, ladder, targets,
open items and carry-forward counters.

Every number must come from the facts sheet or be computed the same way.

Grade last week's targets and recommendations against the data. Something the exports
can't show, such as the size chart, a report being pulled or a decision being taken, is
**unconfirmed**, not missed. Ask Yasir about it in the brief.

### 4. Build, recalculate, read back
```bash
python3 <skill>/scripts/ppc_report.py build --week week.json --previous last_report.xlsx --out <name>.xlsx
cd /mnt/skills/public/xlsx/scripts && python3 recalc.py <abs path>/<name>.xlsx 120
```
Run recalc from its own directory, because it imports a sibling module. If it isn't
available, use `soffice --headless --convert-to xlsx --outdir <dir> <file>`. openpyxl
writes formulas without results, so the file reads as empty until it is recalculated.
Never ship a file with `errors_found`.

Open the result with `data_only=True` and check:
- the current-week row
- both TOTAL rows
- the P&L block

They must match facts.md. Rendering to PDF (`soffice --convert-to pdf`) is a quick visual check.

**File name:**
- `STREGA_Weekly_PPC_Report_21-27_Sep_2026.xlsx` when the week is inside one month
- `STREGA_Weekly_PPC_Report_28_Sep-4_Oct_2026.xlsx` when it crosses a month boundary

### 5. Deliver and roll forward
Send the .xlsx. Then give a short brief in chat, leading with the finding:
- the gate counter
- the headline
- the one or two decisions the Director needs to make
- anything not executed from last week
- the questions only Yasir can answer, such as unconfirmed items or a new product-line label

Keep `week.json` and `facts.md` with the report.

After delivering, update `reference/standing_rules.md` with the new gate counter,
targets, open items and carry-forward counts. If the skill directory is writable, copy
the new pack and its week.json into `assets/` as next week's seed.

## Approved layout (generated by the script)

| Tab | Contents |
|---|---|
| **Weekly PPC Report** | Navy title "STREGA — Weekly PPC Report \| 28th Sep – 4th Oct 2026" and a subtitle. Then one row per week since 1 Jun (Week, ASIN, Product, Total Sales, Total Orders, PPC Orders, Organic Orders, Sessions, Page Views, Unit Session %, PPC Spend, PPC Sales, Clicks, ACOS, ROAS, TACOS), with zebra bands and the current week in green. Below that, TOTAL rows for the last 4 weeks (cream) and the full period (navy), the DATA NOTE, then the numbered Summary and Recommendations. |
| **Profitability & Returns** | One row per product line (units, sales, COGS, fees, contribution and margin, refunds, refund cost, ad spend, PPC units, ad sales, ACOS, and a coloured Paid Verdict), then a TOTAL row and an optional note. Below that, the account P&L (contribution, then break-even before returns, returns, fully-loaded break-even, PPC spend, net profit, actual ACOS, gap, ACOS excluding the worst line), then "What this means" bullets. |
| **Campaign Detail** | Newest week at the top, sorted by spend, then older weeks in their existing order. Missing weeks appear as red "AWAITING CAMPAIGN MANAGER EXPORT" rows. In the newest week only: a red row means zero sales, a green row means ROAS ≥ 4x, and an amber utilisation cell means utilisation ≥ 100% (only when the export has utilisation). |

To rebuild or correct a past pack, first run `ppc_report.py extract --report <pack>.xlsx --out week.json`. Edit the JSON, then build with `--previous` set to that same pack. The week's row and campaign block are replaced in place.
To backfill missing campaign weeks, add `"backfill_campaigns": {"13 Jul - 19 Jul": [ ...rows... ]}` to `week.json`.

## Rules that keep the report honest

<!-- Editing note: never write a dollar sign followed by a digit in this file. The skill loader treats that as an argument placeholder and corrupts the text. Write "1,154 dollars" instead. -->

Each of these rules is here because breaking it has already put a wrong number in front of the Director.

- **Never carry text forward.** The 21–27 Sep pack contains slips that were copied forward or computed by hand:
  - It called sales "2.6x the 27 Jul – 2 Aug trough". The true trough was 13–19 Jul at 1,154 dollars, so the multiple was 5.9x.
  - It said ACOS excluding Women's Moto was 24.3%, while its own P&L formula shows 26.4%.
  - It called CPC "stable at 81 cents" when it had risen from 74 cents.

  The build warns when an entry is word-for-word last week's text.
- **Round only at the end.** ACOS 33.57% against a break-even of 25.02% is a gap of 8.5 points, not 8.6.
- **Separate SP from SD.** On 28 Sep – 4 Oct, account ACOS of 21.5% was made of SD at 6.1%
  and SP at 54.5%. SD views remarketing is view-attributed, and its purchases also inflate
  click-to-order, which is a gate metric. A headline that hides this misleads the Director.
- **Record every change of source or basis in the DATA NOTE, in the week it happens.**
  - Campaign source: Amazon Ads console until 20 Sep, Sellerboard 21–27 Sep, Amazon Ads
    console from 28 Sep.
  - Unit Session % changed basis on 14 Sep.
  - Business Reports may lack Page Views or Unit Session %.
- **Traffic jumps aren't conversion problems until checked.** When sessions move about 50%
  or more, look for a deal or price change before reading Unit Session % as a conversion
  failure. Say which it is, or that it's unknown.
- **Refunds lag sales.** Refunds processed this week come from earlier orders. Report how
  many of this week's units are already marked as returns. That is next week's refund bill.
- **Distinguish "not recorded" from "zero".** A missing week of campaign data is a
  placeholder. A campaign absent from an enabled-only export is probably paused, not
  certainly. Something the exports can't show is unconfirmed.
- **COGS are Sellerboard's per-unit figures.** Flag that they need re-verifying against
  Mima's landed cost until Yasir confirms that has been done.
