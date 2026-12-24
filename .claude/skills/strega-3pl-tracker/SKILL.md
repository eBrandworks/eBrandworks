---
name: strega-3pl-tracker
description: Read and update STREGA's 3PL stock sheet, the Google Sheet "STREGA 3PL Inventory Tracker v2" (ID 1JWphktcsPrULngctzwWSDBuKtrSRmhWYe51GXAVEvn4) for MUS Trading, Chino CA (formerly TEXPERTS). Use it whenever Yasir asks about 3PL stock or "how many left" at the 3PL, or wants the tracker updated after any in/out movement - FBM / MCF orders, a 3PL → FBA dispatch or FBA plan check, a MIMA → 3PL shipment sent or received, cartons opened, the Cartons tab, Stacking Plan, FBM Handover checklist and parcel tracking, 3PL returns, the MUS Trading billing ledger / 3PL invoice check, or the saved 3PL stock report. Use it even when he only pastes a pick-list email, Send to Amazon screenshot, packing list or tracking numbers with "update the sheet". Not for the Amazon FBA inventory report, the export Shipment Tracker xlsx, or MIMA GSR / packing-list files.
---

# STREGA 3PL stock tracker

STREGA sells leather jackets on Amazon US. MIMA Apparel (Lahore) makes the stock and ships it in numbered cartons to the 3PL warehouse, **MUS Trading** in Chino CA (it was called TEXPERTS until 30-Nov-2026; use "MUS Trading" in everything new). From there, stock goes to Amazon FBA in whole cartons or new boxes, or to customers as FBM / MCF orders.

The single source of truth is the Google Sheet:

- **STREGA 3PL Inventory Tracker v2**: `1JWphktcsPrULngctzwWSDBuKtrSRmhWYe51GXAVEvn4`
- Link: https://docs.google.com/spreadsheets/d/1JWphktcsPrULngctzwWSDBuKtrSRmhWYe51GXAVEvn4

Open this sheet by default whenever 3PL stock comes up. Don't ask which sheet. Edit it in place; never make a copy to work in. Use the Google Sheets connector (get_values, update_values, get_spreadsheet, update_spreadsheet). Read `references/sheet-layout.md` before the first write in a session: it has every tab's columns, sheet IDs and the formulas you must not type over.

## The one rule that keeps the numbers right

Stock is counted **only from the Movement Log**. Stock by SKU and Summary are formulas built on it. The Cartons tab, Stacking Plan and FBM Handover tab are locators and checklists; they never change stock. So every physical movement is a Movement Log row (one row per SKU per movement), and the other tabs are then brought in line so people can find things.

If the live sheet and anything you remember (or the saved report) disagree, the sheet wins. People also edit the sheet directly, so **always read the live sheet first**, both before answering and before writing. Look for rows someone else already added before you add any, so nothing gets logged twice.

## Answering "what's in stock / is this available"

1. Read `Stock by SKU!A6:L101` (column K = in stock now, L = on the way) and `Summary!B5:J8` for the headline numbers.
2. For cartons, read `Cartons!A3:H103`: the summary in rows 3–4, then one row per carton from row 13 ("Where now" in column G; red rows = sent to FBA or empty).
3. Answer SKU-wise with the ASIN, and give the carton numbers where the units are. Say which cartons are sealed and whole and which are opened. A "≈" count in a carton is an estimate from the orders logged against it, so say that.
4. For an FBA plan, check every SKU against column K. Then build it from sealed whole cartons first, so MUS Trading doesn't have to open boxes. Use opened cartons only for the remainder. Then show:
   - a box list: box no. · carton · SKU · ASIN · qty · condition · gross kg from the Cartons tab;
   - what is left per SKU after the plan;
   - flags: a mixed-SKU box (it must be declared as mixed in Send to Amazon); a SKU left too low for FBM orders; stock that exists only "by packing list" and isn't physically in a carton yet (cartons 50/56/68 are still to be counted).
5. **A plan is not a movement.** Don't log it until it has actually left the warehouse. Nothing changes until Yasir confirms it shipped (a shipment ID or pickup confirmation, or he says it went out).

## Logging movements

Each kind of movement has its own recipe in `references/workflows.md`. Read the section you need:

| What happened | Movement Type | Section |
|---|---|---|
| FBM / MCF orders packed or shipped from the 3PL | Customer order (MCF / FBM) | FBM orders |
| 3PL → Amazon FBA shipment left the warehouse | Sent to Amazon FBA | FBA dispatch |
| MIMA dispatched cartons to the 3PL | On the way to 3PL | MIMA shipment |
| Those cartons arrived at MUS Trading | Received at 3PL | Receipt |
| A count shows a difference | Adjustment (+ / -) | Adjustments |
| Customer return | (Returns Log tab, not the Movement Log) | Returns |

In short, after any movement:

1. **Movement Log:** append rows after the last filled row. Write columns A–D and F–J only (G order ID, H tracking / FBA ID, I carton, J notes); column E (Product) is a pre-filled formula. Write dates as date serial numbers (formatted dd-Mmm-yy).
2. **Cartons tab, "Where now":** update every carton that shipped, was opened, or arrived. When pieces leave an opened carton, say how many are left ("≈3 MBJB-S left").
3. **Summary:** add or update the shipments-table row for a shipment, and its data note in B60.
4. **Stacking Plan:** delete the rows of cartons that left, and add rows for cartons that arrived or came back. Then check the plan's check row (row 46) still says ✔.
5. **FBM Handover tab:** add the FBM orders here as well.
6. **3PL Ledger tab (billing):** add the charge line(s) for the movement. See "Billing ledger" in `references/workflows.md`.
7. **Verify:**
   - Re-read Summary (J8 must say "✔ adds up").
   - Check the changed SKUs in Stock by SKU.
   - Check the Cartons TOTAL row.
   - 3PL Billing row 43 must say "✔ adds up".
   - If a SKU goes negative or the check breaks, stop and tell Yasir. Don't paper over it.
8. **Report** (when working in the eBrandworks repo): refresh `3PL_STOCK_REPORT.md` and commit/push it in the same turn (see below).

## Things that need a flag, not a guess

Say these clearly in the reply. Never quietly "fix" them:

- An email or plan whose total doesn't match its boxes (e.g. "128 pcs" in the name but 127 in the boxes).
- A carton count that the logged orders say can't be right (e.g. an email says "5 stay in carton 49" when only 4 can be left).
- An instruction that would break a carton reserved for another plan (e.g. "if carton 25 is empty take from 26" when 26 is booked for FBA). Suggest an alternative carton.
- Overlap between two shipment plans that use the same cartons. If a plan turns out not to have shipped, take its rows back out. That means the Movement Log rows, carton "Where now" and the Summary row.
- Any SKU that isn't in Stock by SKU yet. Add the SKU first (references/sheet-layout.md), then log it.
- A missing date, shipment ID, AWB or tracking number: log with "TBC" and list it as an open item.

## Carton numbers and labels

Carton numbers are the Pulse Fashion sticker numbers and run on from one MIMA → 3PL shipment to the next:

| Shipment | Cartons |
|---|---|
| Ship 55 (sea) | 1–68 |
| Ship 62 | 69–70 |
| Ship 64 | 71–73 |
| Ship 73 | 74–75 |
| Ship 77 | 76–77 |
| Ship 79 | 78–80 |
| Ship 81 | 81–82 |
| Ship 83 | 83–87 |
| Ship 84 | 88–90 |

The next shipment starts at **91**. Confirm against the Cartons tab, because the last row there is the truth. Ship 54 (sea, Aug-2026) cartons have no numbers.

## Carrier tracking (FBM Handover tab, column K; column F = deliver-by date since 22-Dec-2026)

- **GOFO:** check live with `scripts/gofo_track.js`. It uses headless Chromium through the tracking page's own search:
  ```
  node scripts/gofo_track.js out.json GFUS0108... GFUS0108...
  ```
  Then read `data.success[].lastTrackEvent` (processContent, processDate local wall time + processTimeZoneMapping, processCity/Province).
- **UPS, USPS and Amazon (TBA) pages** block automated checks. Don't try to get around that. Ask Yasir to paste the statuses, then write them in.
- Write each status in the same style as the existing rows: "DELIVERED 08-Dec 10:20 am ET – Allentown PA (door/yard) · checked 10-Dec". Colour column J: green bold for delivered, light green for out for delivery, blue for in transit, grey for label created, red for delayed or exception.

## Saved stock report (`3PL_STOCK_REPORT.md`)

In the eBrandworks repo, `3PL_STOCK_REPORT.md` is the saved copy of the stock position. Yasir gave standing permission on 1-Dec-2026: after every tracker change, re-read Summary, Stock by SKU and Cartons, then rewrite the report in its existing layout. That layout is: "As of" date, headline + check line, by product line, stock by SKU with carton locations, shipment sections, shipments table, open items. Then commit and push it in the same turn without asking.

Before committing, check that the SKU table's "In stock" and "On the way" columns add up to the Summary totals. Keep the Stacking Plan out of the report until Yasir says it has been shared with the warehouse. Outside the repo (e.g. a plain chat), skip the report and say so.

## Billing ledger (3PL Billing + 3PL Ledger tabs)

MUS Trading bills STREGA per carton in/out, per FBM order, per pallet of storage per month, for labels it buys (at cost), per customer return checked and restocked ($3 a jacket), and per unit packed loose into an FBA box ("Single order to FBA"). The rates live on the **3PL Billing** rate card; the **3PL Ledger** has one line per charge, and accounts match it against MUS Trading's monthly invoice. Every logged movement that MUS Trading charges for gets its ledger line in the same turn. If Yasir asks what the 3PL invoice should be for a month, set 3PL Billing B16 to that month (or read the month-by-month table) and list the TBC lines. The ledger never changes stock.

## Privacy

The Movement Log notes and the FBM Handover tab hold customer names and addresses. Keep them in the Google Sheet only:

- Never put them in the repo, the stock report, or anything sent outside.
- Keep customer names out of tabs meant for warehouse staff or accounts, such as the Stacking Plan, the Cartons "Where now" text it shows, and the 3PL Ledger (use the order ID).

## Reply style

Keep replies short and concrete:

- what changed, tab by tab;
- the new headline numbers (received / sent to FBA / customer orders / in stock / on the way);
- a table where it helps;
- the flags, each one numbered;
- one closing question if a decision is needed.
