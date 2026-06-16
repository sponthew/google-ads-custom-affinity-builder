#!/usr/bin/env python3
"""
build_xlsx.py — Build a Custom Affinity xlsx from per-sub-theme JSON files.

Each sub-theme JSON has 5 lists (any may be empty, e.g. Competitor has no apps):
  {
    "kws": ["...", ...],
    "websites": ["http...", ...],
    "videos": ["http...", ...],     # full YouTube URLs (watch / shorts)
    "channels": ["http...", ...],   # full channel URLs (@handle or /channel/UC...)
    "apps": ["BrandName", ...]
  }

Output xlsx layout (each sub-theme = one tab):
  Tab name (≤ 31 chars, Excel limit):
    | kws | websites | video | channel | APP |
    |-----|----------|-------|---------|-----|
    | ... | ...      | ...   | ...     | ... |

Each column is an independent vertical list. Length differs across columns
— shorter columns leave blank cells, no row-separator/category labels.

Usage:
  python3 build_xlsx.py OUTPUT.xlsx \\
    /path/to/subtheme1.json:Tab1Name \\
    /path/to/subtheme2.json:Tab2Name \\
    ...

  # If JSON has 'subtheme' field, you can omit ':TabName':
  python3 build_xlsx.py OUTPUT.xlsx /path/to/sub1.json /path/to/sub2.json
"""
import json
import sys
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

HEADER_FILL = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
HEADER_FONT = Font(color="FFFFFF", bold=True, size=11)
DATA_FONT = Font(size=10)

COLS = ["kws", "websites", "video", "channel", "APP"]
COL_KEYS = ["kws", "websites", "videos", "channels", "apps"]
TAB_NAME_MAX = 31  # Excel limit


def normalize_item(it):
    """Each list item should end up as a string (URL or brand name)."""
    if isinstance(it, str):
        return it
    if isinstance(it, dict):
        return it.get("url") or it.get("name") or str(it)
    return str(it)


def write_tab(ws, data):
    # Header
    for c, h in enumerate(COLS, start=1):
        cell = ws.cell(row=1, column=c, value=h)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="left", vertical="center")

    # Build columns
    col_lists = []
    for k in COL_KEYS:
        items = data.get(k, []) or []
        col_lists.append([normalize_item(i) for i in items])

    max_rows = max((len(lst) for lst in col_lists), default=0)
    for r in range(max_rows):
        for c, lst in enumerate(col_lists, start=1):
            if r < len(lst):
                cell = ws.cell(row=r + 2, column=c, value=lst[r])
                cell.font = DATA_FONT
                cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=False)

    # Auto width per column (cap at 80)
    for c in range(1, len(COLS) + 1):
        col_letter = get_column_letter(c)
        max_len = len(COLS[c - 1])
        if c <= len(col_lists):
            for v in col_lists[c - 1]:
                if v:
                    max_len = max(max_len, len(str(v)))
        ws.column_dimensions[col_letter].width = min(max(max_len + 2, 14), 80)


def shorten_tab_name(name):
    """Excel tab names must be ≤ 31 chars. Shorten by replacing ' + ' with '+'."""
    if len(name) <= TAB_NAME_MAX:
        return name
    short = name.replace(' + ', '+').replace('  ', ' ').strip()
    if len(short) > TAB_NAME_MAX:
        short = short[:TAB_NAME_MAX]
    return short


def parse_arg(spec):
    """spec = '/path/to/file.json:TabName' or '/path/to/file.json' (uses 'subtheme' field)."""
    if ':' in spec:
        idx = spec.rfind(':')
        path, tab_name = spec[:idx], spec[idx + 1:]
    else:
        path, tab_name = spec, None
    p = Path(path).expanduser()
    if not p.exists():
        raise FileNotFoundError(f"Sub-theme JSON not found: {p}")
    with open(p, encoding='utf-8') as fp:
        data = json.load(fp)
    if tab_name is None:
        tab_name = data.get('subtheme') or p.stem
    return shorten_tab_name(tab_name), data


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    out = Path(sys.argv[1]).expanduser()
    specs = sys.argv[2:]

    wb = Workbook()
    if "Sheet" in wb.sheetnames:
        del wb["Sheet"]

    for spec in specs:
        tab_name, data = parse_arg(spec)
        ws = wb.create_sheet(tab_name)
        write_tab(ws, data)
        rows = max(len(data.get(k, []) or []) for k in COL_KEYS)
        print(f"  {tab_name}: max {rows} rows | "
              f"kws={len(data.get('kws', []))} sites={len(data.get('websites', []))} "
              f"vids={len(data.get('videos', []))} ch={len(data.get('channels', []))} "
              f"app={len(data.get('apps', []))}")

    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)
    print(f"\n✓ Wrote {out}")


if __name__ == "__main__":
    main()
