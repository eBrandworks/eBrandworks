# Workflows: one recipe per movement

Read `sheet-layout.md` first for columns and row numbers. Every recipe starts the same way:

1. Read the Movement Log tail.
2. Check that the movement isn't already logged: someone else may have typed it.

Every recipe also ends the same way:

1. Verify Summary J8 reads ✔ and Stacking Plan row 46 reads ✔.
2. Refresh `3PL_STOCK_REPORT.md`, then commit and push it.

## Contents

- FBM orders
- FBA dispatch
- Cancelling or replacing an FBA plan
- MIMA shipment (on the way)
- Receipt at MUS Trading
- Adjustments (counts)
- Returns
- Tracking status refresh
- Billing ledger

---

## FBM orders

**Input**: usually Yasir's pick-list email ("6 FBM orders to ship today"), giving the order IDs, SKU, carton, carrier and tracking, or Seller Central order pages.

1. **Check stock.** For each SKU, check Stock by SKU K ≥ the qty. Check that the named carton still has the piece (Cartons G "≈N left"). If the carton is empty, suggest the next carton of the same stack that is *not* reserved for an FBA plan.
2. **Movement Log.** Add one row per order:
   - A: the date the order leaves (or the email date).
   - B: `MCF / FBM orders`
   - C: `Customer order (MCF / FBM)`
   - D: the SKU that actually leaves. If a replacement SKU is sent, log that SKU.
   - F: 1
   - G: the Amazon order ID, e.g. `112-8697139-2292246`
   - H: the carrier tracking no.
   - I: the carton, e.g. `15`
   - J: `First name (City, ST) · Status: Labels created`
   - Then cross-check G + D + H against the FBM Handover row for the same order.
3. **Cartons.** Update G for each carton picked from. Example: `At MUS Trading · opened (… ; 3 out for FBM 10-Dec) · ≈5 MBJB-L left`. Use no customer names. When a carton reaches ≈0, say so and point to the next carton ("next from 72").
4. **Summary.**
   - Row 15 (MCF / FBM): set G to the new customer-order total, which must equal F5.
   - Append the batch to the status text, e.g. `· 6 FBM orders to ship 10-Dec (pick list: MBJB-L ×3 carton 15, …)`.
5. **FBM Handover.**
   - Insert one row per order above row 83.
   - Fill A–K and P; leave L–O blank for the warehouse.
   - Link the tracking no.
   - Bump the order count in row 2 and the date range in row 1.
   - Extend the by-date summary.
5a. **3PL Ledger.** One `FBM order` line per parcel (Qty 1, even with 2 jackets in one parcel): Reference = order ID, Details = `SKU · carton N`, Carrier (E) = e.g. `GOFO` / `UPS Ground Saver`, Tracking no. (F) = the tracking number, Check it in = `FBM Handover #N`. If MUS Trading bought the label, type its cost in J (Label cost) on the same line; Amount becomes $3.50 + label. Orders sent from Amazon FBA by MCF get no line.
6. **Stacking Plan.**
   - Update K "Do this" for cartons that are nearly empty, e.g. "Its last Brown M goes to the 10-Dec FBM order. Then flatten carton 25 and tell STREGA."
   - Delete a row only if the carton is gone.
7. **Flag** in the reply:
   - a row dated differently from the ship date in the email;
   - a fallback carton that is reserved for FBA;
   - a carton count that doesn't add up.

## FBA dispatch (3PL → Amazon FBA)

**Input**: an FBA packing list or Send to Amazon screenshot / box list, plus confirmation that it left (shipment ID, pickup, or Yasir saying it went out). A plan alone is not logged.

1. **Name the shipment.** 3PL FBA shipments are numbered 3PL Ship 02, 03, 04, 05…, and the next is **3PL Ship 06**. Check the Summary shipments table for the last number used.
2. **Check stock.** Check every SKU against Stock by SKU K, and check that every carton named is still `At MUS Trading`.
3. **Movement Log.** Add one row per SKU per carton group, for example:
   ```
   03-Dec-26 | 3PL Ship 05 → FBA | Sent to Amazon FBA | MBJB-XL | (auto) | 20 | (no order ID) | EP-27 · FBA ID TBC | 5, 6 (10 each) |
   Whole cartons, kept sealed · boxes 1–2 of 11 · EP-27 FBA shipment, 103 pcs in 11 boxes · dispatched from MUS Trading 3-Dec-2026 · FBA shipment ID and tracking TBC
   ```
   For a new mixed box, use `36 (5)` in I and `Box 9 of 11 (new box: 5 MBJB-S + 5 MBJBL-XL)` in J.
4. **Cartons.**
   - Whole cartons: `Sent to Amazon FBA · 3PL Ship 05 · EP-27, 103 pcs, dispatched 3-Dec-2026 (whole carton, box X of N) · FBA ID TBC`.
   - Cartons that only gave some pieces: `At MUS Trading · opened (5 to FBA EP-27 (3-Dec) box 9; …) · ≈N SKU left`.
   - A carton emptied into a new box: `Sent to Amazon FBA · … (emptied into box X)`.
5. **Summary.** Add a shipments-table row:
   - `3PL Ship 05 → FBA | MUS Trading → Amazon FBA | Carrier TBC | 03-Dec-26 | 103 | <plan name> · <pcs> in <boxes> boxes: whole cartons (…) + new boxes from (…) · dispatched … · FBA ID TBC | Delivered`.
   - Update the B60 data note.
6. **Stacking Plan.** Delete the rows of whole cartons that left, update K for opened ones, and check that row 46 reads ✔.
7. **Totals check.** The plan's stated total must equal the sum of its boxes. If the name says 128 but the boxes add to 127, log what is in the boxes and flag it.
7a. **3PL Ledger.** One `Carton out` line with Qty = boxes that left (whole cartons + new boxes). If any boxes were packed from loose units, add a `Single order to FBA` line with Qty = those loose units and list them per box in Details.
8. List the FBA shipment ID and tracking as an open item until Yasir gives them. Later, find/replace `FBA ID TBC` in Movement Log H/J, the Cartons G column and the Summary row.

### Building a plan before it ships (no writes)

- Use sealed whole cartons first (whole-carton box = carton no.). Open cartons only for the remainder.
- Show a box table: box · carton · SKU · ASIN · qty · sealed/opened · kg from the Cartons tab, and the totals.
- Show stock left per SKU after the plan. Flag:
  - SKUs that drop below what FBM needs;
  - mixed boxes;
  - stock that exists only by packing list (cartons 50, 56 and 68 are not yet counted).
- Say plainly that nothing is logged until it ships.

## Cancelling or replacing an FBA plan

If a plan was logged but did not ship (e.g. FBA1B0KFBMCN, the 127-pc plan, was replaced by EP-27), remove all of it:

1. Delete its Movement Log rows.
2. Set its cartons' "Where now" back to `At MUS Trading`, or to their opened state.
3. Remove or rewrite its Summary row and the B60 note.
4. Re-add its cartons to the Stacking Plan.
5. Then log the shipment that really went.
6. Mention the cancelled plan in the new shipment's notes ("replaces the 127-pc plan …, which did not ship").

Cancelling it in Seller Central is Yasir's job; list it as an open item.

## MIMA shipment (MIMA → 3PL, on the way)

**Input**: a MIMA packing list / GSR, Pulse Fashion carton labels, or an email saying it was dispatched.

1. **Carton numbers.** They continue from the last row of the Cartons tab; the next is **91**. Check against the labels.
2. **Movement Log.** Add one row per SKU:
   - B: `Ship NN · MIMA → 3PL`
   - C: `On the way to 3PL`
   - H: the AWB (or `AWB TBC`)
   - I: the cartons, e.g. `81, 82`
   - J: e.g. `Dispatched by MIMA 9-Dec-2026 · invoice …`
3. **Cartons.**
   - Insert one row per carton above TOTAL, with A–F from the labels and G `On the way · Ship NN (dispatched dd-Mmm-yyyy)`.
   - Insert them just above the last carton row (then rewrite that carton first and the new ones after it): the TOTAL and summary ranges stretch by themselves.
4. **Summary.**
   - Insert a shipments row inside the row-28 formula range: `Ship NN · MIMA → 3PL | MIMA Lahore → MUS Trading | Air/FedEx | Dispatched dd-Mmm-yy | units | On the way · cartons a–b · kg · AWB TBC | To be delivered`.
   - Update the J6 caption.
5. **Warehouse Notice.** Add the shipment row, fix the Total row and update the A2 "Updated …" line.
6. **Stacking Plan.** Add a carton-list row for each new carton, with its stack code (A1–F2 by style and colour) in A and the carton no. in B. Copy C:J from a neighbour.
7. Update the carton-number line in `CLAUDE.md` and the table in `SKILL.md` ("Ship NN = a–b; the next shipment starts at …").

## Receipt at MUS Trading

**Input**: MUS Trading or a carrier confirms delivery, ideally with a count per carton.

1. **Movement Log.** Filter Shipment = that shipment and change C from `On the way to 3PL` to `Received at 3PL`. Set A to the delivery date and note it in J ("Delivered to MUS Trading 8-Dec (both cartons)").
2. If the count differs from the packing list, keep the packing-list rows and add `Adjustment (+ / -)` rows for the difference (see below). Don't edit the received units.
3. **Cartons.** Set G to `At MUS Trading`.
4. **Summary.** Set the shipment row's status to `Delivered to 3PL dd-Mmm · cartons …` and I to `Delivered`. Update the J6 caption.
5. **Warehouse Notice.** Set the status to `Delivered to MUS Trading (dd-Mmm)`.
6. **Stacking Plan.** The status follows automatically. Check that row 46 reads ✔.
7. **3PL Ledger.** One `Carton in` line dated the delivery date, Qty = cartons delivered, Details = carton numbers, pcs and kg; Carrier (E) = e.g. `FedEx`; Tracking no. (F) = the AWB (`AWB TBC` until known).

## Adjustments (counts)

Use these when MUS Trading counts a carton or SKU and it differs from the sheet, e.g. Ship 55 cartons 50, 56 and 68, which are marked differently from MIMA's packing list (MBJBL-L/XL, MBJB-L/XL, MLVBR-XL/XXL).

1. Type the count in Stock by SKU **O** (yellow). P then shows the difference.
2. **Movement Log.** For each SKU that differs, add a row with C `Adjustment (+ / -)`, F the signed difference, and J `Count by MUS Trading dd-Mmm · carton NN · was X, counted Y`.
3. Update the Cartons C/D/G entries for the counted carton, then clear the count-pending wording.

## Returns

Customer returns go in the **Returns Log**, never the Movement Log.

1. Add a row with A the date received, B the ASIN (C and D fill themselves in), E units, F condition, and G Action. Leave G blank while the item is held: a held return counts in stock (Stock by SKU T → K).
2. When the return is sent back to FBA, set G to `Sent back to Amazon FBA` and fill I–L (batch, date sent, FBA shipment ID, Amazon reference ID).
3. If the ASIN shows `⚠ ASIN not found`, check it for typos.
4. **3PL Ledger.** One `Return check & restock` line per batch of returns MUS Trading checks, Qty = jackets, Check it in = `Returns Log rows N–M`. If they go back to FBA, the box is a separate `Carton out` line.

## Tracking status refresh (FBM Handover column K)

1. Collect the tracking numbers from FBM Handover M for undelivered rows (columns since 22-Dec-2026: A # · B order date · C order ID · D carton · E item · F deliver-by date (latest delivery date; colour rules compare it with the DELIVERED date in K) · G SKU · H ASIN · I ship to · J carrier · K delivery status · L Claude update · M tracking · N packed ✔ · O handed ✔ · P handover date · Q warehouse remarks · R STREGA note).
2. GOFO (`GFUS…`): run `node <skill>/scripts/gofo_track.js out.json GFUS… GFUS…` from a directory where `require('playwright')` works.
   - From `data.success[]`, read `lastTrackEvent.processContent`, `processDate` (local wall time), `processTimeZoneMapping`, `processCity` and `processProvince`.
   - Numbers listed under `data.fail` have no scans yet; write "Label created – no scan yet · checked dd-Mmm".
3. UPS (`1Z…`), USPS (`9…`) and Amazon (`TBA…`) block automated checks. Ask Yasir to paste the statuses.
4. Write K in the existing style, e.g. `DELIVERED 08-Dec 10:20 am ET – Allentown PA · checked 10-Dec` or `In transit – Ontario CA, 09-Dec 6:02 pm PT · checked 10-Dec`. Colour the cell with repeatCell:
   - delivered: green bold;
   - out for delivery: light green;
   - in transit: blue;
   - label only: grey;
   - exception or delay: red.
5. Reply with a short table: order · carrier · status. Flag any parcel that is late against its deliver-by date.

## Billing ledger (3PL Billing + 3PL Ledger)

What MUS Trading charges and how each line is written (rates on the 3PL Billing rate card):

| Service | When to add a line | Qty | Date |
|---|---|---|---|
| Carton in | A MIMA shipment is delivered to MUS Trading | cartons delivered | delivery date |
| Carton out | An FBA shipment leaves (whole cartons or new boxes) | boxes that left | dispatch / pickup date |
| FBM order | Each FBM parcel packed and handed over (not MCF from FBA) | 1 per parcel | order date in FBM Handover |
| Return check & restock | A customer return MUS Trading checks and repacks (whether it stays at the 3PL or goes back to FBA) | returned jackets | date received (Returns Log) |
| Single order to FBA | Units picked loose from an opened carton into a new FBA box | loose units | same as the FBA shipment |
| Storage | Once a month, dated the last day of the month | pallets used (MUS Trading confirms; blank until then) | month end |
| Shipping label (at cost) | Only a label MUS Trading bought that has no line of its own; for an FBM order, put the cost in J (Label cost) on the order's line instead | 1, cost typed in Label cost | label date |

- MUS Trading staff update these billing tabs themselves (from 11-Dec-2026). Read both tabs live before writing; never overwrite their rates, quantities, label costs or statuses; before adding a line, look for one they already entered for the same shipment / order / return.
- Ledger columns (from 17-Dec-2026): A Date · B Service · C Reference · D Details (cartons, SKU) · E Carrier · F Tracking no. · G Qty · H Unit · I Rate · J Label cost · K Amount · L Check it in · M Status · N Invoice no. · O Notes.
- Amount (column K) = Qty × Rate + Label cost, so a label bought by MUS Trading can sit on any line.
- Labels STREGA sends (Amazon Buy Shipping, FBA box labels) are not charged. Returns have their own rate (Return check & restock, $3 a jacket, added 10-Dec-2026); a return sent on to FBA also gets a Carton out line for its box.
- "Single order to FBA" is taken as per unit packed loose into an FBA box. MUS Trading has not confirmed this yet; if they define it differently, fix the lines and the rate card text together.
- When MUS Trading sends an invoice: set 3PL Billing B16 to the month, type their total in F26, and compare line by line. Report missing or extra charges; once a line matches, Status = Checked (accounts set Invoiced / Paid and the invoice no.).
- If a rate changes: lines already invoiced must keep the old amount. Before changing the rate card, ask Yasir; one way is to add the new rate as a new service row (e.g. "FBM order (from Jan-27)") so older lines keep their price.
