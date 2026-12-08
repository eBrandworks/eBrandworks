# week.json: the one input file per week

`ppc_report.py ingest` writes the data half of this file from the raw exports (see
data_sources.md). You add the narrative keys after reading `facts.md`. Two complete
examples are in `assets/`:
- `week_2026-09-21.json`, which ties to the approved 21–27 Sep pack (Sellerboard Campaigns export)
- `week_2026-09-28.json`, built from ingest on the Amazon Ads console export

Use them for shape only, and never as a starting draft. Keys that start with `_`
(`_ingest_notes`, `_colourway_split`) are kept for reference and ignored by the build.

```jsonc
{
  "week": {"start": "2026-09-28"},            // Monday. The end date is derived (start + 6).

  "account": {                                  // Account-level figures that aren't in the detail rows
    "sessions": 2930,                           // Business Reports, Sun–Sat row (see data_sources.md)
    "page_views": 3899,                         // null if the export lacks the column (say so in the DATA NOTE)
    "unit_session_pct": 0.0154,                 // a FRACTION: 1.54% is 0.0154
    "returns_net_impact": -972.62,              // Sellerboard: net P&L impact of refunds processed this week (negative)

    // Optional cross-checks. If given, they must agree with the detail rows within $0.05,
    // or the script warns. Leave them out and the script derives them.
    "total_sales": 6799.53,                     // = sum of product_lines.sales
    "total_orders": 46,                         // = sum of product_lines.units
    "ppc_spend": 658.46, "ppc_sales": 1961.35,  // = sums over campaigns
    "ppc_orders": 13, "clicks": 816
  },

  "campaign_source": "Amazon Ads console export",  // set by ingest; names the campaign export on the
                                                // Profitability tab's Sources line (or override it with "pl_sources")

  "product_lines": [                            // Sellerboard Order Items, grouped by line
    {"name": "Men's Bomber", "units": 27, "sales": 4025.48, "cogs": 1566, "fees": 917.99,
     "refunds": 5, "refund_cost": 322.73,
     // optional: "verdict": "Marginal — 27.2%", "verdict_tone": "amber"   (green|amber|red|grey)
     // optional: "ad_spend", "ppc_units", "ad_sales" to override the campaign roll-up
    }
  ],
  // Order the lines by sales, highest first, with zero-sales lines last. A line with ad
  // spend but no sales (Men's Quilted on 21–27 Sep) must be listed here with zeros. If you
  // leave it out, the build adds it and warns. A line with neither sales nor spend is
  // left out, and pl_note says so.

  "campaigns": [                                // Sellerboard Campaigns export, campaign-level rows only
    {"name": "SP | Men's Bomber Leather Jacket | KW | Lumian", "type": "SP", "status": "Active",
     "daily_budget": 5, "utilisation": 1.26,    // utilisation is a FRACTION: 126% is 1.26
     "spend": 126.29, "clicks": 124, "orders": 2, "sales": 299.9,
     "product_line": "Men's Bomber"}            // optional. Auto-mapped from the name when omitted.
  ],

  // ---- narrative: write it in step 4, after reading facts.md ----
  "data_note": "Sales and orders from ...",     // "DATA NOTE." is prepended automatically
  "summary": ["BOTH RE-SCALE GATE CONDITIONS WERE MET ...", "..."],   // numbered automatically
  "recommendations": ["EXECUTE THE REALLOCATION ...", "..."],         // numbered automatically
  "what_this_means": ["Net profit for the week was ...", "..."],      // "• " added automatically

  // ---- optional ----
  "pl_note": "Note: ...",                       // grey italic line under the product-line TOTAL
  "exclude_line": "Women's Moto",               // line for "Account ACOS EXCLUDING ..." (default: the line
                                                // whose spend most exceeds the fully-loaded break-even)
  "subtitle": "...",                            // Weekly tab B3 (default: last pack's subtitle)
  "campaign_subtitle": "...",                   // Campaign Detail B3 (default: generated from the gaps)
  "pl_sources": "...",                          // Profitability B3 (default: the standard sources line)
  "backfill_campaigns": {"13 Jul - 19 Jul": [ /* campaign rows */ ]},  // fills a placeholder in place
  // A week missing from history between the previous pack and this one is inserted automatically as NOT REPORTED.
  "history_updates": {"28 Sep - 4 Oct": {"page_views": 8641}}       // corrects an earlier weekly row; fields:
                                                                   // sessions, page_views, usp, sales, orders,
                                                                   // ppc_orders, spend, ppc_sales, clicks.
                                                                   // Say so in the DATA NOTE.
}
```

## Automatic paid verdicts (when `verdict` is omitted)

Break-evens are this week's account figures. The fully-loaded break-even is the margin
after returns. The pre-return break-even is the contribution margin before returns.

| Condition | Verdict | Tone |
|---|---|---|
| No ad spend | `No ad spend` | grey |
| Spend, no ad sales | `No ad sales — $X spent` | red if $20 or more, else grey |
| ACOS ≤ fully-loaded break-even | `PROFITABLE — 24.0%` | green |
| ACOS ≤ pre-return break-even | `Marginal — 27.2%` | amber |
| ACOS ≥ 100% | `CRITICAL — 127% ACOS` | red |
| Otherwise | `LOSS-MAKING — 45.0%` | red |

Override a verdict when it needs context the rule can't see, as the approved pack did
with `CRITICAL — 127% ACOS, 8 refunds` and `New launch — no ad spend`.

## Campaign name to product line mapping

The script matches campaign names case-insensitively, and the first match wins:

| Pattern in campaign name | Product line |
|---|---|
| `women's moto` | Women's Moto |
| `women's oversized` / `women's cropped` | Women's Oversized Cropped |
| `women's bomber`, or MSKU `WBJ` (for example "Campaign for MSKU WBJ-L") | Women's Bomber |
| `puffer` | Men's Puffer Vest |
| `quilted` (including "Men's Biker Leather Jacket (Quilted)") | Men's Quilted |
| `men's bomber` | Men's Bomber |

Anything else, such as a Sponsored Brands store campaign or an old "Prime Day Deals"
campaign, needs an explicit `"product_line"`. For a multi-product campaign, use
`"Brand (multi-product)"` and add that name to `product_lines` with zero sales, so its
spend is visible but never charged to a single line. If you add a new product line, add
its campaign pattern to `LINE_PATTERNS` and its SKU prefix to `SKU_LINES` in
`scripts/ppc_report.py`, and add it to this table. Confirm the label with Yasir. Men's
Classic Collar (MCLJ) was added on 28 Sep without confirmation.
