from readers.ucs_reader import read_ucs
from readers.cs_reader import read_cs_ucscmp
from functions.check_cdc import check_cdc
from export.cdc_export import export_cdc_report_xlsx

def main():
    ucs_path = r"C:\Firdaous\pro\Stage\docs\V8E2-14334-ZLA_2.ucs"
    cs_path = r"C:\Firdaous\pro\Stage\docs\V8E2-14334-ZLA_2.cs (from UCS_Cmpare).xlsx"

    # UCS
    ucs = read_ucs(ucs_path)
    ucs_issues, ucs_stats = check_cdc(ucs, mode="ucs")
    export_cdc_report_xlsx(
        r"C:\Firdaous\pro\Stage 2\ucs_cs_tool_v2\CDC_UCS_REPORT.xlsx",
        ucs_issues,
        ucs_stats
    )
    print("UCS issues:", len(ucs_issues))

    # CS
    cs, meta = read_cs_ucscmp(cs_path)
    cs_issues, cs_stats = check_cdc(cs, mode="cs")
    export_cdc_report_xlsx(
        r"C:\Firdaous\pro\Stage 2\ucs_cs_tool_v2\CDC_CS_REPORT.xlsx",
        cs_issues,
        cs_stats
    )
    print("CS issues:", len(cs_issues))

if __name__ == "__main__":
    main()