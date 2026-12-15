from __future__ import annotations
from typing import Any, Dict, List, Optional, Tuple
from engine.rule_result import RuleIssue

def s(v: Any) -> str:
    return "" if v is None else str(v).strip()

def is_blank(v: Any) -> bool:
    return s(v) == ""

def f(v: Any) -> Optional[float]:
    try:
        sv = s(v)
        return None if sv == "" else float(sv)
    except Exception:
        return None

def add_missing_data_info(rule_id: str, msg: str) -> List[RuleIssue]:
    return [RuleIssue(rule=rule_id, line="GLOBAL", criticality="INFO",
                      message="Not enough data to evaluate rule",
                      explanation=msg)]
