# Sheet layout: STREGA 3PL Inventory Tracker v2

Spreadsheet ID `1JWphktcsPrULngctzwWSDBuKtrSRmhWYe51GXAVEvn4`. The layout below was checked on 10-Dec-2026. Rows move when people insert things, so confirm a row number by reading its label before you write to it.

## Contents

1. Tabs and sheet IDs
2. Movement Log
3. Stock by SKU (formulas)
4. Summary
5. Cartons
6. Returns Log
7. Warehouse Notice
8. Stacking Plan
9. FBM Handover
10. 3PL Billing and 3PL Ledger (billing)
11. Writing to the sheet: practical notes

## 1. Tabs and sheet IDs

`updateCells`, `repeatCell`, `insertDimension` and `deleteDimension` need the numeric sheet ID.

| Tab | sheetId | What it is |
|---|---|---|
| Summary | 1647085748 | Headline numbers, shipments table, product lines, data notes |
| Stock by SKU | 591973124 | One row per SKU. Formulas only, except the yellow count column |
| Movement Log | 1576515383 | The only place stock moves are typed |
| Cartons | 777002 | One row per numbered carton and where it is now |
| Returns Log | 631097545 | Customer returns that come back to the 3PL |
| Warehouse Notice | 777001 | Inbound MIMA shipments list for MUS Trading |
| Stacking Plan | 777003 | Stacks by style and colour plus a carton list, for warehouse staff |
| FBM Handover | 1963281018 | FBM order checklist for MUS Trading. Holds customer PII |
| 3PL Billing | 777004 | Rate card, one-month invoice check, month-by-month totals |
| 3PL Ledger | 777005 | One line per MUS Trading charge |

## 2. Movement Log

- Row 4 holds the headers and data starts at row 5. Always find the last filled row by reading column A and appending after it; never assume a row number.
- Columns:
  - **A Date**: write a date serial, e.g. 46366 = 10-Dec-2026 or 46359 = 3-Dec-2026 (serial = days since 30-Dec-1899). The cells are formatted dd-Mmm-yy.
  - **B Shipment / Reference**, e.g. `MCF / FBM orders`, `3PL Ship 05 → FBA`, `Ship 81 · MIMA → 3PL`, `Ship 55 · MIMA → 3PL (sea)`.
  - **C Movement Type**: exactly one of `Received at 3PL`, `Sent to Amazon FBA`, `Customer order (MCF / FBM)`, `On the way to 3PL`, `Adjustment (+ / -)`.
  - **D SKU**: must already exist in Stock by SKU column E.
  - **E Product (auto)**: a pre-filled formula. Never write to it; when writing a row, send A–D and F–J as two ranges.
  - **F Units**: always positive. An Adjustment can be negative.
  - **G Amazon Order ID** (added 11-Dec-2026): the Amazon order ID on FBM / MCF rows, e.g. `111-4388600-7640225`; blank on other rows. A 2-jacket parcel has the same order ID on both SKU rows. Formatted as plain text.
  - **H Amazon / Ref #**: carrier tracking no. (FBM / MCF), FBA shipment ID, AWB, or `EP-27 · FBA ID TBC`.
  - **I Carton no.**: Pulse Fashion sticker number(s) only, e.g. `5, 6 (10 each)`, `36 (5)` or `TBC`. If someone types `15 · Order 112-… · name · Status` here, move the order ID to G and the rest to J.
  - **J Notes**: buyer first name (city), status and anything else.
- Cross-check: every FBM row's order ID + SKU should match one FBM Handover row with the same tracking no. (H = Handover K). On 11-Dec-2026 all 66 FBM rows with order IDs matched; the 12-Nov order 114-1626327-7641829 predates the Handover tab.
- Stock by SKU counts Movement Log rows **5–588** only (widened 24-Dec-2026). When the log nears row 560, insert empty rows above row 580 so every range stretches by itself, copy the column E formula and drop-downs into them, and tell Yasir.

## 3. Stock by SKU (formulas, don't type over)

- Rows 4–5 are headers, SKU rows run 6–100 and **row 101 is TOTAL** (24-Dec-2026). The rows are grouped in product blocks; column B is the product line name that Summary uses.
- Columns:
  - A # · B Product · C Colour · D Size · E SKU · F ASIN (FNSKU = ASIN)
  - G Received at 3PL · H Sent to Amazon FBA · I Customer orders · J Adjustments
  - **K IN STOCK AT 3PL NOW** `=G-H-I+J+T` · **L On the way** · M Expected after arrival `=K+L` · N Status
  - **O MUS Trading physical count** (yellow, typed) · P Difference `=O-K`
  - Q–T Returns from the Returns Log (T = returns held at the 3PL, included in K)
- G, H, I, J and L are `SUMIFS('Movement Log'!$F$5:$F$588, …D…, $E6, …C…, "<type>")`.
- **To add a new SKU:**
  1. Insert a row inside its product block, not at the end, so the Summary SUMIFS ranges and the TOTAL row pick it up.
  2. Type A–F.
  3. Copy G:T from the row above (copyPaste PASTE_NORMAL keeps the relative `$E` reference).
  4. Renumber column A.
  5. Check that the TOTAL row still sums the whole block.
  6. If the SKU is new, add it to the Movement Log SKU drop-down validation too.

## 4. Summary

- **B5:J8 headline**: B5 Received, D5 Sent to FBA, F5 Customer orders, H5 In stock now, J5 On the way (all SUMs of Stock by SKU). Row 6 has captions; **J6 is typed text** describing what is on the way (e.g. "Ships 79 & 81 · cartons 78–82 · dispatched 9-Dec"), so update it when that changes. **J8 is the check**: it must read `✔ adds up`.
- **Shipments table**: header row 11, data rows 12–27 (as of 24-Dec). The columns are B Shipment · D From → To · E Mode · F Date · G Units · H Status text · I Delivery (`Delivered` / `To be delivered`). This table is typed.
  - The MCF / FBM row (row 15) holds a running G total of customer orders (it should equal F5) and a status text listing order batches. When you log FBM orders, update both.
  - **Row 28** is a formula counting MIMA shipments over `$G$12:$G$25` / `$I$12:$I$25` / `$D$12:$D$25`. When you add a shipment row, insert it *inside* that range (above the last row), or widen the formula's ranges so new MIMA rows are counted.
- **By product line**: header row 30, lines from row 31 (Women Biker (Moto), Men's Bomber, Women's Bomber, Men's Puffer Vest, …) to row 40, TOTAL row 41. These are formulas: `SUMIFS('Stock by SKU'!…, 'Stock by SKU'!$B$6:$B$100, $B31)`.
- **B60**: data notes, typed text. Rewrite it when a shipment is added or changed, keeping it short and dated.

## 5. Cartons

- Rows 3–5 (added 11-Dec-2026): summary block, all formulas — A3:B4 cartons with stock at MUS Trading, C4 units in stock (`=Summary!$H$5`), D4 sealed / opened / count pending, E3:F4 empty cartons, G4 cartons sent to Amazon FBA, H4 cartons and pcs on the way (`Summary!$J$5`); row 5 is the legend. They count column G over `$G$13:$G$103` (TOTAL row included so the range stretches when cartons are inserted above TOTAL).
- Row 12 holds the headers; **carton n is at row n + 12** (carton 1 = row 13, carton 90 = row 102). TOTAL is at row 103 (it moves down as cartons are added).
- **Hot red rows:** a conditional format on A13:H103 fills a row red with white bold text when G starts `Sent to Amazon FBA` or contains `Empty`. So when a carton ships to FBA or its last piece goes, the row turns red by itself once G is updated.
- Columns: A Carton no. · B Shipment (`Ship 55 · sea`, `Ship 81`, …) · C Contents as marked · D SKU × qty · E Pcs · F Gross kg · **G Where now** · H Notes.
- "Where now" always starts with one of these, because the TOTAL row and the Stacking Plan count by prefix:
  - `At MUS Trading` (sealed), or `At MUS Trading · opened (…) · ≈N SKU left`
  - `Sent to Amazon FBA · 3PL Ship 05 · EP-27, 103 pcs, dispatched 3-Dec-2026 (whole carton, box 1 of 11) · FBA ID TBC`
  - `On the way · Ship 81 (dispatched 9-Dec-2026)`
  - `At MUS Trading · count pending` (cartons 50, 56 and 68 of Ship 55)
  - `At MUS Trading · Empty · opened for FBM (…) · 0 SKU left` when every piece is out (the row turns red; the Stacking Plan shows "Flatten and remove")
- TOTAL row: B `=COUNTIF(G13:G102,"At MUS Trading*")&" cartons at MUS Trading"` (includes empty ones), E and F are sums, G counts `Sent*` and `On the way*`. When you add carton rows, insert them just above the last carton row and rewrite that carton first, so these ranges stretch by themselves.
- No customer names in "Where now": the Stacking Plan shows this text to warehouse staff. Use the order date instead ("1 out for FBM 10-Dec").

## 6. Returns Log

- Headers are at row 4 and data starts at row 5.
- Warehouse columns: A Date received · B ASIN · C SKU (auto) · D Product (auto) · E Units · F Condition after check · G Action (`Sent back to Amazon FBA`, `Sent back to MIMA`, `Disposed`, or blank while held) · H Notes.
- STREGA columns: I Return batch · J Date sent out · K FBA shipment ID · L Amazon reference ID.
- Stock by SKU Q–T read rows 5–154. C and D are formulas.

## 7. Warehouse Notice

- A2 is the "Updated …" line.
- Rows 5+ list one MIMA shipment each, in columns A–G: Shipment · Packed / dispatched · Cartons · Pieces · Gross kg · Tracking / AWB · Status.
- The Total row follows; keep its sums covering every shipment row.
- Update it when a MIMA shipment is dispatched or delivered.

## 8. Stacking Plan (for MUS Trading staff)

- A2 is the "Revised …" line. Rows 4–12 are the rules. E14 is the max cartons per stack and E15 the number of front stacks; both are yellow and typed by the warehouse.
- **Stacks table**: header row 18, stacks A1–F2 in rows 19–44 (C4 Vest Antique Grey, E6 Biker Cognac and E7 Biker Beige/Black added 24-Dec-2026), TOTAL row 45, **check row 46** (E46 must start with `✔`). The whole table is formulas.
- **Carton list**: header row 49, data from row 50, in stacking order. The columns are:

  | Column | What it holds | Typed or formula |
  |---|---|---|
  | A | Stack | typed |
  | B | Carton no. | typed |
  | C | Shipment | lookup from Cartons |
  | D | Pcs packed | lookup from Cartons |
  | E | Gross kg | lookup from Cartons |
  | F | Status (Opened / Sealed / On the way) | lookup |
  | G | Stacks inside | typed |
  | H | Put it | lookup |
  | I | Contents | lookup from Cartons |
  | J | Where now | lookup from Cartons |
  | K | Do this | typed instruction |

  The formulas use open ranges such as `$A$47:$A`, so deleting or inserting carton-list rows is safe.
- When cartons leave for Amazon, **delete** their rows (deleteDimension). When cartons arrive or a plan is cancelled, **insert** rows in their stack and copy the C:J formulas from a neighbour.
- No customer names anywhere on this tab. Keep it out of `3PL_STOCK_REPORT.md` until Yasir says it has been shared.

## 9. FBM Handover (customer PII, sheet only)

- Rows 1–3 are the title, the subtitle ("… · 67 orders · …") and the warehouse instructions. Update the order count and date range in rows 1–2 when you add orders.
- Rows 4–14 are the summary block: C5:D9 counts (total, packed ✔, handed ✔, not yet, on hold) and F5:I14 by order date. These are COUNTIF/COUNTIFS formulas. When you add a new order date, extend the by-date list or fold it into the last bucket (e.g. "07–10 Dec").
- **Row 15 holds the headers and orders run from row 16** (67 orders = rows 16–82). Notes are at rows 84–85.
- Columns:
  - A # · B Order date · C Order ID · D Carton no. · E Item (as on label) · F SKU · G ASIN · H Ship to (name, city, state)
  - I Carrier · **J Delivery status** · K Tracking no. (hyperlinked to the carrier's tracking page; copy the link format of an existing row for the same carrier)
  - **L Packed & labelled ✔ · M Handed to carrier ✔ · N Handover date · O Warehouse remarks** (yellow, filled in by the warehouse; never overwrite them)
  - P Note from STREGA
- Conditional formatting covers A16:K82 and L16:M82. The drop-downs are L:M (✔/✘) and N (date). When adding rows, insert them **above row 83** (inside the ranges) so the formatting, drop-downs and summary formulas extend.
- Columns A–C are frozen; no rows are frozen (Yasir asked for that on 10-Dec).

## 10. 3PL Billing and 3PL Ledger (billing)

**3PL Billing (777004)**
- Rows 5–12: rate card. A6:A12 are the service names, which the ledger's drop-down and lookups use: `Carton in`, `Carton out`, `FBM order`, `Storage`, `Shipping label (at cost)`, `Return check & restock`, `Single order to FBA`. C = unit, D = rate (yellow, typed; D10 is the text "at cost"), E:J merged = when it is charged and where to check. Rename a service only here; never rename it in ledger rows.
- To add a service: insert the row *above* the last service (row 12) so `A6:A12` / `A6:D12` in the ledger drop-down and lookups stretch by themselves; insert its invoice-check row above the last service row there (copy the formulas from the row above and point A at the new rate-card row); insert a month-table column after the last service column, copy the formulas from the column to its left, set the headers in order (`=$A$6`…) and widen the Total formula.
- B16: the month to check (yellow drop-down from A31:A41). Rows 18–24: one row per service with lines, qty, unit, rate, amount and TBC lines for that month (formulas); row 25 TOTAL; F26 = MUS Trading's invoice total (yellow, typed); F27/G27 = difference and ✔ / ✖.
- Row 30 headers; rows 31–41: months Aug-2026 to Jun-2027 (A31 typed, A32 on `=EDATE(A31,1)`), B–H one column per service in rate-card order, I total, J TBC lines. Row 42 TOTAL. **I43/J43: check that all ledger lines are inside these months** (must say ✔ adds up). Before Jul-2027, insert rows above row 42 and copy the row above.
- Rows 46–58 (added 18-Dec-2026): **part-month invoice check**. B47 = first day, C47 = last day (yellow, typed), rows 49–55 one per service (Lines / Qty / Amount / TBC lines by ledger date), row 56 TOTAL, F57 MUS Trading invoice total (typed), F58/G58 difference. Rows 60–73: the 18-Dec review of MUS Trading's rate and line changes (text only; update or clear points as they are agreed).

**3PL Ledger (777005)**
- Rows 1–2 title and how-to; A3 is a formula summary line (lines, total, TBC lines, not yet invoiced). Row 4 headers; lines from row 5, frozen at row 4.
- Columns (from 17-Dec-2026, when Details was split into three): A Date (serial, dd-mmm-yy) · B Service (drop-down from the rate card) · C Reference (shipment name or Amazon order ID) · D Details (cartons and SKU only, e.g. `MBJB-L · carton 18`, `Cartons 78–80 · 37 pcs · 44.65 kg`) · E Carrier (`GOFO`, `GOFO (ECO)`, `UPS Ground Saver`, `UPS Ground`, `USPS Ground Advantage`, `Amazon Shipping`, `FedEx`; blank when there is none) · F Tracking no. (plain-text column so long USPS / FedEx numbers keep every digit; `TBC` or `AWB TBC` when not known; blank for storage, carton-out and return lines, whose FBA shipment ID stays in D or C) · G Qty (blank = not known yet) · **H Unit, I Rate, K Amount are pre-filled formulas: never type in H or K**; a number typed over I is a rate typed by hand (I10 $1.00 and I21 $1.50, typed by MUS Trading; Yasir had agreed $1.00 for I21): leave it and flag it, never overwrite · J Label cost USD (a carrier label MUS Trading bought for that line, e.g. on an FBM order; blank if none) · L Check it in (tab and row/# to check against) · M Status (To check / Checked / Invoiced / Paid / Not charged; accounts fill) · N MUS Trading invoice no. (accounts fill) · O Notes.
- K Amount = Qty × Rate + Label cost (`=G×I+J`; a text rate such as "at cost" counts as 0). It shows `TBC` while Qty is blank, or on a `Shipping label (at cost)` line with no label cost. Write new lines with A–G, J, L–O only, after the last filled row, in date order where possible. Status for a new line = `To check`.
- Ranges run to row 564 since 18-Dec (3PL Billing reads `'3PL Ledger'!$B$5:$B$564`, `$G`, `$K`). Inserting rows inside the range widens them by itself; when lines pass about row 540, widen `$5:$564` in 3PL Billing and in A3, and copy the H:K formulas further down.
- Column J has month colours (conditional format, `=AND(ISNUMBER($A5),MONTH($A5)=m)`, one rule per month, bold text; legend in the note on J4): Aug gold · Sep purple · Oct orange · Nov green · Dec blue · Jan pink · Feb teal · Mar rose · Apr light yellow · May sky blue · Jun peach · Jul violet.
- Carrier names follow FBM Handover column J exactly (e.g. `GOFO (ECO)` for the GOFO parcels of 2–12 Dec, `GOFO` from 14-Dec).

## 11. Writing to the sheet: practical notes

- Read the target range first. Write values with `update_values` (USER_ENTERED) and formulas with `update_formulas`. Use `update_spreadsheet` batchUpdate for inserts, deletes, formatting and find/replace.
- Movement Log rows: send `A{r}:D{r}` and `F{r}:I{r}` in one call so E keeps its formula.
- After writing, re-read Summary B5:J8 and the changed Stock by SKU rows. Never leave the check showing `✖`.
- Copying a formatted .xlsx in as a new tab:
  1. Upload it with Drive `create_file` (it converts to a Google Sheet).
  2. Run `copy_sheet_to_another_spreadsheet` into the tracker.
  3. Rename the tab and set its index.
  4. Trash the temporary Drive file.
