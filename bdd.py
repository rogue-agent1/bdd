#!/usr/bin/env python3
"""Binary Decision Diagram — reduced ordered BDD with operations."""

class BDDNode:
    def __init__(self, var=None, lo=None, hi=None, value=None):
        self.var, self.lo, self.hi, self.value = var, lo, hi, value
    @property
    def is_terminal(self): return self.value is not None
    def __repr__(self):
        if self.is_terminal: return str(self.value)
        return f"({self.var} ? {self.hi} : {self.lo})"

class BDD:
    TRUE = BDDNode(value=True)
    FALSE = BDDNode(value=False)
    _cache = {}
    
    @staticmethod
    def var(name): return BDDNode(var=name, lo=BDD.FALSE, hi=BDD.TRUE)
    
    @staticmethod
    def apply(op, a, b):
        key = (op, id(a), id(b))
        if key in BDD._cache: return BDD._cache[key]
        if a.is_terminal and b.is_terminal:
            result = BDDNode(value=op(a.value, b.value))
        elif b.is_terminal or (not a.is_terminal and a.var <= (b.var if not b.is_terminal else '')):
            if not b.is_terminal and a.var == b.var:
                result = BDDNode(a.var, BDD.apply(op, a.lo, b.lo), BDD.apply(op, a.hi, b.hi))
            else:
                result = BDDNode(a.var, BDD.apply(op, a.lo, b), BDD.apply(op, a.hi, b))
        else:
            result = BDDNode(b.var, BDD.apply(op, a, b.lo), BDD.apply(op, a, b.hi))
        # Reduce
        if not result.is_terminal and result.lo is result.hi: result = result.lo
        BDD._cache[key] = result
        return result
    
    @staticmethod
    def AND(a, b): return BDD.apply(lambda x,y: x and y, a, b)
    @staticmethod
    def OR(a, b): return BDD.apply(lambda x,y: x or y, a, b)
    @staticmethod
    def NOT(a): return BDD.apply(lambda x,y: not x, a, BDD.TRUE)
    
    @staticmethod
    def evaluate(node, assignment):
        while not node.is_terminal:
            node = node.hi if assignment.get(node.var, False) else node.lo
        return node.value
    
    @staticmethod
    def count_nodes(node, seen=None):
        if seen is None: seen = set()
        if id(node) in seen: return 0
        seen.add(id(node))
        if node.is_terminal: return 1
        return 1 + BDD.count_nodes(node.lo, seen) + BDD.count_nodes(node.hi, seen)

if __name__ == "__main__":
    BDD._cache = {}
    x, y, z = BDD.var("x"), BDD.var("y"), BDD.var("z")
    f = BDD.OR(BDD.AND(x, y), z)  # (x AND y) OR z
    print(f"Formula: (x ∧ y) ∨ z")
    for vals in [{"x":True,"y":True,"z":False}, {"x":False,"y":True,"z":False}, {"x":False,"y":False,"z":True}]:
        print(f"  {vals} → {BDD.evaluate(f, vals)}")
    print(f"BDD nodes: {BDD.count_nodes(f)}")
