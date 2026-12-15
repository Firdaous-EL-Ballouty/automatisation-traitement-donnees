# export/ucs_compare_excel.py
from __future__ import annotations

from typing import Any, Dict, List, Tuple
from openpyxl import Workbook
from openpyxl.utils import get_column_letter


# ---- Headers copied from VBA output style ----
WIRES_HEADER = [
    "Remark", "Status", "Wire name", "Wire EPN", "Length", "Color_1", "Color_2",
    "Batch", "CSA", "Type",
    'Terminal "A"', 'Strip "A"', 'Seal "A"',
    "Splice or\nDoubling name", "Splice or\nDoubling", 'Remark "A"',
    'Terminal "B"', 'Strip "B"', 'Seal "B"',
    "Splice or\nDoubling name", "Splice or\nDoubling", "Remark B",
] + [f"5A208V{str(i).zfill(3)}" for i in range(1, 29)]

SPLICES_BASE = [
    "Remark", "Status", "Splice name", "Clip EPN", "Batch", "Remarks",
    'Csa. "A"', 'Csa. "B"', "Total CSA",
    'Wires on side "A"', 'Wires on side "B"',
]
SPLICES_ASSIGN_BLANKS = 8
SPLICES_HEADER = SPLICES_BASE + ([None] * SPLICES_ASSIGN_BLANKS) + [f"5A208V{str(i).zfill(3)}" for i in range(1, 29)]

MULTICORES_HEADER = [
    "Remark", "Status", "Multicore", "EPN", "Batch", "Length",
    'Strip "A"', 'Strip "B"', "Remarks", "Inner cores",
] + [f"5A208V{str(i).zfill(3)}" for i in range(1, 29)]

TUBES_HEADER = ([None] * 13) + [f"5A208V{str(i).zfill(3)}" for i in range(1, 29)]
DOUBLINGS_HEADER = ([None] * 13) + [f"5A208V{str(i).zfill(3)}" for i in range(1, 29)]


def _norm(v: Any) -> str:
    if v is None:
        return ""
    return str(v).strip()


def _to_float(v: Any) -> float | None:
    s = _norm(v)
    if not s:
        return None
    try:
        return float(s)
    except Exception:
        return None


def _to_int_excel(v: Any) -> int | None:
    """
    Convert to int for Excel numeric cell (VBA writes many fields as numbers).
    Handles '02', '100', 100.0, etc.
    """
    s = _norm(v)
    if not s:
        return None
    try:
        return int(float(s))
    except Exception:
        return None


def _csa_wire_to_cs(v: Any) -> float | None:
    # UCS wire cross section like '035' -> 0.35
    s = _norm(v)
    if not s:
        return None
    if s.isdigit():
        return float(int(s)) / 100.0
    return _to_float(s)


def _csa_splice_to_cs(v: Any) -> float | None:
    # UCS splice CSA like 70 -> 0.7 (divide by 100)
    x = _to_float(v)
    if x is None:
        return None
    return x / 100.0


def _strip_to_cs(v: Any) -> float | None:
    # UCS strip in 0.1mm -> CS mm : /10
    x = _to_float(v)
    if x is None:
        return None
    return x / 10.0


def _effective_color2_wire(w: Dict[str, Any]) -> str:
    c1 = _norm(w.get("Color1"))
    c2 = _norm(w.get("Color2"))
    c3 = _norm(w.get("Color3"))
    return c3 or c2 or c1


def _fill_5a_flags(row: Dict[str, Any], tail28: str):
    tail = (tail28 or "")[:28].ljust(28)
    for i in range(1, 29):
        col = f"5A208V{str(i).zfill(3)}"
        row[col] = 1 if tail[i - 1].upper() == "X" else None


def _wire_row_from_ucs(w: Dict[str, Any]) -> Dict[str, Any]:
    r = {h: None for h in WIRES_HEADER if h is not None}

    r["Wire name"] = w.get("WireName")
    r["Wire EPN"] = w.get("WireEPN")

    # ✅ numeric like VBA
    r["Length"] = _to_int_excel(w.get("WireLength"))
    r["Batch"] = _to_int_excel(w.get("PackageQty"))

    r["Color_1"] = _norm(w.get("Color1")) or None
    r["Color_2"] = _effective_color2_wire(w) or None
    r["CSA"] = _csa_wire_to_cs(w.get("CrossSection"))
    r["Type"] = w.get("Type")

    r['Terminal "A"'] = w.get("TerminalEPN_A")
    r['Strip "A"'] = _strip_to_cs(w.get("StripLength_A"))
    r['Seal "A"'] = w.get("Seal_A")
    r['Remark "A"'] = w.get("Remark_A")

    r['Terminal "B"'] = w.get("TerminalEPN_B")
    r['Strip "B"'] = _strip_to_cs(w.get("StripLength_B"))
    r['Seal "B"'] = w.get("Seal_B")
    r["Remark B"] = w.get("Remark_B")

    r["Splice or\nDoubling name"] = w.get("DoublingSpliceName_A")
    r["Splice or\nDoubling"] = w.get("DoublingSpliceType_A")
    r["_B_splice_name"] = w.get("DoublingSpliceName_B")
    r["_B_splice_type"] = w.get("DoublingSpliceType_B")

    _fill_5a_flags(r, w.get("AssignationsRaw") or "")
    return r


def _splice_row_from_ucs(s: Dict[str, Any]) -> Tuple[Dict[str, Any], List[str]]:
    r = {h: None for h in SPLICES_HEADER if h is not None}

    r["Splice name"] = s.get("SpliceName")
    r["Clip EPN"] = s.get("SplicePartNumber")

    # ✅ numeric like VBA
    r["Batch"] = _to_int_excel(s.get("PackageQty"))
    r['Wires on side "A"'] = _to_int_excel(s.get("QtyWiresLeft")) or 0
    r['Wires on side "B"'] = _to_int_excel(s.get("QtyWiresRight")) or 0

    r["Remarks"] = s.get("Remarks")
    r['Csa. "A"'] = _csa_splice_to_cs(s.get("LeftSection"))
    r['Csa. "B"'] = _csa_splice_to_cs(s.get("RightSection"))
    r["Total CSA"] = _csa_splice_to_cs(s.get("TotalSection"))

    assigns = s.get("Assignments", []) or []
    assigns = [_norm(x) for x in assigns if _norm(x)]
    _fill_5a_flags(r, s.get("Flags28") or "")
    return r, assigns


def _multicore_row_from_ucs(m: Dict[str, Any]) -> Dict[str, Any]:
    r = {h: None for h in MULTICORES_HEADER if h is not None}

    r["Multicore"] = m.get("MulticoreCircuitCode")
    r["EPN"] = m.get("WirePartNumber")

    # ✅ numeric like VBA
    r["Batch"] = _to_int_excel(m.get("PackageQty"))
    r["Length"] = _to_int_excel(m.get("WireLength"))

    r['Strip "A"'] = _strip_to_cs(m.get("ACutBack"))
    r['Strip "B"'] = _strip_to_cs(m.get("BCutBack"))
    r["Remarks"] = m.get("ARemarks")

    inner = m.get("Assignments", []) or []
    if len(inner) >= 1:
        code = _norm(inner[0])
        for j, ch in enumerate(code[:18], start=1):
            r[f"5A208V{str(j).zfill(3)}"] = ch
    if len(inner) >= 2:
        code = _norm(inner[1])
        for j, ch in enumerate(code[:10], start=19):
            r[f"5A208V{str(j).zfill(3)}"] = ch

    return r


def _autofilter(ws, header_row: int, last_col: int, last_row: int):
    if last_col <= 0:
        return
    ws.auto_filter.ref = f"A{header_row}:{get_column_letter(last_col)}{last_row}"


def _wires_row_to_list(row: Dict[str, Any]) -> List[Any]:
    out = []
    for h in WIRES_HEADER:
        if h == "Splice or\nDoubling name":
            # 1st occurrence for A, 2nd for B (positional)
            if len(out) < 15:
                out.append(row.get(h))
            else:
                out.append(row.get("_B_splice_name"))
        elif h == "Splice or\nDoubling":
            if len(out) < 16:
                out.append(row.get(h))
            else:
                out.append(row.get("_B_splice_type"))
        else:
            out.append(row.get(h))
    return out


def _splices_row_to_list(base: Dict[str, Any], assigns: List[str]) -> List[Any]:
    out = []
    for h in SPLICES_BASE:
        out.append(base.get(h))
    for i in range(SPLICES_ASSIGN_BLANKS):
        out.append(assigns[i] if i < len(assigns) else None)
    for i in range(1, 29):
        out.append(base.get(f"5A208V{str(i).zfill(3)}"))
    return out


def _multicores_row_to_list(row: Dict[str, Any]) -> List[Any]:
    out = []
    for h in MULTICORES_HEADER:
        out.append(None if h is None else row.get(h))
    return out


def export_ucs_compare_like_vba(
    out_path: str,
    ucs_old: Dict[str, Any],
    ucs_new: Dict[str, Any],
    old_name: str,
    new_name: str,
):
    wb = Workbook()
    wb.remove(wb.active)

    # ---------------- Wires ----------------
    ws = wb.create_sheet("Wires")
    ws.append([None, None, "New UCS file(s):", new_name])
    ws.append([None, None, "Old UCS file(s):", old_name])
    ws.append([None])
    ws.append(WIRES_HEADER)

    old_idx = {_norm(w.get("WireName")): w for w in ucs_old.get("wires", []) if _norm(w.get("WireName"))}
    new_idx = {_norm(w.get("WireName")): w for w in ucs_new.get("wires", []) if _norm(w.get("WireName"))}
    all_keys = sorted(set(old_idx) | set(new_idx))

    def wire_sig(w: Dict[str, Any]) -> Tuple:
        row = _wire_row_from_ucs(w)
        return tuple(_norm(row.get(h)) for h in WIRES_HEADER if h is not None) + (
            _norm(row.get("_B_splice_name")),
            _norm(row.get("_B_splice_type")),
        )

    for k in all_keys:
        in_new = k in new_idx
        in_old = k in old_idx

        if in_new and not in_old:
            row = _wire_row_from_ucs(new_idx[k])
            row["Remark"] = "OK"
            row["Status"] = "New"
            ws.append(_wires_row_to_list(row))
        elif in_old and not in_new:
            row = _wire_row_from_ucs(old_idx[k])
            row["Remark"] = "Old one"
            row["Status"] = "Old"
            ws.append(_wires_row_to_list(row))
        else:
            if wire_sig(new_idx[k]) == wire_sig(old_idx[k]):
                row = _wire_row_from_ucs(new_idx[k])
                row["Remark"] = "OK"
                row["Status"] = "OK"
                ws.append(_wires_row_to_list(row))
            else:
                row_new = _wire_row_from_ucs(new_idx[k])
                row_new["Remark"] = "Same ext.!"
                row_new["Status"] = "New"
                ws.append(_wires_row_to_list(row_new))

                row_old = _wire_row_from_ucs(old_idx[k])
                row_old["Remark"] = "Old one"
                row_old["Status"] = "Old"
                ws.append(_wires_row_to_list(row_old))

    _autofilter(ws, header_row=4, last_col=len(WIRES_HEADER), last_row=ws.max_row)

    # ---------------- Tubes ----------------
    ws = wb.create_sheet("Tubes")
    ws.append([None])
    ws.append(TUBES_HEADER)
    _autofilter(ws, header_row=2, last_col=len(TUBES_HEADER), last_row=max(2, ws.max_row))

    # ---------------- Splices ----------------
    ws = wb.create_sheet("Splices")
    ws.append([None])
    ws.append(SPLICES_HEADER)

    old_idx = {_norm(s.get("SpliceName")): s for s in ucs_old.get("splices", []) if _norm(s.get("SpliceName"))}
    new_idx = {_norm(s.get("SpliceName")): s for s in ucs_new.get("splices", []) if _norm(s.get("SpliceName"))}
    all_keys = sorted(set(old_idx) | set(new_idx))

    def splice_sig(s: Dict[str, Any]) -> Tuple:
        base, assigns = _splice_row_from_ucs(s)
        base_part = tuple(_norm(base.get(h)) for h in SPLICES_BASE)
        assign_part = tuple(assigns)
        flags_part = tuple(_norm(base.get(f"5A208V{str(i).zfill(3)}")) for i in range(1, 29))
        return base_part + assign_part + flags_part

    for k in all_keys:
        if k in new_idx and k not in old_idx:
            base, assigns = _splice_row_from_ucs(new_idx[k])
            base["Remark"] = "OK"
            base["Status"] = "New"
            ws.append(_splices_row_to_list(base, assigns))
        elif k in old_idx and k not in new_idx:
            base, assigns = _splice_row_from_ucs(old_idx[k])
            base["Remark"] = "Old one"
            base["Status"] = "Old"
            ws.append(_splices_row_to_list(base, assigns))
        else:
            if splice_sig(new_idx[k]) == splice_sig(old_idx[k]):
                base, assigns = _splice_row_from_ucs(new_idx[k])
                base["Remark"] = "OK"
                base["Status"] = "OK"
                ws.append(_splices_row_to_list(base, assigns))
            else:
                base1, assigns1 = _splice_row_from_ucs(new_idx[k])
                base1["Remark"] = "Same ext.!"
                base1["Status"] = "New"
                ws.append(_splices_row_to_list(base1, assigns1))

                base2, assigns2 = _splice_row_from_ucs(old_idx[k])
                base2["Remark"] = "Old one"
                base2["Status"] = "Old"
                ws.append(_splices_row_to_list(base2, assigns2))

    _autofilter(ws, header_row=2, last_col=len(SPLICES_HEADER), last_row=ws.max_row)

    # ---------------- Multicores ----------------
    ws = wb.create_sheet("Multicores")
    ws.append([None])
    ws.append(MULTICORES_HEADER)

    old_idx = {_norm(m.get("MulticoreCircuitCode")): m for m in ucs_old.get("multicores", []) if _norm(m.get("MulticoreCircuitCode"))}
    new_idx = {_norm(m.get("MulticoreCircuitCode")): m for m in ucs_new.get("multicores", []) if _norm(m.get("MulticoreCircuitCode"))}
    all_keys = sorted(set(old_idx) | set(new_idx))

    def mc_sig(m: Dict[str, Any]) -> Tuple:
        r = _multicore_row_from_ucs(m)
        return tuple(_norm(r.get(h)) for h in MULTICORES_HEADER if h is not None)

    for k in all_keys:
        if k in new_idx and k not in old_idx:
            r = _multicore_row_from_ucs(new_idx[k])
            r["Remark"] = "OK"
            r["Status"] = "New"
            ws.append(_multicores_row_to_list(r))
        elif k in old_idx and k not in new_idx:
            r = _multicore_row_from_ucs(old_idx[k])
            r["Remark"] = "Old one"
            r["Status"] = "Old"
            ws.append(_multicores_row_to_list(r))
        else:
            if mc_sig(new_idx[k]) == mc_sig(old_idx[k]):
                r = _multicore_row_from_ucs(new_idx[k])
                r["Remark"] = "OK"
                r["Status"] = "OK"
                ws.append(_multicores_row_to_list(r))
            else:
                r1 = _multicore_row_from_ucs(new_idx[k])
                r1["Remark"] = "Same ext.!"
                r1["Status"] = "New"
                ws.append(_multicores_row_to_list(r1))

                r2 = _multicore_row_from_ucs(old_idx[k])
                r2["Remark"] = "Old one"
                r2["Status"] = "Old"
                ws.append(_multicores_row_to_list(r2))

    _autofilter(ws, header_row=2, last_col=len(MULTICORES_HEADER), last_row=ws.max_row)

    # ---------------- Doublings ----------------
    ws = wb.create_sheet("Doublings")
    ws.append([None])
    ws.append(DOUBLINGS_HEADER)
    _autofilter(ws, header_row=2, last_col=len(DOUBLINGS_HEADER), last_row=max(2, ws.max_row))

    wb.save(out_path)