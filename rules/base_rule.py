# rules/base_rule.py

class Rule:
    id = 0
    name = "Base rule"

    def check(self):
        raise NotImplementedError("La règle doit implémenter check()")
