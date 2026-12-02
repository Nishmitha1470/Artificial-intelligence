class Term: pass
class Var(Term):
    def __init__(self, n): self.name = n
    def __eq__(self, o): return isinstance(o, Var) and self.name == o.name
    def __hash__(self): return hash(('V', self.name))
    def __repr__(self): return self.name
class Const(Term):
    def __init__(self, n): self.name = n
    def __eq__(self, o): return isinstance(o, Const) and self.name == o.name
    def __hash__(self): return hash(('C', self.name))
    def __repr__(self): return self.name
class Func(Term):
    def __init__(self, n, a): self.name, self.args = n, list(a)
    def __eq__(self, o): return isinstance(o, Func) and self.name == o.name and self.args == o.args
    def __hash__(self): return hash(('F', self.name, tuple(self.args)))
    def __repr__(self): return f"{self.name}({', '.join(map(str, self.args))})"
class Formula: pass
class Pred(Formula):
    def __init__(self, n, a): self.name, self.args = n, list(a)
    def __eq__(self, o): return isinstance(o, Pred) and self.name == o.name and self.args == o.args
    def __hash__(self): return hash(('P', self.name, tuple(self.args)))
    def __repr__(self): return f"{self.name}({', '.join(map(str, self.args))})" if self.args else self.name
class Not(Formula):
    def __init__(self, e): self.expr = e
    def __eq__(self, o): return isinstance(o, Not) and self.expr == o.expr
    def __hash__(self): return hash(('N', self.expr))
    def __repr__(self): return f"¬{self.expr}" if isinstance(self.expr, Pred) else f"¬({self.expr})"
class BinOp(Formula):
    sym = ""
    def __init__(self, l, r): self.left, self.right = l, r
    def __repr__(self): return f"({self.left} {self.sym} {self.right})"
class And(BinOp): sym = "∧"
class Or(BinOp): sym = "∨"
class Implies(BinOp): sym = "→"
class Iff(BinOp): sym = "↔"
class Quant(Formula):
    sym = ""
    def __init__(self, v, e): self.var, self.expr = v, e
    def __repr__(self): return f"{self.sym}{self.var} ({self.expr})"
class ForAll(Quant): sym = "∀"
class Exists(Quant): sym = "∃"
class FOLParser:
    def __init__(self, t):
        for a, b in [("∀"," FORALL "),("∃"," EXISTS "),("¬"," NOT "),("~"," NOT "),("∧"," AND "),("&"," AND "),("∨"," OR "),("|"," OR "),("↔"," IFF "),("<->"," IFF "),("→"," IMPLIES "),("->"," IMPLIES "),("("," ( "),(")"," ) "), (","," , "),("."," ")]:
            t = t.replace(a, b)
        self.tokens, self.pos = t.split(), 0
    def peek(self): return self.tokens[self.pos] if self.pos < len(self.tokens) else None
    def consume(self):
        self.pos += 1
        return self.tokens[self.pos - 1]
    def parse(self): return self.parse_iff()
    def parse_iff(self):
        l = self.parse_implies()
        while self.peek() == "IFF": self.consume(); l = Iff(l, self.parse_implies())
        return l
    def parse_implies(self):
        l = self.parse_or()
        if self.peek() == "IMPLIES": self.consume(); l = Implies(l, self.parse_implies())
        return l
    def parse_or(self):
        l = self.parse_and()
        while self.peek() == "OR": self.consume(); l = Or(l, self.parse_and())
        return l
    def parse_and(self):
        l = self.parse_unary()
        while self.peek() == "AND": self.consume(); l = And(l, self.parse_unary())
        return l
    def parse_unary(self):
        t = self.peek()
        if t == "NOT": self.consume(); return Not(self.parse_unary())
        if t in ("FORALL", "EXISTS"):
            self.consume(); v = Var(self.consume())
            return (ForAll if t == "FORALL" else Exists)(v, self.parse_unary())
        return self.parse_atom()
    def parse_atom(self):
        if self.peek() == "(":
            self.consume(); e = self.parse_iff()
            if self.peek() == ")": self.consume()
            return e
        n = self.consume()
        return Pred(n, self.parse_args() if self.peek() == "(" else [])
    def parse_term(self):
        n = self.consume()
        if self.peek() == "(": return Func(n, self.parse_args())
        return Var(n) if n[0].islower() else Const(n)
    def parse_args(self):
        self.consume(); args = []
        if self.peek() != ")":
            while True:
                args.append(self.parse_term())
                if self.peek() == ",": self.consume()
                else: break
        self.consume()
        return args
def elim_imp(f):
    if isinstance(f, Not): return Not(elim_imp(f.expr))
    if isinstance(f, (And, Or)): return type(f)(elim_imp(f.left), elim_imp(f.right))
    if isinstance(f, Implies): return Or(Not(elim_imp(f.left)), elim_imp(f.right))
    if isinstance(f, Iff):
        a, b = elim_imp(f.left), elim_imp(f.right)
        return And(Or(Not(a), b), Or(Not(b), a))
    if isinstance(f, Quant): return type(f)(f.var, elim_imp(f.expr))
    return f
def neg_in(f):
    if isinstance(f, (And, Or)): return type(f)(neg_in(f.left), neg_in(f.right))
    if isinstance(f, Quant): return type(f)(f.var, neg_in(f.expr))
    if isinstance(f, Not):
        i = f.expr
        if isinstance(i, Not): return neg_in(i.expr)
        if isinstance(i, (And, Or)): return (Or if isinstance(i, And) else And)(neg_in(Not(i.left)), neg_in(Not(i.right)))
        if isinstance(i, Quant): return (Exists if isinstance(i, ForAll) else ForAll)(i.var, neg_in(Not(i.expr)))
    return f
def sub_term(t, m):
    if isinstance(t, Var): return m.get(t.name, t)
    if isinstance(t, Func): return Func(t.name, [sub_term(a, m) for a in t.args])
    return t
def sub_form(f, m):
    if isinstance(f, Pred): return Pred(f.name, [sub_term(a, m) for a in f.args])
    if isinstance(f, Not): return Not(sub_form(f.expr, m))
    if isinstance(f, (And, Or)): return type(f)(sub_form(f.left, m), sub_form(f.right, m))
    if isinstance(f, Quant): return type(f)(f.var, sub_form(f.expr, {k: v for k, v in m.items() if k != f.var.name}))
    return f
def standardize(f):
    cnt = {}
    def ren(n, s):
        if isinstance(n, Pred): return Pred(n.name, [sub_term(a, s) for a in n.args])
        if isinstance(n, Not): return Not(ren(n.expr, s))
        if isinstance(n, (And, Or)): return type(n)(ren(n.left, s), ren(n.right, s))
        if isinstance(n, Quant):
            b = n.var.name; cnt[b] = cnt.get(b, 0) + 1; nv = Var(f"{b}{cnt[b]}")
            return type(n)(nv, ren(n.expr, {**s, b: nv}))
        return n
    return ren(f, {})
def prenex(f):
    if isinstance(f, Quant): return type(f)(f.var, prenex(f.expr))
    if isinstance(f, (And, Or)):
        l, r, op = prenex(f.left), prenex(f.right), type(f)
        if isinstance(l, Quant): return type(l)(l.var, prenex(op(l.expr, r)))
        if isinstance(r, Quant): return type(r)(r.var, prenex(op(l, r.expr)))
        return op(l, r)
    return f
def skolemize(f):
    c_i = f_i = 0
    def run(n, u):
        nonlocal c_i, f_i
        if isinstance(n, ForAll): return ForAll(n.var, run(n.expr, u + [n.var]))
        if isinstance(n, Exists):
            if not u: c_i += 1; sk = Const(f"SK{c_i}")
            else: f_i += 1; sk = Func(f"sk{f_i}", u)
            return run(sub_form(n.expr, {n.var.name: sk}), u)
        return n
    return run(f, [])
def drop_forall(f):
    while isinstance(f, ForAll): f = f.expr
    return f
def dist(f):
    if isinstance(f, And): return And(dist(f.left), dist(f.right))
    if isinstance(f, Or):
        a, b = dist(f.left), dist(f.right)
        if isinstance(a, And): return And(dist(Or(a.left, b)), dist(Or(a.right, b)))
        if isinstance(b, And): return And(dist(Or(a, b.left)), dist(Or(a, b.right)))
        return Or(a, b)
    return f
def simplify(f):
    def get_c(n): return get_c(n.left) + get_c(n.right) if isinstance(n, And) else [get_l(n)]
    def get_l(n): return get_l(n.left) + get_l(n.right) if isinstance(n, Or) else [n]
    res, seen_c = [], set()
    for lits in get_c(f):
        ul, seen_l, taut = [], set(), False
        for l in lits:
            if (l.expr if isinstance(l, Not) else Not(l)) in seen_l: taut = True; break
            if l not in seen_l: seen_l.add(l); ul.append(l)
        if not taut and frozenset(ul) not in seen_c: seen_c.add(frozenset(ul)); res.append(ul)
    return res
def convert_to_cnf(s):
    steps = [
        ("Original FOL", FOLParser(s).parse()),
        ("1. Eliminate →, ↔", elim_imp),
        ("2. Negations Inward", neg_in),
        ("3. Standardize Vars", standardize),
        ("4. Prenex Normal Form", prenex),
        ("5. Skolemization", skolemize),
        ("6. Drop ∀ Quantifiers", drop_forall),
    ]
    cur = steps[0][1]
    print(f"{steps[0][0]:22}: {cur}")
    for lbl, fn in steps[1:]:
        cur = fn(cur)
        print(f"{lbl:22}: {cur}")
    cls = simplify(dist(cur))
    cnf = " ∧ ".join(str(c[0]) if len(c) == 1 else f"({' ∨ '.join(map(str, c))})" for c in cls) or "TRUE"
    print(f"{'7. Final CNF':22}: {cnf}\n{'   Clauses Set':22}: {[' ∨ '.join(map(str, c)) for c in cls]}")
    return cnf, cls
if __name__ == "__main__":
    for title, expr in [
        ("Example 1: Universal Implication", "∀x (Human(x) -> Mortal(x))"),
        ("Example 2: Existential Skolem Function", "∀x (Person(x) -> ∃y Heart(y) ∧ Has(x, y))"),
        ("Example 3: Quantifier Negation & Skolem Constant", "¬∀x (Student(x) -> Pass(x))"),
        ("Example 4: Distribution of OR over AND", "∀x (P(x) ∨ (Q(x) ∧ R(x)))"),
        ("Example 5: Biconditional Elimination", "∀x (Happy(x) <-> (Healthy(x) ∧ Wealthy(x)))"),
    ]:
        print(f"=== {title} ==="); convert_to_cnf(expr); print("-" * 60
