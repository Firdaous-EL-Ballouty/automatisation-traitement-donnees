# export/cdc_export.py
from __future__ import annotations

from typing import List, Dict, Any
import pandas as pd
from engine.rule_result import RuleIssue


def export_cdc_report_xlsx(out_path: str, issues: List[RuleIssue], stats: Dict[str, Any]):
    # Sheet 1: Erreurs Détaillées
    rows = []
    for it in issues:
        rows.append({
            "Règle": it.rule,
            "Ligne": it.line,
            "Criticité": it.criticality,
            "Message": it.message,
            "Explication": it.explanation,
            "Feuille": it.sheet,
            "Champ": it.field,
            "Valeur": it.ucs_value,
            "Attendu": it.expected,
        })
    df_err = pd.DataFrame(rows)
    if df_err.empty:
        df_err = pd.DataFrame(columns=["Règle","Ligne","Criticité","Message","Explication","Feuille","Champ","Valeur","Attendu"])

    # Sheet 2: Statistiques
    counts = stats.get("counts", {})
    by_rule = stats.get("by_rule", {})
    total = stats.get("total", 0)

    df_stats = pd.DataFrame([
        ["TOTAL_ISSUES", total],
        ["ERROR", counts.get("ERROR", 0)],
        ["WARNING", counts.get("WARNING", 0)],
        ["INFO", counts.get("INFO", 0)],
    ], columns=["STATISTIQUES DE VALIDATION CDC", "Valeur"])

    df_by_rule = pd.DataFrame(
        [{"Règle": k, "Nb": v} for k, v in sorted(by_rule.items())]
    )

    with pd.ExcelWriter(out_path, engine="openpyxl") as writer:
        df_err.to_excel(writer, sheet_name="Erreurs Détaillées", index=False)
        df_stats.to_excel(writer, sheet_name="Statistiques", index=False)
        df_by_rule.to_excel(writer, sheet_name="Par Règle", index=False)
