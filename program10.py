import re
class Variable:
    def __init__(self, name):
        self.name = name

    def __eq__(self, other):
        return isinstance(other, Variable) and self.name == other.name

    def __hash__(self):
        return hash(('Var', self.name))

    def __repr__(self):
        return self.name


class Constant:
    def __init__(self, name):
        self.name = name

    def __eq__(self, other):
        return isinstance(other, Constant) and self.name == other.name

    def __hash__(self):
        return hash(('Const', self.name))

    def __repr__(self):
        return self.name


class Compound:
    def __init__(self, name, args):
        self.name = name
        self.args = list(args)

    def __eq__(self, other):
        return (
            isinstance(other, Compound)
            and self.name == other.name
            and self.args == other.args
        )

    def __hash__(self):
        return hash(('Comp', self.name, tuple(self.args)))

    def __repr__(self):
        return f"{self.name}({', '.join(map(str, self.args))})"


def parse_expression(expr_str):
    """Parse an FOL predicate/term string into AST objects.
    Lowercase identifiers -> Variable; Capitalized identifiers -> Constant.
    """
    tokens = re.findall(r'[A-Za-z_][A-Za-z0-9_]*|||,', expr_str)
    pos = 0

    def parse():
        nonlocal pos
        token = tokens[pos]
        pos += 1

        if pos < len(tokens) and tokens[pos] == '(':
            pos += 1  # consume '('
            args = []
            if tokens[pos] != ')':
                while True:
                    args.append(parse())
                    if tokens[pos] == ',':
                        pos += 1  # consume ','
                    else:
                        break
            pos += 1  # consume ')'
            return Compound(token, args)

        if token[0].islower():
            return Variable(token)
        return Constant(token)

    return parse()


def parse_rule(rule_str):
    """Parse a rule string like 'Parent(x, y) ∧ Ancestor(y, z) -> Ancestor(x, z)'
    into (list_of_premise_ASTs, conclusion_AST).
    """
    normalized = rule_str.replace("→", "->").replace("∧", " AND ").replace("&", " AND ")
    lhs, rhs = normalized.split("->")
    premises = [parse_expression(p.strip()) for p in lhs.split(" AND ") if p.strip()]
    conclusion = parse_expression(rhs.strip())
    return premises, conclusion


def apply_substitution(expr, theta):
    if isinstance(expr, Variable):
        if expr in theta:
            return apply_substitution(theta[expr], theta)
        return expr
    elif isinstance(expr, Constant):
        return expr
    elif isinstance(expr, Compound):
        return Compound(expr.name, [apply_substitution(arg, theta) for arg in expr.args])
    return expr


def occurs(var, expr):
    if var == expr:
        return True
    if isinstance(expr, (Constant, Variable)):
        return False
    if isinstance(expr, Compound):
        return any(occurs(var, arg) for arg in expr.args)
    return False


def unify_asts(expr1, expr2):
    theta = {}
    equations = [(expr1, expr2)]

    while equations:
        s, t = equations.pop(0)
        s = apply_substitution(s, theta)
        t = apply_substitution(t, theta)

        if s == t:
            continue
        elif isinstance(s, Variable):
            if occurs(s, t):
                return None
            new_sub = {s: t}
            theta = {k: apply_substitution(v, new_sub) for k, v in theta.items()}
            theta[s] = t
            equations = [
                (apply_substitution(lhs, new_sub), apply_substitution(rhs, new_sub))
                for lhs, rhs in equations
            ]
        elif isinstance(t, Variable):
            if occurs(t, s):
                return None
            new_sub = {t: s}
            theta = {k: apply_substitution(v, new_sub) for k, v in theta.items()}
            theta[t] = s
            equations = [
                (apply_substitution(lhs, new_sub), apply_substitution(rhs, new_sub))
                for lhs, rhs in equations
            ]
        elif isinstance(s, Constant) and isinstance(t, Constant):
            return None
        elif (
            isinstance(s, Compound)
            and isinstance(t, Compound)
            and s.name == t.name
            and len(s.args) == len(t.args)
        ):
            for arg_s, arg_t in zip(s.args, t.args):
                equations.append((arg_s, arg_t))
        else:
            return None

    return theta


def compose_substitutions(theta, sigma):
    composed = {k: apply_substitution(v, sigma) for k, v in theta.items()}
    for k, v in sigma.items():
        if k not in composed:
            composed[k] = v
    return composed


def find_matches(premises, known_facts):
    substitutions = [{}]

    for premise in premises:
        updated_substitutions = []
        for theta in substitutions:
            premise1 = apply_substitution(premise, theta)
            for fact in known_facts:
                sigma = unify_asts(premise1, fact)
                if sigma is not None:
                    updated_substitutions.append(compose_substitutions(theta, sigma))
        substitutions = updated_substitutions
        if not substitutions:
            return []

    return substitutions


def forward_chain(fact_strs, rule_strs, query_str):
    known_facts = [parse_expression(f) for f in fact_strs]
    rules = [parse_rule(r) for r in rule_strs]
    query = parse_expression(query_str.rstrip("?"))

    # Check if query already matches an initial fact
    for fact in known_facts:
        if unify_asts(fact, query) is not None:
            print("PROVED")
            print("Reason: The query is already present in the initial knowledge base.")
            print(f"Known facts: {', '.join(map(str, known_facts))}")
            return True, known_facts

    derived_facts = []

    while True:
        new_fact_added = False

        for premises, conclusion_template in rules:
            substitutions = find_matches(premises, known_facts)
            for theta in substitutions:
                conclusion = apply_substitution(conclusion_template, theta)
                if conclusion not in known_facts:
                    known_facts.append(conclusion)
                    derived_facts.append(conclusion)
                    new_fact_added = True

                    if unify_asts(conclusion, query) is not None:
                        print("PROVED")
                        print(f"Derived facts: {', '.join(map(str, derived_facts))}")
                        return True, known_facts

        for fact in known_facts:
            if unify_asts(fact, query) is not None:
                print("PROVED")
                print(f"Derived facts: {', '.join(map(str, derived_facts))}")
                return True, known_facts

        if not new_fact_added:
            break

    print("NOT PROVED")
    print(f"Reason: No fact or rule in the knowledge base derives {query}.")
    if derived_facts:
        print(f"Derived facts before stopping: {', '.join(map(str, derived_facts))}")
    return False, known_facts


if __name__ == "__main__":
    # Main Knowledge Base Demonstration
    kb_facts = [
        "Human(Socrates)",
        "Human(Plato)",
        "Parent(John, Mary)",
        "Parent(Mary, Alice)"
    ]
    kb_rules = [
        "Human(x) -> Mortal(x)",
        "Parent(x, y) -> Ancestor(x, y)",
        "Parent(x, y) ∧ Ancestor(y, z) -> Ancestor(x, z)"
    ]

    print("=== Knowledge Base Demonstration: Query 1 (Mortal(Socrates)) ===")
    forward_chain(kb_facts, kb_rules, "Mortal(Socrates)")
    print("-" * 65 + "\n")

    print("=== Knowledge Base Demonstration: Query 2 (Ancestor(John, Alice)) ===")
    forward_chain(kb_facts, kb_rules, "Ancestor(John, Alice)")
    print("-" * 65 + "\n")

    # 5 Lab Test Cases
    test_cases = [
        (
            "Test Case 1: Query Derived Using One Rule",
            ["Human(Socrates)"],
            ["Human(x) -> Mortal(x)"],
            "Mortal(Socrates)"
        ),
        (
            "Test Case 2: Query Derived Using Two-Step Reasoning",
            ["Parent(John, Mary)"],
            ["Parent(x, y) -> Ancestor(x, y)"],
            "Ancestor(John, Mary)"
        ),
        (
            "Test Case 3: Query Derived Using Recursive Rule",
            ["Parent(John, Mary)", "Parent(Mary, Alice)"],
            [
                "Parent(x, y) -> Ancestor(x, y)",
                "Parent(x, y) ∧ Ancestor(y, z) -> Ancestor(x, z)"
            ],
            "Ancestor(John, Alice)"
        ),
        (
            "Test Case 4: Query Already Present as a Fact",
            ["Student(Ravi)", "Enrolled(Ravi)"],
            ["Student(x) -> Person(x)"],
            "Student(Ravi)"
        ),
        (
            "Test Case 5: Query Cannot Be Derived",
            ["Human(Plato)"],
            ["Human(x) -> Mortal(x)"],
            "Doctor(Plato)"
        ),
    ]

    for title, facts, rules, query in test_cases:
        print(f"=== {title} ===")
        print(f"Query: {query}")
        forward_chain(facts, rules, query)
        print("-" * 65 + "\n")
