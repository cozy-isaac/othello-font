"""Redraw the boards in "How this works" from the engine's real decision after d3. Run `make figure`."""
import os, re, subprocess
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "")
out = subprocess.run([os.environ.get("EXPLAIN", root + "font/solver/explain"), root + "font/weights.txt", "d3"], capture_output=True, text=True, check=True).stdout.split("\n")
sq = lambda p: "abcdefgh"[int(p) % 8] + str(int(p) // 8 + 1)
def board(b, new):
    d = lambda c: "".join("M%d %dh0" % (i % 8 * 10 + 5, i // 8 * 10 + 5) for i in range(64) if b[i] == c)
    return '<svg viewBox="0 0 80 80" aria-hidden="true"><use href="#bd"/><path class="b" d="%s"/><path class="w" d="%s"/><circle cx="%d" cy="%d" r="1.6" fill="#e5383b"/></svg>' % (d("U"), d("F"), int(new) % 8 * 10 + 5, int(new) // 8 * 10 + 5)
rows, picks = [], None
for l in out:
    t = l.split()
    if t and t[0] == "picks": picks = t[1]
    if t and t[0] == "move": rows.append((t[1], t[2], []))
    if t and t[0] == "answer": rows[-1][2].append((t[1], int(t[2]), t[3]))
html = ""
for move, b, answers in rows:
    low = min(a[1] for a in answers); k = next(i for i, a in enumerate(answers) if a[1] == low)
    html += '<div class="row%s"><div class="mine">%s<span>%s</span></div><div class="bs">%s</div></div>\n' % (" pick" if move == picks else "", board(b, move), "Font plays " + sq(move) + (", its choice" if move == picks else ""),
        "".join('<div%s>%s<span>%s: %d%%</span></div>' % (' class="worst"' if i == k else "", board(a[2], a[0]), sq(a[0]), a[1]) for i, a in enumerate(answers)))
p = root + "docs/index.html"; h = open(p, encoding="utf-8").read()
h, n = re.subn(r"(<!--boards-->).*?(<!--/boards-->)", lambda m: m[1] + "\n" + html + m[2], h, flags=re.S); assert n == 1
open(p, "w", encoding="utf-8").write(h); print("\n".join("%s %s" % (sq(m), [(sq(a[0]), a[1]) for a in an]) for m, _, an in rows), "picks", sq(picks))
