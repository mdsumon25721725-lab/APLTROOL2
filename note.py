#!/usr/bin/env python3
"""Note - quick notes saved on this phone (for Termux)."""
import json
import os
import sys
import datetime
from common import box, paint, pick

PATH = os.path.expanduser("~/.apl-notes.json")


def load():
    if not os.path.exists(PATH):
        return []
    try:
        with open(PATH) as f:
            return json.load(f)
    except Exception:
        return []


def save(notes):
    with open(PATH, "w") as f:
        json.dump(notes, f, indent=2)


def add(text=None):
    text = text or input("  Note text: ").strip()
    if not text:
        print("  Nothing to save.")
        return
    notes = load()
    notes.append({"id": len(notes) + 1, "text": text,
                   "when": datetime.datetime.now().strftime("%d %b %H:%M")})
    save(notes)
    print(paint("  Saved.", "green"))


def list_notes(_=None):
    notes = load()
    if not notes:
        print("  No notes yet. Add one with: apl note add")
        return
    lines = [(f"{n['id']:>2}. {n['text'][:34]}", None) for n in notes]
    box("YOUR NOTES", lines)


def view(nid=None):
    nid = nid or input("  Note number: ").strip()
    notes = load()
    match = next((n for n in notes if str(n["id"]) == str(nid)), None)
    if not match:
        print("  Not found.")
        return
    box(f"NOTE {match['id']} - {match['when']}", [(match["text"], None)])


def delete(nid=None):
    nid = nid or input("  Note number to delete: ").strip()
    notes = load()
    remaining = [n for n in notes if str(n["id"]) != str(nid)]
    if len(remaining) == len(notes):
        print("  Not found.")
        return
    for i, n in enumerate(remaining, 1):
        n["id"] = i
    save(remaining)
    print(paint("  Deleted.", "green"))


ACTIONS = [
    ("add", "Add a new note"),
    ("list", "List all notes"),
    ("view", "View one note"),
    ("delete", "Delete a note"),
]


def do(action, extra=None):
    {"add": add, "list": list_notes, "view": view, "delete": delete}[action](extra[0] if extra else None)


def menu():
    from common import simple_menu
    simple_menu("NOTES", ACTIONS, lambda a: do(a))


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
