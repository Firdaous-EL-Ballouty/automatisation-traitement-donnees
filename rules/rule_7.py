from __future__ import annotations
from typing import Any, Dict, List
from engine.rule_result import RuleIssue
from rules._rule_utils import add_missing_data_info

RULE_ID = "R07"
DESCRIPTION = "Twisted multicore connectivity Node1-Node2"

def check(data: Dict[str, Any], mode: str = "ucs") -> List[RuleIssue]:
    return add_missing_data_info(RULE_ID, "Needs Node1/Node2 connector/splice info for multicores (not exposed yet).")
