# test_compare_ucs_batch.py
from __future__ import annotations

from pathlib import Path

from readers.ucs_reader import read_ucs
from export.ucs_compare_excel import export_ucs_compare_like_vba
from functions.compare_ucs_batch import match_files, write_text_report


def compare_ucs_batch(old_files, new_files, output_dir):
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    pairs, unmatched_old, unmatched_new = match_files(old_files, new_files)

    # on génère un Excel par paire (format VBA)
    for p in pairs:
        ucs_old = read_ucs(p.old_path)
        ucs_new = read_ucs(p.new_path)

        out_xlsx = Path(output_dir) / f"{p.key}_UCS_COMPARE.xlsx"

        export_ucs_compare_like_vba(
            out_path=str(out_xlsx),
            ucs_old=ucs_old,
            ucs_new=ucs_new,
            old_name=Path(p.old_path).name,
            new_name=Path(p.new_path).name,
        )
        print("Generated:", out_xlsx.name)

    # rapport texte pour les fichiers restants
    report_path = write_text_report(output_dir, pairs, unmatched_old, unmatched_new)
    print("Report:", Path(report_path).name)


if __name__ == "__main__":
    old_files = [
        r"C:\Firdaous\pro\Stage\docs\V8E2-14334-ZLA_2.ucs",
        # ajoute d’autres OLD ici
    ]
    new_files = [
        r"C:\Firdaous\pro\Stage\docs\Nouveau dossier\V8E2-14334-ZLA_2 - Copie.ucs",
        # ajoute d’autres NEW ici
    ]

    output_dir = r"C:\Firdaous\pro\Stage 2\ucs_cs_tool_v2\out_batch_compare"
    compare_ucs_batch(old_files, new_files, output_dir)