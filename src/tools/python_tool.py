import ast
import operator as op
import time

_ALLOWED_OPS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.Pow: op.pow,
    ast.USub: op.neg,
}

def _eval(node):
    if isinstance(node, ast.Constant):  # Python 3.8+
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError("Only numbers allowed.")
    if isinstance(node, ast.BinOp):
        return _ALLOWED_OPS[type(node.op)](_eval(node.left), _eval(node.right))
    if isinstance(node, ast.UnaryOp):
        return _ALLOWED_OPS[type(node.op)](_eval(node.operand))
    raise ValueError("Unsupported expression.")

def safe_calc(expr: str):
    """
    Safe calculator: supports only basic math expressions.
    No imports, no variables, no file access.
    """
    t0 = time.time()
    tree = ast.parse(expr, mode="eval")
    result = _eval(tree.body)
    return {"expression": expr, "result": float(result)}, (time.time() - t0)
