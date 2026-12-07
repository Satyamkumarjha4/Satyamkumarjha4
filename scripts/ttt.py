#!/usr/bin/env python3
"""Community tic-tac-toe for the profile README.

GitHub Actions runs this when someone opens an issue titled "ttt|move|<1-9>".
Visitors play X, the minimax bot plays O, and everyone shares one board.
Run with --render to redraw the board in README.md without making a move.
"""
import json
import os
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "game" / "state.json"
README = ROOT / "README.md"
COMMENT = ROOT / "comment.md"
REPO = "Satyamkumarjha4/Satyamkumarjha4"
START, END = "<!-- TTT:START -->", "<!-- TTT:END -->"
LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
TITLE = re.compile(r"ttt\|move\|([1-9])")
LOGIN = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})")


def winner(b):
    for x, y, z in LINES:
        if b[x] != " " and b[x] == b[y] == b[z]:
            return b[x]
    return "draw" if " " not in b else None


def score(b, turn, depth):
    w = winner(b)
    if w == "O":
        return 10 - depth
    if w == "X":
        return depth - 10
    if w == "draw":
        return 0
    nxt = "X" if turn == "O" else "O"
    vals = []
    for i in range(9):
        if b[i] == " ":
            b[i] = turn
            vals.append(score(b, nxt, depth + 1))
            b[i] = " "
    return max(vals) if turn == "O" else min(vals)


def ai_move(b):
    best, moves = None, []
    for i in range(9):
        if b[i] == " ":
            b[i] = "O"
            s = score(b, "X", 1)
            b[i] = " "
            if best is None or s > best:
                best, moves = s, [i]
            elif s == best:
                moves.append(i)
    return random.choice(moves)


def move_link(n):
    return (f"https://github.com/{REPO}/issues/new?title=ttt%7Cmove%7C{n}"
            "&body=Just+press+%22Create%22.+The+bot+answers+in+about+a+minute.")


def render(state):
    b = state["board"]
    sym = {"X": "❌", "O": "⭕"}
    rows = []
    for r in range(3):
        cells = []
        for c in range(3):
            i = r * 3 + c
            inner = sym[b[i]] if b[i] != " " else f'<a href="{move_link(i + 1)}">⬜</a>'
            cells.append(f'<td align="center" width="64" height="64">{inner}</td>')
        rows.append("<tr>" + "".join(cells) + "</tr>")
    st = state["stats"]
    recent = " · ".join(f"<code>{m}</code>" for m in state["recent"]) or "<i>no moves yet: be first</i>"
    last = f"<br><sub>{state['last']}</sub>" if state.get("last") else ""
    return "\n".join([
        START,
        '<div align="center">',
        "<table>", *rows, "</table>",
        f"<sub><b>{st['games']}</b> games · bot wins <b>{st['ai']}</b> · draws <b>{st['draw']}</b> · "
        f"humans <b>{st['human']}</b> <i>(it can't lose. prove me wrong.)</i></sub>",
        f"<br><sub>recent moves: {recent}</sub>{last}",
        "</div>",
        END,
    ])


def write_readme(state):
    text = README.read_text(encoding="utf-8")
    a, b = text.index(START), text.index(END) + len(END)
    README.write_text(text[:a] + render(state) + text[b:], encoding="utf-8")


def play(state, title, user):
    m = TITLE.fullmatch(title.strip())
    if not m:
        return "That title isn't a move I understand. Click an empty square in the README instead."
    i = int(m[1]) - 1
    b = state["board"]
    if b[i] != " ":
        return f"Square {i + 1} is already taken (someone got there first). Pick an empty one on the profile."
    b[i] = "X"
    state["recent"] = ([f"{user} → {i + 1}"] + state["recent"])[:5]
    result, ai = winner(b), None
    if result is None:
        ai = ai_move(b)
        b[ai] = "O"
        result = winner(b)
    msg = f"You played **{i + 1}**." + (f" The bot answered with **{ai + 1}**." if ai is not None else "")
    if result:
        key = {"O": "ai", "X": "human", "draw": "draw"}[result]
        state["stats"]["games"] += 1
        state["stats"][key] += 1
        state["last"] = {"O": "last game: the bot won",
                         "X": f"last game: {user} beat the bot (?!)",
                         "draw": "last game: draw"}[result]
        msg += "\n\n" + {"O": "Game over: the bot wins this one.",
                         "X": "You beat it?! That should be impossible. Screenshot it.",
                         "draw": "Draw. Honestly, that's the best result against it."}[result]
        msg += " A fresh board is up."
        state["board"] = [" "] * 9
    return msg


def main():
    state = json.loads(STATE.read_text(encoding="utf-8"))
    if "--render" in sys.argv:
        write_readme(state)
        return
    user = os.environ.get("ISSUE_USER", "")
    if not LOGIN.fullmatch(user):
        user = "someone"
    msg = play(state, os.environ.get("ISSUE_TITLE", ""), user)
    STATE.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    write_readme(state)
    COMMENT.write_text(f"@{user} {msg}\n\nSee the board: https://github.com/Satyamkumarjha4\n", encoding="utf-8")


if __name__ == "__main__":
    main()
