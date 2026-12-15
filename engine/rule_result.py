# engine/rule_result.py
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass
class RuleIssue:
    rule: str                 # ex: "R01"
    line: str                 # ex: WireName / SpliceName / row index / "GLOBAL"
    criticality: str          # "ERROR" | "WARNING" | "INFO"
    message: str              # message court
    explanation: str = ""     # détail / justification
    sheet: str = ""           # "Wires" / "Splices" / "Multicores" / "UCS"
    field: str = ""           # nom champ concerné (optionnel)
    ucs_value: Any = None     # valeur trouvée
    expected: Any = None      # valeur attendue
    extra: Optional[Dict[str, Any]] = None  # pour tout autre info


def normalize_criticality(x: str) -> str:
    x = (x or "").strip().upper()
    if x in {"E", "ERR", "ERROR"}:
        return "ERROR"
    if x in {"W", "WARN", "WARNING"}:
        return "WARNING"
    if x in {"I", "INFO"}:
        return "INFO"
    # default safe
    return "ERROR"
