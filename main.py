# JAVILLA CALCULATOR 2.0 - Android version (Kivy)
# Save this file as: main.py
#
# Run with Kivy on Android or package it into an APK with Buildozer.
# This version replaces the old Tkinter interface with a touch-friendly Kivy UI.

import ast
import operator
import math

from kivy.app import App
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle


# JAVILLA colour theme
DARK = (0.03, 0.05, 0.04, 1)
PANEL = (0.07, 0.11, 0.08, 1)
GREEN = (0.22, 0.95, 0.48, 1)
GREEN_DARK = (0.08, 0.40, 0.20, 1)
WHITE = (0.96, 1, 0.97, 1)
GREY = (0.60, 0.68, 0.62, 1)
RED = (1, 0.35, 0.35, 1)

Window.clearcolor = DARK


# Safe mathematical evaluator: it does not use Python eval().
_ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def safe_calculate(expression):
    expression = expression.replace("×", "*").replace("÷", "/")
    expression = expression.replace("−", "-").replace("%", "/100")
    tree = ast.parse(expression, mode="eval")

    def visit(node):
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_OPERATORS:
            left = visit(node.left)
            right = visit(node.right)
            # Avoid extremely large exponent calculations.
            if isinstance(node.op, ast.Pow) and abs(right) > 10:
                raise ValueError("Power is too large")
            result = _ALLOWED_OPERATORS[type(node.op)](left, right)
            if not math.isfinite(result):
                raise ValueError("Result is not finite")
            return result
        if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_OPERATORS:
            return _ALLOWED_OPERATORS[type(node.op)](visit(node.operand))
        raise ValueError("Invalid expression")

    return visit(tree)


class CalculatorButton(Button):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0, 0, 0, 0)
        self.color = WHITE
        self.font_size = sp(23)
        self.bold = True
        self.size_hint_y = 1
        self.bind(pos=self._draw_background, size=self._draw_background)
        with self.canvas.before:
            self._button_color = Color(*PANEL)
            self._button_rect = RoundedRectangle(pos=self.pos, size=self.size,
                                                  radius=[dp(17)])
        self.bind(pos=self._update_rect, size=self._update_rect)

    def _draw_background(self, *_):
        pass

    def _update_rect(self, *_):
        self._button_rect.pos = self.pos
        self._button_rect.size = self.size


class JavillaCalculator(App):
    def build(self):
        self.title = "JAVILLA Calculator 2.0"
        self.expression = ""
        self.just_calculated = False

        root = BoxLayout(orientation="vertical",
                         padding=[dp(16), dp(18), dp(16), dp(16)],
                         spacing=dp(12))
        root.canvas.before.clear()
        with root.canvas.before:
            Color(*DARK)
            self.bg_rect = RoundedRectangle(pos=root.pos, size=root.size)
        root.bind(pos=self._update_bg, size=self._update_bg)

        # App heading
        heading = BoxLayout(orientation="vertical",
                            size_hint_y=None, height=dp(58), spacing=dp(2))
        title = Label(text="[b]JAVILLA[/b] [color=39F278]CALCULATOR 2.0[/color]",
                      markup=True, color=WHITE, font_size=sp(21),
                      halign="left", valign="middle", size_hint_y=0.65)
        title.bind(size=lambda obj, value: setattr(obj, "text_size", value))
        subtitle = Label(text="SMART • SIMPLE • POWERFUL",
                         color=GREY, font_size=sp(10),
                         halign="left", valign="middle", size_hint_y=0.35)
        subtitle.bind(size=lambda obj, value: setattr(obj, "text_size", value))
        heading.add_widget(title)
        heading.add_widget(subtitle)
        root.add_widget(heading)

        # Display panel
        display_panel = BoxLayout(orientation="vertical",
                                  padding=[dp(16), dp(12)],
                                  spacing=dp(5), size_hint_y=0.30)
        with display_panel.canvas.before:
            Color(*PANEL)
            self.display_bg = RoundedRectangle(pos=display_panel.pos,
                                               size=display_panel.size,
                                               radius=[dp(22)])
        display_panel.bind(pos=self._update_display_bg,
                           size=self._update_display_bg)

        self.expression_label = Label(
            text="", color=GREY, font_size=sp(20),
            halign="right", valign="bottom", size_hint_y=0.45)
        self.expression_label.bind(
            size=lambda obj, value: setattr(obj, "text_size", value))
        self.result_label = Label(
            text="[color=39F278]🌿 0[/color]", markup=True,
            color=GREEN, font_size=sp(38), bold=True,
            halign="right", valign="middle", size_hint_y=0.55)
        self.result_label.bind(
            size=lambda obj, value: setattr(obj, "text_size", value))
        display_panel.add_widget(self.expression_label)
        display_panel.add_widget(self.result_label)
        root.add_widget(display_panel)

        # Calculator keypad
        keys = [
            ["AC", "DEL", "%", "÷"],
            ["7", "8", "9", "×"],
            ["4", "5", "6", "−"],
            ["1", "2", "3", "+"],
            ["±", "0", ".", "="],
        ]
        keypad = GridLayout(cols=4, spacing=dp(9),
                            size_hint_y=0.70)
        for row in keys:
            for key in row:
                btn = CalculatorButton(text=key)
                if key in ("÷", "×", "−", "+"):
                    btn.color = GREEN
                    self._set_button_colour(btn, GREEN_DARK)
                elif key == "=":
                    btn.color = DARK
                    self._set_button_colour(btn, GREEN)
                elif key == "AC":
                    btn.color = RED
                elif key in ("DEL", "%", "±"):
                    btn.color = GREEN
                btn.bind(on_release=lambda instance, value=key:
                         self.press(value))
                keypad.add_widget(btn)

        root.add_widget(keypad)

        footer = Label(text="Made with Python • JAVILLA",
                       color=GREY, font_size=sp(10),
                       size_hint_y=None, height=dp(20))
        root.add_widget(footer)
        return root

    def _set_button_colour(self, button, colour):
        # Change the rounded button background colour.
        button._button_color.rgba = colour

    def _update_bg(self, widget, *_):
        self.bg_rect.pos = widget.pos
        self.bg_rect.size = widget.size

    def _update_display_bg(self, widget, *_):
        self.display_bg.pos = widget.pos
        self.display_bg.size = widget.size

    def press(self, key):
        if key == "AC":
            self.expression = ""
            self.just_calculated = False
            self.expression_label.text = ""
            self.result_label.text = "[color=39F278]🌿 0[/color]"
            return

        if key == "DEL":
            if self.just_calculated:
                self.expression = ""
                self.just_calculated = False
            else:
                self.expression = self.expression[:-1]
            self.expression_label.text = self.expression
            self.result_label.text = "[color=39F278]🌿[/color]"
            return

        if key == "=":
            self.calculate()
            return

        if key == "±":
            if not self.expression:
                return
            try:
                value = safe_calculate(self.expression)
                self.expression = str(-value)
                self.expression_label.text = self.expression
                self.result_label.text = "[color=39F278]🌿 " + self._format(value * -1) + "[/color]"
                self._animate_result()
            except Exception:
                pass
            return

        if key == ".":
            # Allow only one decimal point in the current number.
            current = self.expression.replace("+", " ").replace("−", " ")
            current = current.replace("×", " ").replace("÷", " ")
            current = current.replace("*", " ").replace("/", " ")
            current = current.replace("%", " ").split(" ")[-1]
            if "." in current:
                return

        if self.just_calculated and key not in ("+", "−", "×", "÷", "%"):
            self.expression = ""

        self.just_calculated = False
        self.expression += key
        self.expression_label.text = self.expression
        self.result_label.text = "[color=39F278]🌿[/color]"

    def calculate(self):
        if not self.expression.strip():
            return
        try:
            result = safe_calculate(self.expression)
            self.expression_label.text = self.expression + " ="
            self.result_label.text = "[color=39F278]🌿 " + self._format(result) + "[/color]"
            self.just_calculated = True
            self._animate_result()
        except ZeroDivisionError:
            self.result_label.text = "[color=FF6666]Cannot divide by zero[/color]"
        except Exception:
            self.result_label.text = "[color=FF6666]Invalid calculation[/color]"

    @staticmethod
    def _format(value):
        if isinstance(value, float) and value.is_integer():
            return f"{int(value):,}"
        if isinstance(value, float):
            return f"{value:,.8f}".rstrip("0").rstrip(".")
        return f"{value:,}"

    def _animate_result(self):
        self.result_label.font_size = sp(30)
        anim = Animation(font_size=sp(42), duration=0.18, t="out_back")
        anim.start(self.result_label)
        self.result_label.opacity = 0.35
        Animation(opacity=1, duration=0.22).start(self.result_label)


if __name__ == "__main__":
    JavillaCalculator().run()
