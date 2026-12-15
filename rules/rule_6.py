from __future__ import annotations
from typing import Any, Dict, List, Dict as TDict
from engine.rule_result import RuleIssue
from rules._rule_utils import s, f, add_missing_data_info

RULE_ID = "R06"
DESCRIPTION = "Twisted multicore: inner lengths must be equal"

def check(data: Dict[str, Any], mode: str = "ucs") -> List[RuleIssue]:
    multicores = data.get("multicores", [])
    if not multicores:
        return add_missing_data_info(RULE_ID, "No multicores found.")

    # If your structures do not expose inner wires lengths, we cannot validate.
    # We'll check only when a list like InnerLengths exists.
    issues: List[RuleIssue] = []
    for idx, row in enumerate(multicores, start=1):
        if not isinstance(row, dict):
            continue
        key = s(row.get("MulticoreCircuitCode") or row.get("Multicore") or f"ROW_{idx}")
        inner = row.get("InnerLengths") or row.get("inner_lengths")
        if inner is None:
            continue
        vals = [f(x) for x in inner]
        vals = [x for x in vals if x is not None]
        if len(vals) >= 2 and (max(vals) - min(vals)) > 0.01:
            issues.append(RuleIssue(RULE_ID, key, "WARNING",
                                    "Inner lengths are not uniform",
                                    "Twisted multicore inner wires must have equal lengths.",
                                    sheet="Multicores"))
    if not issues:
        # If we never had InnerLengths field, return INFO so you know reader needs enhancement
        if all((not isinstance(r, dict) or ("InnerLengths" not in r and "inner_lengths" not in r)) for r in multicores):
            return add_missing_data_info(RULE_ID, "Need inner wire lengths per multicore (not currently exposed).")
    return issues
