# rules/rule_3.py
from __future__ import annotations
from typing import Any, Dict, List, Optional
from engine.rule_result import RuleIssue
from rules._rule_utils import s, f, is_blank

RULE_ID = "R03"
DESCRIPTION = "Wire specifications completeness"

def _get(row: Dict[str, Any], candidates: List[str]) -> Any:
    # try exact
    for k in candidates:
        if k in row:
            return row.get(k)
    # try normalized (ignore quotes/newlines)
    def norm(x: str) -> str:
        return x.lower().replace("\n", " ").replace('"', "").strip()
    nrow = {norm(k): k for k in row.keys()}
    for k in candidates:
        nk = norm(k)
        if nk in nrow:
            return row.get(nrow[nk])
    return None

def check(data: Dict[str, Any], mode: str = "ucs") -> List[RuleIssue]:
    wires = data.get("wires", [])
    issues: List[RuleIssue] = []
    if not wires:
        issues.append(RuleIssue(rule=RULE_ID, line="GLOBAL", criticality="ERROR",
                                message="No wires found", explanation="Wires section is empty.", sheet="Wires"))
        return issues

    for idx, row in enumerate(wires, start=1):
        if not isinstance(row, dict):
            continue

        if mode == "ucs":
            key = s(row.get("WireName") or f"ROW_{idx}")
            if is_blank(row.get("WireName")):
                issues.append(RuleIssue(RULE_ID, key, "ERROR", "Missing wire name",
                                        "WireName is mandatory.", sheet="Wires", field="WireName"))
            if is_blank(row.get("WireEPN")):
                issues.append(RuleIssue(RULE_ID, key, "ERROR", "Missing wire EPN",
                                        "WireEPN is mandatory.", sheet="Wires", field="WireEPN"))
            sa = f(row.get("StripLength_A"))
            if sa is not None and sa <= 0:
                issues.append(RuleIssue(RULE_ID, key, "WARNING", "Strip A invalid",
                                        "StripLength_A should be > 0.", sheet="Wires", field="StripLength_A",
                                        ucs_value=row.get("StripLength_A"), expected=">0"))

        else:
            # CS: accept multiple header variants
            wire_name = _get(row, ["Wire name", "WireName", "Wire Name"])
            wire_epn  = _get(row, ["Wire EPN", "WireEPN", "Wire epn"])
            strip_a   = _get(row, ['Strip "A"', 'Strip A', "Strip_A"])

            key = s(wire_name) or f"ROW_{idx}"

            if is_blank(wire_name):
                issues.append(RuleIssue(RULE_ID, key, "ERROR", "Missing wire name",
                                        'Column "Wire name" is mandatory.', sheet="Wires", field="Wire name"))
            if is_blank(wire_epn):
                issues.append(RuleIssue(RULE_ID, key, "ERROR", "Missing wire EPN",
                                        'Column "Wire EPN" is mandatory.', sheet="Wires", field="Wire EPN"))

            sa = f(strip_a)
            if sa is not None and sa <= 0:
                issues.append(RuleIssue(RULE_ID, key, "WARNING", 'Strip "A" invalid',
                                        'Strip "A" should be > 0.', sheet="Wires", field='Strip "A"',
                                        ucs_value=strip_a, expected=">0"))

    return issues