"""Stoichiometry tools. Balancing does not predict reaction feasibility or safety."""
import re
from collections import defaultdict
TOKEN=re.compile(r"([A-Z][a-z]?|\\(|\\)|\\d+)")
def parse_formula(formula):
    tokens=TOKEN.findall(formula)
    if not tokens or "".join(tokens)!=formula: raise ValueError(f"malformed formula: {formula}")
    i=0
    def group(nested=False):
        nonlocal i
        counts=defaultdict(int)
        while i<len(tokens):
            t=tokens[i]
            if t==")":
                if not nested: raise ValueError("unmatched closing parenthesis")
                i+=1; return dict(counts)
            if t=="(":
                i+=1; sub=group(True); mult=1
                if i<len(tokens) and tokens[i].isdigit(): mult=int(tokens[i]); i+=1
                for e,n in sub.items(): counts[e]+=n*mult
            elif t.isdigit(): raise ValueError("count must follow an element or group")
            else:
                i+=1; n=1
                if i<len(tokens) and tokens[i].isdigit(): n=int(tokens[i]); i+=1
                if n<1: raise ValueError("element count must be positive")
                counts[t]+=n
        if nested: raise ValueError("unclosed parenthesis")
        return dict(counts)
    return group()
def balance_reaction(reactants,products):
    if not reactants or not products: raise ValueError("reactants and products are required")
    try: import sympy as sp
    except ImportError as exc: raise RuntimeError("install optional dependency: pip install 'indefinite-law[science]'") from exc
    fs=[parse_formula(x) for x in list(reactants)+list(products)]; elements=sorted({e for f in fs for e in f})
    matrix=sp.Matrix([[f.get(e,0)*(1 if j<len(reactants) else -1) for j,f in enumerate(fs)] for e in elements])
    basis=matrix.nullspace()
    if not basis: raise ValueError("no non-zero stoichiometric solution")
    vec=basis[0]; scale=sp.ilcm(*[x.q for x in vec]); coeff=[int(x*scale) for x in vec]
    if all(x<0 for x in coeff): coeff=[-x for x in coeff]
    if any(x<=0 for x in coeff): raise ValueError("no all-positive stoichiometric solution")
    from math import gcd
    from functools import reduce
    g=reduce(gcd,coeff); coeff=[x//g for x in coeff]
    left=" + ".join(f"{c if c!=1 else ''}{s}" for c,s in zip(coeff[:len(reactants)],reactants))
    right=" + ".join(f"{c if c!=1 else ''}{s}" for c,s in zip(coeff[len(reactants):],products))
    return {"reactants":coeff[:len(reactants)],"products":coeff[len(reactants):],"balanced_equation":left+" -> "+right}
