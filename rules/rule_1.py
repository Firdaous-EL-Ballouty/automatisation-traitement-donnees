from __future__ import annotations
from typing import Any, Dict, List
from engine.rule_result import RuleIssue
from rules._rule_utils import s, f, is_blank, add_missing_data_info

RULE_ID = "R01"
DESCRIPTION = "Twist length vs inner wires ratio: inner/1.0316 = twist"

def check(data: Dict[str, Any], mode: str = "ucs") -> List[RuleIssue]:
    # Needs CS twist length + inner wires lengths (multicores)
    # If fields not present => INFO
    if mode == "cs":
        multicores = data.get("multicores", [])
        # Expect: Multicores rows contain twist length + inner wires lengths somewhere (not in your current CS model)
        # So we only warn if obvious fields exist.
        if not multicores:
            return add_missing_data_info(RULE_ID, "CS multicores sheet missing/empty.")
        return []  # TODO: implement when twist fields are available
    else:
        return add_missing_data_info(RULE_ID, "UCS alone cannot compute twist length (twist length is in CS).")

