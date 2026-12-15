from __future__ import annotations
from typing import Any, Dict, List
from engine.rule_result import RuleIssue
from rules._rule_utils import add_missing_data_info

RULE_ID = "R14"
DESCRIPTION = "RBK heat shrink validation depending on splice type (2-sides/1-side)"

def check(data: Dict[str, Any], mode: str = "ucs") -> List[RuleIssue]:
    return add_missing_data_info(RULE_ID, "Needs splice type + RBK sleeve fields in CS (not exposed yet).")
