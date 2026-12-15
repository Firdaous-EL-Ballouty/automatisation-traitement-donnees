# functions/compare_ucs_batch.py
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple, Dict


@dataclass(frozen=True)
class MatchedPair:
    key: str
    old_path: str
    new_path: str


def _normalize_title(stem: str) -> str:
    """
    Normalise le titre de fichier pour apparier OLD/NEW.
    Même logique que les scripts classiques:
    - enlever les suffixes " - Copie", " - Copy", "(Copie)", "(Copy)", "_Copie", "_Copy"
    - si " - " existe, garder la partie gauche
    """
    s = stem.strip()

    low = s.lower()
    # enlever suffixes copy/copie
    for suf in [" - copie", " - copy", " (copie)", " (copy)", "_copie", "_copy"]:
        if low.endswith(suf):
            s = s[: -len(suf)].strip()
            break

    # si le nom contient " - " (ex: "ABC - REV1"), on garde le titre principal
    if " - " in s:
        s = s.split(" - ")[0].strip()

    return s


def _key_from_path(p: str) -> str:
    return _normalize_title(Path(p).stem)


def match_files(old_files: List[str], new_files: List[str]) -> Tuple[List[MatchedPair], List[str], List[str]]:
    """
    Appariement OLD/NEW par key (issue du titre/filename).
    Gère aussi les doublons: si plusieurs OLD ont la même key, on paire par ordre.
    """
    old_map: Dict[str, List[str]] = {}
    new_map: Dict[str, List[str]] = {}

    for p in old_files:
        old_map.setdefault(_key_from_path(p), []).append(p)
    for p in new_files:
        new_map.setdefault(_key_from_path(p), []).append(p)

    keys = sorted(set(old_map.keys()) | set(new_map.keys()))

    pairs: List[MatchedPair] = []
    unmatched_old: List[str] = []
    unmatched_new: List[str] = []

    for k in keys:
        olds = old_map.get(k, [])
        news = new_map.get(k, [])
        n = min(len(olds), len(news))

        for i in range(n):
            pairs.append(MatchedPair(key=k, old_path=olds[i], new_path=news[i]))

        for i in range(n, len(olds)):
            unmatched_old.append(olds[i])

        for i in range(n, len(news)):
            unmatched_new.append(news[i])

    return pairs, unmatched_old, unmatched_new


def write_text_report(
    output_dir: str,
    pairs: List[MatchedPair],
    unmatched_old: List[str],
    unmatched_new: List[str],
    report_name: str = "UCS_COMPARE_BATCH_REPORT.txt",
) -> str:
    out = Path(output_dir) / report_name
    lines: List[str] = []
    lines.append("UCS BATCH COMPARISON REPORT")
    lines.append("=" * 50)
    lines.append("")
    lines.append(f"Pairs compared: {len(pairs)}")
    lines.append("")

    for p in pairs:
        lines.append(f"- KEY: {p.key}")
        lines.append(f"  OLD: {Path(p.old_path).name}")
        lines.append(f"  NEW: {Path(p.new_path).name}")
        lines.append("")

    lines.append("=" * 50)
    lines.append(f"Unmatched OLD files: {len(unmatched_old)}")
    for f in unmatched_old:
        lines.append(f"- {Path(f).name}")
    lines.append("")
    lines.append(f"Unmatched NEW files: {len(unmatched_new)}")
    for f in unmatched_new:
        lines.append(f"- {Path(f).name}")
    lines.append("")

    out.write_text("\n".join(lines), encoding="utf-8")
    return str(out)
