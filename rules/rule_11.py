from __future__ import annotations
from typing import Any, Dict, List
from engine.rule_result import RuleIssue
from rules._rule_utils import add_missing_data_info

RULE_ID = "R11"
DESCRIPTION = "Naming consistency splices & tubes insulation (principal/extension)"

def check(data: Dict[str, Any], mode: str = "ucs") -> List[RuleIssue]:
    return add_missing_data_info(RULE_ID, "Requires extension/principal naming tables (not implemented yet).")
