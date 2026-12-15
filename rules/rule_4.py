from __future__ import annotations
from typing import Any, Dict, List
from engine.rule_result import RuleIssue
from rules._rule_utils import add_missing_data_info

RULE_ID = "R04"
DESCRIPTION = "UCS and CS extracted on the same day"

def check(data: Dict[str, Any], mode: str = "ucs") -> List[RuleIssue]:
    # This rule needs BOTH file dates -> belongs more to validate_ucs_cs function (FCT4).
    return add_missing_data_info(RULE_ID, "Rule requires UCS file date + CS file date (handled in UCS↔CS validation).")
