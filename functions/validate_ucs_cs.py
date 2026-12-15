# functions/validate_ucs_cs.py
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Tuple


@dataclass
class DiffItem:
    sheet: str
    key: str
    kind: str               # MISSING_IN_CS / EXTRA_IN_CS / VALUE_MISMATCH
    field: str | None
    ucs_value: Any = None
    cs_value: Any = None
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


def _to_int(v: Any) -> int | None:
    s = _norm(v)
    if not s:
        return None
    try:
        return int(float(s))
    except Exception:
        return None


def _strip_ucs_to_cs_mm(ucs_strip: Any) -> float | None:
    """
    UCS strip is in 0.1 mm -> divide by 10 to match CS mm.
    """
    x = _to_float(ucs_strip)
    if x is None:
        return None
    return x / 10.0


def _csa_ucs_to_cs(ucs_csa: Any) -> float | None:
    """
    UCS splice CSA seems in hundredths:
      70  -> 0.7
      35  -> 0.35
      150 -> 1.5
    => divide by 100 to match CS
    """
    x = _to_float(ucs_csa)
    if x is None:
        return None
    return x / 100.0


def _effective_color2_from_ucs(u_wire: Dict[str, Any]) -> str:
    """
    CS Color_2 is derived like:
      Color3 (stripe) > Color2 > Color1
    """
    c1 = _norm(u_wire.get("Color1"))
    c2 = _norm(u_wire.get("Color2"))
    c3 = _norm(u_wire.get("Color3"))
    return c3 or c2 or c1


def _index_by(rows: List[Dict[str, Any]], key_field: str) -> Dict[str, Dict[str, Any]]:
    idx: Dict[str, Dict[str, Any]] = {}
    for r in rows:
        k = _norm(r.get(key_field))
        if k:
            idx[k] = r
    return idx


def _compare_rows(
    sheet: str,
    key: str,
    u: Dict[str, Any],
    c: Dict[str, Any],
    mapping: List[Tuple[str, str]],
) -> List[DiffItem]:
    diffs: List[DiffItem] = []
    for u_field, c_field in mapping:
        uv = u.get(u_field)
        cv = c.get(c_field)
        if _norm(uv) != _norm(cv):
            diffs.append(
                DiffItem(
                    sheet=sheet,
                    key=key,
                    kind="VALUE_MISMATCH",
                    field=c_field,
                    ucs_value=uv,
                    cs_value=cv,
                    message=f"{sheet} {key}: '{c_field}' mismatch",
                )
            )
    return diffs


def validate_ucs_vs_cs(ucs: Dict[str, Any], cs: Dict[str, Any]) -> List[DiffItem]:
    """
    Function 4:
    Validate CS corresponds to UCS (missing/extra/mismatch) with normalization rules.
    """
    diffs: List[DiffItem] = []

    # ---------- WIRES ----------
    ucs_wires = ucs.get("wires", [])
    cs_wires = cs.get("wires", [])

    u_idx = {_norm(w.get("WireName")): w for w in ucs_wires if _norm(w.get("WireName"))}
    c_idx = _index_by(cs_wires, "Wire name")

    for k in u_idx.keys():
        if k not in c_idx:
            diffs.append(DiffItem("Wires", k, "MISSING_IN_CS", None, message="Wire exists in UCS but missing in CS"))
    for k in c_idx.keys():
        if k not in u_idx:
            diffs.append(DiffItem("Wires", k, "EXTRA_IN_CS", None, message="Wire exists in CS but not in UCS"))

    wire_map = [
        ("Family", "Family"),
        ("WireEPN", "Wire EPN"),
        ("WireLength", "Length"),
        ("Color1", "Color_1"),
        ("Type", "Type"),
        ("TerminalEPN_A", 'Terminal "A"'),
        ("Seal_A", 'Seal "A"'),
        ("Remark_A", 'Remark "A"'),
        ("TerminalEPN_B", 'Terminal "B"'),
        ("Seal_B", 'Seal "B"'),
        # Remark "B" handled as special (only if CS filled)
    ]

    for k in u_idx.keys():
        if k in c_idx:
            diffs.extend(_compare_rows("Wires", k, u_idx[k], c_idx[k], wire_map))

            # Color_2 effective
            u_eff_c2 = _effective_color2_from_ucs(u_idx[k])
            cs_c2 = _norm(c_idx[k].get("Color_2"))
            if _norm(u_eff_c2) != cs_c2:
                diffs.append(
                    DiffItem(
                        sheet="Wires",
                        key=k,
                        kind="VALUE_MISMATCH",
                        field="Color_2",
                        ucs_value=u_eff_c2,
                        cs_value=cs_c2,
                        message="Effective Color_2 mismatch (Color3 > Color2 > Color1)",
                    )
                )

            # Strip A/B (UCS 0.1mm)
            u_sa = _strip_ucs_to_cs_mm(u_idx[k].get("StripLength_A"))
            c_sa = _to_float(c_idx[k].get('Strip "A"'))
            if (u_sa is not None or c_sa is not None) and (u_sa != c_sa):
                diffs.append(DiffItem("Wires", k, "VALUE_MISMATCH", 'Strip "A"', u_sa, c_sa, 'Strip "A" mismatch (UCS/10)'))

            u_sb = _strip_ucs_to_cs_mm(u_idx[k].get("StripLength_B"))
            c_sb = _to_float(c_idx[k].get('Strip "B"'))
            if (u_sb is not None or c_sb is not None) and (u_sb != c_sb):
                diffs.append(DiffItem("Wires", k, "VALUE_MISMATCH", 'Strip "B"', u_sb, c_sb, 'Strip "B" mismatch (UCS/10)'))

            # Remark "B" only if CS filled
            cs_rb = _norm(c_idx[k].get('Remark "B"'))
            ucs_rb = _norm(u_idx[k].get("Remark_B"))
            if cs_rb and (ucs_rb != cs_rb):
                diffs.append(DiffItem("Wires", k, "VALUE_MISMATCH", 'Remark "B"', ucs_rb, cs_rb, 'Remark "B" mismatch'))

    # ---------- SPLICES ----------
    ucs_sp = ucs.get("splices", [])
    cs_sp = cs.get("splices", [])

    u_idx = {_norm(s.get("SpliceName")): s for s in ucs_sp if _norm(s.get("SpliceName"))}
    c_idx = _index_by(cs_sp, "Splice name")

    for k in u_idx.keys():
        if k not in c_idx:
            diffs.append(DiffItem("Splices", k, "MISSING_IN_CS", None, message="Splice exists in UCS but missing in CS"))
    for k in c_idx.keys():
        if k not in u_idx:
            diffs.append(DiffItem("Splices", k, "EXTRA_IN_CS", None, message="Splice exists in CS but not in UCS"))

    splice_map = [
        ("Family", "Family"),
        ("SplicePartNumber", "Clip EPN"),
        ("PackageQty", "Batch"),
        ("Remarks", "Remarks"),
    ]

    for k in u_idx.keys():
        if k in c_idx:
            diffs.extend(_compare_rows("Splices", k, u_idx[k], c_idx[k], splice_map))

            # counts as int
            u_a = _to_int(u_idx[k].get("QtyWiresLeft"))
            c_a = _to_int(c_idx[k].get('Wires on side "A"'))
            if (u_a is not None or c_a is not None) and (u_a != c_a):
                diffs.append(DiffItem("Splices", k, "VALUE_MISMATCH", 'Wires on side "A"', u_a, c_a, 'Wires on side "A" mismatch'))

            u_b = _to_int(u_idx[k].get("QtyWiresRight"))
            c_b = _to_int(c_idx[k].get('Wires on side "B"'))
            if (u_b is not None or c_b is not None) and (u_b != c_b):
                diffs.append(DiffItem("Splices", k, "VALUE_MISMATCH", 'Wires on side "B"', u_b, c_b, 'Wires on side "B" mismatch'))

            # CSA normalized: UCS/100 vs CS
            uA = _csa_ucs_to_cs(u_idx[k].get("LeftSection"))
            uB = _csa_ucs_to_cs(u_idx[k].get("RightSection"))
            uT = _csa_ucs_to_cs(u_idx[k].get("TotalSection"))

            cA = _to_float(c_idx[k].get('Csa. "A"'))
            cB = _to_float(c_idx[k].get('Csa. "B"'))
            cT = _to_float(c_idx[k].get("Total CSA"))

            if (uA is not None or cA is not None) and (uA != cA):
                diffs.append(DiffItem("Splices", k, "VALUE_MISMATCH", 'Csa. "A"', uA, cA, 'CSA "A" mismatch (UCS/100)'))
            if (uB is not None or cB is not None) and (uB != cB):
                diffs.append(DiffItem("Splices", k, "VALUE_MISMATCH", 'Csa. "B"', uB, cB, 'CSA "B" mismatch (UCS/100)'))
            if (uT is not None or cT is not None) and (uT != cT):
                diffs.append(DiffItem("Splices", k, "VALUE_MISMATCH", "Total CSA", uT, cT, "Total CSA mismatch (UCS/100)"))

    # ---------- MULTICORES ----------
    ucs_mc = ucs.get("multicores", [])
    cs_mc = cs.get("multicores", [])

    u_idx = {_norm(m.get("MulticoreCircuitCode")): m for m in ucs_mc if _norm(m.get("MulticoreCircuitCode"))}
    c_idx = _index_by(cs_mc, "Multicore")

    for k in u_idx.keys():
        if k not in c_idx:
            diffs.append(DiffItem("Multicores", k, "MISSING_IN_CS", None, message="Multicore exists in UCS but missing in CS"))
    for k in c_idx.keys():
        if k not in u_idx:
            diffs.append(DiffItem("Multicores", k, "EXTRA_IN_CS", None, message="Multicore exists in CS but not in UCS"))

    mc_map = [
        ("Family", "Family"),
        ("WirePartNumber", "EPN"),
        ("PackageQty", "Batch"),
        ("WireLength", "Length"),
        ("ACutBack", 'Strip "A"'),
        ("BCutBack", 'Strip "B"'),
    ]

    for k in u_idx.keys():
        if k in c_idx:
            diffs.extend(_compare_rows("Multicores", k, u_idx[k], c_idx[k], mc_map))

    return diffs
