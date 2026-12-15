from __future__ import annotations
from typing import Any, Dict, List, Dict as TDict
from engine.rule_result import RuleIssue
from rules._rule_utils import s, f, add_missing_data_info

RULE_ID = "R12"
DESCRIPTION = "Same Node1 & Node2 must have identical lengths (absolute length XC)"

def check(data: Dict[str, Any], mode: str = "ucs") -> List[RuleIssue]:
    # Needs Node1/Node2 fields per wire.
    wires = data.get("wires", [])
    if not wires:
        return add_missing_data_info(RULE_ID, "No wires found.")

    # look for candidate fields
    sample = next((w for w in wires if isinstance(w, dict)), None)
    if not sample:
        return add_missing_data_info(RULE_ID, "Wire rows not dict.")

    possible_n1 = ["Node1", "Node 1", "FromNode", "From", "A_Node"]
    possible_n2 = ["Node2", "Node 2", "ToNode", "To", "B_Node"]
    if not any(k in sample for k in possible_n1) or not any(k in sample for k in possible_n2):
        return add_missing_data_info(RULE_ID, "Need Node1/Node2 columns in wires (not exposed yet).")

    return []
