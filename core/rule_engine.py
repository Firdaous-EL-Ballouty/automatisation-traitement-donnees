# core/rule_engine.py
from __future__ import annotations

import importlib
import os
import re
from typing import Callable, Iterable, List, Optional

from core.rule_result import RuleResult


RuleFn = Callable[..., List[RuleResult]]


class RuleEngine:
    """
    Loads rules from rules/rule_*.py.
    Each rule module must expose: check(...)
    """

    def __init__(self, rules_package: str = "rules"):
        self.rules_package = rules_package
        self.rules: List[tuple[int, RuleFn]] = []

    def register_rules(self, enabled_rule_ids: Optional[Iterable[int]] = None) -> None:
        enabled_set = set(enabled_rule_ids) if enabled_rule_ids is not None else None

        rules_dir = os.path.join(os.path.dirname(__file__), "..", self.rules_package)
        rules_dir = os.path.abspath(rules_dir)

        pattern = re.compile(r"^rule_(\d+)\.py$", re.IGNORECASE)

        found: List[tuple[int, str]] = []
        for fname in os.listdir(rules_dir):
            m = pattern.match(fname)
            if not m:
                continue
            rid = int(m.group(1))
            if enabled_set is not None and rid not in enabled_set:
                continue
            mod_name = f"{self.rules_package}.rule_{rid}"
            found.append((rid, mod_name))

        found.sort(key=lambda x: x[0])

        self.rules = []
        for rid, mod_name in found:
            mod = importlib.import_module(mod_name)
            if not hasattr(mod, "check"):
                continue
            fn = getattr(mod, "check")
            self.rules.append((rid, fn))

    def run(self, **context) -> List[RuleResult]:
        """
        context is passed to each rule.check(...) as keyword arguments.
        Typical context: ucs_data=..., cs_data=..., cdc=..., config=...
        """
        results: List[RuleResult] = []
        for rid, fn in self.rules:
            try:
                results.extend(fn(**context))
            except TypeError as e:
                # rule signature mismatch -> convert to ERROR result
                results.append(
                    RuleResult(
                        rule_id=rid,
                        status="ERROR",
                        message=f"Rule {rid} signature mismatch: {e}",
                        element_id=""
                    )
                )
        return results
