# engine/rule_engine.py
from __future__ import annotations

import importlib
import inspect
from typing import Any, Dict, List, Tuple

from engine.rule_result import RuleIssue, normalize_criticality


def _load_rule_module(mod_path: str):
    return importlib.import_module(mod_path)


def _pick_callable(mod):
    for name in ("run", "check", "apply"):
        if hasattr(mod, name):
            return getattr(mod, name)
    raise AttributeError(f"Rule module {mod.__name__} must define run() or check() or apply()")


def _invoke(fn, data: Dict[str, Any], mode: str):
    """
    Supporte:
      fn(data)
      fn(data, mode)
      fn(data, *, mode=...)
    """
    try:
        sig = inspect.signature(fn)
        params = list(sig.parameters.values())

        # If it accepts 1 positional param -> call with data only
        # If it accepts >=2 positional -> call with (data, mode)
        # If it accepts **kwargs or has 'mode' kw-only -> call with kw
        has_var_kw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params)
        has_mode = "mode" in sig.parameters

        positional = [p for p in params if p.kind in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)]
        if len(positional) <= 1 and not has_var_kw and not has_mode:
            return fn(data)

        # Prefer keyword if 'mode' exists
        if has_mode or has_var_kw:
            return fn(data, mode=mode)

        return fn(data, mode)

    except TypeError:
        # fallback safe
        try:
            return fn(data, mode=mode)
        except TypeError:
            return fn(data)


def _to_rule_issues(mod, out) -> List[RuleIssue]:
    issues: List[RuleIssue] = []
    if out is None:
        return issues

    for item in out:
        if isinstance(item, RuleIssue):
            item.criticality = normalize_criticality(item.criticality)
            issues.append(item)
        elif isinstance(item, dict):
            issues.append(
                RuleIssue(
                    rule=str(item.get("rule", getattr(mod, "RULE_ID", mod.__name__))),
                    line=str(item.get("line", "GLOBAL")),
                    criticality=normalize_criticality(str(item.get("criticality", getattr(mod, "CRITICALITY", "ERROR")))),
                    message=str(item.get("message", "")),
                    explanation=str(item.get("explanation", "")),
                    sheet=str(item.get("sheet", "")),
                    field=str(item.get("field", "")),
                    ucs_value=item.get("ucs_value", None),
                    expected=item.get("expected", None),
                    extra=item.get("extra", None),
                )
            )
        else:
            issues.append(
                RuleIssue(
                    rule=str(getattr(mod, "RULE_ID", mod.__name__)),
                    line="GLOBAL",
                    criticality=normalize_criticality(str(getattr(mod, "CRITICALITY", "ERROR"))),
                    message=str(item),
                    explanation=str(getattr(mod, "DESCRIPTION", "")),
                )
            )

    return issues


def run_rules(mod_paths: List[str], data: Dict[str, Any], mode: str) -> Tuple[List[RuleIssue], Dict[str, Any]]:
    all_issues: List[RuleIssue] = []
    by_rule: Dict[str, int] = {}
    counts = {"ERROR": 0, "WARNING": 0, "INFO": 0}

    for mp in mod_paths:
        mod = _load_rule_module(mp)
        fn = _pick_callable(mod)
        out = _invoke(fn, data, mode)
        issues = _to_rule_issues(mod, out)

        for it in issues:
            all_issues.append(it)
            by_rule[it.rule] = by_rule.get(it.rule, 0) + 1
            counts[it.criticality] = counts.get(it.criticality, 0) + 1

    stats = {"counts": counts, "by_rule": by_rule, "total": len(all_issues)}
    return all_issues, stats


def default_rule_modules() -> List[str]:
    """
    Charge uniquement les rules qui existent réellement dans /rules.
    Ex: rule_1.py, rule_2.py ... rule_16.py
    """
    from pathlib import Path

    rules_dir = Path(__file__).resolve().parents[1] / "rules"
    mods: List[str] = []

    for p in sorted(rules_dir.glob("rule_*.py")):
        if p.name == "__init__.py":
            continue
        mods.append(f"rules.{p.stem}")  # ex: rules.rule_10

    return mods

