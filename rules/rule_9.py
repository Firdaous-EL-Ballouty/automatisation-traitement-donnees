from __future__ import annotations
from typing import Any, Dict, List
from engine.rule_result import RuleIssue
from rules._rule_utils import s, is_blank

RULE_ID = "R09"
DESCRIPTION = "Missing important multicore information (in-house, inner cores count)"

def check(data: Dict[str, Any], mode: str = "ucs") -> List[RuleIssue]:
    multicores = data.get("multicores", [])
    issues: List[RuleIssue] = []
    if not multicores:
        return [RuleIssue(RULE_ID, "GLOBAL", "INFO", "No multicores found",
                          "If project has multicores, this is unexpected.", sheet="Multicores")]

    for idx, row in enumerate(multicores, start=1):
        if not isinstance(row, dict):
            continue
        key = s(row.get("MulticoreCircuitCode") or row.get("Multicore") or f"ROW_{idx}")
        # Inner wires count
        cnt = row.get("QtyInnerWires") or row.get("Inner cores") or row.get("InnerCores")
        if cnt is not None and is_blank(cnt):
            issues.append(RuleIssue(RULE_ID, key, "WARNING",
                                    "Missing inner cores count",
                                    "Inner cores quantity is missing.", sheet="Multicores"))
    return issues
