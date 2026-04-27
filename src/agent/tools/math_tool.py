from __future__ import annotations

import math


class MathTool:
    def eval_expr(self, expr: str) -> float:
        allowed = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
        allowed["abs"] = abs
        allowed["round"] = round
        code = compile(expr, "<math>", "eval")
        for name in code.co_names:
            if name not in allowed:
                raise ValueError(f"Unsafe token: {name}")
        return float(eval(code, {"__builtins__": {}}, allowed))
