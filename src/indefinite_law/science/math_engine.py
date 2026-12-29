"""Safe arithmetic and optional symbolic equation solving; never uses eval."""
import ast, math
_ALLOWED = {"sin": math.sin, "cos": math.cos, "tan": math.tan, "asin": math.asin, "acos": math.acos, "atan": math.atan, "atan2": math.atan2, "sqrt": math.sqrt, "log": math.log, "log10": math.log10, "exp": math.exp, "abs": abs}
_CONSTANTS = {"pi": math.pi, "e": math.e, "tau": math.tau}
def evaluate_expression(expression, variables=None):
    try: tree = ast.parse(expression, mode="eval")
    except (SyntaxError, TypeError) as exc: raise ValueError(f"invalid expression: {exc}") from exc
    names = {**_CONSTANTS, **(variables or {})}
    def visit(n):
        if isinstance(n, ast.Expression): return visit(n.body)
        if isinstance(n, ast.Constant) and type(n.value) in (int, float): return float(n.value)
        if isinstance(n, ast.Name):
            if n.id not in names: raise ValueError(f"unknown name: {n.id}")
            return float(names[n.id])
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.UAdd, ast.USub)):
            v=visit(n.operand); return v if isinstance(n.op, ast.UAdd) else -v
        if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add,ast.Sub,ast.Mult,ast.Div,ast.Pow,ast.Mod)):
            a,b=visit(n.left),visit(n.right)
            if isinstance(n.op,ast.Add): v=a+b
            elif isinstance(n.op,ast.Sub): v=a-b
            elif isinstance(n.op,ast.Mult): v=a*b
            elif isinstance(n.op,ast.Div): v=a/b
            elif isinstance(n.op,ast.Pow):
                if abs(b)>1000: raise ValueError("exponent exceeds limit")
                v=a**b
            else: v=a%b
            if isinstance(v,complex) or not math.isfinite(float(v)): raise ValueError("result is not a finite real number")
            return float(v)
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in _ALLOWED:
            v=_ALLOWED[n.func.id](*[visit(x) for x in n.args])
            if not math.isfinite(float(v)): raise ValueError("function result is not finite")
            return float(v)
        raise ValueError(f"unsupported expression element: {type(n).__name__}")
    try: return float(visit(tree))
    except (ArithmeticError, OverflowError) as exc: raise ValueError(f"math domain error: {exc}") from exc

def solve_equations(equations, variables):
    if not equations or not variables: raise ValueError("equations and variables are required")
    try: import sympy as sp
    except ImportError as exc: raise RuntimeError("install optional dependency: pip install 'indefinite-law[science]'") from exc
    symbols=sp.symbols(" ".join(variables)); symbols=(symbols,) if not isinstance(symbols,tuple) else symbols
    parsed=[]
    for equation in equations:
        if equation.count("=") != 1: raise ValueError("each equation must contain exactly one equals sign")
        lhs,rhs=equation.split("="); parsed.append(sp.Eq(sp.sympify(lhs),sp.sympify(rhs)))
    return [{str(k):str(v) for k,v in row.items()} for row in sp.solve(parsed,symbols,dict=True)]
