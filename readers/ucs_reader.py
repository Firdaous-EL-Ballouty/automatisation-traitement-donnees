# readers/ucs_reader.py
from __future__ import annotations

from typing import Any, Dict, List, Optional
import os
import re


def _norm(v: Any) -> str:
    return "" if v is None else str(v).strip()


def _split_fields(payload: str) -> List[str]:
    """
    UCS records are fixed-width, but easiest safe split is: 2+ spaces.
    """
    return [p for p in re.split(r"\s{2,}", payload.rstrip()) if p != ""]


def _split_len_colors(s: str) -> Dict[str, str]:
    """
    Example: '1835YEGY' -> length=1835, colors=['YE','GY']
             '1650GN'   -> length=1650, colors=['GN']
             '1950WHGN' -> length=1950, colors=['WH','GN']
    """
    m = re.match(r"^(\d+)([A-Z]+)?$", _norm(s))
    if not m:
        return {"WireLength": "", "Color1": "", "Color2": "", "Color3": ""}
    length = m.group(1)
    col = m.group(2) or ""
    colors = [col[i:i+2] for i in range(0, len(col), 2)] if col else []
    return {
        "WireLength": length,
        "Color1": colors[0] if len(colors) > 0 else "",
        "Color2": colors[1] if len(colors) > 1 else "",
        "Color3": colors[2] if len(colors) > 2 else "",
    }


def _split_csa_type_terminal(s: str) -> Dict[str, str]:
    """
    Example: '035NE02914700' -> CrossSection=035, Type=N, TerminalEPN_A=E02914700
             '050N320263346' -> CrossSection=050, Type=N, TerminalEPN_A=320263346
    """
    s = _norm(s)
    if len(s) < 4:
        return {"CrossSection": "", "Type": "", "TerminalEPN_A": ""}
    return {
        "CrossSection": s[:3],
        "Type": s[3:4],
        "TerminalEPN_A": s[4:],
    }


def _looks_like_terminal(x: str) -> bool:
    x = _norm(x)
    if not x:
        return False
    # often like '0E02914700' or 'E02914700' or numeric-like with length
    if re.match(r"^0?[A-Z]\d{6,}$", x):
        return True
    return False


def _clean_terminal(x: str) -> str:
    x = _norm(x)
    # '0E02914700' -> 'E02914700'
    if len(x) >= 2 and x[0] == "0" and x[1].isalpha():
        return x[1:]
    return x


def read_ucs(path: str) -> Dict[str, Any]:
    wires: List[Dict[str, Any]] = []
    splices: List[Dict[str, Any]] = []
    multicores: List[Dict[str, Any]] = []

    meta: Dict[str, Any] = {
        "path": path,
        "filename": os.path.basename(path),
    }

    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for raw in f:
            line = raw.rstrip("\n")
            if not line.strip():
                continue

            rec = line[0]

            # ---- META lines ----
            if rec in ("A", "B"):
                # store full line for now (you can parse later if needed)
                meta.setdefault("header_lines", []).append(line)
                continue
            if rec == "Z":
                # ZEOF
                continue

            payload = line[1:]
            parts = _split_fields(payload)

            # ---- WIRES (C) ----
            if rec == "C":
                # expected core parts: Family, WireName, WireEPN, Len+Colors, Batch, CSA+Type+TermA, StripA, ...
                row: Dict[str, Any] = {"RecordType": "C"}

                row["Family"] = parts[0] if len(parts) > 0 else ""
                row["WireName"] = parts[1] if len(parts) > 1 else ""
                row["WireEPN"] = parts[2] if len(parts) > 2 else ""

                # length + colors packed
                lc = parts[3] if len(parts) > 3 else ""
                row.update(_split_len_colors(lc))

                row["PackageQty"] = parts[4] if len(parts) > 4 else ""

                # CSA+Type+TerminalA packed
                csa_term = parts[5] if len(parts) > 5 else ""
                row.update(_split_csa_type_terminal(csa_term))

                row["StripLength_A"] = parts[6] if len(parts) > 6 else ""

                # Now the rest is variable: may contain Terminal_B, Strip_B, SpliceName_B, SpliceType_B, flags
                rest = parts[7:] if len(parts) > 7 else []

                row["TerminalEPN_B"] = ""
                row["StripLength_B"] = ""
                row["DoublingSpliceName_B"] = ""
                row["DoublingSpliceType_B"] = ""
                row["AssignationsRaw"] = ""

                # last chunk often is flags (contains X or X with spaces)
                if rest:
                    row["AssignationsRaw"] = _norm(rest[-1])

                # Try parse terminalB / stripB / spliceB
                # Pattern examples:
                #  - CLN03C: 0, 150, S9LN03A, S, 0, flags
                #  - CPR208C: 0E02914700, 40, 0, flags
                tmp = rest[:-1] if len(rest) >= 2 else rest  # exclude flags
                # remove trailing single "0" placeholders
                tmp2 = [x for x in tmp if _norm(x) != ""]
                # assign by heuristic
                i = 0
                if i < len(tmp2) and _looks_like_terminal(tmp2[i]):
                    row["TerminalEPN_B"] = _clean_terminal(tmp2[i]); i += 1
                # next could be stripB
                if i < len(tmp2) and re.match(r"^\d+(\.\d+)?$", _norm(tmp2[i])):
                    # could be 150 or 40
                    # Heuristic: if already have Terminal_B then this is Strip_B else this might be placeholder -> still accept as Strip_B
                    row["StripLength_B"] = _norm(tmp2[i]); i += 1
                # next could be splice/doubling name + type
                if i < len(tmp2) and _norm(tmp2[i]).startswith("S"):
                    row["DoublingSpliceName_B"] = _norm(tmp2[i]); i += 1
                    if i < len(tmp2):
                        row["DoublingSpliceType_B"] = _norm(tmp2[i]); i += 1

                wires.append(row)
                continue

            # ---- SPLICES (E) ----
            if rec == "E":
                row: Dict[str, Any] = {"RecordType": "E"}

                # Expected: Family, SpliceName, PartNumber, Batch, LeftCSA, RightCSA, Combined(total+qtyA+qtyB+firstWire), then other wires, flags
                row["Family"] = parts[0] if len(parts) > 0 else ""
                row["SpliceName"] = parts[1] if len(parts) > 1 else ""
                row["SplicePartNumber"] = parts[2] if len(parts) > 2 else ""
                row["PackageQty"] = parts[3] if len(parts) > 3 else ""

                # sometimes Remarks is absent -> we set empty
                row["Remarks"] = ""

                row["LeftSection"] = parts[4] if len(parts) > 4 else ""
                row["RightSection"] = parts[5] if len(parts) > 5 else ""

                row["TotalSection"] = ""
                row["QtyWiresLeft"] = ""
                row["QtyWiresRight"] = ""
                row["Assignments"] = []
                row["Flags28"] = ""

                if len(parts) > 6:
                    combo = _norm(parts[6])
                    # total(3 digits) + qtyA(2) + qtyB(2) + wireName(rest)
                    m = re.match(r"^(\d{3})(\d{2})(\d{2})(.*)$", combo)
                    if m:
                        row["TotalSection"] = m.group(1)
                        row["QtyWiresLeft"] = m.group(2)
                        row["QtyWiresRight"] = m.group(3)
                        first_wire = _norm(m.group(4))
                        if first_wire:
                            row["Assignments"].append(first_wire)
                    else:
                        # fallback: keep raw
                        row["TotalSection"] = combo

                # remaining fields until last are assignments, last may be flags
                if len(parts) >= 2:
                    tail = parts[7:] if len(parts) > 7 else []
                    if tail:
                        row["Flags28"] = _norm(tail[-1])
                        assigns = tail[:-1]
                        for a in assigns:
                            aa = _norm(a)
                            if aa:
                                row["Assignments"].append(aa)

                splices.append(row)
                continue

            # ---- MULTICORES (F) ----
            if rec == "F":
                row: Dict[str, Any] = {"RecordType": "F"}

                # Expected: Family, MulticoreCircuitCode, WirePartNumber, 'Batch Length', ACutBack, BCutBack, ARemarks, BRemarks, 'Qty Inner + first', second, flags
                row["Family"] = parts[0] if len(parts) > 0 else ""
                row["MulticoreCircuitCode"] = parts[1] if len(parts) > 1 else ""
                row["WirePartNumber"] = parts[2] if len(parts) > 2 else ""

                # parts[3] looks like "100 1490" => PackageQty + WireLength
                batch_len = _norm(parts[3]) if len(parts) > 3 else ""
                bl = batch_len.split()
                row["PackageQty"] = bl[0] if len(bl) > 0 else ""
                row["WireLength"] = bl[1] if len(bl) > 1 else ""

                row["ACutBack"] = parts[4] if len(parts) > 4 else ""
                row["BCutBack"] = parts[5] if len(parts) > 5 else ""
                row["ARemarks"] = parts[6] if len(parts) > 6 else ""
                row["BRemarks"] = parts[7] if len(parts) > 7 else ""

                row["QtyInnerWires"] = ""
                row["Assignments"] = []
                row["Flags28"] = ""

                # After remarks, we usually have "2 VDB177H" then "VDB178H" then flags
                tail = parts[8:] if len(parts) > 8 else []
                if tail:
                    row["Flags28"] = _norm(tail[-1])
                    core_fields = tail[:-1]

                    if core_fields:
                        first = _norm(core_fields[0])
                        m = re.match(r"^(\d+)\s+(.*)$", first)
                        if m:
                            row["QtyInnerWires"] = m.group(1)
                            first_inner = _norm(m.group(2))
                            if first_inner:
                                row["Assignments"].append(first_inner)
                        else:
                            # maybe just qty or just inner
                            if first.isdigit():
                                row["QtyInnerWires"] = first
                            else:
                                row["Assignments"].append(first)

                    for x in core_fields[1:]:
                        xx = _norm(x)
                        if xx:
                            row["Assignments"].append(xx)

                multicores.append(row)
                continue

    return {
        "meta": meta,
        "wires": wires,
        "splices": splices,
        "multicores": multicores,
    }
