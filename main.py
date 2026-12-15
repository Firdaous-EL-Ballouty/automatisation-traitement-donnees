from readers.cs_reader import read_cs_excel_all_sheets, get_sheet

cs_path = r"TON_FICHIER_CS.xlsx"

sheets_rows, meta = read_cs_excel_all_sheets(cs_path)

print("Sheets:", meta["sheet_names"])
for sh in meta["sheet_names"]:
    print(f"\n--- {sh} ---")
    print("Rows:", meta["row_count_by_sheet"][sh])
    print("Cols:", meta["columns_by_sheet"][sh][:30])

h_sheet = get_sheet(sheets_rows, "H")
print("\nH sheet found:", h_sheet is not None)
