from __future__ import annotations
from typing import Any, Dict, List
from engine.rule_result import RuleIssue
from rules._rule_utils import add_missing_data_info

RULE_ID = "R15"
DESCRIPTION = "End splices at branches not called"

def check(data: Dict[str, Any], mode: str = "ucs") -> List[RuleIssue]:
    return add_missing_data_info(RULE_ID, "Needs branch/end splice detection data (not exposed yet).")
