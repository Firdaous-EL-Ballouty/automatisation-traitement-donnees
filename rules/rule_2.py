from __future__ import annotations
from typing import Any, Dict, List
from engine.rule_result import RuleIssue
from rules._rule_utils import s, is_blank, add_missing_data_info

RULE_ID = "R02"
DESCRIPTION = "Splices with missing heat shrink (CS only)"

def check(data: Dict[str, Any], mode: str = "ucs") -> List[RuleIssue]:
    if mode != "cs":
        return add_missing_data_info(RULE_ID, "Heat shrink info exists only in CS.")
    splices = data.get("splices", [])
    if not splices:
        return add_missing_data_info(RULE_ID, "CS splices sheet missing/empty.")

    issues: List[RuleIssue] = []
    # If your CS reader exposes a field like 'HeatShrink' / 'Seal' / 'Sleeve' / 'RBK', check it here.
    for idx, row in enumerate(splices, start=1):
        if not isinstance(row, dict):
            continue
        # placeholder common names
        hs = row.get("HeatShrink") or row.get("Heat shrink") or row.get("Sleeve")
        if hs is not None and is_blank(hs):
            issues.append(RuleIssue(
                rule=RULE_ID, line=s(row.get("Splice name") or row.get("SpliceName") or idx),
                criticality="WARNING", sheet="Splices",
                message="Missing heat shrink",
                explanation="Splice requires heat shrink (CS)."
            ))
    return issues
