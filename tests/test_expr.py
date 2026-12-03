import math

import pytest

from tactile_math.expr import compile_expr


def test_arithmetic_and_calls():
    fn = compile_expr("sin(x) + x^2")
    assert fn(x=0.0) == pytest.approx(0.0)
    assert fn(x=1.0) == pytest.approx(math.sin(1) + 1)


def test_rejects_python():
    with pytest.raises(ValueError):
        compile_expr("__import__('os').system('echo hi')")
    with pytest.raises(ValueError):
        compile_expr("x.real")
    with pytest.raises(ValueError):
        compile_expr("open('x')")
