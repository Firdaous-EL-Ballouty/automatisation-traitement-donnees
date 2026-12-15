# export/excel_export.py
from __future__ import annotations

from typing import Any, Dict, List
import pandas as pd
from openpyxl.utils import get_column_letter


def _write_sheet(writer: pd.ExcelWriter, sheet_name: str, rows: List[dict], template_cols: List[str] | None = None):
    """
    Write sheet with:
      - empty first row (startrow=1)
      - header on row 2
      - AutoFilter enabled like in the reference CS
    """
    if template_cols is None:
        df = pd.DataFrame(rows)
    else:
        fixed_rows = [{c: r.get(c, None) for c in template_cols} for r in rows]
        df = pd.DataFrame(fixed_rows, columns=template_cols)

    # Write with empty row 1, header row = 2
    df.to_excel(writer, sheet_name=sheet_name, index=False, startrow=1)

    # Add AutoFilter (openpyxl)
    ws = writer.sheets[sheet_name]

    # If there are no columns, nothing to filter
    if df.shape[1] == 0:
        return

    header_row = 2  # because startrow=1 => header at row 2
    last_col = get_column_letter(df.shape[1])

    # last row includes header + data rows
    last_row = header_row + len(df)

    ws.auto_filter.ref = f"A{header_row}:{last_col}{last_row}"




def export_cs_generated(
    output_path: str,
    generated: Dict[str, Any],
    cs_template: Dict[str, Any],
):
    """
    Export generated CS into an Excel with same sheets and same columns order as template.
    """
    # template columns from first row keys (already unique + correct)
    wires_cols = list(cs_template["wires"][0].keys()) if cs_template.get("wires") else None
    sp_cols = list(cs_template["splices"][0].keys()) if cs_template.get("splices") else None
    mc_cols = list(cs_template["multicores"][0].keys()) if cs_template.get("multicores") else None

    # Tubes/Doublings may be empty, keep empty sheets with no columns
    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        _write_sheet(writer, "Wires", generated.get("Wires", []), wires_cols)
        _write_sheet(writer, "Tubes", generated.get("Tubes", []), None)
        _write_sheet(writer, "Splices", generated.get("Splices", []), sp_cols)
        _write_sheet(writer, "Multicores", generated.get("Multicores", []), mc_cols)
        _write_sheet(writer, "Doublings", generated.get("Doublings", []), None)
