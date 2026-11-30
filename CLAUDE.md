# STREGA · notes for Claude

STREGA sells leather jackets on Amazon US. Stock is made by MIMA Apparel (Lahore), shipped to a US 3PL, then sent on to Amazon FBA or straight to customers (FBM / MCF).

## 3PL warehouse

- **Name: MUS Trading** (Chino, CA). It was called **TEXPERTS** until 30-Nov-2026 and changed its name then. Use "MUS Trading" in every sheet, label, checklist and email from now on; mention "formerly TEXPERTS" only where older records need it.
- Documents made before the change (e.g. `STREGA_3PL_Dispatch_Checklist_220_units_2026-11-25.xlsx`) still say TEXPERTS. Leave them as they are; they are historical.

## 3PL inventory tracker (Google Sheet)

- "STREGA 3PL Inventory Tracker v2", ID `1JWphktcsPrULngctzwWSDBuKtrSRmhWYe51GXAVEvn4`. Edit it in place.
- The **Movement Log** tab is the only place stock moves are typed. One row per SKU per movement. The Movement Types are: Received at 3PL, Sent to Amazon FBA, Customer order (MCF / FBM), On the way to 3PL, Adjustment (+ / -). Product (column E) fills itself in.
- **Stock by SKU** and **Summary** are formulas. Don't type over them, except the Summary shipments table and the yellow physical-count column.
- FBM / MCF orders go in the log under Shipment "MCF / FBM orders", with the carrier tracking number in "Amazon / Ref #". If a different SKU is sent as a replacement, log the SKU that actually left the warehouse.
- Customer returns go in the **Returns Log** tab, not the Movement Log.
- FNSKU = ASIN for STREGA products.
