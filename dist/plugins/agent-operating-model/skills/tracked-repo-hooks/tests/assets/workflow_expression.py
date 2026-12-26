"""Small evaluator for the GitHub Actions expressions used by hosted-gate examples."""

from __future__ import annotations

import ast
import math
import re
from typing import Any


def _lookup(context: dict[str, Any], path: str) -> Any:
    value: Any = context
    for part in path.split("."):
        if not isinstance(value, dict) or part not in value:
            return ""
        value = value[part]
    return value


def _loose_equal(left: Any, right: Any) -> bool:
    if type(left) is type(right):
        if isinstance(left, str):
            return left.casefold() == right.casefold()
        return left == right

    def number(value: Any) -> float:
        if value is None:
            return 0
        if isinstance(value, bool):
            return int(value)
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, str):
            if value == "":
                return 0
            try:
                return float(value)
            except ValueError:
                return math.nan
        return math.nan

    left_number, right_number = number(left), number(right)
    return not (math.isnan(left_number) or math.isnan(right_number)) and left_number == right_number


def evaluate(expression: str, context: dict[str, Any]) -> Any:
    """Evaluate the small GitHub expression subset used by these workflows."""
    expression = expression.strip()
    if expression.startswith("${{") and expression.endswith("}}"):
        expression = expression[3:-2].strip()

    def substitute(match: re.Match[str]) -> str:
        return repr(_lookup(context, match.group(0).removeprefix("github.")))

    python_expression = re.sub(r"github(?:\.[A-Za-z_][\w-]*)+", substitute, expression)
    python_expression = python_expression.replace("||", " or ").replace("&&", " and ")
    python_expression = re.sub(r"\bfalse\b", "False", python_expression, flags=re.IGNORECASE)
    python_expression = re.sub(r"\btrue\b", "True", python_expression, flags=re.IGNORECASE)
    python_expression = re.sub(r"\s+", " ", python_expression)
    tree = ast.parse(python_expression, mode="eval")

    def visit(node: ast.AST) -> Any:
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.BoolOp):
            if isinstance(node.op, ast.And):
                result: Any = True
                for value in node.values:
                    result = visit(value)
                    if not result:
                        return result
                return result
            if isinstance(node.op, ast.Or):
                result = False
                for value in node.values:
                    result = visit(value)
                    if result:
                        return result
                return result
        if isinstance(node, ast.Compare) and len(node.ops) == 1:
            left, right = visit(node.left), visit(node.comparators[0])
            if isinstance(node.ops[0], ast.Eq):
                return _loose_equal(left, right)
            if isinstance(node.ops[0], ast.NotEq):
                return not _loose_equal(left, right)
        raise AssertionError(f"Unsupported expression node in workflow expression: {ast.dump(node)}")

    return visit(tree)


def interpolate(template: str, context: dict[str, Any]) -> str:
    """Replace each `${{ expression }}` in a workflow template."""
    return re.sub(
        r"\$\{\{\s*(.*?)\s*\}\}",
        lambda match: str(evaluate(match.group(1), context)),
        template,
    )


def pull_request_context(
    action: str,
    *,
    draft: bool = False,
    changes: dict[str, Any] | None = None,
    event_name: str = "pull_request",
    run_id: int = 1001,
    number: int = 42,
) -> dict[str, Any]:
    """Build the payload shape relevant to pull-request workflow filtering."""
    payload: dict[str, Any] = {
        "event_name": event_name,
        "ref": f"refs/pull/{number}/merge" if event_name == "pull_request" else "refs/heads/main",
        "run_id": run_id,
        "event": {"action": action},
    }
    if event_name == "pull_request":
        payload["event"]["pull_request"] = {
            "number": number,
            "draft": draft,
            "head": {"sha": "head-sha"},
            "base": {"ref": "main"},
        }
    if changes is not None:
        payload["event"]["changes"] = changes
    return payload
