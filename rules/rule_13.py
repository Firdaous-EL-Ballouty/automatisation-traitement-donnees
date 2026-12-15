from __future__ import annotations
from typing import Any, Dict, List
from engine.rule_result import RuleIssue
from rules._rule_utils import add_missing_data_info

RULE_ID = "R13"
DESCRIPTION = "Cavity L/R errors"

def check(data: Dict[str, Any], mode: str = "ucs") -> List[RuleIssue]:
    return add_missing_data_info(RULE_ID, "Needs cavity L/R fields from CS (and mapping to UCS).")
