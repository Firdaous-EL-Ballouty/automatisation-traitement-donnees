from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font
from datetime import datetime

# Styles (ARGB format)
FILL_OK = PatternFill(start_color="FFC6EFCE", end_color="FFC6EFCE", fill_type="solid")
FILL_WARNING = PatternFill(start_color="FFFFEB9C", end_color="FFFFEB9C", fill_type="solid")
FILL_ERROR = PatternFill(start_color="FFFFC7CE", end_color="FFFFC7CE", fill_type="solid")


FONT_BOLD = Font(bold=True)


def export_results_to_excel(results, summary, global_status, filepath,
                            cs_name="UNKNOWN_CS",
                            tool_version="v1.0"):
    wb = Workbook()

    # =====================
    # Sheet 1 : SUMMARY
    # =====================
    ws_summary = wb.active
    ws_summary.title = "Summary"

    ws_summary["A1"] = "CS Name"
    ws_summary["B1"] = cs_name
    ws_summary["A2"] = "Date"
    ws_summary["B2"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    ws_summary["A3"] = "Tool Version"
    ws_summary["B3"] = tool_version

    ws_summary["A5"] = "Status"
    ws_summary["B5"] = "Count"
    ws_summary["A5"].font = FONT_BOLD
    ws_summary["B5"].font = FONT_BOLD

    ws_summary.append(["OK", summary["OK"]])
    ws_summary.append(["WARNING", summary["WARNING"]])
    ws_summary.append(["ERROR", summary["ERROR"]])

    ws_summary.append([])
    ws_summary.append(["Global CS Status", global_status])
    ws_summary["A10"].font = FONT_BOLD

    # Color global status
    cell_status = ws_summary["B10"]
    if global_status == "OK":
        cell_status.fill = FILL_OK
    elif global_status == "WARNING":
        cell_status.fill = FILL_WARNING
    else:
        cell_status.fill = FILL_ERROR

    # =====================
    # Sheet 2 : RESULTS
    # =====================
    ws_results = wb.create_sheet(title="Results")

    headers = ["rule_id", "status", "message", "element_id"]
    ws_results.append(headers)

    for col in range(1, len(headers) + 1):
        ws_results.cell(row=1, column=col).font = FONT_BOLD

    for r in results:
        ws_results.append([
            r.rule_id,
            r.status,
            r.message,
            r.element_id
        ])

        row_idx = ws_results.max_row
        status_cell = ws_results.cell(row=row_idx, column=2)

        if r.status == "OK":
            status_cell.fill = FILL_OK
        elif r.status == "WARNING":
            status_cell.fill = FILL_WARNING
        elif r.status == "ERROR":
            status_cell.fill = FILL_ERROR

    wb.save(filepath)

    # =====================
    # FINAL TOUCHES (PRO)
    # =====================

    # Auto-adjust column width
    for ws in [ws_summary, ws_results]:
        for column_cells in ws.columns:
            max_length = 0
            column_letter = column_cells[0].column_letter
            for cell in column_cells:
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))
            ws.column_dimensions[column_letter].width = max_length + 3

    # Freeze header row in Results
    ws_results.freeze_panes = "A2"

    # Enable filters in Results
    ws_results.auto_filter.ref = ws_results.dimensions
