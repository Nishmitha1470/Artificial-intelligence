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

    def __repr__(self):
        return f"{self.name}({', '.join(map(str, self.args))})"


def parse_expression(expr_str):
    """Parse a First-Order Logic expression string into AST objects.
    Convention: lowercase single-letter/starting identifiers without '(' are Variables;
    capitalized identifiers without '(' are Constants; identifiers followed by '(' are Compound terms/predicates.
    """
    tokens = re.findall(r'[A-Za-z_][A-Za-z0-9_]*|||,', expr_str)
    pos = 0

    def parse():
        nonlocal pos
        token = tokens[pos]
        pos += 1

        # Compound term / predicate: Name(arg1, arg2, ...)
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

        # Variable (starts with lowercase) vs Constant (starts with uppercase)
        if token[0].islower():
            return Variable(token)
        return Constant(token)

    return parse()


def apply_substitution(expr, theta):
    """Replace every variable in expression using theta until no further replacement is possible."""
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
    """Check whether variable occurs anywhere inside expression."""
    if var == expr:
        return True
    if isinstance(expr, (Constant, Variable)):
        return False
    if isinstance(expr, Compound):
        return any(occurs(var, arg) for arg in expr.args)
    return False


def unify(expr1_str, expr2_str):
    expr1 = parse_expression(expr1_str)
    expr2 = parse_expression(expr2_str)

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
                return "FAILURE"
            new_sub = {s: t}
            theta = {k: apply_substitution(v, new_sub) for k, v in theta.items()}
            theta[s] = t
            equations = [
                (apply_substitution(lhs, new_sub), apply_substitution(rhs, new_sub))
                for lhs, rhs in equations
            ]

        elif isinstance(t, Variable):
            if occurs(t, s):
                return "FAILURE"
            new_sub = {t: s}
            theta = {k: apply_substitution(v, new_sub) for k, v in theta.items()}
            theta[t] = s
            equations = [
                (apply_substitution(lhs, new_sub), apply_substitution(rhs, new_sub))
                for lhs, rhs in equations
            ]

        elif isinstance(s, Constant) and isinstance(t, Constant):
            return "FAILURE"

        elif (
            isinstance(s, Compound)
            and isinstance(t, Compound)
            and s.name == t.name
            and len(s.args) == len(t.args)
        ):
            for arg_s, arg_t in zip(s.args, t.args):
                equations.append((arg_s, arg_t))

        else:
            return "FAILURE"

    return theta


def format_mgu(theta):
    if not theta:
        return "θ = {}"
    bindings = ", ".join(f"{var} / {val}" for var, val in theta.items())
    return f"θ = {{{bindings}}}"


if __name__ == "__main__":
    test_cases = [
        ("Test Case 1: Successful Unification with Two Variables", "P(x, a)", "P(b, y)"),
        ("Test Case 2: Successful Unification with Predicate Arguments", "Knows(John, x)", "Knows(y, Mary)"),
        ("Test Case 3: Successful Unification with Compound Terms", "f(x, g(a))", "f(g(y), g(a))"),
        ("Test Case 4: Failure Due to Inconsistent Variable Substitution", "Loves(x, x)", "Loves(John, Mary)"),
        ("Test Case 5: Failure Due to Occurs Check", "x", "f(x)"),
    ]

    for title, e1, e2 in test_cases:
        print(f"=== {title} ===")
        print(f"Expression 1: {e1}")
        print(f"Expression 2: {e2}")
        result = unify(e1, e2)
        if result == "FAILURE":
            print("Result: FAILURE (Unification is not possible).")
        else:
            print(f"MGU: {format_mgu(result)}")
            print("Result: Unification successful.")
        print("-" * 65 + "\n")


