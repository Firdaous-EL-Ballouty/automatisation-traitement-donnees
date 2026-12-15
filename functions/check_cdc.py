# functions/check_cdc.py
from __future__ import annotations

from typing import Any, Dict, List, Tuple

from engine.rule_engine import run_rules, default_rule_modules
from engine.rule_result import RuleIssue


def check_cdc(data: Dict[str, Any], mode: str = "ucs") -> Tuple[List[RuleIssue], Dict[str, Any]]:
    """
    Fonction 5 (CDC):
      - mode="ucs" : data vient de read_ucs(...)
      - mode="cs"  : data vient de read_cs_ucscmp(...)

    Retour:
      issues: List[RuleIssue]
      stats: dict (counts + by_rule + total)
    """
    mod_paths = default_rule_modules()
    issues, stats = run_rules(mod_paths, data, mode)
    return issues, stats
