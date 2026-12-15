from __future__ import annotations
from typing import Any, Dict, List
from engine.rule_result import RuleIssue
from rules._rule_utils import s, f, add_missing_data_info

RULE_ID = "R10"
DESCRIPTION = "Min distance splices on same wire 150mm + wires length 100mm flagged"

def check(data: Dict[str, Any], mode: str = "ucs") -> List[RuleIssue]:
    wires = data.get("wires", [])
    if not wires:
        return add_missing_data_info(RULE_ID, "No wires found.")

    issues: List[RuleIssue] = []

    # Part 1: wires length around 100mm
    for idx, row in enumerate(wires, start=1):
        if not isinstance(row, dict):
            continue
        key = s(row.get("WireName") if mode=="ucs" else row.get("Wire name")) or f"ROW_{idx}"
        length = f(row.get("WireLength") if mode=="ucs" else row.get("Length"))
        if length is not None and length <= 100:
            issues.append(RuleIssue(RULE_ID, key, "WARNING",
                                    "Wire length <= 100mm",
                                    "Wires with 100mm should be investigated.", sheet="Wires",
                                    field="Length", ucs_value=length, expected="> 100"))

    # Part 2: distance between two splices on same wire needs splice position info (not exposed)
    # If your CS/UCS contains splice positions/cutbacks per wire, implement here.
    return issues
