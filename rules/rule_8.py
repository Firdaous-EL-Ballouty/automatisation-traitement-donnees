# rules/rule_8.py
from __future__ import annotations

from typing import Any, Dict, List
from engine.rule_result import RuleIssue
from rules._rule_utils import add_missing_data_info

RULE_ID = "R08"
DESCRIPTION = "Derivatives / penetrations format in multicores"

def check(data: Dict[str, Any], mode: str = "ucs") -> List[RuleIssue]:
    """
    Rule 8:
    - Checks format of derivatives / penetrations in multicores
    - Requires specific columns which are not present in UCS_Compare CS nor UCS
    """
    return add_missing_data_info(
        RULE_ID,
        "Derivative / penetration fields are not present in current UCS/CS readers."
    )
