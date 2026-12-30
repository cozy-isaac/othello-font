import sys, math, os, pickle
from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import GlyphComponent, Glyph
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from otlib import *
from othello import *
import otlib
DEJAVU = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "third_party", "dejavu", "")
OUT, SLOTS = sys.argv[1], int(sys.argv[2])                          # and DEPTH in the environment, read by othello.py
MSG = {"TI": "your turn", "TSTART": "type a move", "TL": "can't go there", "TYOU": "you win!", "TFONT": "the font wins", "TDRAW": "a draw",
       "TBAD": "letter first", "TOUT": "no turns left"} | {"TCOL%d" % c: "abcdefgh"[c] + "\u2026" for c in range(8)}
STAT = {m: alloc("STAT", m) for m in MSG}
BOARD = alloc("BOARD")
program(SLOTS)
single({HI: BOARD} | {G[m,]: STAT[m] for m in MSG if not m.startswith("TCOL")} | {TCOL[c,]: STAT["TCOL%d" % c] for c in range(8)})
# Browsers decide what to reuse while you type from "unsafe to break" flags; make sure the whole run is flagged.
out = {g for g in G.values() if not FIRST <= g < LAST}
rev([Rule({g: g for g in out}, back=[out])], free=False)

# ------------------------------------------------------------ outlines
mono = TTFont(DEJAVU + "DejaVuSansMono-Bold.ttf"); base = TTFont(DEJAVU + "DejaVuSansMono.ttf")
UPM, CELL, TOP, LEFT, EDGE = 1000, 1000, -1080, 560, 110
def text(pen, font, t, x, y, sc):
    gs, cm = font.getGlyphSet(), font.getBestCmap(); s = sc * UPM / font["head"].unitsPerEm
    for c in t:
        r = DecomposingRecordingPen(gs); gs[cm[ord(c)]].draw(r); r.replay(TransformPen(pen, (s, 0, 0, s, x, y))); x += gs[cm[ord(c)]].width * s
def circle(p, x, y, r, cw=True):
    n = 8; k = r / math.cos(math.pi / n); q = [(x + (r if i % 2 == 0 else k) * math.cos(math.pi * i / n), y + (r if i % 2 == 0 else k) * math.sin(math.pi * i / n)) for i in range(2 * n)]
    if cw: q = [q[0]] + q[:0:-1]
    q = [(round(a), round(b)) for a, b in q]
    p.moveTo(q[0]); 
    for i in range(1, 2 * n, 2): p.qCurveTo(q[i], q[(i + 1) % (2 * n)])
    p.closePath()
def rrect(p, x0, y0, x1, y1, r):
    p.moveTo((x0 + r, y0)); p.lineTo((x0 + r, y0))
    p.qCurveTo((x0, y0), (x0, y0 + r)); p.lineTo((x0, y1 - r)); p.qCurveTo((x0, y1), (x0 + r, y1)); p.lineTo((x1 - r, y1))
    p.qCurveTo((x1, y1), (x1, y1 - r)); p.lineTo((x1, y0 + r)); p.qCurveTo((x1, y0), (x1 - r, y0)); p.closePath()
def draw(f):
    p = TTGlyphPen(None); f(p); return p.glyph()
XC = lambda c: LEFT + EDGE + c * CELL + CELL // 2
YC = lambda r: TOP - EDGE - r * CELL - CELL // 2
RAD = 410
RIGHT, BOTTOM = LEFT + 8 * CELL + 2 * EDGE, TOP - 8 * CELL - 2 * EDGE
gl, helpers, layers, adv = {}, {}, {}, {}
name = lambda g: "g%05d" % g
s = UPM / base["head"].unitsPerEm; CWD = round(base["hmtx"]["a"][0] * s)
for c, g in CHR.items(): gl[name(g)] = draw(lambda p: text(p, base, c, 0, 0, 1)); adv[g] = CWD
def box(p, x0, y0, x1, y1): p.moveTo((x0, y0)); p.lineTo((x0, y1)); p.lineTo((x1, y1)); p.lineTo((x1, y0)); p.closePath()
def grid(p):
    for i in range(1, 8):
        box(p, XC(0) + (i - 1) * CELL + CELL // 2 - 14, BOTTOM + EDGE, XC(0) + (i - 1) * CELL + CELL // 2 + 14, TOP - EDGE)
        box(p, LEFT + EDGE, YC(0) - (i - 1) * CELL - CELL // 2 - 14, RIGHT - EDGE, YC(0) - (i - 1) * CELL - CELL // 2 + 14)
def names(p):
    for i in range(8): text(p, mono, "abcdefgh"[i], XC(i) - 166, TOP + 130, .55); text(p, mono, str(i + 1), 60, YC(i) - 200, .55)
def unit(nm, f): helpers[nm] = draw(f)
unit("shade", lambda p: rrect(p, LEFT, BOTTOM - 70, RIGHT, TOP - 400, 220)); unit("frame", lambda p: rrect(p, LEFT, BOTTOM, RIGHT, TOP, 220))
unit("grid", grid); unit("names", names)
unit("stars", lambda p: [circle(p, XC(c) + CELL // 2, YC(r) - CELL // 2, 60) for c in (1, 5) for r in (1, 5)])
unit("under", lambda p: circle(p, 0, -34, RAD)); unit("disc", lambda p: circle(p, 0, 0, RAD)); unit("inner", lambda p: circle(p, 0, 0, 300))
unit("dot", lambda p: circle(p, 0, 0, 105)); unit("can", lambda p: circle(p, 0, 0, 120))
def comp(h, x, y):
    g = Glyph(); g.numberOfContours = -1; c = GlyphComponent(); c.glyphName, c.x, c.y, c.flags = h, x, y, 6; g.components = [c]; return g
PAL = ["#1E8F5E", "#176E48", "#125A3A", "#17181C", "#2C2E36", "#08090B", "#FFFDF5", "#EAE5D6", "#BDB59E", "#E5383B", "#8FD3AE"]
GREEN, DEEP, LINE, BLACK, BLACK2, BLACK3, WHITE, WHITE2, WHITE3, RED, MINT = range(len(PAL)); INK = 0xFFFF
def put(h, p):
    n = "%s_%d" % (h, p)
    if n not in helpers: helpers[n] = comp(h, XC(p % 8), YC(p // 8))
    return n
for (k, p), g in Z.items():
    a, i, u = (BLACK, BLACK2, BLACK3) if k == "you" else (WHITE, WHITE2, WHITE3)
    L = [(put("can", p), MINT)] if k == "can" else [(put("under", p), u), (put("disc", p), a), (put("inner", p), i)]
    if k == "last": L.append((put("dot", p), RED))
    layers[name(g)] = L; gl[name(g)] = comp("can" if k == "can" else "disc", XC(p % 8), YC(p // 8))
layers[name(BOARD)] = [("shade", DEEP), ("frame", GREEN), ("grid", LINE), ("stars", LINE), ("names", INK)]
gl[name(BOARD)] = draw(lambda p: (rrect(p, LEFT, BOTTOM, RIGHT, TOP, 220), names(p)))

for m, g in STAT.items(): gl[name(g)] = draw(lambda p: text(p, mono, MSG[m], LEFT, 40, .57))
unit("ring", lambda p: (circle(p, 0, 0, 262))); unit("mini", lambda p: circle(p, 0, 0, 218))
for (who, n), g in SCORE.items():
    x = RIGHT - (3200 if who == "U" else 1560); nm = "score%s%d" % (who, n)
    helpers[nm] = draw(lambda p: text(p, mono, str(n), x + 640, 40, .74)); helpers["ring" + who] = comp("ring", x + 270, 290); helpers["mini" + who] = comp("mini", x + 270, 290)
    layers[name(g)] = [("ring" + who, INK), ("mini" + who, BLACK if who == "U" else WHITE), (nm, INK)]; gl[name(g)] = helpers[nm]

order = [name(i) for i in range(len(G))] + sorted(helpers)
empty = TTGlyphPen(None).glyph(); full = {n: empty for n in order}; full.update(gl); full.update(helpers)
fb = FontBuilder(UPM, isTTF=True); fb.setupGlyphOrder(order); fb.setupCharacterMap({ord(c): name(g) for c, g in CHR.items()}); fb.setupGlyf(full)
ASC, DESC = 900, BOTTOM - 130
fb.setupHorizontalMetrics({n: (adv.get(i, 0), getattr(full[n], "xMin", 0) or 0) for i, n in enumerate(order)})
fb.setupHorizontalHeader(ascent=ASC, descent=DESC)
fb.setupNameTable({"familyName": "Othello Quick" if DEPTH == 1 else "Othello Strong", "styleName": "Regular", "copyright": "Letter outlines derived from DejaVu Sans Mono (Bitstream Vera license)."})
fb.setupOS2(sTypoAscender=ASC, sTypoDescender=DESC, sTypoLineGap=0, usWinAscent=ASC, usWinDescent=-DESC, fsSelection=0xC0, version=4); fb.setupPost(keepGlyphNames=False)
f = fb.font
f["COLR"] = buildCOLR(layers, version=0, glyphMap=f.getReverseGlyphMap())
f["CPAL"] = buildCPAL([[tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)) + (1,) for c in PAL]])
write_tables(f, range(FIRST, LAST), pad=int(os.environ.get("PADDING", 3000000)))
print("glyphs", len(order)); assert len(order) < 65536
f.save(OUT + ".ttf"); f.flavor = "woff2"; f.save(OUT + ".woff2")
print({e: os.path.getsize(OUT + e) for e in (".ttf", ".woff2")})
pickle.dump({v: k for k, v in G.items()}, open(OUT + ".pkl", "wb"))
