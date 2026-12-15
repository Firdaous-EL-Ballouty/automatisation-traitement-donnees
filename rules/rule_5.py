from __future__ import annotations
from typing import Any, Dict, List
from engine.rule_result import RuleIssue
from rules._rule_utils import add_missing_data_info

RULE_ID = "R05"
DESCRIPTION = "Compare old vs new UCS for twist notes"

def check(data: Dict[str, Any], mode: str = "ucs") -> List[RuleIssue]:
    # Requires two UCS versions => belongs to Compare UCS (FCT2).
    return add_missing_data_info(RULE_ID, "Rule requires OLD+NEW UCS (handled in UCS compare).")
