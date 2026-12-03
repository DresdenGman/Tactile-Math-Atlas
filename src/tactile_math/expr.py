"""A small arithmetic parser. It does not call Python ``eval``."""

from __future__ import annotations

import ast
import math

_FUNCS = {
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "exp": math.exp,
    "log": math.log,
    "sqrt": math.sqrt,
    "abs": abs,
}

_CONST = {"pi": math.pi, "e": math.e}

_NODES = (
    ast.Expression,
    ast.BinOp,
    ast.UnaryOp,
    ast.Name,
    ast.Load,
    ast.Constant,
    ast.Call,
    ast.Add,
    ast.Sub,
    ast.Mult,
    ast.Div,
    ast.Pow,
    ast.USub,
    ast.UAdd,
)


def compile_expr(source: str, variables: tuple[str, ...] = ("x",)):
    """Return ``fn(**variables) -> float``. ``log`` is natural log. ``^`` is power."""
    if not isinstance(source, str) or not source.strip():
        raise ValueError("empty expression")
    if len(source) > 240:
        raise ValueError("expression is too long")
    tree = ast.parse(source.replace("^", "**"), mode="eval")
    for node in ast.walk(tree):
        if not isinstance(node, _NODES):
            raise ValueError(f"not allowed in an expression: {type(node).__name__}")
        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name) or node.func.id not in _FUNCS:
                raise ValueError("only sin, cos, tan, exp, log, sqrt, abs are allowed")
            if node.keywords:
                raise ValueError("keyword arguments are not allowed")
        if isinstance(node, ast.Name) and not isinstance(node.ctx, ast.Load):
            raise ValueError("only names can be read")
        if isinstance(node, ast.Name) and node.id not in variables and node.id not in _CONST and node.id not in _FUNCS:
            raise ValueError(f"unknown name {node.id!r}")

    def _ev(node, env):
        if isinstance(node, ast.Expression):
            return _ev(node.body, env)
        if isinstance(node, ast.Constant):
            if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
                raise ValueError("only numbers are allowed")
            return float(node.value)
        if isinstance(node, ast.Name):
            if node.id in env:
                return float(env[node.id])
            if node.id in _CONST:
                return float(_CONST[node.id])
            raise ValueError(f"missing value for {node.id}")
        if isinstance(node, ast.UnaryOp):
            v = _ev(node.operand, env)
            return v if isinstance(node.op, ast.UAdd) else -v
        if isinstance(node, ast.BinOp):
            a = _ev(node.left, env)
            b = _ev(node.right, env)
            if isinstance(node.op, ast.Add):
                return a + b
            if isinstance(node.op, ast.Sub):
                return a - b
            if isinstance(node.op, ast.Mult):
                return a * b
            if isinstance(node.op, ast.Div):
                return a / b
            if isinstance(node.op, ast.Pow):
                return a ** b
            raise ValueError("operator not allowed")
        if isinstance(node, ast.Call):
            args = [_ev(a, env) for a in node.args]
            return float(_FUNCS[node.func.id](*args))
        raise ValueError("bad expression")

    def fn(**kwargs):
        unknown = set(kwargs) - set(variables)
        if unknown:
            raise ValueError(f"unexpected variables {sorted(unknown)}")
        try:
            value = _ev(tree, kwargs)
        except (ValueError, ZeroDivisionError, OverflowError, ArithmeticError):
            return math.nan
        if isinstance(value, complex) or not math.isfinite(value):
            return math.nan
        return float(value)

    return fn
