from __future__ import annotations
from typing import Any, Dict, List
from engine.rule_result import RuleIssue
from rules._rule_utils import add_missing_data_info

RULE_ID = "R16"
DESCRIPTION = "Identify wires with set path feature"

def check(data: Dict[str, Any], mode: str = "ucs") -> List[RuleIssue]:
    # Needs DSI / set-path flag per wire (not in current readers)
    return add_missing_data_info(RULE_ID, "Needs set-path feature flag (DSI) for wires (not exposed yet).")
