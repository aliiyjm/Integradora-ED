from __future__ import annotations

import textwrap
import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk

import sympy as sp
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from laplace_solver import LaplaceResult, LaplaceSolver


class CalculadoraApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Calculadora de Ecuaciones por Laplace")
        self.root.geometry("1280x820")
        self.root.minsize(1080, 720)
        self.root.configure(bg="#2b211d")

        self.equation_var = tk.StringVar()
        self.y0_var = tk.StringVar()
        self.y1_var = tk.StringVar()
        self.time_limit_var = tk.StringVar(value="10")
        self.order_display_var = tk.StringVar(value="--")
        self.solution_var = tk.StringVar(
            value="La solucion final aparecera aqui despues de resolver."
        )
        self.status_var = tk.StringVar(value="")

        self._configure_styles()
        self._build_layout()
        self._render_message(
            "Procedimiento",
            "Escribe una ecuacion diferencial, agrega las condiciones iniciales y presiona Resolver.",
        )
        self._draw_placeholder_plot(
            "La grafica de la solucion se mostrara aqui despues de resolver."
        )
        self.root.bind("<Return>", lambda _event: self.solve_equation())

    def _configure_styles(self) -> None:
        heading_family = self._pick_font("Bahnschrift", "Segoe UI Variable Display", "Segoe UI")
        body_family = self._pick_font("Aptos", "Segoe UI Variable Text", "Segoe UI")
        mono_family = self._pick_font("Cascadia Code", "Consolas", "Courier New")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("App.TFrame", background="#2b211d")
        style.configure("Card.TFrame", background="#3a2d28")
        style.configure("ResultCard.TFrame", background="#47362f")
        style.configure(
            "Hero.TLabel",
            background="#2b211d",
            foreground="#f1dfcb",
            font=(heading_family, 22, "bold"),
        )
        style.configure(
            "SubHero.TLabel",
            background="#2b211d",
            foreground="#d9bfa7",
            font=(body_family, 10),
        )
        style.configure(
            "Section.TLabel",
            background="#3a2d28",
            foreground="#f1dfcb",
            font=(heading_family, 13, "bold"),
        )
        style.configure(
            "Body.TLabel",
            background="#3a2d28",
            foreground="#e2cdc0",
            font=(body_family, 10),
        )
        style.configure(
            "CardTitle.TLabel",
            background="#47362f",
            foreground="#d9bfa7",
            font=(body_family, 9, "bold"),
        )
        style.configure(
            "Formula.TLabel",
            background="#47362f",
            foreground="#f6ede3",
            font=(mono_family, 10),
        )
        style.configure(
            "HighlightFormula.TLabel",
            background="#47362f",
            foreground="#f4c9a7",
            font=(mono_family, 11, "bold"),
        )
        style.configure(
            "OrderValue.TLabel",
            background="#47362f",
            foreground="#f4c9a7",
            font=(heading_family, 20, "bold"),
        )
        style.configure(
            "TEntry",
            padding=6,
            font=(body_family, 10),
            fieldbackground="#241b18",
            background="#241b18",
            foreground="#f6ede3",
            insertcolor="#f6ede3",
            bordercolor="#6a4a3a",
            lightcolor="#6a4a3a",
            darkcolor="#6a4a3a",
        )
        style.map(
            "TEntry",
            fieldbackground=[("focus", "#2c211d")],
            bordercolor=[("focus", "#b86a44")],
            lightcolor=[("focus", "#b86a44")],
            darkcolor=[("focus", "#b86a44")],
        )
        style.configure(
            "Accent.TButton",
            font=(body_family, 10, "bold"),
            padding=(12, 8),
            background="#b86a44",
            foreground="#ffffff",
            borderwidth=0,
        )
        style.map(
            "Accent.TButton",
            background=[("active", "#9e5534"), ("pressed", "#8b492b")],
            foreground=[("disabled", "#f0ebe6")],
        )
        style.configure(
            "Neutral.TButton",
            font=(body_family, 10),
            padding=(12, 8),
            background="#eadfce",
            foreground="#5b3924",
            borderwidth=0,
        )
        style.map(
            "Neutral.TButton",
            background=[("active", "#ddd0bc"), ("pressed", "#ccbda8")],
        )
        style.configure(
            "TNotebook",
            background="#3a2d28",
            borderwidth=0,
            tabmargins=(0, 8, 0, 0),
        )
        style.configure(
            "TNotebook.Tab",
            font=(body_family, 10, "bold"),
            padding=(18, 10),
            background="#47362f",
            foreground="#e8d6c7",
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", "#3a2d28"), ("active", "#5a4339")],
            foreground=[("selected", "#f4c9a7"), ("active", "#f1dfcb")],
        )
        self.heading_font_family = heading_family
        self.body_font_family = body_family
        self.mono_font_family = mono_family

    def _pick_font(self, *preferred_fonts: str) -> str:
        available_fonts = {name.lower(): name for name in tkfont.families()}
        for family in preferred_fonts:
            match = available_fonts.get(family.lower())
            if match:
                return match
        return "TkDefaultFont"

    def _build_layout(self) -> None:
        main_frame = ttk.Frame(self.root, padding=20, style="App.TFrame")
        main_frame.pack(fill="both", expand=True)
        main_frame.columnconfigure(0, weight=0)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)

        header_frame = ttk.Frame(main_frame, style="App.TFrame")
        header_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 18))
        ttk.Label(
            header_frame,
            text="Resolucion de EDOs con Transformada de Laplace",
            style="Hero.TLabel",
        ).pack(anchor="w")

        sidebar = ttk.Frame(main_frame, padding=18, style="Card.TFrame")
        sidebar.grid(row=1, column=0, sticky="nsew", padx=(0, 18))
        sidebar.columnconfigure(0, weight=1)

        content = ttk.Frame(main_frame, padding=16, style="Card.TFrame")
        content.grid(row=1, column=1, sticky="nsew")
        content.columnconfigure(0, weight=1)
        content.rowconfigure(1, weight=1)

        self._build_sidebar(sidebar)
        self._build_content(content)

        status_label = ttk.Label(
            main_frame,
            textvariable=self.status_var,
            style="SubHero.TLabel",
            wraplength=1220,
            justify="left",
        )
        status_label.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(14, 0))

    def _build_sidebar(self, parent: ttk.Frame) -> None:
        ttk.Label(parent, text="Entrada de datos", style="Section.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(
            parent,
            text=(
                "Sintaxis admitida: y', y'', sin(t), cos(t), e^t, exp(t), "
                "sqrt(t) y multiplicacion implicita como 3y."
            ),
            style="Body.TLabel",
            wraplength=300,
            justify="left",
        ).grid(row=1, column=0, sticky="ew", pady=(8, 16))

        ttk.Label(parent, text="Ecuacion diferencial", style="Body.TLabel").grid(
            row=2, column=0, sticky="w"
        )
        self.equation_entry = ttk.Entry(parent, textvariable=self.equation_var, width=36)
        self.equation_entry.grid(row=3, column=0, sticky="ew", pady=(6, 12))

        ttk.Label(parent, text="Condicion y(0)", style="Body.TLabel").grid(
            row=4, column=0, sticky="w"
        )
        ttk.Entry(parent, textvariable=self.y0_var).grid(
            row=5, column=0, sticky="ew", pady=(6, 12)
        )

        ttk.Label(parent, text="Condicion y'(0)", style="Body.TLabel").grid(
            row=6, column=0, sticky="w"
        )
        ttk.Entry(parent, textvariable=self.y1_var).grid(
            row=7, column=0, sticky="ew", pady=(6, 12)
        )

        ttk.Label(parent, text="Limite de grafica", style="Body.TLabel").grid(
            row=8, column=0, sticky="w"
        )
        ttk.Entry(parent, textvariable=self.time_limit_var).grid(
            row=9, column=0, sticky="ew", pady=(6, 18)
        )

        button_frame = ttk.Frame(parent, style="Card.TFrame")
        button_frame.grid(row=10, column=0, sticky="ew")
        button_frame.columnconfigure(0, weight=1)
        button_frame.columnconfigure(1, weight=1)
        ttk.Button(
            button_frame,
            text="Resolver",
            style="Accent.TButton",
            command=self.solve_equation,
        ).grid(row=0, column=0, sticky="ew", padx=(0, 6))
        ttk.Button(
            button_frame,
            text="Limpiar",
            style="Neutral.TButton",
            command=self.clear_form,
        ).grid(row=0, column=1, sticky="ew")

    def _build_content(self, parent: ttk.Frame) -> None:
        summary_frame = ttk.Frame(parent, style="Card.TFrame")
        summary_frame.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        summary_frame.columnconfigure(0, weight=1)
        summary_frame.columnconfigure(1, weight=1)

        ttk.Label(summary_frame, text="Resumen de solucion", style="Section.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 12)
        )

        self._create_result_card(
            summary_frame,
            row=1,
            column=0,
            title="ORDEN DETECTADO",
            variable=self.order_display_var,
            value_style="OrderValue.TLabel",
        )
        self._create_result_card(
            summary_frame,
            column=1,
            row=1,
            title="SOLUCION FINAL",
            variable=self.solution_var,
            value_style="HighlightFormula.TLabel",
        )

        notebook = ttk.Notebook(parent)
        notebook.grid(row=1, column=0, sticky="nsew")

        steps_frame = ttk.Frame(notebook, style="Card.TFrame")
        plot_frame = ttk.Frame(notebook, style="Card.TFrame")
        notebook.add(steps_frame, text="Procedimiento")
        notebook.add(plot_frame, text="Grafica")

        steps_frame.columnconfigure(0, weight=1)
        steps_frame.rowconfigure(0, weight=1)
        self.steps_text = tk.Text(
            steps_frame,
            wrap="word",
            bg="#241b18",
            fg="#f6ede3",
            relief="flat",
            font=(self.mono_font_family, 10),
            padx=16,
            pady=16,
            insertbackground="#f6ede3",
            spacing1=3,
            spacing3=3,
        )
        self.steps_text.grid(row=0, column=0, sticky="nsew")
        steps_scrollbar = ttk.Scrollbar(
            steps_frame,
            orient="vertical",
            command=self.steps_text.yview,
        )
        steps_scrollbar.grid(row=0, column=1, sticky="ns")
        self.steps_text.configure(yscrollcommand=steps_scrollbar.set)
        self.steps_text.tag_configure(
            "heading",
            font=(self.heading_font_family, 14, "bold"),
            foreground="#f4c9a7",
            spacing1=2,
            spacing3=12,
        )
        self.steps_text.tag_configure(
            "step",
            font=(self.body_font_family, 11, "bold"),
            foreground="#d6b59c",
            spacing1=12,
            spacing3=6,
        )
        self.steps_text.tag_configure(
            "label",
            font=(self.body_font_family, 10, "bold"),
            foreground="#f1dfcb",
        )
        self.steps_text.tag_configure(
            "body",
            font=(self.body_font_family, 10),
            foreground="#e2cdc0",
            spacing3=4,
        )
        self.steps_text.tag_configure(
            "formula",
            font=(self.mono_font_family, 10),
            foreground="#f6ede3",
            lmargin1=18,
            lmargin2=18,
            spacing3=8,
        )

        plot_frame.columnconfigure(0, weight=1)
        plot_frame.rowconfigure(0, weight=1)
        self.figure = Figure(figsize=(7.2, 4.6), dpi=100, facecolor="#3a2d28")
        self.axis = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=plot_frame)
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew")

    def _create_result_card(
        self,
        parent: ttk.Frame,
        row: int,
        column: int,
        title: str,
        variable: tk.StringVar,
        value_style: str,
    ) -> None:
        card = ttk.Frame(parent, padding=14, style="ResultCard.TFrame")
        card.grid(row=row, column=column, sticky="nsew", padx=(0 if column == 0 else 6, 0), pady=6)
        parent.rowconfigure(row, weight=1)
        ttk.Label(card, text=title, style="CardTitle.TLabel").pack(anchor="w")
        ttk.Label(
            card,
            textvariable=variable,
            style=value_style,
            justify="left",
            wraplength=340,
        ).pack(anchor="w", fill="x", pady=(10, 0))

    def solve_equation(self) -> None:
        try:
            result = LaplaceSolver.solve(
                self.equation_var.get(),
                self.y0_var.get(),
                self.y1_var.get(),
            )
            self._render_result(result)
            self.status_var.set(
                "Ecuacion resuelta correctamente con transformada de Laplace."
            )
        except Exception as error:
            self._reset_summary()
            self._render_message(
                "No fue posible resolver la ecuacion",
                f"{error}\n\nVerifica la sintaxis, el orden de la ecuacion y las condiciones iniciales.",
            )
            self._draw_placeholder_plot("Corrige la entrada para generar la grafica.")
            self.status_var.set(f"Error: {error}")

    def _render_result(self, result: LaplaceResult) -> None:
        self.order_display_var.set(f"{result.order}° orden")
        self.solution_var.set(f"y(t) = {self._format_card_text(result.time_solution)}")
        self._render_procedure(result)

        try:
            final_time = float(self.time_limit_var.get())
        except ValueError:
            self._draw_placeholder_plot("Ingresa un limite numerico valido para la grafica.")
            self.status_var.set(
                "La ecuacion se resolvio, pero el limite de grafica no es valido."
            )
            return

        try:
            time_values, solution_values = LaplaceSolver.build_plot_data(
                result.time_solution,
                final_time=final_time,
            )
        except Exception as plot_error:
            self._draw_placeholder_plot(str(plot_error))
            self.status_var.set(
                "La ecuacion se resolvio, pero no fue posible graficar la solucion."
            )
            return

        self.axis.clear()
        self.axis.plot(time_values, solution_values, color="#b86a44", linewidth=2.4)
        self.axis.set_title("Comportamiento de y(t)", fontsize=13, color="#f1dfcb")
        self.axis.set_xlabel("t", fontsize=11, color="#e8d6c7")
        self.axis.set_ylabel("y(t)", fontsize=11, color="#e8d6c7")
        self.axis.grid(True, linestyle="--", alpha=0.35)
        self.axis.set_facecolor("#241b18")
        self.axis.tick_params(colors="#e8d6c7")
        for spine in self.axis.spines.values():
            spine.set_color("#6a4a3a")
        self.figure.tight_layout()
        self.canvas.draw_idle()

    def _render_procedure(self, result: LaplaceResult) -> None:
        self.steps_text.configure(state="normal")
        self.steps_text.delete("1.0", "end")
        self.steps_text.insert("end", "Procedimiento paso a paso\n", "heading")

        self._insert_step(
            "1. Ecuacion interpretada",
            [
                ("Entrada", result.input_equation),
                ("Forma normalizada", self._format_formula(result.normalized_equation)),
                ("Orden", f"{result.order}"),
                ("Condiciones iniciales", self._format_initial_values(result)),
            ],
        )
        self._insert_step(
            "2. Aplicar la transformada de Laplace",
            [("Transformada", self._format_formula(result.raw_transform_equation))],
        )
        self._insert_step(
            "3. Reescribir en funcion de Y(s)",
            [("Correspondencia", self._format_formula(result.correspondence_equation))],
        )
        self._insert_step(
            "4. Sustituir las condiciones iniciales",
            [("Sustitucion", self._format_formula(result.initial_conditions_equation))],
        )
        self._insert_step(
            "5. Despejar en el dominio de Laplace",
            [("Resultado", f"Y(s) = {self._format_formula(result.laplace_solution)}")],
        )
        self._insert_step(
            "6. Aplicar la transformada inversa",
            [("Solucion final", f"y(t) = {self._format_formula(result.time_solution)}")],
        )

        self.steps_text.configure(state="disabled")

    def _insert_step(self, title: str, items: list[tuple[str, str]]) -> None:
        self.steps_text.insert("end", f"{title}\n", "step")
        for label, value in items:
            self.steps_text.insert("end", f"{label}\n", "label")
            self.steps_text.insert("end", f"{self._wrap_text(value)}\n", "formula")
        self.steps_text.insert("end", "\n", "body")

    def _render_message(self, title: str, message: str) -> None:
        self.steps_text.configure(state="normal")
        self.steps_text.delete("1.0", "end")
        self.steps_text.insert("end", f"{title}\n", "heading")
        self.steps_text.insert("end", f"{message}\n", "body")
        self.steps_text.configure(state="disabled")

    def _format_formula(self, expression: sp.Expr | sp.Equality | str) -> str:
        if isinstance(expression, str):
            return expression
        return sp.sstr(expression)

    def _format_card_text(self, expression: sp.Expr | sp.Equality) -> str:
        return self._wrap_text(self._format_formula(expression), width=42)

    def _wrap_text(self, text: str, width: int = 84) -> str:
        wrapped_lines = []
        for line in str(text).splitlines():
            wrapped_lines.append(
                textwrap.fill(
                    line,
                    width=width,
                    break_long_words=False,
                    break_on_hyphens=False,
                )
            )
        return "\n".join(wrapped_lines)

    def _format_initial_values(self, result: LaplaceResult) -> str:
        rows = [f"{name} = {sp.sstr(value)}" for name, value in result.initial_values.items()]
        return " | ".join(rows)

    def _reset_summary(self) -> None:
        self.order_display_var.set("--")
        self.solution_var.set("La solucion final aparecera aqui despues de resolver.")

    def _draw_placeholder_plot(self, message: str) -> None:
        self.axis.clear()
        self.axis.set_facecolor("#241b18")
        self.axis.text(
            0.5,
            0.5,
            message,
            ha="center",
            va="center",
            wrap=True,
            fontsize=11,
            color="#d9bfa7",
            transform=self.axis.transAxes,
        )
        self.axis.set_xticks([])
        self.axis.set_yticks([])
        for spine in self.axis.spines.values():
            spine.set_visible(False)
        self.figure.tight_layout()
        self.canvas.draw_idle()

    def clear_form(self) -> None:
        self.equation_var.set("")
        self.y0_var.set("")
        self.y1_var.set("")
        self._reset_summary()
        self._render_message(
            "Procedimiento",
            "Escribe una ecuacion diferencial, agrega las condiciones iniciales y presiona Resolver.",
        )
        self._draw_placeholder_plot("La grafica de la solucion se mostrara aqui despues de resolver.")
        self.status_var.set("Formulario limpio. Puedes capturar una nueva ecuacion.")
        self.equation_entry.focus_set()


def main() -> None:
    root = tk.Tk()
    CalculadoraApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
