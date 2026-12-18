
import tkinter as tk
import ast
import operator
import math

# ==========================================
# JAVILLA CALCULATOR 2.0
# ==========================================

root = tk.Tk()
root.title("JAVILLA Calculator")
root.geometry("360x640")
root.configure(bg="#080F0A")
root.resizable(True, True)

GREEN = "#39FF14"
DARK = "#080F0A"
PANEL = "#142018"
WHITE = "#FFFFFF"
GREY = "#8C9B8D"

expression = ""
just_calculated = False

display_var = tk.StringVar(value="0")
answer_var = tk.StringVar(value="🌱 READY")

# ==========================================
# SAFE MATHEMATICAL CALCULATIONS
# ==========================================

operators = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos
}


def safe_calculate(node):

    if isinstance(node, ast.Expression):
        return safe_calculate(node.body)

    if isinstance(node, ast.Constant):
        if type(node.value) in (int, float):
            return node.value
        raise ValueError("Invalid number")

    if isinstance(node, ast.BinOp):
        op = type(node.op)

        if op not in operators:
            raise ValueError("Invalid operator")

        left = safe_calculate(node.left)
        right = safe_calculate(node.right)

        return operators[op](left, right)

    if isinstance(node, ast.UnaryOp):
        op = type(node.op)

        if op not in operators:
            raise ValueError("Invalid operator")

        return operators[op](safe_calculate(node.operand))

    raise ValueError("Invalid expression")


def calculate(text):

    tree = ast.parse(text, mode="eval")
    result = safe_calculate(tree)

    if not math.isfinite(result):
        raise ValueError("Number too large")

    return result


def format_number(number):

    if abs(number) < 1e-10:
        number = 0

    if number == int(number):
        return str(int(number))

    return f"{number:.10g}"


# ==========================================
# DISPLAY
# ==========================================

header = tk.Label(
    root,
    text="🌱 JAVILLA CALCULATOR",
    font=("Arial", 19, "bold"),
    bg=DARK,
    fg=GREEN
)

header.pack(pady=(15, 5))

subtitle = tk.Label(
    root,
    text="SMART • SIMPLE • POWERFUL",
    font=("Arial", 9),
    bg=DARK,
    fg=GREY
)

subtitle.pack(pady=3)

display_frame = tk.Frame(
    root,
    bg=PANEL,
    padx=15,
    pady=15
)

display_frame.pack(
    fill="x",
    padx=12,
    pady=15
)

display_label = tk.Label(
    display_frame,
    textvariable=display_var,
    font=("Arial", 27, "bold"),
    bg=PANEL,
    fg=GREEN,
    anchor="e"
)

display_label.pack(fill="x", pady=12)

answer_label = tk.Label(
    display_frame,
    textvariable=answer_var,
    font=("Arial", 17, "bold"),
    bg=PANEL,
    fg=WHITE,
    anchor="e"
)

answer_label.pack(fill="x", pady=5)


# ==========================================
# ANSWER ANIMATION
# ==========================================

def animate_answer(result):

    answer_label.config(fg=GREEN)

    steps = 12
    counter = 0

    def animation():

        nonlocal counter

        counter += 1

        progress = counter / steps
        current = result * progress

        answer_var.set(
            "🌱 " + format_number(current)
        )

        if counter < steps:
            root.after(25, animation)

        else:
            answer_var.set(
                "🌱 " + format_number(result)
            )

    animation()


# ==========================================
# BUTTON FUNCTIONS
# ==========================================

def refresh():

    display_var.set(expression if expression else "0")


def press(value):

    global expression, just_calculated

    if just_calculated:

        if value in "+-×÷":
            expression = format_number(
                calculate(expression)
            )
        else:
            expression = ""

        just_calculated = False

    if value == "×":
        expression += "*"

    elif value == "÷":
        expression += "/"

    else:
        expression += value

    refresh()


def clear():

    global expression, just_calculated

    expression = ""
    just_calculated = False

    display_var.set("0")
    answer_var.set("🌱 READY")
    answer_label.config(fg=WHITE)


def delete():

    global expression, just_calculated

    just_calculated = False
    expression = expression[:-1]

    refresh()


def percentage():

    global expression, just_calculated

    try:
        if not expression:
            return

        value = calculate(expression)

        expression = format_number(value / 100)

        just_calculated = False
        refresh()

        answer_var.set("🌱 PERCENTAGE")

    except Exception:
        answer_var.set("Invalid percentage")


def calculate_answer():

    global expression, just_calculated

    try:

        if not expression:
            return

        original = expression

        result = calculate(expression)

        if abs(result) > 1e100:
            raise ValueError("Result too large")

        formatted = format_number(result)

        history_list.insert(
            0,
            original.replace("*", "×").replace("/", "÷")
            + " = " + formatted
        )

        expression = formatted
        just_calculated = True

        animate_answer(result)
        refresh()

    except ZeroDivisionError:

        answer_var.set("Cannot divide by zero")
        answer_label.config(fg="#FF5555")

    except Exception:

        answer_var.set("Check your calculation")
        answer_label.config(fg="#FF5555")


# ==========================================
# BUTTON DESIGN
# ==========================================

button_frame = tk.Frame(root, bg=DARK)

button_frame.pack(
    fill="both",
    expand=True,
    padx=12,
    pady=5
)

buttons = [
    ["C", "DEL", "%", "÷"],
    ["7", "8", "9", "×"],
    ["4", "5", "6", "-"],
    ["1", "2", "3", "+"],
    ["(", "0", ".", "="]
]


def button_action(value):

    if value == "C":
        clear()

    elif value == "DEL":
        delete()

    elif value == "%":
        percentage()

    elif value == "=":
        calculate_answer()

    else:
        press(value)


for row_index, row in enumerate(buttons):

    button_frame.rowconfigure(
        row_index,
        weight=1
    )

    for col_index, value in enumerate(row):

        button_frame.columnconfigure(
            col_index,
            weight=1
        )

        if value == "=":
            bg_color = GREEN
            fg_color = DARK

        elif value in ["C", "DEL", "%", "÷",
                       "×", "-", "+"]:
            bg_color = "#24442A"
            fg_color = GREEN

        else:
            bg_color = PANEL
            fg_color = WHITE

        btn = tk.Button(
            button_frame,
            text=value,
            font=("Arial", 17, "bold"),
            bg=bg_color,
            fg=fg_color,
            activebackground=GREEN,
            activeforeground=DARK,
            relief="flat",
            bd=0,
            command=lambda v=value: button_action(v)
        )

        btn.grid(
            row=row_index,
            column=col_index,
            sticky="nsew",
            padx=4,
            pady=4
        )


# ==========================================
# CALCULATION HISTORY
# ==========================================

history_title = tk.Label(
    root,
    text="🌱 RECENT CALCULATIONS",
    font=("Arial", 12, "bold"),
    bg=DARK,
    fg=GREEN
)

history_title.pack(pady=(8, 4))

history_frame = tk.Frame(root, bg=PANEL)

history_frame.pack(
    fill="x",
    padx=12,
    pady=(0, 10)
)

history_list = tk.Listbox(
    history_frame,
    height=4,
    font=("Arial", 11),
    bg=PANEL,
    fg=WHITE,
    selectbackground=GREEN,
    selectforeground=DARK,
    relief="flat",
    bd=0
)

history_list.pack(
    fill="both",
    expand=True,
    padx=8,
    pady=6
)


# ==========================================
# FOOTER
# ==========================================

footer = tk.Label(
    root,
    text="JAVILLA TECH © 2026",
    font=("Arial", 9),
    bg=DARK,
    fg=GREY
)

footer.pack(pady=(0, 8))


# ==========================================
# KEYBOARD SUPPORT
# ==========================================

def keyboard_input(event):

    key = event.char

    if key in "0123456789.+-*/()":
        press(key)

    elif event.keysym == "Return":
        calculate_answer()

    elif event.keysym == "BackSpace":
        delete()

    elif event.keysym == "Escape":
        clear()


root.bind("<Key>", keyboard_input)

# ==========================================
# START APPLICATION
# ==========================================

root.mainloop()
