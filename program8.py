import itertools
import re


def extract_propositional_symbols(kb, query):
    """Extract all unique uppercase propositional symbols from KB and Query."""
    tokens = set()
    keywords = {"NOT", "AND", "OR", "IMPLIES", "IFF"}
    for expr in kb + [query]:
        for match in re.findall(r"\b[A-Za-z_][A-Za-z0-9_]*\b", expr):
            if match not in keywords:
                tokens.add(match)
    return sorted(tokens)


def generate_all_truth_assignments(symbols):
    """Generate all 2^n truth-value assignments for the given symbols."""
    assignments = []
    # Order True before False so standard truth-table rows match expected counterexamples
    for values in itertools.product([True, False], repeat=len(symbols)):
        assignments.append(dict(zip(symbols, values)))
    return assignments


def tokenize(expression):
    """Tokenize a propositional logic expression."""
    # Normalize Unicode operators to standard keywords
    expr = (
        expression.replace("¬", " NOT ")
        .replace("~", " NOT ")
        .replace("∧", " AND ")
        .replace("&", " AND ")
        .replace("∨", " OR ")
        .replace("|", " OR ")
        .replace("↔", " IFF ")
        .replace("<->", " IFF ")
        .replace("→", " IMPLIES ")
        .replace("->", " IMPLIES ")
        .replace("(", " ( ")
        .replace(")", " ) ")
    )
    return expr.split()


class Parser:
    """Recursive-descent parser and evaluator following standard operator precedence:
    NOT > AND > OR > IMPLIES > IFF
    """

    def __init__(self, tokens, assignment):
        self.tokens = tokens
        self.assignment = assignment
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def consume(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def parse_iff(self):
        left = self.parse_implies()
        while self.peek() == "IFF":
            self.consume()
            right = self.parse_implies()
            left = (left == right)
        return left

    def parse_implies(self):
        left = self.parse_or()
        if self.peek() == "IMPLIES":
            self.consume()
            # Right-associative: A -> B -> C is A -> (B -> C)
            right = self.parse_implies()
            left = (not left) or right
        return left

    def parse_or(self):
        left = self.parse_and()
        while self.peek() == "OR":
            self.consume()
            right = self.parse_and()
            left = left or right
        return left

    def parse_and(self):
        left = self.parse_not()
        while self.peek() == "AND":
            self.consume()
            right = self.parse_not()
            left = left and right
        return left

    def parse_not(self):
        if self.peek() == "NOT":
            self.consume()
            return not self.parse_not()
        return self.parse_primary()

    def parse_primary(self):
        tok = self.peek()
        if tok == "(":
            self.consume()
            val = self.parse_iff()
            if self.peek() == ")":
                self.consume()
            return val
        self.consume()
        return self.assignment[tok]


def evaluate_expression(expression, assignment):
    tokens = tokenize(expression)
    parser = Parser(tokens, assignment)
    return parser.parse_iff()


def evaluate_kb(kb, assignment):
    return all(evaluate_expression(statement, assignment) for statement in kb)


def format_assignment(assignment):
    return ", ".join(f"{sym} = {'TRUE' if val else 'FALSE'}" for sym, val in assignment.items())


def check_entailment(kb, query):
    symbols = extract_propositional_symbols(kb, query)
    assignments = generate_all_truth_assignments(symbols)
    counterexample_found = False

    for assignment in assignments:
        kb_value = evaluate_kb(kb, assignment)
        if kb_value:
            query_value = evaluate_expression(query, assignment)
            if not query_value:
                print("NOT ENTAILED")
                print(f"Counterexample: {format_assignment(assignment)}")
                counterexample_found = True
                return False

    if not counterexample_found:
        print("ENTAILED")
        return True


if __name__ == "__main__":
    test_cases = [
        ("Main Example (Rain & Wet Ground)", ["R -> W", "R"], "W"),
        ("Test Case 1: Query Directly Given as a Fact", ["P"], "P"),
        ("Test Case 2: Query Follows from an Implication", ["P -> Q", "P"], "Q"),
        ("Test Case 3: Query Not Entailed", ["P v Q".replace("v", "OR")], "P"),
        ("Test Case 4: Query Follows from a Conjunction", ["P AND Q"], "Q"),
        ("Test Case 5: Query Not Entailed by an Implication Alone", ["P -> Q"], "P"),
    ]

    # Note: Supports both Unicode symbols (→, ∧, ∨, ¬, ↔) and ASCII/words (->, AND, OR, NOT, <->)
    test_cases[3] = ("Test Case 3: Query Not Entailed", ["P ∨ Q"], "P")
    test_cases[4] = ("Test Case 4: Query Follows from a Conjunction", ["P ∧ Q"], "Q")

    for title, kb_statements, query_expr in test_cases:
        print(f"=== {title} ===")
        print(f"KB: {{{', '.join(kb_statements)}}}")
        print(f"Query: {query_expr}")
        print("Result:", end=" ")
        check_entailment(kb_statements, query_expr)
        print("-" * 55 + "\n")
