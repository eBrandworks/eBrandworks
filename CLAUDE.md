# STREGA · notes for Claude

STREGA sells leather jackets on Amazon US. Stock is made by MIMA Apparel (Lahore), shipped to a US 3PL, then sent on to Amazon FBA or straight to customers (FBM / MCF).

## 3PL warehouse

- **Name: MUS Trading** (Chino, CA). It was called **TEXPERTS** until 30-Nov-2026 and changed its name then. Use "MUS Trading" in every sheet, label, checklist and email from now on; mention "formerly TEXPERTS" only where older records need it.
- Documents made before the change (e.g. `STREGA_3PL_Dispatch_Checklist_220_units_2026-11-25.xlsx`) still say TEXPERTS. Leave them as they are; they are historical.

## 3PL stock report (saved copy, standing permission)

- `3PL_STOCK_REPORT.md` is the saved copy of the 3PL stock position: headline numbers, product lines, stock by SKU with carton locations, shipments and open items. Its first line under the title gives the "As of" date.
- **Keep it current without asking** (the user gave standing permission on 1-Dec-2026). After every change Claude makes to the tracker sheet, re-read Summary, Stock by SKU and Cartons, rewrite the report in the same layout with the new "As of" date, then commit and push it in the same turn.
- When asked about 3PL stock, read the live sheet first; the report can lag if someone edited the sheet directly. If the sheet differs from the report, answer from the sheet and refresh the report.

## 3PL inventory tracker (Google Sheet)

- The skill `.claude/skills/strega-3pl-tracker/` holds the full method (tab layout, one recipe per movement, GOFO tracking script). Use it for any 3PL stock question or update.

- "STREGA 3PL Inventory Tracker v2", ID `1JWphktcsPrULngctzwWSDBuKtrSRmhWYe51GXAVEvn4`. Edit it in place.
- The **Movement Log** tab is the only place stock moves are typed. One row per SKU per movement. The Movement Types are: Received at 3PL, Sent to Amazon FBA, Customer order (MCF / FBM), On the way to 3PL, Adjustment (+ / -). Product (column E) fills itself in.
- Movement Log columns: A Date · B Shipment · C Movement Type · D SKU · E Product (auto) · F Units · G Amazon / Ref # · **H Carton no.** · I Notes. Column H holds the Pulse Fashion carton sticker number(s), e.g. "69, 70".
- Carton numbers run on from one MIMA → 3PL shipment to the next: Ship 55 (sea) = 1–68, Ship 62 = 69–70, Ship 64 = 71–73, Ship 73 = 74–75, Ship 77 = 76–77, Ship 79 = 78–80 (labels made 7-Dec-2026), Ship 81 = 81–82 (labels made 9-Dec-2026). The next shipment starts at 83.
- The **Cartons** tab has one row per carton: contents, SKU × qty, pieces, weight and "Where now" (At MUS Trading / Sent to Amazon FBA / On the way / count pending). Update "Where now" whenever a carton ships or is opened, and start it with `At MUS Trading · Empty ·` once its last piece is out; rows sent to Amazon FBA or empty turn hot red by themselves, and rows 3–4 hold a self-updating summary (cartons with stock, units in stock, empty, sent, on the way). It is a locator only, and stock is still counted from the Movement Log.
- Ship 55 cartons 50, 56 and 68 are marked differently from MIMA's packing list (MBJBL-L/XL, MBJB-L/XL, MLVBR-XL/XXL). Stock stays at packing-list figures until MUS Trading counts them; then record the difference with Adjustment rows.
- A new SKU must be added to **Stock by SKU** (insert a row inside its product block, copy the G:T formulas from a neighbouring row, renumber column A) before it can be logged.
- **Stock by SKU** and **Summary** are formulas. Don't type over them, except the Summary shipments table and the yellow physical-count column.
- FBM / MCF orders go in the log under Shipment "MCF / FBM orders", with the carrier tracking number in "Amazon / Ref #". If a different SKU is sent as a replacement, log the SKU that actually left the warehouse.
- Customer returns go in the **Returns Log** tab, not the Movement Log.
- The **FBM Handover** tab (added 10-Dec-2026) is the FBM order checklist for MUS Trading: one row per FBM / MCF order with carton, SKU, ASIN, ship-to, carrier, delivery status (column J), tracking no. (linked) and the warehouse's yellow ✔ / handover-date / remarks columns. When FBM orders are added to the Movement Log, add them here too, and refresh column J when asked for tracking status. GOFO can be checked live; ups.com and usps.com block automated checks, so ask the user to paste those statuses. It holds customer names and addresses, so never copy it into the repo.
- The **3PL Billing** and **3PL Ledger** tabs (added 10-Dec-2026) are the MUS Trading billing ledger for accounts. 3PL Billing holds the rate card (as of 10-Dec-2026: Carton in $1.25 · Carton out $1.25 · FBM order $3.50 · Storage $30/pallet/month · Shipping label at cost · Return check & restock $3 per jacket · Single order to FBA $1; the sheet is the truth), a one-month invoice check and a month-by-month table. 3PL Ledger has one line per charge (date, service, reference, details, qty; unit, rate and amount fill in by themselves). Whenever Claude logs an FBM order, an FBA dispatch or a shipment received at MUS Trading, it adds the matching ledger line(s) too: one FBM order line per parcel (MCF orders from FBA are not charged), one Carton out line per FBA shipment (boxes), a Single order to FBA line for units packed loose into new FBA boxes, one Carton in line per delivered shipment, and one Return check & restock line (Qty = jackets) for each customer return MUS Trading checks and repacks. One Storage line per month, Qty = pallets as MUS Trading confirms. No customer names on these tabs. **MUS Trading staff update the 3PL Billing / 3PL Ledger tabs themselves** (told 11-Dec-2026): read them live before writing, never overwrite or re-price what they typed (rates, quantities, label costs, statuses), and check for a line they already added before adding one, so nothing is billed twice. Billing tabs don't change stock, so they stay out of `3PL_STOCK_REPORT.md` apart from open items.
- The **Stacking Plan** tab (made 10-Dec-2026, revised the same day, for MUS Trading staff) groups the cartons into stacks by style and colour (A1–F2). Its stacks table is all formulas. In its carton list, column A (stack) and column B (carton no.) are typed and the rest is looked up from Cartons. When cartons are sent to Amazon, delete their rows from the carton list. When a new MIMA shipment is booked, add a row for each new carton with its stack code. Keep the Stacking Plan out of `3PL_STOCK_REPORT.md` until the user says it has been shared with the warehouse.
- FNSKU = ASIN for STREGA products.
