from ast import (
    Add,
    BinOp,
    BitXor,
    Constant,
    Div,
    Expr,
    FloorDiv,
    Mod,
    Mult,
    Name,
    NodeVisitor,
    Pow,
    Sub,
    UAdd,
    UnaryOp,
    USub,
    parse,
)
from ast import (
    operator as AstOperator,
)
from operator import add, floordiv, mod, mul, pow, sub, truediv, xor
from typing import Any, Callable, ClassVar, Dict, List, NoReturn, Type

from ..basetypes import Real
from ..response import Context


class SafeEvaluator(NodeVisitor):
    """A safe evaluator that only allows basic math operations."""

    operators: ClassVar[Dict[Type[AstOperator], Callable[[Real, Real], Real]]] = {
        Add: add,
        Sub: sub,
        Mult: mul,
        Div: truediv,
        FloorDiv: floordiv,
        Mod: mod,
        Pow: pow,
        BitXor: xor,
    }

    def __init__(self, variables):
        self.variables = variables

    def visit_BinOp(self, node: BinOp) -> Any:
        return self.operators[type(node.op)](
            self.visit(node.left), self.visit(node.right)
        )

    def visit_UnaryOp(self, node: UnaryOp) -> Any:
        operand = self.visit(node.operand)
        if isinstance(node.op, UAdd):
            return +operand
        elif isinstance(node.op, USub):
            return -operand
        raise ValueError("Unsupported operation")

    def visit_Name(self, node: Name) -> Any:
        if node.id in self.variables:
            return self.variables[node.id]
        raise ValueError(f"Unknown variable: {node.id}")

    def visit_Constant(self, node: Constant) -> Any:
        return node.value

    def visit_Expr(self, node: Expr) -> Any:
        return self.visit(node.value)

    def generic_visit(self, node) -> NoReturn:
        raise ValueError("Unsupported operation in formula")


class Formula:
    """
    Represents a mathematical formula based on a string expression.

    Example
    -------
    .. code-block:: python3

        # 11 (dec) -> A
        # 64 (dec) -> B
        unparsed = [11, 64]

        formula = Formula("(256*A+B)/4")
        result = formula(context, unparsed)
        # (256 * 11 + 64)/4

        >>> result
        720.0
    """

    def __init__(self, expression: str):
        """
        Initialize the Formula with a given expression.

        Parameters
        ----------
        expression: str
            The expression string to evaluate. Variable names are converted to uppercase.
        """
        self.expression = expression.upper()

        self.parsed_expr = parse(self.expression, mode="eval")

    def __call__(self, context: Context, unparsed: List[int]) -> Real:
        """
        Evaluate the formula against the response data.

        Parameters
        ----------
        context: Context
            The context of the query the response belongs to. Not used by this parser.
        unparsed: List[int]
            The response data to evaluate the formula against.

        Returns
        -------
        Real
            The result of the evaluated expression.
        """
        if not unparsed:
            raise ValueError(
                "Invalid unparsed: must contain at least one non-empty list."
            )

        values = {chr(ord('A') + i): v for i, v in enumerate(unparsed)}

        evaluator = SafeEvaluator(values)
        return evaluator.visit(self.parsed_expr.body)


class MultiFormula:
    """
    Represents multiple mathematical formulas based on string expressions.

    Example
    -------
    .. code-block:: python3

        # 143 (dec) -> A
        # 125 (dec) -> B
        # 149 (dec) -> C
        # 128 (dec) -> D
        # 111 (dec) -> E
        unparsed = [143, 125, 149, 128, 111]

        engine_torque = MultiFormula("A-125", "B-125", "C-125", "D-125", "E-125")
        result = engine_torque(context, unparsed)

        >>> result
        [18, 0, 24, 3, -14]
    """

    def __init__(self, *expressions: str) -> None:
        """
        Initialize formulas based on given expressions.

        Parameters
        ----------
        *expressions: str
            Expression strings to evaluate. Variable names are converted to uppercase.
        """
        self.formulas = [Formula(expr) for expr in expressions]

    def __call__(self, context: Context, unparsed: List[int]) -> List[Real]:
        """
        Evaluate all formulas on the given unparsed.

        Parameters
        ----------
        context: Context
            The context of the query the response belongs to. Not used by this parser.
        unparsed: List[int]
            The data to evaluate the formulas against.

        Returns
        -------
        List[Real]
            The result of each evaluated expression, in the order they were given.
        """
        return [formula(context, unparsed) for formula in self.formulas]
