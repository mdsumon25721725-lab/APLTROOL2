#!/usr/bin/env python3
"""Calc - calculator and unit converter (for Termux)."""
import sys
import math
from common import box, paint, pick

SAFE = {k: v for k, v in math.__dict__.items() if not k.startswith("_")}
SAFE.update({"abs": abs, "round": round})

UNITS = {
    ("km", "mi"): 0.621371, ("mi", "km"): 1.60934,
    ("kg", "lb"): 2.20462, ("lb", "kg"): 0.453592,
    ("m", "ft"): 3.28084, ("ft", "m"): 0.3048,
    ("l", "gal"): 0.264172, ("gal", "l"): 3.78541,
}


def calc(expr=None):
    expr = expr or input("  Expression (e.g. 12*3+5): ").strip()
    try:
        result = eval(expr, {"__builtins__": {}}, SAFE)
        print(paint(f"  = {result}", "green"))
    except Exception:
        print(paint("  Could not calculate that.", "red"))


def c_to_f(c):
    return c * 9 / 5 + 32


def f_to_c(f):
    return (f - 32) * 5 / 9


def convert(args=None):
    if args and len(args) >= 3:
        value, frm, to = args[0], args[1].lower(), args[2].lower()
    else:
        value = input("  Value: ").strip()
        frm = input("  From unit (km, mi, kg, lb, m, ft, l, gal, c, f): ").strip().lower()
        to = input("  To unit: ").strip().lower()
    try:
        value = float(value)
    except ValueError:
        print("  Invalid number.")
        return
    if frm == "c" and to == "f":
        print(paint(f"  = {c_to_f(value):.2f} F", "green"))
        return
    if frm == "f" and to == "c":
        print(paint(f"  = {f_to_c(value):.2f} C", "green"))
        return
    factor = UNITS.get((frm, to))
    if factor is None:
        print("  Unknown conversion. Try: km<->mi, kg<->lb, m<->ft, l<->gal, c<->f")
        return
    print(paint(f"  = {value * factor:.3f} {to}", "green"))


ACTIONS = [
    ("calc", "Do a calculation"),
    ("convert", "Convert units"),
]


def do(action, extra=None):
    if action == "calc":
        calc(" ".join(extra) if extra else None)
    else:
        convert(extra if extra else None)


def menu():
    from common import simple_menu
    simple_menu("CALC", ACTIONS, lambda a: do(a))


def main():
    args = sys.argv[1:]
    if not args:
        menu()
        return
    action = pick(ACTIONS, args[0])
    if not action:
        print("Words: " + ", ".join(w for w, _ in ACTIONS))
        return
    do(action, args[1:])


if __name__ == "__main__":
    main()
