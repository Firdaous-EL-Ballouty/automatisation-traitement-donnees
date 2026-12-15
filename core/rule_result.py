from dataclasses import dataclass

@dataclass
class RuleResult:
    rule_id: int
    status: str      # "OK", "WARNING", "ERROR"
    message: str
    element_id: str = ""
