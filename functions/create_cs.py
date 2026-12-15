# functions/create_cs.py
from __future__ import annotations

from typing import Any, Dict, List


def _get_cols(template_rows: List[Dict[str, Any]]) -> List[str]:
    return list(template_rows[0].keys()) if template_rows else []


def _empty(cols: List[str]) -> Dict[str, Any]:
    return {c: None for c in cols}


def _csa_to_decimal(x: Any):
    """
    UCS cross section like '035' => CS expected 0.35
    """
    if x is None:
        return None
    s = str(x).strip()
    if not s:
        return None
    if s.isdigit():
        try:
            return float(int(s)) / 100.0
        except Exception:
            return s
    try:
        return float(s)
    except Exception:
        return s


def _fill_5a_flags_from_tail(row: Dict[str, Any], tail28: str):
    """
    For Wires/Splices: tail is 28 chars.
    If char is 'X' => put 1 in 5A column.
    """
    tail = (tail28 or "")[:28].ljust(28)
    for i in range(1, 29):
        col = f"5A208V{str(i).zfill(3)}"
        if col in row:
            row[col] = 1 if tail[i - 1].upper() == "X" else None


def _fill_5a_chars_slot(row: Dict[str, Any], code: str, start_index: int, end_index: int):
    """
    For Multicores: write code chars into 5A columns.
    code1 => 5A001..5A018
    code2 => 5A019..5A028
    """
    if not code:
        return
    code = str(code).strip()
    cols = [f"5A208V{str(i).zfill(3)}" for i in range(start_index, end_index + 1)]
    for j, ch in enumerate(code):
        if j >= len(cols):
            break
        c = cols[j]
        if c in row:
            row[c] = ch


def create_cs_from_ucs(ucs: Dict[str, Any], cs_template: Dict[str, Any]) -> Dict[str, Any]:
    """
    Create CS sheets from UCS parsed data, aligned to UCS_Compare CS template.
    Template keys expected: wires/splices/multicores/tubes/doublings.
    Output keys are Excel sheet names: Wires/Tubes/Splices/Multicores/Doublings.
    """
    out: Dict[str, Any] = {}

    # ---------------- WIRES ----------------
    wires_cols = _get_cols(cs_template.get("wires", []))
    wires_out: List[Dict[str, Any]] = []

    for w in ucs.get("wires", []):
        r = _empty(wires_cols)

        r["Family"] = w.get("Family")
        r["Wire name"] = w.get("WireName")
        r["Wire EPN"] = w.get("WireEPN")
        r["Length"] = w.get("WireLength")

        # --- Colors mapping (CS attendu) ---
        c1 = (w.get("Color1") or "").strip()
        c2 = (w.get("Color2") or "").strip()
        c3 = (w.get("Color3") or "").strip()

        r["Color_1"] = c1 or None

        # Priority: Color3 (stripe) > Color2 > Color1 (if Color2 is blank => same as Color1)
        if c3:
            r["Color_2"] = c3
        elif c2:
            r["Color_2"] = c2
        else:
            r["Color_2"] = c1 or None

        if "Color_3" in r:
            r["Color_3"] = c3 or None

        if "Batch" in r:
            r["Batch"] = w.get("PackageQty")

        if "CSA" in r:
            r["CSA"] = _csa_to_decimal(w.get("CrossSection"))

        if "Type" in r:
            r["Type"] = w.get("Type")

        # A side
        if 'Terminal "A"' in r:
            r['Terminal "A"'] = w.get("TerminalEPN_A")
        if 'Strip "A"' in r:
            r['Strip "A"'] = w.get("StripLength_A")
        if 'Seal "A"' in r:
            r['Seal "A"'] = w.get("Seal_A")
        if 'Remark "A"' in r:
            r['Remark "A"'] = w.get("Remark_A")

        # B side (if present)
        if 'Terminal "B"' in r:
            r['Terminal "B"'] = w.get("TerminalEPN_B")
        if 'Strip "B"' in r:
            r['Strip "B"'] = w.get("StripLength_B")
        if 'Seal "B"' in r:
            r['Seal "B"'] = w.get("Seal_B")
        if 'Remark "B"' in r:
            r['Remark "B"'] = w.get("Remark_B")

        # splice/doubling
        if "Splice or\nDoubling name" in r:
            r["Splice or\nDoubling name"] = w.get("DoublingSpliceName_A")
        if "Splice or\nDoubling" in r:
            r["Splice or\nDoubling"] = w.get("DoublingSpliceType_A")

        # 5A flags from tail
        _fill_5a_flags_from_tail(r, w.get("AssignationsRaw") or "")

        wires_out.append(r)

    out["Wires"] = wires_out

    # ---------------- TUBES / DOUBLINGS ----------------
    out["Tubes"] = []      # UCS file has none
    out["Doublings"] = []  # UCS file has none

    # ---------------- SPLICES ----------------
    sp_cols = _get_cols(cs_template.get("splices", []))
    sp_out: List[Dict[str, Any]] = []

    for s in ucs.get("splices", []):
        r = _empty(sp_cols)

        if "Family" in r:
            r["Family"] = s.get("Family")
        if "Splice name" in r:
            r["Splice name"] = s.get("SpliceName")
        if "Clip EPN" in r:
            r["Clip EPN"] = s.get("SplicePartNumber")
        if "Batch" in r:
            r["Batch"] = s.get("PackageQty")
        if "Remarks" in r:
            r["Remarks"] = s.get("Remarks")

        if 'Csa. "A"' in r:
            r['Csa. "A"'] = _csa_to_decimal(s.get("LeftSection"))
        if 'Csa. "B"' in r:
            r['Csa. "B"'] = _csa_to_decimal(s.get("RightSection"))
        if "Total CSA" in r:
            r["Total CSA"] = _csa_to_decimal(s.get("TotalSection"))

        if 'Wires on side "A"' in r:
            r['Wires on side "A"'] = s.get("QtyWiresLeft")
        if 'Wires on side "B"' in r:
            r['Wires on side "B"'] = s.get("QtyWiresRight")

        assigns = s.get("Assignments", [])

        # split assigns into side A and side B
        try:
            a_n = int(str(s.get("QtyWiresLeft") or "0").strip())
        except Exception:
            a_n = 0
        try:
            b_n = int(str(s.get("QtyWiresRight") or "0").strip())
        except Exception:
            b_n = 0

        a_list = assigns[:a_n] if a_n > 0 else []
        b_list = assigns[a_n:a_n + b_n] if b_n > 0 else []

        for i, val in enumerate(a_list, start=1):
            col = f'Wire : A{i}'
            if col in r:
                r[col] = val

        for i, val in enumerate(b_list, start=1):
            col = f'Wire : B{i}'
            if col in r:
                r[col] = val

        # flags28 (must be provided by ucs_reader parse_E)
        _fill_5a_flags_from_tail(r, s.get("Flags28") or "")

        sp_out.append(r)

    out["Splices"] = sp_out

    # ---------------- MULTICORES ----------------
    mc_cols = _get_cols(cs_template.get("multicores", []))
    mc_out: List[Dict[str, Any]] = []

    for m in ucs.get("multicores", []):
        r = _empty(mc_cols)

        if "Family" in r:
            r["Family"] = m.get("Family")
        if "Multicore" in r:
            r["Multicore"] = m.get("MulticoreCircuitCode")
        if "EPN" in r:
            r["EPN"] = m.get("WirePartNumber")
        if "Batch" in r:
            r["Batch"] = m.get("PackageQty")
        if "Length" in r:
            r["Length"] = m.get("WireLength")
        if 'Strip "A"' in r:
            r['Strip "A"'] = m.get("ACutBack")
        if 'Strip "B"' in r:
            r['Strip "B"'] = m.get("BCutBack")
        if "Remarks" in r:
            r["Remarks"] = m.get("ARemarks")

        inner = m.get("Assignments", [])
        if len(inner) >= 1:
            _fill_5a_chars_slot(r, inner[0], 1, 18)
        if len(inner) >= 2:
            _fill_5a_chars_slot(r, inner[1], 19, 28)

        mc_out.append(r)

    out["Multicores"] = mc_out

    return out
