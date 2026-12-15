# functions/compare_ucs.py
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Tuple


@dataclass
class UcsDiff:
    entity: str     # Wires / Splices / Multicores
    key: str        # WireName / SpliceName / MulticoreCircuitCode
    kind: str       # MISSING_IN_UCS2 / EXTRA_IN_UCS2 / VALUE_MISMATCH
    field: str | None
    ucs1_value: Any = None
    ucs2_value: Any = None
    message: str = ""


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


def _effective_color2_wire(w: Dict[str, Any]) -> str:
    # same idea as CS validation
    c1 = _norm(w.get("Color1"))
    c2 = _norm(w.get("Color2"))
    c3 = _norm(w.get("Color3"))
    return c3 or c2 or c1


def _index(rows: List[Dict[str, Any]], key_field: str) -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for r in rows:
        k = _norm(r.get(key_field))
        if k:
            out[k] = r
    return out


def _compare_fields(
    entity: str,
    key: str,
    a: Dict[str, Any],
    b: Dict[str, Any],
    mapping: List[Tuple[str, str]],
) -> List[UcsDiff]:
    diffs: List[UcsDiff] = []
    for f1, f2 in mapping:
        v1 = a.get(f1)
        v2 = b.get(f2)
        if _norm(v1) != _norm(v2):
            diffs.append(
                UcsDiff(
                    entity=entity,
                    key=key,
                    kind="VALUE_MISMATCH",
                    field=f1,
                    ucs1_value=v1,
                    ucs2_value=v2,
                    message=f"{entity} {key}: '{f1}' mismatch",
                )
            )
    return diffs


def compare_ucs(ucs1: Dict[str, Any], ucs2: Dict[str, Any]) -> List[UcsDiff]:
    """
    Function 2:
    Compare 2 UCS parsed dicts.
    Returns list of diffs (missing/extra/mismatch).
    """
    diffs: List[UcsDiff] = []

    # ---------------- WIRES ----------------
    a = _index(ucs1.get("wires", []), "WireName")
    b = _index(ucs2.get("wires", []), "WireName")

    for k in a.keys():
        if k not in b:
            diffs.append(UcsDiff("Wires", k, "MISSING_IN_UCS2", None, message="Wire exists in UCS1 but missing in UCS2"))
    for k in b.keys():
        if k not in a:
            diffs.append(UcsDiff("Wires", k, "EXTRA_IN_UCS2", None, message="Wire exists in UCS2 but not in UCS1"))

    wire_map = [
        ("Family", "Family"),
        ("WireEPN", "WireEPN"),
        ("WireLength", "WireLength"),
        ("Type", "Type"),
        ("CrossSection", "CrossSection"),
        ("TerminalEPN_A", "TerminalEPN_A"),
        ("StripLength_A", "StripLength_A"),
        ("Seal_A", "Seal_A"),
        ("Remark_A", "Remark_A"),
        ("TerminalEPN_B", "TerminalEPN_B"),
        ("StripLength_B", "StripLength_B"),
        ("Seal_B", "Seal_B"),
        ("Remark_B", "Remark_B"),
        ("DoublingSpliceName_A", "DoublingSpliceName_A"),
        ("DoublingSpliceType_A", "DoublingSpliceType_A"),
        ("DoublingSpliceName_B", "DoublingSpliceName_B"),
        ("DoublingSpliceType_B", "DoublingSpliceType_B"),
        ("Process12", "Process12"),
    ]

    for k in a.keys():
        if k in b:
            diffs.extend(_compare_fields("Wires", k, a[k], b[k], wire_map))

            # Special: Color_2 effective (handles empty Color2 when same as Color1)
            c2a = _effective_color2_wire(a[k])
            c2b = _effective_color2_wire(b[k])
            if _norm(c2a) != _norm(c2b):
                diffs.append(UcsDiff("Wires", k, "VALUE_MISMATCH", "Color2_effective", c2a, c2b, "Effective Color2 mismatch"))

    # ---------------- SPLICES ----------------
    a = _index(ucs1.get("splices", []), "SpliceName")
    b = _index(ucs2.get("splices", []), "SpliceName")

    for k in a.keys():
        if k not in b:
            diffs.append(UcsDiff("Splices", k, "MISSING_IN_UCS2", None, message="Splice exists in UCS1 but missing in UCS2"))
    for k in b.keys():
        if k not in a:
            diffs.append(UcsDiff("Splices", k, "EXTRA_IN_UCS2", None, message="Splice exists in UCS2 but not in UCS1"))

    splice_map = [
        ("Family", "Family"),
        ("SplicePartNumber", "SplicePartNumber"),
        ("PackageQty", "PackageQty"),
        ("Remarks", "Remarks"),
        ("LeftSection", "LeftSection"),
        ("RightSection", "RightSection"),
        ("TotalSection", "TotalSection"),
        ("QtyWiresLeft", "QtyWiresLeft"),
        ("QtyWiresRight", "QtyWiresRight"),
    ]

    for k in a.keys():
        if k in b:
            diffs.extend(_compare_fields("Splices", k, a[k], b[k], splice_map))

            # assignments list compare (order-sensitive)
            as1 = a[k].get("Assignments", [])
            as2 = b[k].get("Assignments", [])
            if [ _norm(x) for x in as1 ] != [ _norm(x) for x in as2 ]:
                diffs.append(UcsDiff("Splices", k, "VALUE_MISMATCH", "Assignments", as1, as2, "Assignments mismatch"))

    # ---------------- MULTICORES ----------------
    a = _index(ucs1.get("multicores", []), "MulticoreCircuitCode")
    b = _index(ucs2.get("multicores", []), "MulticoreCircuitCode")

    for k in a.keys():
        if k not in b:
            diffs.append(UcsDiff("Multicores", k, "MISSING_IN_UCS2", None, message="Multicore exists in UCS1 but missing in UCS2"))
    for k in b.keys():
        if k not in a:
            diffs.append(UcsDiff("Multicores", k, "EXTRA_IN_UCS2", None, message="Multicore exists in UCS2 but not in UCS1"))

    mc_map = [
        ("Family", "Family"),
        ("WirePartNumber", "WirePartNumber"),
        ("PackageQty", "PackageQty"),
        ("WireLength", "WireLength"),
        ("ACutBack", "ACutBack"),
        ("BCutBack", "BCutBack"),
        ("ARemarks", "ARemarks"),
        ("BRemarks", "BRemarks"),
        ("QtyInnerWires", "QtyInnerWires"),
    ]

    for k in a.keys():
        if k in b:
            diffs.extend(_compare_fields("Multicores", k, a[k], b[k], mc_map))

            inner1 = a[k].get("Assignments", [])
            inner2 = b[k].get("Assignments", [])
            if [ _norm(x) for x in inner1 ] != [ _norm(x) for x in inner2 ]:
                diffs.append(UcsDiff("Multicores", k, "VALUE_MISMATCH", "Assignments", inner1, inner2, "Inner wires mismatch"))

    return diffs
