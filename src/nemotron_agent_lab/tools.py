from __future__ import annotations

import ast
import operator
from dataclasses import dataclass
from typing import Callable


SAFE_NOTES = [
    "Deployment note: keep local agent tools allowlisted and auditable.",
    "Ops note: prefer mock mode for CI so tests do not pull large model weights.",
    "Cost note: local inference avoids per-token API bills but still consumes hardware.",
]


Tool = Callable[[dict[str, object]], dict[str, object]]


@dataclass
class ToolRegistry:
    tools: dict[str, Tool]

    def run(self, name: str, args: dict[str, object]) -> dict[str, object]:
        if name not in self.tools:
            raise ValueError(f"unknown tool: {name}")
        return self.tools[name](args)


def default_registry() -> ToolRegistry:
    return ToolRegistry({"search_notes": search_notes, "calculate": calculate})


def search_notes(args: dict[str, object]) -> dict[str, object]:
    query = str(args.get("query", "")).lower()
    matches = [note for note in SAFE_NOTES if query and query in note.lower()]
    return {"matches": matches}


def calculate(args: dict[str, object]) -> dict[str, object]:
    expression = str(args.get("expression", ""))
    tree = ast.parse(expression, mode="eval")
    return {"answer": _eval_math(tree.body)}


def _eval_math(node: ast.AST) -> int | float:
    ops: dict[type[ast.operator], Callable[[object, object], object]] = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
    }
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in ops:
        left = _eval_math(node.left)
        right = _eval_math(node.right)
        return ops[type(node.op)](left, right)
    raise ValueError("only simple numeric arithmetic is allowed")

