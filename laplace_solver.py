from __future__ import annotations

from dataclasses import dataclass
import re

import numpy as np
import sympy as sp
from sympy.integrals.transforms import (
    inverse_laplace_transform,
    laplace_correspondence,
    laplace_initial_conds,
    laplace_transform,
)
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)


T = sp.symbols("t", positive=True, real=True)
S = sp.symbols("s", real=True)
Y_FUNCTION = sp.Function("y")
LAPLACE_FUNCTION = sp.Function("Y")
TRANSFORMATIONS = standard_transformations + (
    implicit_multiplication_application,
    convert_xor,
)
TRANSLATION_TABLE = str.maketrans(
    {
        "−": "-",
        "–": "-",
        "—": "-",
        "×": "*",
        "÷": "/",
        "′": "'",
        "´": "'",
        "`": "'",
    }
)
SAFE_LOCALS = {
    "t": T,
    "s": S,
    "y": Y_FUNCTION,
    "Derivative": sp.Derivative,
    "E": sp.E,
    "e": sp.E,
    "pi": sp.pi,
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "asin": sp.asin,
    "acos": sp.acos,
    "atan": sp.atan,
    "sinh": sp.sinh,
    "cosh": sp.cosh,
    "tanh": sp.tanh,
    "exp": sp.exp,
    "sqrt": sp.sqrt,
    "log": sp.log,
    "ln": sp.log,
    "Abs": sp.Abs,
    "Heaviside": sp.Heaviside,
}


@dataclass(slots=True)
class LaplaceResult:
    input_equation: str
    normalized_equation: sp.Equality
    order: int
    raw_transform_equation: sp.Equality
    correspondence_equation: sp.Equality
    initial_conditions_equation: sp.Equality
    laplace_solution: sp.Expr
    time_solution: sp.Expr
    initial_values: dict[str, sp.Expr]


class LaplaceSolver:
    """Solve first and second order ODEs with Laplace transforms."""

    @staticmethod
    def _rationalize_literals(expression: sp.Expr) -> sp.Expr:
        float_map = {
            number: sp.Rational(str(number))
            for number in expression.atoms(sp.Float)
        }
        if not float_map:
            return expression
        return expression.xreplace(float_map)

    @staticmethod
    def normalize_text(text: str) -> str:
        cleaned_text = text.strip().translate(TRANSLATION_TABLE)
        cleaned_text = re.sub(r"\bsen\s*\(", "sin(", cleaned_text, flags=re.IGNORECASE)
        cleaned_text = re.sub(
            r"(?<![A-Za-z_])y(?:\s*\(\s*t\s*\))?\s*''(?:\s*\(\s*t\s*\))?(?![A-Za-z_])",
            "__Y2__",
            cleaned_text,
        )
        cleaned_text = re.sub(
            r"(?<![A-Za-z_])y(?:\s*\(\s*t\s*\))?\s*'(?:\s*\(\s*t\s*\))?(?![A-Za-z_])",
            "__Y1__",
            cleaned_text,
        )
        cleaned_text = re.sub(
            r"(?<![A-Za-z_])y(?:\s*\(\s*t\s*\))?(?![A-Za-z_])",
            "y(t)",
            cleaned_text,
        )
        cleaned_text = cleaned_text.replace("__Y2__", "Derivative(y(t), (t, 2))")
        cleaned_text = cleaned_text.replace("__Y1__", "Derivative(y(t), t)")
        return cleaned_text

    @staticmethod
    def parse_expression(text: str) -> sp.Expr:
        normalized_text = LaplaceSolver.normalize_text(text)
        expression = parse_expr(
            normalized_text,
            local_dict=SAFE_LOCALS,
            transformations=TRANSFORMATIONS,
            evaluate=True,
        )
        return LaplaceSolver._rationalize_literals(expression)

    @staticmethod
    def parse_value(text: str) -> sp.Expr:
        if not text.strip():
            raise ValueError("Ingresa un valor para la condicion inicial.")
        value = parse_expr(
            text.strip().translate(TRANSLATION_TABLE),
            local_dict=SAFE_LOCALS,
            transformations=TRANSFORMATIONS,
            evaluate=True,
        )
        return LaplaceSolver._rationalize_literals(value)

    @staticmethod
    def parse_equation(equation_text: str) -> sp.Equality:
        if "=" not in equation_text:
            raise ValueError("La ecuacion debe incluir un signo '='.")

        left_text, right_text = equation_text.split("=", 1)
        left_expression = LaplaceSolver.parse_expression(left_text)
        right_expression = LaplaceSolver.parse_expression(right_text)
        equation = sp.Eq(left_expression, right_expression)

        order = sp.ode_order(equation.lhs - equation.rhs, Y_FUNCTION(T))
        if order not in (1, 2):
            raise ValueError("Solo se admiten ecuaciones diferenciales de primer o segundo orden.")

        return equation

    @staticmethod
    def solve(equation_text: str, y0_text: str, y1_text: str = "") -> LaplaceResult:
        equation = LaplaceSolver.parse_equation(equation_text)
        order = sp.ode_order(equation.lhs - equation.rhs, Y_FUNCTION(T))

        initial_values = {"y(0)": LaplaceSolver.parse_value(y0_text)}
        if order == 2:
            initial_values["y'(0)"] = LaplaceSolver.parse_value(y1_text)

        raw_transform_equation = sp.Eq(
            laplace_transform(equation.lhs, T, S, noconds=True),
            laplace_transform(equation.rhs, T, S, noconds=True),
        )
        correspondence_equation = sp.Eq(
            laplace_correspondence(raw_transform_equation.lhs, {Y_FUNCTION: LAPLACE_FUNCTION}),
            laplace_correspondence(raw_transform_equation.rhs, {Y_FUNCTION: LAPLACE_FUNCTION}),
        )

        initial_conditions_map = {Y_FUNCTION: [initial_values["y(0)"]]}
        if order == 2:
            initial_conditions_map[Y_FUNCTION].append(initial_values["y'(0)"])

        initial_conditions_equation = sp.Eq(
            laplace_initial_conds(correspondence_equation.lhs, T, initial_conditions_map),
            laplace_initial_conds(correspondence_equation.rhs, T, initial_conditions_map),
        )

        laplace_solutions = sp.solve(
            initial_conditions_equation,
            LAPLACE_FUNCTION(S),
            dict=True,
        )
        if not laplace_solutions:
            raise ValueError(
                "No fue posible despejar Y(s). Revisa que la ecuacion sea lineal y este bien escrita."
            )

        laplace_solution = sp.simplify(laplace_solutions[0][LAPLACE_FUNCTION(S)])
        try:
            laplace_solution = sp.apart(laplace_solution, S)
        except Exception:
            laplace_solution = sp.together(laplace_solution)
        time_solution = sp.simplify(
            sp.expand(inverse_laplace_transform(laplace_solution, S, T))
        )

        return LaplaceResult(
            input_equation=equation_text.strip(),
            normalized_equation=equation,
            order=order,
            raw_transform_equation=raw_transform_equation,
            correspondence_equation=correspondence_equation,
            initial_conditions_equation=initial_conditions_equation,
            laplace_solution=laplace_solution,
            time_solution=time_solution,
            initial_values=initial_values,
        )

    @staticmethod
    def build_plot_data(
        solution_expression: sp.Expr,
        final_time: float = 10.0,
        samples: int = 400,
    ) -> tuple[np.ndarray, np.ndarray]:
        if final_time <= 0:
            raise ValueError("El intervalo de la grafica debe ser mayor que cero.")

        extra_symbols = solution_expression.free_symbols - {T}
        if extra_symbols:
            symbols_text = ", ".join(sorted(str(symbol) for symbol in extra_symbols))
            raise ValueError(
                f"No se puede graficar una solucion con parametros simbolicos: {symbols_text}."
            )

        time_values = np.linspace(0.0, final_time, samples)
        numeric_function = sp.lambdify(T, solution_expression, modules=["numpy"])
        solution_values = np.asarray(numeric_function(time_values), dtype=np.complex128)

        if solution_values.shape == ():
            solution_values = np.full_like(time_values, fill_value=solution_values, dtype=np.complex128)

        solution_values = np.real_if_close(solution_values)
        if np.iscomplexobj(solution_values):
            raise ValueError("La solucion no es real en el intervalo indicado.")

        return time_values, solution_values.astype(float)
