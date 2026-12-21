#!/usr/bin/env python3
"""
STREGA Weekly PPC Report: facts / build / extract.

    python3 ppc_report.py facts   --week week.json --previous last_report.xlsx [--out facts.md]
    python3 ppc_report.py build   --week week.json --previous last_report.xlsx --out new_report.xlsx
    python3 ppc_report.py extract --report some_report.xlsx --out week.json

The workbook is regenerated from data every week: history comes from the previous
report, this week comes from week.json. Nothing is patched in place, so the layout,
formulas and colour rules stay identical from week to week.

week.json schema: see reference/week_json.md.
"""
import argparse
import collections
import json
import math
import re
import sys
from collections import OrderedDict
from datetime import date, timedelta

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

SHEET_WEEKLY = "Weekly PPC Report"
SHEET_PL = "Profitability & Returns"
SHEET_CAMP = "Campaign Detail"

# Palette (approved; matches the 21-27 Sep 2026 pack)
NAVY, WHITE, BLACK = "1F3864", "FFFFFF", "000000"
GREEN_T, GREEN_F = "1E7D45", "E8F5EC"
RED_T, RED_F = "C0392B", "FDECEA"
AMBER_T, AMBER_F = "9C6500", "FFF2CC"
CREAM, NOTE_T = "FCF0CC", "7A6A1F"
GREY_T, GREY_F = "666666", "EDF0F5"
BORDER_C = "B8BFC9"
TONES = {"green": (GREEN_T, GREEN_F), "amber": (AMBER_T, AMBER_F),
         "red": (RED_T, RED_F), "grey": (GREY_T, GREY_F)}

MONEY, MONEY0, INT = r"\$#,##0.00", r"\$#,##0", "#,##0"
PCT0, PCT1, PCT2, ROAS_FMT = "0%", "0.0%", "0.00%", r"0.00\x"

GATE_THRESHOLD = 0.015   # Unit Session % and click-to-order must both clear this
GATE_WEEKS = 2           # ... for this many consecutive weeks
WINNER_ROAS = 4.0        # green rows on Campaign Detail
PLACEHOLDER_TEXT = "— AWAITING CAMPAIGN MANAGER EXPORT —"
MISSING_WEEK_TEXT = "— NOT REPORTED —"
DEFAULT_SCOPE = "All STREGA ASINs"
DEFAULT_PRODUCT = "STREGA — Full Catalog (Men’s & Women’s Leather Jackets & Vests)"
DEFAULT_SUBTITLE = ("Account level (all STREGA ASINs) | Prepared by: Yasir — Brand Manager | "
                    "Internal strategic input for Director review")

# Campaign name -> product line. First match wins, so women's lines come before
# men's (a bare "men's bomber" pattern would also match inside "Women's Bomber").
LINE_PATTERNS = [
    # Multi-product brand campaigns (launched 19 Nov): never charge them to one line
    (r"new\s*styles", "Brand (multi-product)"),
    # Its ad sales on 23-29 Nov ($257.85) equalled the two Heritage Patchwork orders exactly;
    # mapping inferred, not confirmed by Yasir. Must come before the plain "quilted" rule.
    (r"quilted\s*&\s*premium", "Men's Heritage Patchwork"),
    (r"women'?s?\s+moto", "Women's Moto"),
    (r"women'?s?\s+(oversized|cropped)", "Women's Oversized Cropped"),
    (r"women'?s?\s+bomber|\bWBJ\b", "Women's Bomber"),
    (r"puffer", "Men's Puffer Vest"),
    (r"quilted", "Men's Quilted"),
    (r"\bmen'?s?\s+bomber", "Men's Bomber"),
    (r"\bMZeg\b", "Men's Zeg"),
]

WARNINGS = []


def warn(msg):
    WARNINGS.append(msg)
    print(f"WARNING: {msg}", file=sys.stderr)


# --------------------------------------------------------------------------- dates
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MON_IDX = {m.lower(): i + 1 for i, m in enumerate(MON)}
NUM_WORDS = "zero one two three four five six seven eight nine ten eleven twelve".split()


def dm(d):
    return f"{d.day} {MON[d.month - 1]}"


def week_label(start):
    return f"{dm(start)} - {dm(start + timedelta(days=6))}"


def short_range(s, e):
    if s.month == e.month:
        return f"{s.day}–{e.day} {MON[e.month - 1]}"
    return f"{dm(s)} – {dm(e)}"


def ordinal(n):
    suf = "th" if 11 <= n % 100 <= 13 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suf}"


def title_range(s, e):
    return f"{ordinal(s.day)} {MON[s.month - 1]} – {ordinal(e.day)} {MON[e.month - 1]} {e.year}"


def parse_dm(txt, year):
    m = re.match(r"\s*(\d{1,2})\s+([A-Za-z]{3})", txt)
    if not m:
        raise ValueError(f"cannot read a date from {txt!r}")
    return date(year, MON_IDX[m.group(2).lower()], int(m.group(1)))


def parse_week_label(label, anchor_end):
    """'29 Jun - 5 Jul' -> (start, end). Labels carry no year, so infer it from anchor_end."""
    first = re.split(r"\s+[-–]\s+", label.strip(), maxsplit=1)[0]
    start = parse_dm(first, anchor_end.year)
    if start > anchor_end + timedelta(days=7):
        start = parse_dm(first, anchor_end.year - 1)
    return start, start + timedelta(days=6)


def count_words(n):
    return NUM_WORDS[n] if 0 <= n < len(NUM_WORDS) else str(n)


# --------------------------------------------------------------------------- helpers
def num(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return v
    s = str(v).strip()
    if s.startswith("=") or s in ("", "-"):
        return None
    try:
        return float(s.replace("$", "").replace(",", ""))
    except ValueError:
        return None


def z(v):
    return v if v is not None else 0


def div(a, b):
    return a / b if b else None


def money(x):
    return "n/a" if x is None else (f"-${-x:,.2f}" if x < 0 else f"${x:,.2f}")


def pct(x, dp=1):
    return "n/a" if x is None else f"{x * 100:.{dp}f}%"


def xfmt(x):
    return "n/a" if x is None else f"{x:.2f}x"


def chg(cur, prev):
    if cur is None or not prev:
        return "n/a"
    return f"{(cur / prev - 1) * 100:+.1f}%"


def pts(cur, prev, dp=1):
    if cur is None or prev is None:
        return "n/a"
    return f"{(cur - prev) * 100:+.{dp}f} pts"


def map_line(name):
    n = str(name).replace("’", "'")
    for pat, line in LINE_PATTERNS:
        if re.search(pat, n, re.I):
            return line
    return None


def variant(name):
    m = re.search(r"\((Black|Brown|Tan|Cognac|Burgundy|Red|Blue|Green|Grey|Gray|White)\)", str(name), re.I)
    return m.group(1).title() if m else ""


def sheet(wb, name, idx):
    return wb[name] if name in wb.sheetnames else wb.worksheets[idx]


def strip_number(text):
    return re.sub(r"^\s*\d+\.\s*", "", str(text)).strip()


def strip_bullet(text):
    return re.sub(r"^\s*[•\-\*]\s*", "", str(text)).strip()


# --------------------------------------------------------------------------- read previous report
def read_report(path):
    """Pull every input number and every piece of narrative out of an existing report."""
    wb = load_workbook(path)  # formulas stay as text; inputs are plain numbers
    out = {"path": path}

    ws = sheet(wb, SHEET_WEEKLY, 0)
    title = str(ws["B2"].value or "")
    ym = re.search(r"(20\d\d)", title)
    out["year"] = int(ym.group(1)) if ym else date.today().year
    out["subtitle"] = ws["B3"].value
    weeks, r = [], 6
    while True:
        b = ws.cell(r, 2).value
        if b is None or str(b).strip().upper().startswith("TOTAL"):
            break
        c = lambda col: num(ws.cell(r, col).value)
        weeks.append(dict(label=str(b).strip(), scope=ws.cell(r, 3).value, product=ws.cell(r, 4).value,
                          sales=c(5), orders=c(6), ppc_orders=c(7), sessions=c(9), page_views=c(10),
                          usp=c(11), spend=c(12), ppc_sales=c(13), clicks=c(14),
                          missing=str(ws.cell(r, 3).value or "").strip().startswith("—")))
        r += 1
    # Labels carry no year: anchor the last one on the title year, walk back 7 days a row.
    if weeks:
        last_start, _ = parse_week_label(weeks[-1]["label"], date(out["year"], 12, 31))
        tm = re.search(r"(\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]{3})\s*(?:–|-)\s*(\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]{3})\s+(20\d\d)", title)
        if tm:
            last_start = date(int(tm.group(5)), MON_IDX[tm.group(2).lower()], int(tm.group(1)))
            if last_start.month == 12 and MON_IDX[tm.group(4).lower()] == 1:
                last_start = last_start.replace(year=last_start.year - 1)
        for i, w in enumerate(reversed(weeks)):
            anchor = last_start - timedelta(days=7 * i) + timedelta(days=6)
            w["start"], w["end"] = parse_week_label(w["label"], anchor)
    out["weeks"] = weeks

    data_note, summary, recs, mode = None, [], [], None
    for rr in range(r, ws.max_row + 1):
        v = ws.cell(rr, 2).value
        if v is None:
            continue
        s = str(v).strip()
        key = s.rstrip(":").strip().lower()
        if s.upper().startswith("DATA NOTE"):
            data_note, mode = s, None
        elif key == "summary":
            mode = "s"
        elif key == "recommendations":
            mode = "r"
        elif s.upper().startswith("TOTAL"):
            continue
        elif mode == "s":
            summary.append(s)
        elif mode == "r":
            recs.append(s)
    out.update(data_note=data_note, summary=summary, recommendations=recs)

    ws2 = sheet(wb, SHEET_PL, 1)
    out["pl_title"] = ws2["B2"].value
    out["pl_sources"] = ws2["B3"].value
    lines, r = [], 6
    while ws2.cell(r, 2).value is not None and str(ws2.cell(r, 2).value).strip().upper() != "TOTAL":
        g = lambda col: num(ws2.cell(r, col).value)
        vcell = ws2.cell(r, 15)
        tone = None
        if vcell.fill and vcell.fill.fill_type:
            rgb = str(vcell.fill.fgColor.rgb)[-6:].upper()
            tone = {GREEN_F: "green", AMBER_F: "amber", RED_F: "red", GREY_F: "grey"}.get(rgb)
        lines.append(dict(name=str(ws2.cell(r, 2).value).strip(), units=g(3), sales=g(4), cogs=g(5), fees=g(6),
                          refunds=g(9), refund_cost=g(10), ad_spend=g(11), ppc_units=g(12), ad_sales=g(13),
                          verdict=vcell.value, verdict_tone=tone))
        r += 1
    total_row = r
    out["pl_lines"] = lines
    note = ws2.cell(total_row + 1, 2).value
    out["pl_note"] = str(note).strip() if note and str(note).strip().lower().startswith("note") else None
    out["returns_net"], out["exclude_line"], what, mode = None, None, [], None
    for rr in range(total_row + 1, ws2.max_row + 1):
        b = ws2.cell(rr, 2).value
        if b is None:
            continue
        s = str(b).strip()
        if s.lower().startswith("less: net impact of returns"):
            out["returns_net"] = num(ws2.cell(rr, 3).value)
        elif s.lower().startswith("account acos excluding"):
            out["exclude_line"] = re.sub(r"(?i)^account acos excluding\s*", "", s).replace("’", "'").strip()
        elif s.lower().startswith("what this means"):
            mode = "w"
        elif mode == "w":
            what.append(s)
    out["what_this_means"] = what

    ws3 = sheet(wb, SHEET_CAMP, 2)
    out["campaign_subtitle"] = ws3["B3"].value
    blocks = OrderedDict()
    for rr in range(6, ws3.max_row + 1):
        b, c = ws3.cell(rr, 2).value, ws3.cell(rr, 3).value
        if b is None and c is None:
            continue
        label = str(b).strip()
        if isinstance(c, str) and "AWAITING" in c.upper():
            blocks[label] = None  # placeholder: week known to be missing
            continue
        g = lambda col: num(ws3.cell(rr, col).value)
        row = dict(name=c, type=ws3.cell(rr, 4).value, status=ws3.cell(rr, 5).value, daily_budget=g(6),
                   utilisation=g(7), spend=z(g(8)), clicks=z(g(9)), orders=z(g(11)), sales=z(g(12)))
        blocks.setdefault(label, [])
        if blocks[label] is None:
            blocks[label] = []
        blocks[label].append(row)
    out["campaign_blocks"] = blocks
    return out


# --------------------------------------------------------------------------- this week's data
def load_week(path):
    with open(path, encoding="utf-8") as f:
        w = json.load(f)
    start = date.fromisoformat(w["week"]["start"])
    if start.weekday() != 0:
        warn(f"week.start {start} is a {start:%A}; the report week runs Monday to Sunday")
    w["_start"], w["_end"] = start, start + timedelta(days=6)
    w["_label"] = week_label(start)
    for c in w["campaigns"]:
        for k in ("spend", "clicks", "orders", "sales"):
            c[k] = z(num(c.get(k)))
        if not c.get("product_line"):
            c["product_line"] = map_line(c["name"])
            if c["product_line"] is None:
                warn(f"campaign {c['name']!r} matches no product line; set \"product_line\" on it in week.json")
    return w


def check_stale(w, prev):
    """Narrative copied forward from last week is the commonest way a wrong number ships."""
    if not prev or (prev["weeks"] and prev["weeks"][-1]["label"] == w["_label"]):
        return
    old = set()
    for k in ("summary", "recommendations", "what_this_means"):
        old |= {re.sub(r"^\s*(\d+\.|•)\s*", "", s).strip() for s in prev.get(k) or []}
    for k in ("data_note", "pl_note"):
        if prev.get(k):
            old.add(prev[k].strip())
    for k in ("summary", "recommendations", "what_this_means", "data_note", "pl_note"):
        v = w.get(k)
        items = v if isinstance(v, list) else [v] if v else []
        for s in items:
            if re.sub(r"^\s*(\d+\.|•)\s*", "", str(s)).strip() in old:
                warn(f"{k}: an entry is word-for-word last week's text; rewrite it from this week's facts: {str(s)[:80]!r}")


def check_stale_export(w, prev):
    """A campaign export that repeats last week's units and sales is almost certainly the wrong file."""
    if not prev:
        return
    reported = [x for x in prev["weeks"] if not x.get("missing") and x["start"] < w["_start"]]
    block = (prev["campaign_blocks"].get(reported[-1]["label"]) or []) if reported else []
    pmap = {c["name"]: c for c in block}
    sold = [c for c in w["campaigns"] if c["sales"] > 0 and c["name"] in pmap]
    same = [c for c in sold if pmap[c["name"]]["sales"] == c["sales"] and pmap[c["name"]]["orders"] == c["orders"]]
    if len(same) >= 3 and len(same) * 2 >= len(sold):
        warn(f"{len(same)} of {len(sold)} selling campaigns show exactly last week's units and sales; "
             f"check the campaign export covers {w['_label']}")


def line_rollup(w):
    """Product lines with ad metrics rolled up from campaigns (explicit overrides win)."""
    lines = [dict(l) for l in w["product_lines"]]
    by = {l["name"]: l for l in lines}
    roll = OrderedDict()
    for c in w["campaigns"]:
        key = c.get("product_line") or "Unmapped"
        a = roll.setdefault(key, dict(ad_spend=0.0, ppc_units=0, ad_sales=0.0))
        a["ad_spend"] += c["spend"]
        a["ppc_units"] += c["orders"]
        a["ad_sales"] += c["sales"]
    for key, a in roll.items():
        if key not in by:
            if a["ad_spend"] > 0:
                warn(f"campaigns for {key!r} spent {money(a['ad_spend'])} but it has no product_lines entry; added as a zero-sales line")
            nl = dict(name=key, units=0, sales=0, cogs=0, fees=0, refunds=0, refund_cost=0)
            lines.append(nl)
            by[key] = nl
    for l in lines:
        a = roll.get(l["name"], dict(ad_spend=0.0, ppc_units=0, ad_sales=0.0))
        for k in ("ad_spend", "ppc_units", "ad_sales"):
            l[k] = round(num(l[k]), 2) if l.get(k) is not None else round(a[k], 2)
        for k in ("units", "sales", "cogs", "fees", "refunds", "refund_cost"):
            l[k] = z(num(l.get(k)))
    return lines


def account(w, lines):
    acc = w.get("account", {})
    camps = w["campaigns"]
    derived = dict(sales=sum(l["sales"] for l in lines), orders=sum(l["units"] for l in lines),
                   ppc_orders=sum(c["orders"] for c in camps), spend=sum(c["spend"] for c in camps),
                   ppc_sales=sum(c["sales"] for c in camps), clicks=sum(c["clicks"] for c in camps))
    keymap = dict(sales="total_sales", orders="total_orders", ppc_orders="ppc_orders",
                  spend="ppc_spend", ppc_sales="ppc_sales", clicks="clicks")
    a = {}
    for k, jk in keymap.items():
        if acc.get(jk) is not None:
            a[k] = num(acc[jk])
            if abs(a[k] - derived[k]) > 0.05:
                warn(f"account.{jk} = {a[k]:,.2f} but the detail adds up to {derived[k]:,.2f}; check the export")
        else:
            a[k] = round(derived[k], 2)
    a["sessions"], a["page_views"], a["usp"] = num(acc.get("sessions")), num(acc.get("page_views")), num(acc.get("unit_session_pct"))
    for k in ("sessions", "page_views", "usp"):
        jk = {"usp": "unit_session_pct"}.get(k, k)
        if a[k] is None and jk not in acc:  # an explicit null is a known export gap; say so in the DATA NOTE
            warn(f"account.{jk} is missing (Business Reports); set it, or null if the export lacks it")
    a["returns_net"] = num(acc.get("returns_net_impact"))
    if a["returns_net"] is None:
        warn("account.returns_net_impact is missing; P&L treats returns as $0")
        a["returns_net"] = 0.0
    if a["returns_net"] > 0:
        warn("account.returns_net_impact is positive; it should be the (negative) net cost of refunds processed")
    return a


def weekly_row_from(w, a):
    prev_scope = w.get("_prev_scope") or DEFAULT_SCOPE
    prev_product = w.get("_prev_product") or DEFAULT_PRODUCT
    return dict(label=w["_label"], start=w["_start"], end=w["_end"], scope=prev_scope, product=prev_product,
                sales=a["sales"], orders=a["orders"], ppc_orders=a["ppc_orders"], sessions=a["sessions"],
                page_views=a["page_views"], usp=a["usp"], spend=a["spend"], ppc_sales=a["ppc_sales"], clicks=a["clicks"])


HISTORY_FIELDS = {"sessions", "page_views", "usp", "sales", "orders", "ppc_orders", "spend", "ppc_sales", "clicks"}


def merge_history(prev, row, updates=None):
    weeks = [dict(x) for x in (prev["weeks"] if prev else [])]
    # Corrections to earlier weeks, e.g. page views that a later Business Report supplies
    for label, fields in (updates or {}).items():
        hit = next((x for x in weeks if x["label"] == label), None)
        if hit is None:
            warn(f"history_updates: no week {label!r} in the previous report")
            continue
        for k, v in fields.items():
            if k not in HISTORY_FIELDS:
                warn(f"history_updates: {k!r} is not an editable weekly field")
                continue
            print(f"history update: {label} {k} {hit.get(k)} -> {v}", file=sys.stderr)
            hit[k] = num(v)
    if weeks:
        row["scope"], row["product"] = weeks[-1].get("scope") or DEFAULT_SCOPE, weeks[-1].get("product") or DEFAULT_PRODUCT
    weeks = [x for x in weeks if x["label"] != row["label"]]
    weeks.append(row)
    weeks.sort(key=lambda x: x["start"])
    # A week nobody reported becomes an explicit "not reported" row, so the table stays one row per week
    filled = []
    for x in weeks:
        if filled and (x["start"] - filled[-1]["start"]).days < 7:
            warn(f"weekly history overlaps between {filled[-1]['label']} and {x['label']}")
        while filled and (x["start"] - filled[-1]["start"]).days > 7:
            s_ = filled[-1]["start"] + timedelta(days=7)
            filled.append(dict(label=week_label(s_), start=s_, end=s_ + timedelta(days=6), missing=True,
                               **{k: None for k in ("scope", "product", "sales", "orders", "ppc_orders", "sessions",
                                                    "page_views", "usp", "spend", "ppc_sales", "clicks")}))
            print(f"note: {filled[-1]['label']} was never reported; shown as a NOT REPORTED row", file=sys.stderr)
        filled.append(x)
    return filled


def pl_metrics(lines, returns_net):
    t = {k: sum(z(l.get(k)) for l in lines) for k in
         ("units", "sales", "cogs", "fees", "refunds", "refund_cost", "ad_spend", "ppc_units", "ad_sales")}
    t["contrib"] = t["sales"] - t["cogs"] - t["fees"]
    t["be_pre"] = div(t["contrib"], t["sales"])
    t["returns_net"] = returns_net
    t["after_returns"] = t["contrib"] + z(returns_net)
    t["be_full"] = div(t["after_returns"], t["sales"])
    t["net_profit"] = t["after_returns"] - t["ad_spend"]
    t["net_margin"] = div(t["net_profit"], t["sales"])
    t["acos"] = div(t["ad_spend"], t["ad_sales"])
    return t


def pick_exclude_line(lines, be_full, override=None):
    """The line whose ad spend most exceeds what the fully-loaded break-even allows."""
    if override:
        return override
    total = sum(l["ad_spend"] for l in lines)
    cands = [l for l in lines if l["ad_spend"] > 0 and l["ad_spend"] >= 0.05 * total]  # ignore token spend
    if not cands or be_full is None:
        return None
    worst = max(cands, key=lambda l: l["ad_spend"] - be_full * l["ad_sales"])
    if worst["ad_spend"] - be_full * worst["ad_sales"] > 0:
        return worst["name"]
    # every line clears the break-even: exclude the one with the highest ACOS instead
    return max(cands, key=lambda l: l["ad_spend"] / l["ad_sales"] if l["ad_sales"] else float("inf"))["name"]


def auto_verdict(l, be_full, be_pre):
    spend, sales = l["ad_spend"], l["ad_sales"]
    if spend == 0:
        return ("No ad spend", "grey")
    if sales == 0:
        return (f"No ad sales — {money(spend)} spent", "red" if spend >= 20 else "grey")
    acos = spend / sales
    if be_full is not None and acos <= be_full:
        return (f"PROFITABLE — {acos:.1%}", "green")
    if be_pre is not None and acos <= be_pre:
        return (f"Marginal — {acos:.1%}", "amber")
    if acos >= 1:
        return (f"CRITICAL — {acos:.0%} ACOS", "red")
    return (f"LOSS-MAKING — {acos:.1%}", "red")


# --------------------------------------------------------------------------- styling
def side():
    return Side(style="thin", color=BORDER_C)


BOX = Border(left=side(), right=side(), top=side(), bottom=side())


def put(ws, row, col, value=None, *, size=10, bold=False, italic=False, color=BLACK, fill=None,
        fmt=None, h=None, v=None, wrap=False, border=True):
    c = ws.cell(row=row, column=col)
    if value is not None:
        c.value = value
    c.font = Font(name="Arial", size=size, bold=bold, italic=italic, color=color)
    if fill:
        c.fill = PatternFill("solid", fgColor=fill)
    if fmt:
        c.number_format = fmt
    c.alignment = Alignment(horizontal=h, vertical=v, wrap_text=wrap)
    if border:
        c.border = BOX
    return c


def banner(ws, row, first_col, last_col, text, *, size=11, color=WHITE, fill=NAVY, bold=True,
           italic=False, h=None, v=None, wrap=False, height=None):
    put(ws, row, first_col, text, size=size, bold=bold, italic=italic, color=color, fill=fill,
        h=h, v=v, wrap=wrap, border=False)
    ws.merge_cells(start_row=row, start_column=first_col, end_row=row, end_column=last_col)
    if height:
        ws.row_dimensions[row].height = height


def text_height(text, width_chars, font_pt=10, min_h=15.0):
    """Merged cells don't auto-fit, so size the row from the text length."""
    cpl = max(20, int(width_chars * (1.2 if font_pt <= 9 else 1.05)))
    lines = sum(max(1, math.ceil(len(p) / cpl)) for p in str(text).split("\n"))
    return max(min_h, round(lines * (12.0 if font_pt <= 9 else 13.0) + 5, 2))


def set_widths(ws, widths):
    for col, wdt in widths.items():
        ws.column_dimensions[col].width = wdt
    # Print/PDF: landscape, one page wide (the Director often reads it as a PDF)
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def headers(ws, row, first_col, labels, height):
    for i, lab in enumerate(labels):
        put(ws, row, first_col + i, lab, bold=True, color=WHITE, fill=NAVY, h="center", v="center", wrap=True)
    ws.row_dimensions[row].height = height


def numbered(items):
    return [f"{i}. {strip_number(t)}" for i, t in enumerate(items, 1)]


def bulleted(items):
    return [f"• {strip_bullet(t)}" for t in items]


# --------------------------------------------------------------------------- build
WEEKLY_HEADERS = ["Week", "ASIN", "Product", "Total Sales", "Total Orders", "PPC Orders", "Organic Orders",
                  "Sessions", "Page Views", "Unit Session %", "PPC Spend", "PPC Sales", "Clicks",
                  "ACOS", "ROAS", "TACOS"]
PL_HEADERS = ["Product Line", "Units Sold", "Sales", "COGS", "Amazon Fees", "Contribution (before ads)",
              "Contribution Margin %", "Refunds (#)", "Refund Cost", "Ad Spend", "PPC Units", "Ad Sales",
              "ACOS", "Paid Verdict"]
CAMP_HEADERS = ["Week", "Campaign", "Type", "Status", "Daily Budget", "Budget Utilisation", "Spend",
                "Clicks", "CPC", "Orders", "Sales", "ROAS", "ACOS"]
DRAFT = "[DRAFT — narrative not yet written]"


def build_weekly(ws, w, weeks):
    ws.title = SHEET_WEEKLY
    ws.sheet_view.showGridLines = False
    widths = dict(A=2, B=16, C=17, D=40, E=12, F=11, G=13, H=13, I=10, J=11, K=12, L=11, M=13, N=9, O=13, P=13, Q=13)
    set_widths(ws, widths)
    span = sum(v for k, v in widths.items() if k != "A")
    s, e = w["_start"], w["_end"]
    banner(ws, 2, 2, 17, f"STREGA — Weekly PPC Report | {title_range(s, e)}", size=14, h="center", v="center", height=25.5)
    banner(ws, 3, 2, 17, w.get("subtitle") or w.get("_prev_subtitle") or DEFAULT_SUBTITLE, size=9, italic=True,
           bold=False, color=NAVY, fill=None, h="center", height=15)
    headers(ws, 5, 2, WEEKLY_HEADERS, 31.5)

    r0 = 6
    cur_row = None
    for i, wk in enumerate(weeks):
        r = r0 + i
        is_cur = i == len(weeks) - 1
        fill = GREEN_F if is_cur else GREY_F if i % 2 else None  # zebra bands, current week green
        color = GREEN_T if is_cur else BLACK
        kw = dict(fill=fill, color=color, bold=is_cur)
        if wk.get("missing"):
            for col in range(2, 18):
                put(ws, r, col, wk["label"] if col == 2 else MISSING_WEEK_TEXT if col == 3
                    else "No report or exports for this week" if col == 4 else None,
                    italic=True, color=RED_T, fill=RED_F, h=None if col <= 4 else "center")
            ws.row_dimensions[r].height = 15
            continue
        put(ws, r, 2, wk["label"], **{**kw, "bold": True})
        put(ws, r, 3, wk.get("scope") or DEFAULT_SCOPE, **kw)
        put(ws, r, 4, wk.get("product") or DEFAULT_PRODUCT, **kw)
        vals = [(5, wk["sales"], MONEY), (6, wk["orders"], INT), (7, wk["ppc_orders"], INT),
                (8, f"=F{r}-G{r}", INT), (9, wk["sessions"], INT), (10, wk["page_views"], INT),
                (11, wk["usp"], PCT2), (12, wk["spend"], MONEY), (13, wk["ppc_sales"], MONEY),
                (14, wk["clicks"], INT), (15, f'=IF(M{r}=0,"-",L{r}/M{r})', PCT1),
                (16, f'=IF(L{r}=0,"-",M{r}/L{r})', ROAS_FMT), (17, f'=IF(E{r}=0,"-",L{r}/E{r})', PCT1)]
        for col, val, fmt in vals:
            put(ws, r, col, val, fmt=fmt, h="center", **kw)
        ws.row_dimensions[r].height = 15
        if is_cur:
            cur_row = r
    last = r0 + len(weeks) - 1

    def total_row(r, first, label, fill, color):
        put(ws, r, 2, label, bold=True, fill=fill, color=color)
        for col in (3, 4, 9, 10, 11):
            put(ws, r, col, None, bold=True, fill=fill, color=color, h="center")
        for col, L, fmt in ((5, "E", MONEY), (6, "F", INT), (7, "G", INT), (8, "H", INT),
                            (12, "L", MONEY), (13, "M", MONEY), (14, "N", INT)):
            put(ws, r, col, f"=SUM({L}{first}:{L}{last})", fmt=fmt, bold=True, fill=fill, color=color, h="center")
        put(ws, r, 15, f"=L{r}/M{r}", fmt=PCT1, bold=True, fill=fill, color=color, h="center")
        put(ws, r, 16, f"=M{r}/L{r}", fmt=ROAS_FMT, bold=True, fill=fill, color=color, h="center")
        put(ws, r, 17, f"=L{r}/E{r}", fmt=PCT1, bold=True, fill=fill, color=color, h="center")
        ws.row_dimensions[r].height = 15

    n4 = min(4, len(weeks))
    f4 = weeks[-n4]
    gap4 = [x["label"] for x in weeks[-n4:] if x.get("missing")]
    gapall = sum(1 for x in weeks if x.get("missing"))
    total_row(last + 1, last - n4 + 1,
              f"TOTAL — Last {n4} Weeks ({dm(f4['start'])} – {dm(e)}"
              + (f"; {', '.join(gap4)} not reported)" if gap4 else ")"), CREAM, NAVY)
    total_row(last + 2, r0,
              f"TOTAL — Full Period ({dm(weeks[0]['start'])} – {dm(e)}, {len(weeks)} wks"
              + (f", {gapall} not reported)" if gapall else ")"), NAVY, WHITE)

    r = last + 4
    note = w.get("data_note") or DRAFT
    if not note.upper().startswith("DATA NOTE"):
        note = "DATA NOTE. " + note
    banner(ws, r, 2, 17, note, size=9, italic=True, bold=False, color=NOTE_T, fill=CREAM, v="center", wrap=True,
           height=max(30, text_height(note, span, 9)))
    r += 2
    for head, key in (("Summary:", "summary"), ("Recommendations:", "recommendations")):
        banner(ws, r, 2, 17, head, height=15)
        r += 1
        items = w.get(key) or [DRAFT]
        for t in numbered(items):
            banner(ws, r, 2, 17, t, size=10, bold=False, color=None, fill=None, v="top", wrap=True,
                   height=max(30, text_height(t, span, 10)))
            r += 1
        r += 1
    return cur_row


def build_pl(ws, w, lines, t, cur_row):
    ws.title = SHEET_PL
    ws.sheet_view.showGridLines = False
    widths = dict(A=2, B=48, C=14, D=12, E=11, F=12, G=17, H=13, I=13, J=12, K=13, L=11, M=12, N=10, O=30, P=10)
    set_widths(ws, widths)
    span = sum(v for k, v in widths.items() if k != "A")
    s, e = w["_start"], w["_end"]
    sr = short_range(s, e)
    banner(ws, 2, 2, 16, f"Profitability, Returns & Paid Efficiency by Product Line — {dm(s)} – {dm(e)} {e.year}",
           size=13, h="center", v="center", height=24)
    banner(ws, 3, 2, 16, w.get("pl_sources") or (
        f"Sources: Sellerboard Order Items (sales, COGS, fees, refunds) + "
        f"{w.get('campaign_source') or 'Sellerboard Campaigns export'} "
        f"(spend, {'purchases' if 'console' in (w.get('campaign_source') or '') else 'units'}, ad sales), both {sr}."), size=9, italic=True, bold=False, color=NAVY, fill=None,
        h="center", height=15)
    headers(ws, 5, 2, PL_HEADERS, 36)

    row_of = {}
    for i, l in enumerate(lines):
        r = 6 + i
        row_of[l["name"]] = r
        band = GREY_F if i % 2 else None
        put(ws, r, 2, l["name"], bold=True, fill=band)
        cells = [(3, l["units"], None), (4, l["sales"], MONEY), (5, l["cogs"], MONEY), (6, l["fees"], MONEY),
                 (7, f"=D{r}-E{r}-F{r}", MONEY), (8, f'=IF(D{r}=0,"-",G{r}/D{r})', PCT1),
                 (9, l["refunds"], None), (10, l["refund_cost"], MONEY), (11, l["ad_spend"], MONEY),
                 (12, l["ppc_units"], None), (13, l["ad_sales"], MONEY),
                 (14, f'=IF(M{r}=0,"no sales",K{r}/M{r})', PCT1)]
        for col, val, fmt in cells:
            put(ws, r, col, val, fmt=fmt, fill=band, h="center")
        text, tone = l.get("verdict"), l.get("verdict_tone")
        if not text:
            text, tone = auto_verdict(l, t["be_full"], t["be_pre"])
        tc, tf = TONES.get(tone or "grey", TONES["grey"])
        put(ws, r, 15, text, size=9, bold=True, color=tc, fill=tf, h="center", v="center")
        ws.row_dimensions[r].height = 15
    T = 6 + len(lines)
    put(ws, T, 2, "TOTAL", bold=True, color=WHITE, fill=NAVY)
    for col, L, fmt in ((3, "C", None), (4, "D", MONEY), (5, "E", MONEY), (6, "F", MONEY), (9, "I", None),
                        (10, "J", MONEY), (11, "K", MONEY), (12, "L", None), (13, "M", MONEY)):
        put(ws, T, col, f"=SUM({L}6:{L}{T - 1})", fmt=fmt, bold=True, color=WHITE, fill=NAVY, h="center")
    put(ws, T, 7, f"=D{T}-E{T}-F{T}", fmt=MONEY, bold=True, color=WHITE, fill=NAVY, h="center")
    put(ws, T, 8, f"=G{T}/D{T}", fmt=PCT1, bold=True, color=WHITE, fill=NAVY, h="center")
    put(ws, T, 14, f"=K{T}/M{T}", fmt=PCT1, bold=True, color=WHITE, fill=NAVY, h="center")
    put(ws, T, 15, None, bold=True, color=WHITE, fill=NAVY)
    ws.row_dimensions[T].height = 15

    r = T + 1
    if w.get("pl_note"):
        banner(ws, r, 2, 16, w["pl_note"], size=9, italic=True, bold=False, color=GREY_T, fill=None, wrap=True,
               height=text_height(w["pl_note"], span, 9))
    r += 2
    banner(ws, r, 2, 16, "Account P&L and Break-Even — where the money actually went", fill=RED_T, height=15)
    p = r + 1
    excl = pick_exclude_line(lines, t["be_full"], w.get("exclude_line"))
    xr = row_of.get(excl)
    rows = [
        (f"Sales ({sr})", f"=D{T}", MONEY, None),
        ("Less: COGS", f"=-E{T}", MONEY, None),
        ("Less: Amazon fees", f"=-F{T}", MONEY, None),
        ("Contribution BEFORE advertising", f"=C{p}+C{p + 1}+C{p + 2}", MONEY, GREEN_F),
        ("Contribution margin  →  break-even ACOS before returns", f"=C{p + 3}/C{p}", PCT1, GREEN_F),
        ("Less: net impact of returns processed this week", round(z(t["returns_net"]), 2), MONEY, None),
        ("Contribution AFTER returns", f"=C{p + 3}+C{p + 5}", MONEY, RED_F),
        ("FULLY-LOADED margin  →  true break-even ACOS", f"=C{p + 6}/C{p}", PCT1, RED_F),
        ("Less: PPC spend", f"=-K{T}", MONEY, None),
        ("NET PROFIT for the week", f"=C{p + 6}+C{p + 8}", MONEY, CREAM),
        ("Net margin on sales", f"=C{p + 9}/C{p}", PCT1, CREAM),
        ("This week’s actual account ACOS", f"='{SHEET_WEEKLY}'!O{cur_row}", PCT1, AMBER_F),
        ("Gap to fully-loaded break-even", f"=C{p + 11}-C{p + 7}", PCT1, AMBER_F),
    ]
    if xr:
        rows.append((f"Account ACOS EXCLUDING {excl.replace(chr(39), '’')}",
                     f'=IF((M{T}-M{xr})=0,"-",(K{T}-K{xr})/(M{T}-M{xr}))', PCT1, GREEN_F))
    for i, (lab, val, fmt, fill) in enumerate(rows):
        rr = p + i
        put(ws, rr, 2, lab, bold=bool(fill), fill=fill)
        put(ws, rr, 3, val, fmt=fmt, bold=bool(fill), fill=fill, h="center")
        ws.row_dimensions[rr].height = 15
    r = p + len(rows) + 1
    banner(ws, r, 2, 16, "What this means", fill=GREEN_T, height=15)
    r += 1
    for t_ in bulleted(w.get("what_this_means") or [DRAFT]):
        banner(ws, r, 2, 16, t_, size=10, bold=False, color=None, fill=None, v="top", wrap=True,
               height=max(30, text_height(t_, span, 10)))
        r += 1


def campaign_blocks(w, prev):
    """Newest week on top; every older block (and missing-week placeholder) keeps its order."""
    blocks = OrderedDict()
    blocks[w["_label"]] = sorted(w["campaigns"], key=lambda c: -c["spend"])
    prev_blocks = prev["campaign_blocks"] if prev else {}
    top = next((l for l in prev_blocks if l != w["_label"]), None)
    if top:
        top_start = parse_week_label(top, w["_end"])[0]
        s_ = w["_start"] - timedelta(days=7)
        while s_ > top_start:
            blocks[week_label(s_)] = None  # never reported
            s_ -= timedelta(days=7)
    for label, rows in prev_blocks.items():
        if label != w["_label"]:
            blocks[label] = rows
    for label, rows in (w.get("backfill_campaigns") or {}).items():
        if label not in blocks:
            warn(f"backfill week {label!r} is not in Campaign Detail; appended at the bottom")
        for c in rows:
            for k in ("spend", "clicks", "orders", "sales"):
                c[k] = z(num(c.get(k)))
        blocks[label] = sorted(rows, key=lambda c: -c["spend"])
    return blocks


def campaign_subtitle(w, blocks, weeks):
    if w.get("campaign_subtitle"):
        return w["campaign_subtitle"]
    anchor = w["_end"]
    missing = sorted(parse_week_label(l, anchor)[0] for l, rows in blocks.items() if rows is None)
    ranges, cur = [], []
    for d in missing:
        if cur and (d - cur[-1]).days == 7:
            cur.append(d)
        else:
            if cur:
                ranges.append(cur)
            cur = [d]
    if cur:
        ranges.append(cur)
    gap = "; ".join(f"{dm(g[0])} – {dm(g[-1] + timedelta(days=6))} ({count_words(len(g))} week{'s' if len(g) > 1 else ''})"
                    for g in ranges)
    head = f"Latest week {short_range(w['_start'], w['_end'])} highlighted."
    gap_txt = f" GAP REMAINS: {gap} still missing." if ranges else " All weeks populated."
    return head + gap_txt + " Red = zero sales. Green = 4x ROAS or better. Amber utilisation = budget-capped."


def build_campaigns(ws, w, blocks, weeks):
    ws.title = SHEET_CAMP
    ws.sheet_view.showGridLines = False
    set_widths(ws, dict(A=2, B=15, C=60, D=7, E=13, F=12, G=13, H=11, I=13, J=13, K=13, L=13, M=13, N=13))
    banner(ws, 2, 2, 14, "Campaign-Level Detail", size=13, h="center", v="center", height=24)
    banner(ws, 3, 2, 14, campaign_subtitle(w, blocks, weeks), size=9, bold=True, color=NAVY, fill=CREAM,
           h="center", v="center", height=21.75)
    headers(ws, 5, 2, CAMP_HEADERS, 30)
    ws.freeze_panes = "B6"
    r = 6
    for bi, (label, rows) in enumerate(blocks.items()):
        if rows is None:
            for col in range(2, 15):
                put(ws, r, col, label if col == 2 else PLACEHOLDER_TEXT if col == 3 else None,
                    size=9, italic=True, color=RED_T, fill=RED_F, h=None if col <= 5 else "center")
            ws.row_dimensions[r].height = 15
            r += 1
            continue
        latest = bi == 0
        for c in rows:
            spend, sales = c["spend"], c["sales"]
            roas = div(sales, spend)
            fill = None
            if latest and sales == 0:
                fill = RED_F
            elif latest and roas is not None and roas >= WINNER_ROAS:
                fill = GREEN_F
            kw = dict(size=9, fill=fill)
            put(ws, r, 2, label, **kw)
            put(ws, r, 3, c["name"], **kw)
            put(ws, r, 4, c.get("type"), **kw)
            put(ws, r, 5, c.get("status"), **kw)
            budget, util = num(c.get("daily_budget")), num(c.get("utilisation"))
            put(ws, r, 6, budget, fmt=MONEY0 if budget is not None else None, h="center", **kw)
            capped = latest and util is not None and util >= 1.0
            put(ws, r, 7, util, size=9, fmt=PCT0 if util is not None else None, h="center",
                bold=capped, color=AMBER_T if capped else BLACK, fill=AMBER_F if capped else fill)
            put(ws, r, 8, spend, fmt=MONEY, h="center", **kw)
            put(ws, r, 9, c["clicks"], fmt=INT, h="center", **kw)
            put(ws, r, 10, f'=IF(I{r}=0,"-",H{r}/I{r})', fmt=MONEY, h="center", **kw)
            put(ws, r, 11, c["orders"], h="center", **kw)
            put(ws, r, 12, sales, fmt=MONEY, h="center", **kw)
            put(ws, r, 13, f'=IF(H{r}=0,"-",L{r}/H{r})', fmt=ROAS_FMT, h="center", **kw)
            put(ws, r, 14, f'=IF(L{r}=0,"no sales",H{r}/L{r})', fmt=PCT1, h="center", **kw)
            ws.row_dimensions[r].height = 15
            r += 1


def cmd_build(args):
    prev = read_report(args.previous) if args.previous else None
    w = load_week(args.week)
    if prev:
        w["_prev_subtitle"] = prev.get("subtitle")
    check_stale(w, prev)
    lines = line_rollup(w)
    a = account(w, lines)
    t = pl_metrics(lines, a["returns_net"])
    for k in ("data_note", "summary", "recommendations", "what_this_means"):
        if not w.get(k):
            warn(f"week.json has no {k!r}; a draft placeholder was written")
    weeks = merge_history(prev, weekly_row_from(w, a), w.get("history_updates"))
    blocks = campaign_blocks(w, prev)

    wb = Workbook()
    ws1 = wb.active
    cur_row = build_weekly(ws1, w, weeks)
    build_pl(wb.create_sheet(), w, lines, t, cur_row)
    build_campaigns(wb.create_sheet(), w, blocks, weeks)
    wb.active = 0
    wb.save(args.out)
    print(f"Saved {args.out}  ({len(weeks)} weeks of history, {len(w['campaigns'])} campaigns this week, "
          f"{len(WARNINGS)} warning(s))")
    print("Next: recalculate with LibreOffice before reading or sharing (openpyxl stores no formula results).")


# --------------------------------------------------------------------------- facts
def wk_metrics(x):
    m = dict(x)
    if x.get("missing"):  # never reported: no metrics, never a record, never in a streak
        m.update({k: None for k in ("organic", "organic_share", "acos", "roas", "tacos", "cpc", "cto", "aov")})
        m["gate"] = False
        return m
    m["organic"] = z(x["orders"]) - z(x["ppc_orders"])
    m["organic_share"] = div(m["organic"], x["orders"])
    m["acos"] = div(x["spend"], x["ppc_sales"])
    m["roas"] = div(x["ppc_sales"], x["spend"])
    m["tacos"] = div(x["spend"], x["sales"])
    m["cpc"] = div(x["spend"], x["clicks"])
    m["cto"] = div(x["ppc_orders"], x["clicks"])
    m["aov"] = div(x["sales"], x["orders"])
    m["gate"] = bool(x.get("usp") is not None and m["cto"] is not None
                     and x["usp"] > GATE_THRESHOLD and m["cto"] > GATE_THRESHOLD)
    return m


def streak(ms, pred):
    n = 0
    for m in reversed(ms):
        if not pred(m):
            break
        n += 1
    return n


def rank_note(ms, key, higher_better=True, fmt=lambda v: f"{v:,.2f}"):
    vals = [(m[key], m["label"]) for m in ms if m.get(key) is not None]
    if not vals:
        return "n/a"
    cur = ms[-1].get(key)
    if cur is None:
        return "n/a"
    rank = 1 + sum(1 for v, _ in vals if (v > cur if higher_better else v < cur))
    prior = vals[:-1]
    best_prior = (max if higher_better else min)(prior, key=lambda v: v[0]) if prior else None
    tag = "RECORD" if rank == 1 else f"rank {rank} of {len(vals)}"
    return f"{tag}; prior best {fmt(best_prior[0])} ({best_prior[1]})" if best_prior else tag


def table(head, rows):
    cell = lambda c: str(c).replace("|", "\\|")  # campaign names contain pipes
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"]
    out += ["| " + " | ".join(cell(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def cmd_facts(args):
    prev = read_report(args.previous) if args.previous else None
    w = load_week(args.week)
    check_stale(w, prev)
    check_stale_export(w, prev)
    lines = line_rollup(w)
    a = account(w, lines)
    t = pl_metrics(lines, a["returns_net"])
    weeks = merge_history(prev, weekly_row_from(w, a), w.get("history_updates"))
    ms = [wk_metrics(x) for x in weeks]
    cur = ms[-1]
    pw = next((m for m in reversed(ms[:-1]) if not m.get("missing")), None)
    unreported = [m["label"] for m in ms if m.get("missing")]
    gap_before = bool(len(ms) > 1 and ms[-2].get("missing"))
    out = []
    P = out.append
    sr = short_range(w["_start"], w["_end"])
    P(f"# Facts sheet — week {w['_label']} {w['_end'].year}  ({sr})")
    P("Every number in the narrative must come from this sheet (or be computed the same way). "
      "Round only the final figure: a gap is computed from unrounded values, then rounded.\n")

    P("## 0. Validation")
    if unreported:
        P(f"- NOTE (not a defect): never reported, shown as NOT REPORTED rows: {', '.join(unreported)}.")
    if gap_before and pw:
        P(f"- NOTE: the week before this one was not reported, so every 'prior week' comparison below is against "
          f"{pw['label']}, not the immediately preceding week. Say so in the narrative.")
    if WARNINGS:
        for m in WARNINGS:
            P(f"- WARNING: {m}")
    else:
        P("- No warnings.")
    P(f"- Product-line units {t['units']:,.0f} vs total orders {a['orders']:,.0f}; "
      f"product-line sales {money(t['sales'])} vs total sales {money(a['sales'])}")
    P(f"- Campaign rows: {len(w['campaigns'])}; spend {money(a['spend'])}, clicks {a['clicks']:,.0f}, "
      f"PPC units {a['ppc_orders']:,.0f}, PPC sales {money(a['ppc_sales'])}")
    unm = [c["name"] for c in w["campaigns"] if not c.get("product_line")]
    if unm:
        P(f"- Unmapped campaigns: {unm}")
    P("")

    P("## 1. Headline (Weekly tab)")
    rows = []
    for lab, k, f in (("Total sales", "sales", money), ("Orders (units)", "orders", lambda v: f"{v:,.0f}"),
                      ("AOV", "aov", money), ("PPC orders", "ppc_orders", lambda v: f"{v:,.0f}"),
                      ("Organic orders", "organic", lambda v: f"{v:,.0f}"),
                      ("Organic share", "organic_share", lambda v: pct(v)),
                      ("PPC spend", "spend", money), ("PPC sales", "ppc_sales", money),
                      ("Clicks", "clicks", lambda v: f"{v:,.0f}"), ("CPC", "cpc", money),
                      ("Click-to-order (PPC orders ÷ clicks)", "cto", lambda v: pct(v, 2)),
                      ("Unit Session % (Business Reports)", "usp", lambda v: pct(v, 2)),
                      ("Sessions", "sessions", lambda v: f"{v:,.0f}"),
                      ("ACOS", "acos", lambda v: pct(v)), ("ROAS", "roas", xfmt), ("TACOS", "tacos", lambda v: pct(v, 2))):
        c, p = cur.get(k), (pw.get(k) if pw else None)
        if k in ("organic_share", "acos", "tacos", "cto", "usp"):
            delta = pts(c, p, 2 if k in ("cto", "usp", "tacos") else 1)
        else:
            delta = chg(c, p)
        rows.append((lab, f(c) if c is not None else "n/a", f(p) if p is not None else "n/a", delta))
    P(table(["Metric", sr, pw["label"] if pw else "prior", "Change" if gap_before else "WoW"], rows))
    P("")
    P(f"- Consecutive weeks of sales growth (ending this week): {grow_streak(ms)}")
    n0 = lambda v: f"{v:,.0f}"
    P(f"- Total sales: {rank_note(ms, 'sales', fmt=money)}")
    P(f"- Orders: {rank_note(ms, 'orders', fmt=n0)}")
    P(f"- Organic orders: {rank_note(ms, 'organic', fmt=n0)}; organic share: {rank_note(ms, 'organic_share', fmt=pct)}")
    P(f"- TACOS (lower is better): {rank_note(ms, 'tacos', higher_better=False, fmt=lambda v: pct(v, 2))}")
    P(f"- ACOS (lower is better): {rank_note(ms, 'acos', higher_better=False, fmt=pct)}")
    P(f"- ROAS: {rank_note(ms, 'roas', fmt=xfmt)}")
    others = [m for m in ms[:-1] if m.get("sales")]
    if others:
        trough = min(others, key=lambda m: m["sales"])
        peak = max(others, key=lambda m: m["sales"])
        P(f"- Lowest-sales week before this one: {trough['label']} at {money(trough['sales'])} "
          f"→ this week is {cur['sales'] / trough['sales']:.2f}x it")
        P(f"- Highest-sales week before this one: {peak['label']} at {money(peak['sales'])} "
          f"→ this week is {chg(cur['sales'], peak['sales'])} vs it")
    if len(ms) >= 8:
        l4 = sum(z(m["sales"]) for m in ms[-4:])
        p4 = sum(z(m["sales"]) for m in ms[-8:-4])
        P(f"- Last 4 weeks sales {money(l4)} vs prior 4 weeks {money(p4)} ({chg(l4, p4)})")
    P("")

    P("## 2. Re-scale gate (Unit Session % > 1.5% AND click-to-order > 1.5%, two consecutive weeks)")
    gs = streak(ms, lambda m: m["gate"])
    P(f"- This week: USP {pct(cur.get('usp'), 2)} ({'clears' if (cur.get('usp') or 0) > GATE_THRESHOLD else 'misses'}), "
      f"click-to-order {pct(cur['cto'], 2)} ({'clears' if (cur['cto'] or 0) > GATE_THRESHOLD else 'misses'})")
    P(f"- Gate counter: {gs} of {GATE_WEEKS}" + ("  → GATE OPEN: re-scale authorised" if gs >= GATE_WEEKS else ""))
    if gap_before:
        P("- The week before was not reported, so the consecutive count cannot run through it. State the gate "
          "as: this week cleared/failed, the unreported week is unknown.")
    P(table(["Week", "USP", "Click-to-order", "Both clear?"],
            [(m["label"], pct(m.get("usp"), 2), pct(m["cto"], 2),
              "not reported" if m.get("missing") else "yes" if m["gate"] else "no") for m in ms[-6:]]))
    P("- Caveat: Unit Session % for weeks before 14 Sep 2026 used a different basis and reads ~0.1–0.2 pts high.")
    P("")

    P("## 3. Profitability & returns (Profitability tab)")
    excl = pick_exclude_line(lines, t["be_full"], w.get("exclude_line"))
    prow = []
    for l in lines:
        cm = div(l["sales"] - l["cogs"] - l["fees"], l["sales"])
        v = l.get("verdict") or auto_verdict(l, t["be_full"], t["be_pre"])[0]
        prow.append((l["name"], f"{l['units']:,.0f}", money(l["sales"]), pct(cm), f"{l['refunds']:,.0f}",
                     money(l["refund_cost"]), money(l["ad_spend"]), pct(div(l["ad_spend"], t["ad_spend"])),
                     f"{l['ppc_units']:,.0f}", money(l["ad_sales"]), pct(div(l["ad_spend"], l["ad_sales"])),
                     xfmt(div(l["ad_sales"], l["ad_spend"])), v))
    P(table(["Line", "Units", "Sales", "CM%", "Refunds", "Refund $", "Ad spend", "% of spend", "PPC units",
             "Ad sales", "ACOS", "ROAS", "Verdict"], prow))
    P("")
    acos = div(a["spend"], a["ppc_sales"])
    P(f"- Contribution before ads {money(t['contrib'])} ({pct(t['be_pre'])}) → break-even ACOS before returns {pct(t['be_pre'])}")
    P(f"- Returns net impact {money(t['returns_net'])}; gross refund cost (sum of lines) {money(t['refund_cost'])}; "
      f"refunds {t['refunds']:,.0f} vs {a['orders']:,.0f} units sold = {pct(div(t['refunds'], a['orders']))} refund rate")
    P(f"- Contribution after returns {money(t['after_returns'])} → FULLY-LOADED break-even ACOS {pct(t['be_full'])}")
    P(f"- Net profit {money(t['net_profit'])}; net margin {pct(t['net_margin'])}")
    P(f"- Account ACOS {pct(acos)}; gap to fully-loaded break-even {pts(acos, t['be_full'])} "
      f"({'underwater' if acos and t['be_full'] is not None and acos > t['be_full'] else 'inside break-even'})")
    if excl:
        xl = next(l for l in lines if l["name"] == excl)
        xa = div(a["spend"] - xl["ad_spend"], a["ppc_sales"] - xl["ad_sales"])
        P(f"- Account ACOS excluding {excl}: {pct(xa)} (this is exactly what the P&L row computes)")
    P(f"- Returns vs advertising: {money(-z(t['returns_net']))} net returns vs {money(a['spend'])} ad spend")
    pp = prior_pl(prev, pw)
    if pp:
        P(f"- Prior week ({pw['label']}) from last report: net profit {money(pp['net_profit'])} "
          f"({pct(pp['net_margin'])}); refunds {pp['refunds']:,.0f}, returns net {money(pp['returns_net'])}; "
          f"fully-loaded BE {pct(pp['be_full'])}; contribution margin before returns {pct(pp['be_pre'])}")
        P(f"- Net profit WoW: {chg(t['net_profit'], pp['net_profit'])}; refund rate prior "
          f"{pct(div(pp['refunds'], pw['orders']))}")
        P(f"- Prior week account ACOS {pct(pw['acos'])}; its gap to its own fully-loaded break-even "
          f"{pts(pw['acos'], pp['be_full'])}")
    else:
        P("- Prior-week P&L not available from the previous report (its Profitability tab is not the prior week).")
    P("")

    P("## 4. Campaigns (Campaign Detail tab)")
    camps = sorted(w["campaigns"], key=lambda c: -c["spend"])
    tot_spend = sum(c["spend"] for c in camps)

    def agg(cs):
        s_, v_ = sum(c["spend"] for c in cs), sum(c["sales"] for c in cs)
        return s_, v_, div(v_, s_)
    winners = [c for c in camps if c["spend"] > 0 and c["sales"] / c["spend"] >= WINNER_ROAS]
    capped = [c for c in camps if num(c.get("utilisation")) is not None and num(c["utilisation"]) >= 1.0
              and c not in winners]
    zero = [c for c in camps if c["sales"] == 0 and c["spend"] > 0]
    s_, v_, r_ = agg(capped)
    P(f"- Budget-capped (utilisation ≥ 100%, excluding winners): {len(capped)} campaigns, spend {money(s_)}, sales {money(v_)}, ROAS {xfmt(r_)}")
    s_, v_, r_ = agg(winners)
    utils = [num(c.get("utilisation")) for c in winners if num(c.get("utilisation")) is not None]
    P(f"- Winners (ROAS ≥ 4x): {len(winners)} campaigns, spend {money(s_)}, sales {money(v_)}, ROAS {xfmt(r_)}"
      + (f", utilisation {min(utils):.0%}–{max(utils):.0%}" if utils else ""))
    zs = sum(c["spend"] for c in zero)
    P(f"- Zero-return: {len(zero)} campaigns, spend {money(zs)} ({pct(div(zs, tot_spend))} of spend), "
      f"clicks {sum(c['clicks'] for c in zero):,.0f}")
    P(f"- Account ACOS if zero-return spend were removed at unchanged sales: {pct(div(a['spend'] - zs, a['ppc_sales']))}")
    prior_block = None
    if prev and pw:
        prior_block = prev["campaign_blocks"].get(pw["label"])
    pmap = {c["name"]: c for c in (prior_block or [])}

    def by_type(block):
        g = OrderedDict()
        for c in block or []:
            t_ = str(c.get("type") or "SP").upper()
            t_ = "SD" if t_.startswith("SD") else "SB" if t_.startswith("SB") else "SP"
            x = g.setdefault(t_, dict(spend=0.0, sales=0.0, orders=0, clicks=0))
            x["spend"] += c["spend"]; x["sales"] += c["sales"]; x["orders"] += c["orders"]; x["clicks"] += c["clicks"]
        return g
    bt, pbt = by_type(camps), by_type(prior_block)
    P("### By ad type (Sponsored Display views remarketing is view-attributed; judge prospecting on SP)")
    P(table(["Type", "Spend", "Orders", "Sales", "Clicks", "ACOS", "ROAS", "Click-to-order", "Prior wk ACOS", "Prior wk CTO"],
            [(k, money(x["spend"]), f"{x['orders']:,.0f}", money(x["sales"]), f"{x['clicks']:,.0f}",
              pct(div(x["spend"], x["sales"])), xfmt(div(x["sales"], x["spend"])), pct(div(x["orders"], x["clicks"]), 2),
              pct(div(pbt[k]["spend"], pbt[k]["sales"])) if k in pbt else "—",
              pct(div(pbt[k]["orders"], pbt[k]["clicks"]), 2) if k in pbt else "—") for k, x in bt.items()]))
    sp_lines = OrderedDict()
    for c in camps:
        if str(c.get("type") or "SP").upper().startswith("SP"):
            x = sp_lines.setdefault(c.get("product_line") or "?", [0.0, 0.0])
            x[0] += c["spend"]; x[1] += c["sales"]
    P("- SP-only ACOS by line: " + "; ".join(f"{k} {pct(div(v[0], v[1]))} ({money(v[0])} → {money(v[1])})"
                                              for k, v in sp_lines.items()))
    P("")
    crow = []
    for c in camps:
        u = num(c.get("utilisation"))
        pc = pmap.get(c["name"])
        flag = []
        if c["sales"] == 0:
            flag.append("ZERO")
        if u is not None and u >= 1:
            flag.append("CAPPED")
        if c["spend"] > 0 and c["sales"] / c["spend"] >= WINNER_ROAS:
            flag.append("WINNER")
        if pc:
            proas = div(pc["sales"], pc["spend"])
            if proas and proas >= WINNER_ROAS and c["sales"] == 0:
                flag.append("REVERSAL (was winner)")
            if pc["sales"] == 0 and c["sales"] == 0:
                flag.append(f"ZERO 2 WKS ({money(pc['spend'] + c['spend'])})")
        prior = f"{money(pc['spend'])} / {pc['orders']:,.0f} / {money(pc['sales'])}" if pc else "—"
        crow.append((c["name"], c.get("product_line") or "?", money(c["spend"]),
                     f"{u:.0%}" if u is not None else "", f"{c['clicks']:,.0f}", f"{c['orders']:,.0f}",
                     money(c["sales"]), xfmt(div(c["sales"], c["spend"])), prior, ", ".join(flag)))
    P(table(["Campaign", "Line", "Spend", "Util", "Clicks", "Units", "Sales", "ROAS",
             "Prior wk spend / units / sales", "Flags"], crow))
    P("")
    if prior_block:
        P(f"### Two-week view by line and colourway (this week + {pw['label']})")
        grp = OrderedDict()
        for wk_name, block in (("cur", camps), ("prev", prior_block)):
            for c in block:
                key = (c.get("product_line") or map_line(c["name"]) or "?", variant(c["name"]))
                g = grp.setdefault(key, dict(spend=0.0, orders=0, sales=0.0))
                g["spend"] += c["spend"]; g["orders"] += c["orders"]; g["sales"] += c["sales"]
        P(table(["Line", "Colourway", "2-wk spend", "2-wk PPC units", "2-wk ad sales", "2-wk ACOS"],
                [(k[0], k[1] or "—", money(g["spend"]), f"{g['orders']:,.0f}", money(g["sales"]),
                  pct(div(g["spend"], g["sales"]))) for k, g in grp.items()]))
        P("")
        P(f"### Budget ladder on two reported weeks' ACOS (this week + {pw['label']}"
          + ("; not a trailing 14 days because the week between was not reported)" if gap_before else ")"))
        lad = []
        for c in camps:
            pc = pmap.get(c["name"])
            sp = c["spend"] + (pc["spend"] if pc else 0)
            sa = c["sales"] + (pc["sales"] if pc else 0)
            ac = div(sp, sa)
            if ac is None:
                band = "PAUSE (no sales in 14 days)"
            elif t["be_full"] is not None and ac < t["be_full"]:
                band = "SCALE (under fully-loaded BE)"
            elif t["be_pre"] is not None and ac <= t["be_pre"]:
                band = "HOLD"
            else:
                band = "HALVE / PAUSE"
            lad.append((c["name"], money(sp), money(sa), pct(ac), band))
        P(f"Bands: under {pct(t['be_full'])} scale · {pct(t['be_full'])}–{pct(t['be_pre'])} hold · "
          f"above {pct(t['be_pre'])} halve or pause.")
        P(table(["Campaign", "14-day spend", "14-day sales", "14-day ACOS", "Band"], lad))
        P("")

    if prev:
        P("## 5. Last week's narrative (check what was executed, carry-forwards, targets)")
        if prev["weeks"] and prev["weeks"][-1]["label"] == w["_label"]:
            P("NOTE: the previous report is this same week, so the text below is the version being revised, "
              "not last week's.")
        P("### Last week's recommendations")
        for s_ in prev["recommendations"]:
            P(f"- {s_}")
        P("\n### Last week's summary")
        for s_ in prev["summary"]:
            P(f"- {s_}")
        if prev.get("data_note"):
            P(f"\n### Last week's data note\n{prev['data_note']}")
    text = "\n".join(out) + "\n"
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"Saved {args.out}")
    else:
        print(text)


def grow_streak(ms):
    n = 0
    for a_, b_ in zip(reversed(ms[:-1]), reversed(ms)):
        if a_.get("sales") is None or b_.get("sales") is None or b_["sales"] <= a_["sales"]:
            break
        n += 1
    return n


def prior_pl(prev, pw):
    """Last report's Profitability tab, only if it really is the prior week."""
    if not prev or not pw or not prev.get("pl_lines"):
        return None
    sales = sum(z(l["sales"]) for l in prev["pl_lines"])
    if pw.get("sales") is None or abs(sales - pw["sales"]) > 0.05:
        return None
    t = pl_metrics(prev["pl_lines"], prev.get("returns_net"))
    return t


# --------------------------------------------------------------------------- extract
def cmd_extract(args):
    rep = read_report(args.report)
    weeks = rep["weeks"]
    wk = weeks[-1] if not args.week_label else next(x for x in weeks if x["label"] == args.week_label)
    camps = rep["campaign_blocks"].get(wk["label"]) or []
    out = OrderedDict()
    out["week"] = {"start": wk["start"].isoformat(), "end": wk["end"].isoformat()}
    acc = OrderedDict(total_sales=wk["sales"], total_orders=wk["orders"], sessions=wk["sessions"],
                      page_views=wk["page_views"], unit_session_pct=wk["usp"])
    csum = dict(ppc_orders=sum(c["orders"] for c in camps), ppc_spend=sum(c["spend"] for c in camps),
                ppc_sales=sum(c["sales"] for c in camps), clicks=sum(c["clicks"] for c in camps))
    for k, src in (("ppc_orders", "ppc_orders"), ("ppc_spend", "spend"), ("ppc_sales", "ppc_sales"), ("clicks", "clicks")):
        if wk[src] is not None and abs(wk[src] - csum[k]) > 0.005:
            acc[k] = wk[src]
    is_latest = wk is weeks[-1]
    if is_latest:
        acc["returns_net_impact"] = rep["returns_net"]
    out["account"] = acc
    if is_latest:
        out["product_lines"] = []
        for l in rep["pl_lines"]:
            d = OrderedDict((k, l[k]) for k in ("name", "units", "sales", "cogs", "fees", "refunds", "refund_cost"))
            if l.get("verdict"):
                d["verdict"], d["verdict_tone"] = l["verdict"], l.get("verdict_tone")
            out["product_lines"].append(d)
        if rep.get("exclude_line"):
            out["exclude_line"] = rep["exclude_line"]
    else:
        out["product_lines"] = []
        warn("the Profitability tab only holds the latest week; product_lines left empty")
    out["campaigns"] = []
    for c in camps:
        d = OrderedDict((k, c[k]) for k in ("name", "type", "status", "daily_budget", "utilisation",
                                             "spend", "clicks", "orders", "sales"))
        d["product_line"] = map_line(c["name"])
        out["campaigns"].append(d)
    if is_latest:
        out["data_note"] = rep["data_note"]
        out["summary"] = [strip_number(s) for s in rep["summary"]]
        out["recommendations"] = [strip_number(s) for s in rep["recommendations"]]
        out["what_this_means"] = [strip_bullet(s) for s in rep["what_this_means"]]
        if rep.get("pl_note"):
            out["pl_note"] = rep["pl_note"]
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print(f"Saved {args.out} for week {wk['label']} ({len(camps)} campaigns)")


# --------------------------------------------------------------------------- ingest raw exports
# SKU prefix -> (product line, colourway). Checked in order, so longer prefixes come first.
SKU_LINES = [
    (r"^MBJBL", "Men's Bomber", "Black"), (r"^MBJB", "Men's Bomber", "Brown"),
    (r"^MB-AGray", "Men's Bomber", "Antique Grey"),
    # A2 flight bomber (shirt collar, new 24 Nov): same parent ASIN as Men's Bomber but a different jacket
    (r"^MB-A2-Cognac", "Men's A2 Bomber", "Cognac"), (r"^MB-A2-A\.?Brown", "Men's A2 Bomber", "Distressed Brown"),
    (r"^MB-A2", "Men's A2 Bomber", ""),
    (r"^WBikerJB", "Women's Moto", "Black"), (r"^WBikerBR", "Women's Moto", "Brown"),
    (r"^WBiker", "Women's Moto", ""),
    (r"^MLVBR", "Men's Puffer Vest", "Brown"), (r"^MLVB", "Men's Puffer Vest", "Black"),
    (r"^MLV", "Men's Puffer Vest", ""),
    (r"^WBJ", "Women's Bomber", "Black"),
    (r"^MCLJ", "Men's Classic Collar", "Black"),
    (r"^WOver", "Women's Oversized Cropped", "Black"),
    (r"^MBikerBL", "Men's Cafe Racer", "Black"), (r"^MBiker", "Men's Cafe Racer", ""),
    (r"^MQH-Black", "Men's Cafe Racer", "Black Hooded"), (r"^MQH", "Men's Cafe Racer", "Hooded"),  # hooded variant on the Cafe Racer parent, first sale 7–13 Dec
    (r"^WBlazer", "Women's Leather Blazer", ""),  # WBlazerJB-*: fees only so far
    (r"^MVest-Cognac", "Men's Puffer Vest", "Cognac"), (r"^MVestB-AGray", "Men's Puffer Vest", "Antique Grey"),
    (r"^MVest", "Men's Puffer Vest", ""),
    (r"^W-BikerDChoc", "Women's Cropped Moto", "Dark Chocolate"),
    (r"^W-BikerCognac", "Women's Cropped Moto", "Cognac"),
    (r"^W-BikerAGray", "Women's Cropped Moto", "Antique Grey"), (r"^W-BikerCapri", "Women's Cropped Moto", "Capri Blue"),
    (r"^W-Biker", "Women's Cropped Moto", ""),
    (r"^MZeg", "Men's Zeg", "Black"),  # stand-collar jacket; its title says "Bomber Style", so it must be caught by SKU
    (r"^Mlama", "Men's Heritage Patchwork", ""),
]
# Title fallback for SKUs not listed above. "Quilted" alone is useless: the bomber has a
# quilted lining and the vest is a quilted puffer, so it is matched last and only for men's biker.
TITLE_LINES = [
    (r"puffer|vest", "Men's Puffer Vest"),
    (r"women.*cropped.*(moto|biker)", "Women's Cropped Moto"),
    (r"women.*(oversized|cropped)", "Women's Oversized Cropped"),
    (r"women.*(motorcycle|biker|moto)", "Women's Moto"),
    (r"women.*bomber", "Women's Bomber"),
    (r"\bA2\b.*(flight|bomber)", "Men's A2 Bomber"),
    (r"\bmen.*bomber", "Men's Bomber"),
    (r"classic collar", "Men's Classic Collar"),
    (r"cafe racer", "Men's Cafe Racer"),
    (r"heritage|patchwork", "Men's Heritage Patchwork"),
    (r"stand collar", "Men's Zeg"),
    (r"\bmen.*biker", "Men's Quilted"),
]


def _read_csv(path):
    import csv
    with open(path, encoding="utf-8-sig", newline="") as f:
        text = f.read()
    delim = ";" if text[:4096].count(";") > text[:4096].count(",") else ","
    rows = list(csv.DictReader(text.splitlines(), delimiter=delim))
    # normalise headers (Sellerboard spells "Refund cost" with a Cyrillic "с")
    norm = lambda k: (k or "").replace("с", "c").strip().lower()
    return [{norm(k): (v or "").strip() for k, v in r.items()} for r in rows]


def _col(row, *names):
    for n in names:
        if n in row:
            return row[n]
    return None


def _money(v):
    if v is None:
        return 0.0
    # Sellerboard's Products export writes thousands with a space ("2 475.04")
    s = str(v).replace("$", "").replace(",", "").replace("%", "").replace("\u00a0", "").replace("\u202f", "").replace(" ", "").strip()
    try:
        return float(s) if s not in ("", "-") else 0.0
    except ValueError:
        return 0.0


def sku_line(sku, title):
    # Grade & Resell / merchant-fulfilled copies: "FBM-MBJB-L", "FBM- MBJBL-XL" (3 Dec), "FBM WBJ-L" (14–20 Dec)
    base = re.sub(r"^(amzn\.gr\.|FBM[-\s]+)", "", (sku or "").strip(), flags=re.I)
    base = re.sub(r"\s+", "-", base)  # "MB AGray-3XL" (14–20 Dec) → "MB-AGray-3XL"
    for pat, line, colour in SKU_LINES:
        if re.match(pat, base, re.I):
            return line, colour
    t = str(title or "")
    colour = (re.search(r"\b(Black|Brown)\b", t) or [None, ""])[1]
    for pat, line in TITLE_LINES:
        if re.search(pat, t, re.I):
            return line, colour
    return None, colour


def ingest_order_items(path, start, end, notes):
    rows = _read_csv(path)
    lines = OrderedDict()
    colour = OrderedDict()
    returned_in_week, refund_rows, adjust_rows, outside, gr, replacements = [], [], [], [], [], []
    daily = OrderedDict()      # order date -> [units, sales]
    prices = OrderedDict()     # line -> list of unit prices
    net = 0.0
    for r in rows:
        order = _col(r, "order number") or ""
        if not order:
            continue
        status = order.split(" / ")[1].strip() if " / " in order else ""
        try:
            od = date(*reversed([int(x) for x in (_col(r, "order date") or "").split(".")]))
        except ValueError:
            od = None
        sku, title = _col(r, "sku") or "", _col(r, "product") or ""
        line, col = sku_line(sku, title)
        if line is None:
            line = "UNMAPPED"
            notes.append(f"SKU {sku!r} matched no product line ({title[:60]}); fix SKU_LINES/TITLE_LINES")
        units, refunds = _money(_col(r, "units")), _money(_col(r, "refunds"))
        sales, rcost = _money(_col(r, "sales")), _money(_col(r, "refund cost"))
        fees = _money(_col(r, "amazon fees")) + _money(_col(r, "promo")) + _money(_col(r, "shipping"))
        cogs = _money(_col(r, "cost of goods"))
        L = lines.setdefault(line, dict(name=line, units=0, sales=0.0, cogs=0.0, fees=0.0, refunds=0, refund_cost=0.0))
        C = colour.setdefault((line, col), dict(units=0, sales=0.0, refunds=0, refund_cost=0.0, returned_in_week=0))
        if units and not sales:
            # $0 shipment (replacement or free unit): carries COGS and fees but is not a sale
            L["cogs"] -= cogs; L["fees"] -= fees
            replacements.append(f"{sku} ({od}) COGS {-cogs:,.2f}")
        elif units:
            if od and not (start <= od <= end):
                outside.append(f"{order.split(' / ')[0]} dated {od}")
            L["units"] += int(units); L["sales"] += sales; L["cogs"] -= cogs; L["fees"] -= fees
            if od and start <= od <= end:
                dd = daily.setdefault(od, [0, 0.0]); dd[0] += int(units); dd[1] += sales
            if not sku.lower().startswith("amzn.gr."):  # resold returns are always cheaper; not a price event
                stem = re.sub(r"-(XS|S|M|L|XL|XXL|2XL|3XL|4XL)$", "", sku, flags=re.I)  # one listing, any size
                prices.setdefault(stem, []).append(sales / units)
            C["units"] += int(units); C["sales"] += sales
            if status.lower() == "return":
                returned_in_week.append((line, col, sku))
                C["returned_in_week"] += 1
            if sku.lower().startswith("amzn.gr."):
                gr.append(f"{sku} sold at ${sales:,.2f} (Grade & Resell, COGS {cogs:,.2f})")
        if refunds or (not units and rcost):
            L["refunds"] += int(refunds); L["refund_cost"] -= rcost
            C["refunds"] += int(refunds); C["refund_cost"] -= rcost
            net += rcost
            (refund_rows if refunds else adjust_rows).append((line, col, sku, rcost, od))
    for L in lines.values():
        for k in ("sales", "cogs", "fees", "refund_cost"):
            L[k] = round(L[k], 2)
    if outside:
        notes.append(f"{len(outside)} sale row(s) dated outside the week: {outside[:5]}")
    notes.append(f"Order Items: {sum(L['units'] for L in lines.values())} units sold in the week; "
                 f"{sum(int(L['refunds']) for L in lines.values())} refunds processed and "
                 f"{len(adjust_rows)} refund adjustment rows without a refund count; net refund impact ${net:,.2f}")
    gross_cost = -sum(x[3] for x in refund_rows + adjust_rows if x[3] < 0)
    credits = sum(x[3] for x in refund_rows + adjust_rows if x[3] > 0)
    notes.append(f"Refund cost: gross losses ${gross_cost:,.2f}, credits +${credits:,.2f} "
                 f"({[f'{x[2]} {x[3]:+.2f} (order {x[4]})' for x in refund_rows + adjust_rows if x[3] > 0]})")
    if returned_in_week:
        notes.append(f"{len(returned_in_week)} of this week's units are already marked Return in Sellerboard: "
                     + ", ".join(f"{s}" for _, _, s in returned_in_week))
    for g in gr:
        notes.append(g)
    if replacements:
        notes.append(f"{len(replacements)} zero-price shipment(s) (replacements?) counted for COGS/fees only, "
                     f"not as units or sales: {replacements}")
    same_week = [x for x in refund_rows if x[4] and start <= x[4] <= end]
    if same_week:
        notes.append(f"{len(same_week)} refund(s) on orders placed inside the week (same-week buy-and-return): "
                     + ", ".join(f"{x[2]} {x[3]:+.2f}" for x in same_week))
    # Price events: units sold more than $1 below the line's reference price (the highest price
    # sold at least twice this week, so one odd high-priced order can't set it), plus the daily curve
    def ref_price(ps):
        c = collections.Counter(round(p, 2) for p in ps)
        repeated = [p for p, n in c.items() if n >= 2]
        return max(repeated) if repeated else max(ps)
    below = sum(sum(1 for p in ps if p < ref_price(ps) - 1) for ps in prices.values())
    tot = sum(len(ps) for ps in prices.values())
    if tot:
        notes.append(f"{below} of {tot} units (excluding Grade & Resell) sold more than $1 below their listing's "
                     "reference price (highest price sold at least twice this week, per SKU family; a listing "
                     "selling at one price can't show a discount here) — "
                     + "; ".join(f"{k}: ref ${ref_price(v):,.2f}" + (f", low ${min(v):,.2f}" if min(v) < ref_price(v) - 1 else "")
                                 for k, v in prices.items()))
    if daily:
        notes.append("Daily units / sales / avg price: " + "; ".join(
            f"{d:%a %d %b} {u} / ${s_:,.2f} / ${s_ / u:,.2f}" for d, (u, s_) in sorted(daily.items())))
    ordered = sorted(lines.values(), key=lambda l: (l["sales"] == 0, -l["sales"]))
    split = [dict(line=k[0], colourway=k[1] or "—", **{kk: (round(vv, 2) if isinstance(vv, float) else vv)
                                                          for kk, vv in v.items()}) for k, v in colour.items()]
    return ordered, round(net, 2), split


def ingest_sellerboard_products(path, notes):
    """Sellerboard Dashboard → Products export: one row per SKU for the chosen range. Same money columns as
    Order Items, but no order number, date or status, so there is no daily curve, no Return / Unshipped status,
    no channel (except the FBM- SKU prefix) and no return rates by order week."""
    rows = _read_csv(path)
    lines, colour = OrderedDict(), OrderedDict()
    net, fbm, gr, replacements, below, extra, credit, nocost = 0.0, [0, 0.0], [], [], [], [], [], []
    other = dict(fees_cost=0.0, credits=0.0, cogs=0.0, skus=[])  # rows with no sale or refund
    for r in rows:
        sku, title = _col(r, "sku") or "", _col(r, "product") or ""
        units, refunds = _money(_col(r, "units")), _money(_col(r, "refunds"))
        sales, rcost = _money(_col(r, "sales")), _money(_col(r, "refund cost"))
        fees = _money(_col(r, "amazon fees")) + _money(_col(r, "promo")) + _money(_col(r, "shipping"))
        cogs = _money(_col(r, "cost of goods"))
        if not any((units, refunds, sales, rcost, fees, cogs)):
            continue
        if not units and not refunds and not rcost:
            # storage-type fees, FBA reimbursements (a fee credit) and the COGS of reimbursed or removed units:
            # not order activity, and the Order Items export used by earlier packs never carried them
            other["fees_cost" if fees < 0 else "credits"] += fees; other["cogs"] -= cogs
            if fees > 0 or cogs:
                other["skus"].append(f"{sku} fees {fees:+,.2f} COGS {-cogs:,.2f}")
            continue
        line, col = sku_line(sku, title)
        if line is None:
            line = "UNMAPPED"
            notes.append(f"SKU {sku!r} matched no product line ({title[:60]}); fix SKU_LINES/TITLE_LINES")
        L = lines.setdefault(line, dict(name=line, units=0, sales=0.0, cogs=0.0, fees=0.0, refunds=0, refund_cost=0.0))
        C = colour.setdefault((line, col), dict(units=0, sales=0.0, refunds=0, refund_cost=0.0, returned_in_week=0))
        L["cogs"] -= cogs; L["fees"] -= fees
        if units and not sales:
            replacements.append(f"{sku} x{int(units)} COGS {-cogs:,.2f}")
        elif units:
            L["units"] += int(units); L["sales"] += sales
            C["units"] += int(units); C["sales"] += sales
            lp = re.search(r"Price:\s*([\d.]+)", title)
            if lp and not sku.lower().startswith("amzn.gr.") and sales / units < float(lp.group(1)) - 1:
                below.append((sku, int(units), sales / units, float(lp.group(1))))
            if sku.upper().startswith("FBM"):
                fbm[0] += int(units); fbm[1] += sales
            uc = re.search(r"COG:\s*([\d.]+)", title)
            if uc and -cogs > units * float(uc.group(1)) + 0.5:  # COGS for more units than were sold
                extra.append((sku, -cogs - units * float(uc.group(1))))
            if fees > 0:
                credit.append(f"{sku} {fees:+,.2f}")
            if not cogs and not sku.lower().startswith("amzn.gr."):  # no cost set in Sellerboard ("COG: 0", seen 14–20 Dec)
                nocost.append(f"{sku} x{int(units)}")
            if sku.lower().startswith("amzn.gr."):
                gr.append(f"{sku} x{int(units)} at ${sales:,.2f} (Grade & Resell, COGS {cogs:,.2f})")
        L["refunds"] += int(refunds); L["refund_cost"] -= rcost
        C["refunds"] += int(refunds); C["refund_cost"] -= rcost
        net += rcost
    for L in lines.values():
        for k in ("sales", "cogs", "fees", "refund_cost"):
            L[k] = round(L[k], 2)
    tot_u = sum(L["units"] for L in lines.values())
    notes.append("Sellerboard PRODUCTS export (one row per SKU, no order dates or statuses), not Order Items: "
                 "no daily curve, no units marked Return or Unshipped, no channel except the FBM- SKU prefix, and "
                 "no return rates by order week (cohorts needs the Order Items export)")
    notes.append(f"Products: {tot_u} units sold; {sum(int(L['refunds']) for L in lines.values())} refunds processed; "
                 f"net refund impact ${net:,.2f}")
    if other["fees_cost"] or other["credits"] or other["cogs"]:
        notes.append(f"Left out of the product lines (rows with no sale or refund): fees ${-other['fees_cost']:,.2f} "
                     f"(storage and similar), fee credits +${other['credits']:,.2f} (reimbursements?) and COGS "
                     f"${other['cogs']:,.2f} on those rows; net ${other['fees_cost'] + other['credits'] - other['cogs']:,.2f}. "
                     f"Detail: {other['skus']}")
    if fbm[0]:
        notes.append(f"FBM- SKUs: {fbm[0]} units, ${fbm[1]:,.2f} (FBM orders on plain SKUs can't be seen in this export)")
    if replacements:
        notes.append(f"SKU rows with units but no sales (replacements?), COGS/fees only: {replacements}")
    if below:
        notes.append(f"{sum(b[1] for b in below)} of {tot_u} units sold more than $1 below the price in the product "
                     "title, which is Sellerboard's price at the pull and may postdate the week (average per SKU): " + "; ".join(f"{s} x{u} at ${a:,.2f} vs ${p:,.2f}" for s, u, a, p in below))
    if extra:
        notes.append(f"COGS on sold SKUs includes ${sum(e[1] for e in extra):,.2f} beyond units x unit cost "
                     f"(replacements or reimbursed units): " + ", ".join(f"{s} {e:,.2f}" for s, e in extra))
    if credit:
        notes.append("Fee credits netted inside sold SKUs' fees (reimbursements?): " + ", ".join(credit))
    if nocost:
        notes.append("WARNING-LEVEL: sold SKUs with zero COGS in Sellerboard (no cost set), so profit is overstated; add the "
                     "unit cost to that line's cogs in week.json and say so in the DATA NOTE: " + ", ".join(nocost))
    for g in gr:
        notes.append(g)
    ordered = sorted(lines.values(), key=lambda l: (l["sales"] == 0, -l["sales"]))
    split = [dict(line=k[0], colourway=k[1] or "—", **{kk: (round(vv, 2) if isinstance(vv, float) else vv)
                                                          for kk, vv in v.items()}) for k, v in colour.items()]
    return ordered, round(net, 2), split


def ingest_campaigns(path, notes):
    rows = _read_csv(path)
    if not rows:
        raise SystemExit(f"{path}: no rows")
    cols = set(rows[0])
    name_k = next((k for k in ("campaign name", "campaign", "campaigns") if k in cols), None)
    spend_k = next((k for k in ("total cost", "spend", "cost", "ad spend") if k in cols), None)
    sales_k = next((k for k in ("sales", "ad sales", "7 day total sales", "14 day total sales") if k in cols), None)
    units_k = next((k for k in ("units", "units sold", "purchases", "orders", "7 day total orders (#)") if k in cols), None)
    if not (name_k and spend_k and sales_k and units_k):
        raise SystemExit(f"{path}: unrecognised campaign export columns: {sorted(cols)}")
    if units_k != "units":
        notes.append(f"Campaign export has no Units column; PPC orders use {units_k!r}")
    budget_k = next((k for k in ("campaign budget amount", "daily budget", "budget") if k in cols), None)
    util_k = next((k for k in cols if "utili" in k), None)
    if not util_k:
        notes.append("Campaign export has no budget-utilisation column; utilisation left blank")
    states = {(r.get("state") or "").upper() for r in rows if r.get(name_k)}
    if "campaign id" in cols and "start date" not in cols and "date" not in cols:
        notes.append("Amazon Ads console export: the file does not state its date range; confirm it was "
                     "exported for the report week. Budgets and states are as at the export date"
                     + ("; it lists enabled campaigns only (a campaign paused mid-week would be missing)"
                        if states <= {"ENABLED", ""} else
                        f"; it includes {', '.join(sorted(x.title() for x in states - {''}))} campaigns, so a "
                        "campaign paused mid-week still shows its spend"))
    paused_spend = [r.get(name_k) for r in rows if r.get(name_k) and (r.get("state") or "").upper() not in ("", "ENABLED")
                    and _money(r.get(spend_k)) > 0]
    if paused_spend:
        notes.append(f"Paused/archived at the pull but spent in the week (kept): {paused_spend}")
    out, skipped = [], []
    for r in rows:
        name = r.get(name_k)
        if not name:
            continue
        spend = _money(r.get(spend_k))
        if spend == 0:
            skipped.append(name)
            continue
        ctype = (r.get("campaign type") or r.get("ad product") or r.get("type") or
                 _type_from_name(name))
        util = _money(r.get(util_k)) if util_k else None
        if util is not None and util > 3:  # given as a percentage
            util = util / 100
        out.append(OrderedDict(name=name, type=ctype, status=r.get("status") or r.get("state") or None,
                               daily_budget=_money(r.get(budget_k)) if budget_k else None,
                               utilisation=util, spend=round(spend, 2), clicks=int(_money(r.get("clicks"))),
                               orders=int(_money(r.get(units_k))), sales=round(_money(r.get(sales_k)), 2),
                               product_line=map_line(name)))
    if skipped:
        notes.append(f"Left out {len(skipped)} campaign(s) with $0 spend: {skipped}")
    for c in out:
        if not c["product_line"]:
            notes.append(f"Campaign {c['name']!r} matches no product line; set product_line")
    return sorted(out, key=lambda c: -c["spend"])


def _br_date(r):
    try:
        m, dd, y = [int(x) for x in (r.get("date") or "").split("/")]
        return date(y + 2000 if y < 100 else y, m, dd)
    except ValueError:
        return None


def _type_from_name(name):
    """Ad type from a campaign name: 'SDI | ...' and 'SDVI-NewStyles' are SD, 'SBPC | ...' and
    'Brand-SB-NewStyles' are SB, everything else SP. Looks at the first segment's tokens."""
    prefix = name.split("|")[0].strip().upper()
    tokens = [t for t in re.split(r"[^A-Z0-9]+", prefix) if t]
    for t in tokens[:3]:
        if t.startswith("SD"):
            return "SD"
        if t == "SB" or t.startswith("SBPC") or t.startswith("SBV") or (t.startswith("SB") and len(t) <= 4):
            return "SB"
        if t == "SP":
            return "SP"
    return "SP"


def ingest_business_report_by_child(rows, notes):
    """'Detail Page Sales and Traffic by Child Item': one row per child SKU, no dates, often only children that
    sold. Each row's 'Session Percentage - Total' is its share of ALL sessions, so account totals are
    sum(sessions) / sum(share) over the listed children (deduplicated by child ASIN: a Grade & Resell SKU
    repeats its parent child's traffic)."""
    seen, ses, ses_pct, pv, pv_pct = set(), 0.0, 0.0, 0.0, 0.0
    for r in rows:
        child = r.get("(child) asin")
        if not child or child in seen:
            continue
        seen.add(child)
        ses += _money(r.get("sessions - total")); ses_pct += _money(r.get("session percentage - total"))
        pv += _money(r.get("page views - total")); pv_pct += _money(r.get("page views percentage - total"))
    units = sum(_money(r.get("units ordered")) for r in rows)
    sales = sum(_money(r.get("ordered product sales")) for r in rows)
    sessions = round(ses / (ses_pct / 100)) if ses_pct else None
    page_views = round(pv / (pv_pct / 100)) if pv_pct else None
    usp = round(units / sessions, 4) if sessions else None
    notes.append(f"Business Report is by CHILD ASIN ({len(rows)} rows, {len(seen)} children, no date column — confirm "
                 f"its date range). The listed children hold {ses_pct:.2f}% of sessions; account totals derived as "
                 f"listed sessions ÷ their share: sessions ≈ {sessions:,}, page views ≈ {page_views:,} (estimates, "
                 f"±1% from rounding). Units {units:,.0f}, ordered product sales ${sales:,.2f}; Unit Session % = "
                 f"units ÷ derived sessions = {usp:.2%}")
    return dict(sessions=sessions, page_views=page_views, unit_session_pct=usp)


def ingest_business_report(path, start, notes):
    rows = _read_csv(path)
    if rows and "(child) asin" in rows[0]:
        return ingest_business_report_by_child(rows, notes)
    end = start + timedelta(days=6)
    days = [r for r in rows if _br_date(r) and start <= _br_date(r) <= end]
    dated = [_br_date(r) for r in rows if _br_date(r)]
    daily = len(dated) > 1 and all((b - a).days == 1 for a, b in zip(sorted(dated), sorted(dated)[1:]))
    if daily and days:
        # Report viewed by day: sum the report week's own Mon-Sun days (no Sun-Sat offset this time)
        sessions = sum(_money(r.get("sessions - total")) for r in days)
        units = sum(_money(r.get("units ordered")) for r in days)
        pv_vals = [r.get("page views - total") for r in days]
        pv = int(sum(_money(v) for v in pv_vals)) if all(pv_vals) else None
        usp = round(units / sessions, 4) if sessions else None
        notes.append(f"Business Report is by day: summed {len(days)} daily rows for {start:%a %d %b} – {end:%a %d %b} "
                     f"(our own Mon–Sun week, so no one-day offset this time): sessions {sessions:,.0f}, units "
                     f"{units:,.0f}; Unit Session % = units ÷ sessions = {usp:.2%}")
        if len(days) < 7:
            notes.append(f"Business Report covers only {len(days)} of the 7 days in the week")
        if pv is None:
            notes.append("Business Report has no Page Views column; page views left blank")
        return dict(sessions=int(sessions), page_views=pv, unit_session_pct=usp)
    want = start - timedelta(days=1)  # Business Reports weeks run Sun-Sat
    pick = None
    for r in rows:
        d = r.get("date") or ""
        try:
            m, dd, y = [int(x) for x in d.split("/")]
            rd = date(y + 2000 if y < 100 else y, m, dd)
        except ValueError:
            continue
        if rd == want:
            pick = r
    if pick is None:
        if len(rows) == 1:
            pick = rows[0]
            notes.append(f"Business Report row is dated {pick.get('date')}, expected {want:%m/%d/%y}; used it anyway")
        else:
            raise SystemExit(f"{path}: no row dated {want:%m/%d/%y} (Sun before the report week)")
    sessions = _money(pick.get("sessions - total"))
    pv = pick.get("page views - total")
    usp_raw = pick.get("unit session percentage")
    units = _money(pick.get("units ordered"))
    if usp_raw:
        usp = _money(usp_raw) / 100
    else:
        usp = round(units / sessions, 4) if sessions else None
        notes.append(f"Business Report has no Unit Session Percentage column; used Units Ordered ÷ Sessions "
                     f"= {units:,.0f} ÷ {sessions:,.0f}")
    if pv is None:
        notes.append("Business Report has no Page Views column; page views left blank")
    notes.append(f"Business Report row {pick.get('date')} (Sun–Sat): sessions {sessions:,.0f}, units {units:,.0f}, "
                 f"ordered product sales {pick.get('ordered product sales')}")
    if len(rows) > 1:
        notes.append("Business Report has other weekly rows; use them to fill gaps in earlier weeks via "
                     "history_updates (the first row of a date range can be a partial week): "
                     + "; ".join(f"{r.get('date')}: sessions {r.get('sessions - total')}, page views "
                                 f"{r.get('page views - total') or 'n/a'}, USP {r.get('unit session percentage') or 'n/a'}"
                                 for r in rows))
    return dict(sessions=int(sessions), page_views=int(_money(pv)) if pv else None, unit_session_pct=usp)


def cmd_ingest(args):
    start = date.fromisoformat(args.week_start)
    end = start + timedelta(days=6)
    notes = []
    head = _read_csv(args.order_items)[:1]
    if head and "order number" not in head[0] and "units" in head[0]:
        lines, net, split = ingest_sellerboard_products(args.order_items, notes)
    else:
        lines, net, split = ingest_order_items(args.order_items, start, end, notes)
    camps = ingest_campaigns(args.campaigns, notes)
    br = ingest_business_report(args.business_report, start, notes)
    out = OrderedDict()
    out["week"] = {"start": start.isoformat(), "end": end.isoformat()}
    out["account"] = OrderedDict(sessions=br["sessions"], page_views=br["page_views"],
                                 unit_session_pct=br["unit_session_pct"], returns_net_impact=net)
    out["product_lines"] = lines
    out["campaigns"] = camps
    out["campaign_source"] = ("Amazon Ads console export"
                              if any(n.startswith("Amazon Ads console export") for n in notes)
                              else "Sellerboard Campaigns export")
    out["_ingest_notes"] = notes
    out["_colourway_split"] = split
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print(f"Saved {args.out}")
    for n in notes:
        print(f"- {n}")


def cmd_cohorts(args):
    """Return rates by the week orders were placed, across several weekly Order Items exports.
    A week's refund count mixes orders from earlier weeks; this shows what each order week really returned,
    and flags orders refunded in more than one export (possible double counts)."""
    sales, refunds = OrderedDict(), OrderedDict()
    for path in args.order_items:
        rows = _read_csv(path)
        m = re.search(r"(\d{2})_(\d{2})_(\d{4})-(\d{2})_(\d{2})_(\d{4})", path)
        export = f"{m.group(1)}.{m.group(2)}–{m.group(4)}.{m.group(5)}" if m else path
        for r in rows:
            order = _col(r, "order number") or ""
            if " / " not in order:
                continue
            oid, status = order.split(" / ")[0].strip(), order.split(" / ")[1].strip()
            sku = _col(r, "sku") or ""
            try:
                od = date(*reversed([int(x) for x in (_col(r, "order date") or "").split(".")]))
            except ValueError:
                continue
            if _money(_col(r, "units")) and _money(_col(r, "sales")):
                wk = od - timedelta(days=od.weekday())
                sales[(oid, sku)] = (wk, sku_line(sku, _col(r, "product"))[0], sku_line(sku, _col(r, "product"))[1],
                                     status.lower() == "return")
            if _money(_col(r, "refunds")):
                refunds.setdefault((oid, sku), []).append((export, _money(_col(r, "refund cost"))))
    by = OrderedDict()
    for k, (wk, line, col, flagged) in sorted(sales.items(), key=lambda x: x[1][0]):
        g = by.setdefault(wk, OrderedDict())
        for key in ("ALL", f"{line} {col}".strip()):
            x = g.setdefault(key, [0, 0, 0])
            x[0] += 1
            x[1] += k in refunds
            x[2] += (k not in refunds) and flagged
    print("# Return rate by order week (refunded so far + marked Return but not yet refunded)\n")
    for wk, g in by.items():
        a = g["ALL"]
        print(f"## Orders placed {wk:%d %b} – {wk + timedelta(days=6):%d %b}: {a[0]} units, {a[1]} refunded, "
              f"{a[2]} marked Return not yet refunded → {(a[1] + a[2]) / a[0]:.1%}")
        for key, x in g.items():
            if key != "ALL" and x[0] >= 3:
                print(f"- {key}: {x[1] + x[2]} of {x[0]} ({(x[1] + x[2]) / x[0]:.0%})")
        print()
    dup = {k: v for k, v in refunds.items() if len({e for e, _ in v}) > 1}
    if dup:
        print("## Orders with a refund count in more than one export (possible double count)")
        for k, v in dup.items():
            print(f"- {k[0]} {k[1]}: " + "; ".join(f"{e} {c:+.2f}" for e, c in v))
    print("\nOnly orders sold inside the exports given are covered; refunds on older orders are ignored.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("ingest", help="turn the raw exports into the data half of week.json")
    i.add_argument("--week-start", required=True, help="Monday, YYYY-MM-DD")
    i.add_argument("--order-items", required=True, help="Sellerboard Order Items CSV (or the Dashboard Products export, detected automatically)")
    i.add_argument("--campaigns", required=True, help="Amazon Ads console or Sellerboard campaigns CSV")
    i.add_argument("--business-report", required=True, help="Business Reports (by week) CSV")
    i.add_argument("--out", required=True)
    co = sub.add_parser("cohorts", help="return rate by order week across several Order Items exports")
    co.add_argument("--order-items", nargs="+", required=True, help="weekly Sellerboard Order Items CSVs, any order")
    b = sub.add_parser("build", help="write the report workbook")
    b.add_argument("--week", required=True)
    b.add_argument("--previous", help="last week's report .xlsx (source of all history)")
    b.add_argument("--out", required=True)
    f = sub.add_parser("facts", help="print the numbers the narrative must be written from")
    f.add_argument("--week", required=True)
    f.add_argument("--previous")
    f.add_argument("--out")
    e = sub.add_parser("extract", help="pull a week back out of an existing report into week.json")
    e.add_argument("--report", required=True)
    e.add_argument("--week-label", help="e.g. '21 Sep - 27 Sep' (default: latest week)")
    e.add_argument("--out", required=True)
    args = ap.parse_args()
    {"build": cmd_build, "facts": cmd_facts, "extract": cmd_extract, "ingest": cmd_ingest, "cohorts": cmd_cohorts}[args.cmd](args)


if __name__ == "__main__":
    main()
