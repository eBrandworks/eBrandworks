# Where each number comes from

The report week runs **Monday to Sunday**. Business Reports are the one exception: they
are offset by one day under a standing convention (section 3).

Start every week with `ppc_report.py ingest`. It reads the three exports in the formats
below, writes the data half of `week.json`, and prints notes on everything unusual. Copy
those notes into the DATA NOTE in your own words. The formats were confirmed on the
28 Sep – 4 Oct 2026 exports. If a column has moved or been renamed, ingest stops and
lists the columns it found. Fix the column lookup in `scripts/ppc_report.py` rather than
hand-keying the week.

```bash
python3 <skill>/scripts/ppc_report.py ingest --week-start 2026-10-05 \
    --order-items <Sellerboard Order Items>.csv --campaigns <Campaign export>.csv \
    --business-report <BusinessReport>.csv --out week.json
```

## 1. Sellerboard: Order Items export (Mon–Sun)

The file is named `STREGA_Dashboard_Order_Items_<dd_mm_yyyy>-<dd_mm_yyyy>_..._sellerboard.com.csv`.
It is **semicolon**-separated. Its columns are: `Order number; Order date (dd.mm.yyyy);
Product; ASIN; SKU; Units; Refunds; Sales; Promo; Sellable Quota; Refund cost; Amazon
fees; Cost of Goods; Shipping; Gross profit; …`. The "с" in "Refund cost" is Cyrillic,
and ingest handles that.

- **The row type is inside the order number**: `112-… / Shipped / COG: 58 / FBA` or `… / Return / …`.
- **Sale rows** have `Units` = 1 and an order date inside the week. Some are marked `Return`
  because the order was refunded *after* the week. These still count as sales this week.
  Report their count: it is the leading indicator of next weeks' refunds (12 of 69 units
  on 28 Sep – 4 Oct).
- **Refund rows** carry an order date *before* the week, `Refunds` = 1, and a `Refund cost`.
  The refund cost is negative for a loss. It is positive for a credit, for example on a
  same-week buy-and-return.
- **The "Refund cost" header** is spelled with a Cyrillic "с" in some exports and a Latin "c" in others. ingest
  handles both; hand-written scripts must too.
- **Repeat refunds**: some orders carry a refund count in two consecutive weekly exports (7 in
  12–25 Oct). `cohorts` lists them; flag each one, and the dollar amount per week, until Sellerboard confirms.
- **Refund adjustment rows** carry a `Refund cost` (for example −$4.09) but no refund
  count. Include them in the refund cost and the net impact, but not in the refund count.
- **Same-week buy-and-return**: a row with `Units` = 1 *and* `Refunds` = 1 is both a sale and a
  refund. ingest counts both.
- **$0 shipments** (`Units` = 1, no Sales, COGS charged) are replacements or free units.
  They count for COGS and fees only, not as units or sales (two Men's Bomber Brown on 5–11 Oct).
- **`Unshipped`** status rows are sales. Flag any still unshipped days after the week ends:
  all 8 Cognac vest orders from 26 Oct – 1 Nov were still unshipped at the 11 Nov pull.
- **Price events**: ingest prints daily units, sales and average price, plus the units sold
  below each line's top price in the week. A two-day dip in average price with a unit
  spike (6–7 Oct 2026: 69 of 107 units at about $118) is a deal. Report sales and
  conversion with that context. The top price is not always the old list price: from
  Thu 3 Dec 2026 Men's Bomber, vests and the A2 Cognac sold at $154.69, above the
  November $149.95 list, so a week can be "below reference" on most units without a deal.
  Compare the reference with the previous full-price week before calling a discount.
- **Unshipped FBA orders several days old** are the stock-out signal. Split them by order
  date: units 1–3 days old at the pull are normal, while older ones in the same sizes as a
  jump in FBM units (30 Nov – 6 Dec: 12 FBA units from 30 Nov – 3 Dec, 45 FBM units) mean
  FBA is short and the 3PL is covering.
- **`amzn.gr.<SKU>-…`** is an Amazon Grade & Resell sale: a returned unit resold, with no
  COGS. Count it in its line and mention it.
- ingest maps each SKU to a product line by prefix (`SKU_LINES` in the script), with a
  title fallback:

  | SKU prefix | Product line |
  |---|---|
  | `MBJBL` | Men's Bomber, Black |
  | `MBJB` / `MBJBN` | Men's Bomber, Brown |
  | `WBikerJB` / `WBikerBR` | Women's Moto, Black / Brown |
  | `MLVB` / `MLVBR` | Men's Puffer Vest, Black / Brown |
  | `WBJ` | Women's Bomber |
  | `MCLJ` | Men's Classic Collar (new 28 Sep) |
  | `WOver` | Women's Oversized Cropped |
  | `MBikerBL` / `MBiker` | Men's Cafe Racer (new 5 Oct; label to confirm) |
  | `MVest-Cognac` | Men's Puffer Vest, Cognac (first sale 22 Oct) |
  | `MB-AGray` | Men's Bomber, Antique Grey (first sale 23 Oct) |
  | `W-BikerDChoc` / `W-BikerCognac` / `W-BikerAGray` | Women's Cropped Moto, Dark Chocolate / Cognac / Antique Grey (new 28 Oct – 6 Nov; label to confirm) |
  | `Mlama` | Men's Heritage Patchwork (FBM, new 28 Oct; label to confirm) |
  | `W-BikerCapri` | Women's Cropped Moto, Capri Blue (first sale 9–15 Nov; label to confirm) |
  | `MB-A2-Cognac` / `MB-A2-A.Brown` | Men's A2 Bomber, Cognac / Distressed Brown (new 24 Nov; shares the Men's Bomber parent ASIN but is a different jacket; label to confirm) |
  | `MVestB-AGray` | Men's Puffer Vest, Antique Grey (new 28 Nov; label to confirm) |
  | `MQH-Black` / `MQH` | Men's Cafe Racer, Black Hooded (new 7–13 Dec, $134.89; label to confirm) |
  | `WBlazer` | Women's Leather Blazer (fee-only rows on 7–13 Dec, no sale yet; label to confirm) |
  | `MZeg` | Men's Zeg, the stand-collar jacket (new 9–15 Nov; label to confirm). Its title says "Bomber Style", so it must map by SKU, never by title |
  | `FBM-<sku>` | Merchant-fulfilled copy of an FBA SKU, also written `FBM- <sku>` and `FBM <sku>` (e.g. `FBM WBJ-L`, `FBM MB AGray-3XL` on 14–20 Dec); the prefix is stripped and inner spaces become hyphens. It maps to the same line. Its COGS matched FBA in 30 Nov – 6 Dec ($58 for Men's Bomber; $40 in earlier weeks) and it carries about $15 shipping instead of FBA fees. FBM orders can also carry the plain FBA SKU (7 WBikerJB-M units in 30 Nov – 6 Dec): the channel is the last field of the Order number, so count FBM from there, not from the SKU |

  Never map on the word "Quilted": the bomber has a quilted lining and the vest is a
  quilted puffer.
- Field conventions:
  - `cogs` and `fees` are entered positive. `fees` is Amazon fees plus Promo plus Shipping.
  - `refund_cost` is positive for a cost and negative for a net credit.
  - `returns_net_impact` is the sum of all Refund cost values, negative for a cost.
  - The colourway split (`_colourway_split` in week.json) gives the Black and Brown
    breakdown of units, sales, refunds and already-returned units.

## 1b. Sellerboard: Products export (fallback)

`STREGA_Dashboard_Products_<dd_mm_yyyy>-<dd_mm_yyyy>_..._sellerboard.com.csv`, used for
7–13 Dec 2026. Semicolon-separated, **one row per SKU** for the date range: `Product; ASIN;
SKU; Units; Refunds; Sales; Promo; Ads; Sponsored products (PPC); Sponsored Display;
Sponsored brands (HSA); …; Refund cost; Amazon fees; Cost of Goods; Shipping; …; Sessions;
Unit Session Percentage; Average Sales Price; …`. Thousands can be written with a space
("2 475.04"). ingest detects it from the header (no `Order number`, has `Units`) and maps
SKUs to lines as for Order Items. Ask for Order Items next time and say why: this export
- has **no order dates or statuses**, so there is no daily curve, no units marked Return or
  Unshipped (no stock-out signal), and `cohorts` can't run;
- shows FBM only through the `FBM-` SKU prefix, never FBM orders on plain SKUs;
- carries **non-order rows** (storage fees, reimbursement credits with the reimbursed units'
  COGS, no units and no refunds). ingest leaves them out of the lines and notes them, because
  the Order Items basis never carried them (7–13 Dec: fees $129.05, credits +$284.72, COGS
  $221.00, net −$65.33);
- can include COGS beyond units × unit cost, and fee credits, inside sold SKUs (replacements
  or reimbursed units); ingest notes both;
- has a price in each product title that is Sellerboard's price at the pull, which may
  postdate the week (on 20 Dec: $158.69 Men's Bomber and vests, $147.59 Women's Moto);
- gives one net Refund cost per SKU, so gross losses and credits can't be split;
- can carry **COG 0** for a SKU with no cost set (FBM-W-BikerDChoc-XL on 14–20 Dec). ingest
  flags it; add the unit cost to that line's `cogs` in week.json by hand and say so in the DATA NOTE.
Its Ads columns match the campaign export by type (7–13 Dec: SP and SD to the cent; SB is
not in Sellerboard's ad total), which is a good check of the campaign export's date range.
When Sellerboard is pulled late on the Sunday, that night's spend is missing (14–20 Dec: $7.25).

**Business Report downloaded on the Sunday** (14–20 Dec: `BusinessReport-12-20-26_1.csv`)
probably misses part of that day: 240 units against Sellerboard's 273. Unit Session % stays
usable (same days on both sides), but sessions read low; don't call that falling traffic.

**Two campaign exports on one day** (`Campaign_Dec_21_2026.csv` and `..._1.csv`): budgets are
the settings at each download, so comparing them shows budget changes made in between
(21 Dec: $387 a day, then $190).

## 2. Campaign export (Mon–Sun)

Two formats have been used. ingest detects which one it has.

**Amazon Ads console campaign export** (`Campaign_<Mon_DD_YYYY>.csv`; used 28 Sep – 4 Oct,
and before 21 Sep). Its columns are: `State, Campaign name, Campaign ID, Status, Campaign
budget amount, CPM, Clicks, CTR, CPC, Total cost, Purchases, Sales, ACOS, ROAS`. It has
four limitations, and each one goes in the DATA NOTE:
- **The file does not state its date range.** Ask for, or confirm, the range it was pulled
  for. A stale or mis-dated file shows up as campaigns repeating last week's numbers, and
  `facts` warns when that happens.
- **It lists enabled campaigns only.** A campaign paused mid-week after spending is missing
  from it. A campaign missing from the export is *probably* paused, not certainly.
- **Budgets are as at the pull date**, not as they were during the week. It has **no
  utilisation column**, so leave utilisation blank and say so. Don't compute it from spend
  and budget.
- **There is no Units column, so PPC orders use `Purchases`.** For SD, purchases include
  view-through and brand-halo attribution over a 14-day window. Attribution maturity
  depends on the pull date. A file pulled 12 or more days after the week has complete
  windows; one pulled within about 5 days does not, and its PPC sales can still rise. Say
  which in the DATA NOTE.

**Sellerboard Campaigns export** (used 21–27 Sep). Campaign rows are nested with ad-group
and keyword rows. Keep only the campaign-level rows, or spend is double-counted. PPC
orders use the **Units** column, because its Orders column reports zero for SD
view-through. This export has a budget-utilisation column.

The 11 Nov console export added `Type` (SP/SD/SB2), `Targeting`, `Top-of-search bid
adjustment` and `Detail page views`, and listed **every campaign state** (enabled, paused,
archived). A campaign paused after spending therefore still shows its spend, and ingest
keeps it. Don't treat absence from an all-states export as "paused": if a campaign isn't
there, it didn't exist.

The 8 Dec console export (`Campaign_Dec_8_2026.csv`, used for 9–15 Nov and again, a different
file with the same name, for 16–22 Nov) dropped the `Type` column and added `Portfolio`.
ingest then reads the type from the first tokens of the name: `SDI |` and `SDVI-…` are SD,
`SBPC |`, `SB-…` and `Brand-SB-…` are SB. Two exports can share a file name, so check the
figures differ from last week's before using one. Campaign names map to lines through
`LINE_PATTERNS`: anything with "NewStyles" is `Brand (multi-product)`, and "Men's Quilted &
Premium" is charged to Heritage Patchwork (its 23–29 Nov ad sales equalled the two
Heritage Patchwork orders exactly; Yasir to confirm). Budgets
are as at the pull date, which can be weeks after the report week, so say "budgets as at
<pull date>" and don't use them to judge that week's pacing. Campaigns launched after the
week (e.g. Brand-SB-NewStyles and SDVI-NewStyles, 19 Nov) appear with $0 spend and are
left out.

In both formats, `type` comes from the `Type` column when present, otherwise from the name prefix: `SP |` is SP, `SDI |`/`SD |` is SD and
`SB…` is SB. Campaigns with $0 spend are left out, and ingest lists them. Campaign names
map to product lines through `LINE_PATTERNS`. An unmatched campaign needs `"product_line"`
set by hand.

## 3. Amazon Business Reports: Sales and Traffic by date, viewed by week

The file is named `BusinessReport-<mm-dd-yy>.csv`. Weeks run **Sunday to Saturday**: use
the row dated the Sunday before our Monday. For the week of Mon 28 Sep, that is row
9/27/26, covering 27 Sep – 3 Oct. The one-day offset is the standing convention.

The 28 Sep – 4 Oct export had `Sessions - Total` and `Units Ordered` but **no Page Views
and no Unit Session Percentage**. In that case ingest sets Unit Session % = Units Ordered ÷
Sessions (Amazon's own basis) and leaves page views as null, so it shows blank. Ask for
the report *with* Page Views and Unit Session Percentage if possible.

The 19 Oct export came back with **several weekly rows**, including Page Views and Unit
Session Percentage. ingest picks the right row and lists the others. Use them to fill gaps
in earlier weeks through `history_updates`. Note that the first row of a date range can
be a partial week: the 9/13/26 row showed 781 sessions against about 2,750 for a full
week, so don't use it.

**Pull the campaign export a few days after the week**, ideally on the Thursday or Friday,
and the same weekday every week. A next-morning pull (19 Oct for 12–18 Oct) leaves the SP
7-day and SD 14-day attribution windows open, so PPC sales read low against weeks pulled
later.

The 11 Nov export came **by day** (one row per date, 26 Oct – 1 Nov). ingest detects
consecutive daily rows and sums the report week's own Mon–Sun days, so there is no one-day
offset that week. Say so in the DATA NOTE. It had no Page Views or Unit Session %
columns.

The 7 Dec export (used for 9–15 Nov) was the **by child ASIN** view (`(Child) ASIN`,
`Sessions - Total`, `Session Percentage - Total`, `Page Views - Total`, `Page Views
Percentage - Total`, `Units Ordered`, no dates). It lists only the children that sold, so
summing their sessions understates the account. ingest detects the `(Child) ASIN` column
and derives account totals as listed sessions ÷ their combined session share (4,840 from
39 children holding 90.02%), and the same for page views. Unit Session % = units ÷
derived sessions. Say in the DATA NOTE that sessions and page views are estimates to
within about 1%, and ask for the by-date report next time. The file carries no dates, so
confirm from the filename and the user's message which week it covers.

Sessions vary a great deal. They jumped to 6,542 from 2,930 in the week Men's Bomber sold at
$134.95 instead of $149.95. When sessions move more than about 50% week-on-week, say so,
and look for a deal, coupon or price change before reading Unit Session % as a conversion
problem. Weeks before 14 Sep 2026 used a different basis and read about 0.1–0.2 points high.

## 4. Last week's report

The script reads all history from it: weekly rows, campaign blocks, missing-week
placeholders, last week's P&L and last week's narrative. Always use the most recent pack.
The newest pack in `assets/` is the seed only when the new week directly follows it.

## Writing the DATA NOTE

One paragraph that states:
- each source, with its dates and the date it was pulled
- any change of source from last week
- every limitation that ingest noted (missing columns, enabled-only export, budgets as at
  the pull date, no date range in the file, a matured attribution window)
- the Business Reports row used and the dates it covers, with the offset convention
- the Unit Session % basis

The 28 Sep – 4 Oct note in `assets/week_2026-09-28.json` is a full example.
