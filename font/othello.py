"""Othello as OpenType GSUB rules. You are black and move first; the font is white.

A turn: play your move on the real board, copy the board once for each move the font has, copy each of those once for
each answer you have, score them all, and play the move whose best answer is worst for you. solver/engine.h is the same
engine in C++. Square p = row * 8 + column. Each glyph knows its own square, so no rule can run off the edge.
"""
import os
from otlib import *

DEPTH = int(os.environ.get("DEPTH", 2))                             # moves the font looks ahead

LINES = open("weights.txt").read().split("\n")
OFF = [list(map(int, l.split()))[1:] for l in LINES[:64]]           # the other squares each square looks at when scoring
WEIGHT = [[list(map(int, l.split())) for l in LINES[64 + 64 * s:128 + 64 * s]] for s in range(6)]
LEVELS, DISC, MODS, POS = 1716, 13, (11, 12, 13), range(64)
PLUS = (1, 8, 9, 7)                                                 # right, down, down-right, down-left; each has an opposite
STEP = {1: (0, 1), 8: (1, 0), 9: (1, 1), 7: (1, -1)}
def on(p, d, k):
    """is the square k steps from p in direction d on the board?"""
    r, c = STEP[d]; return 0 <= p // 8 + r * k < 8 and 0 <= p % 8 + c * k < 8
def stage(slot):
    n = min(64, 5 + DEPTH + 2 * slot); return next((i for i, m in enumerate((14, 24, 34, 44, 54)) if n <= m), 5)
V = lambda f: set(f.values())

alloc(".notdef")
CHR = {chr(c): alloc("chr", chr(c)) for c in range(32, 127)}
FIRST = len(G)
# Boards: R is the real one, S a search board, L a copy that only lists moves. Squares: E empty, G empty and playable,
# U yours, F the font's, N the font's last disc. The number has a bit for each direction in PLUS: on a disc, "the line
# from here that way ends in the other color"; on an empty square, "a move here turns discs the opposite way".
B = fam("R", "R", "EGUFN", range(16), POS) | fam("L", "L", "EGUF", range(16), POS) | fam("S", "S", "EGUF", range(16), POS)
KINDS = {"U": "U", "F": "FN", "E": "EG"}
C = fam("C", range(16), POS)                                        # playable, and in the chosen column
NEW = fam("NEW", "RS", range(16), POS)                              # the disc just played
TURN = fam("TURN", "RS", range(5), POS)                             # a disc being turned, by direction; 4 is any opposite one
D = fam("D", "EUF", POS)                                            # the board that copies are made from
LB, DB, CB = fam("LB", POS), fam("DB", POS), fam("CB", POS)         # blanks waiting to be copied onto
X = fam("X", (1, 2, 3), POS)                                        # empty: the font could play here (1), you could (2), or both
NP = [6 * 3 ** len(o) for o in OFF]
P = {(p, v): alloc("P", p, v) for p in POS for v in range(NP[p])}   # a square and the ones it looks at
VAL = fam("VAL", range(LEVELS))                                     # a square's score, then a running total
HS = fam("HS", range(LEVELS))                                       # a finished total
K = fam("K", range(LEVELS))                                         # the same, in order: 0 is worst for you
KX, KY = fam("KX", range(12)), fam("KY", range(12))                 # totals that lost a comparison
HC, HG, WIN = fam("HC", POS), fam("HG", POS), fam("WIN", POS)       # headers: a move of the font's, its answers, the winner
HI, DX, HL, HP, HX, HD, PAD, DEL, DONE, START, HIDE = (alloc(x) for x in ("HI", "DX", "HL", "HP", "HX", "HD", "PAD", "DEL", "DONE", "START", "HIDE"))
TN = ("TI", "TV", "TP", "TL", "TM", "TOVER", "TYOU", "TFONT", "TDRAW", "TBAD", "TSTART", "TMORE", "TOUT")
TI, TV, TP, TL, TM, TOVER, TYOU, TFONT, TDRAW, TBAD, TSTART, TMORE, TOUT = (alloc(x) for x in TN)
TCOL = fam("TCOL", range(8))                                        # a letter typed, waiting for its number
COLS, ROWS = fam("COL", range(8)), fam("ROW", range(8))
FIRSTCOL = fam("FIRSTCOL", range(8))
QB = fam("QB", range(3))
QH = fam("QH", range(3), range(132))                                # final count: yours, the font's, the difference
LAST = len(G)
T = {G[t,] for t in TN} | V(TCOL)
TOK = V(COLS) | V(ROWS)
pick = lambda F, f: {g for k, g in F.items() if f(*k)}
discs = lambda bs, c: pick(B, lambda b, k, a, p: b in bs and k in KINDS[c])

def ahead(ctx): return [ctx.get(i, ALL) for i in range(1, max(ctx) + 1)]

def anchor(bs, op, me):
    """mark each `op` disc whose line in a PLUS direction ends in a `me` disc. One pass each: the signal ripples left"""
    for i, d in enumerate(PLUS):
        ends = discs(bs, me) | pick(B, lambda b, k, a, p: b in bs and k in KINDS[op] and a >> i & 1)
        rev([Rule({g: B[b, k, a | 1 << i, p] for (b, k, a, p), g in B.items() if b in bs and k in KINDS[op] and not a >> i & 1 and on(p, d, 1)}, ahead=ahead({d: ends}))])

def behind(op, me, d, k): return ahead({**{d * j: op for j in range(1, k + 1)}, d * (k + 1): me})

def find(bs, op, me):
    """find every move for `me`"""
    anchor(bs, op, me)
    o, m = discs(bs, op), discs(bs, me)
    for i, d in enumerate(PLUS):
        rev([Rule({g: B[b, k, a | 1 << i, p] for (b, k, a, p), g in B.items() if b in bs and k == "E" and not a >> i & 1 and on(p, d, -k_ - 1)}, back=behind(o, m, d, k_)) for k_ in range(1, 7)])
    rev([Rule({g: B[b, "G", a, p] for (b, k, a, p), g in B.items() if b in bs and k == "E" and a})] +
        [Rule({g: B[b, "G", a, p] for (b, k, a, p), g in B.items() if b in bs and k == "E" and not a and on(p, d, 2)},
              ahead=ahead({d: pick(B, lambda b, k, a, p: b in bs and k in KINDS[op] and a >> i & 1)})) for i, d in enumerate(PLUS)])

def turn(b, op, me, mark=None):
    """turn the discs that the NEW disc traps, then tidy the board. `op` discs must be anchored"""
    o, new, rs = discs(b, op), pick(NEW, lambda x, a, p: x == b), []
    for i, d in enumerate(PLUS):
        for k in range(1, 7):
            rs.append(Rule({g: TURN[b, 4, p] for (x, c, a, p), g in B.items() if x == b and c in KINDS[op] and a >> i & 1 and on(p, d, -k)}, back=ahead({**{d * j: o for j in range(1, k)}, d * k: new})))
        rs.append(Rule({g: TURN[b, i, p] for (x, c, a, p), g in B.items() if x == b and c in KINDS[op] and on(p, d, 1)},
                       ahead=ahead({d: pick(NEW, lambda x, a, p: x == b and a >> i & 1) | pick(TURN, lambda x, j, p: x == b and j == i)})))
    rev(rs)
    tidy = {g: B[b, "E" if c == "G" else c, 0, p] for (x, c, a, p), g in B.items() if x == b and (a or c == "G")}
    tidy |= {g: B[b, mark or me, 0, p] for (x, a, p), g in NEW.items() if x == b} | {g: B[b, me, 0, p] for (x, i, p), g in TURN.items() if x == b}
    if b == "R": tidy |= {g: B["R", "E", 0, p] for (a, p), g in C.items()}
    single(tidy)

def copy(blank, to, back=None, forward=None, src=None):
    """fill blanks from the board a fixed distance away"""
    rs = []
    for c in "EUF":
        ctx = [ALL] * ((back or forward) - 1) + [src[c]]
        rs.append(Rule({g: to(c, p) for (p,), g in blank.items()}, **{"back" if back else "ahead": ctx}))
    rev(rs)
SRC = {b: {c: discs(b, c) | (pick(NEW, lambda x, a, p: x == b) if c == "E" and b == "S" else set()) for c in "EUF"} for b in "RS"}
SRCD = {c: SRC["S"][c] | pick(D, lambda k, p: k == c) for c in "EUF"}

def spawn(head, extra):
    """in a list of moves, each move becomes a header and a blank board with the new disc on it; the rest goes"""
    multiple({g: [head(p)] + [NEW["S", a, p] if q == p else CB[q,] for q in POS] if k == "G" else [] for (b, k, a, p), g in B.items() if b == "L"} | extra)

def can_move(op, me, bit):
    """leaf boards: flag the empty squares where `me` could play"""
    anchor("S", op, me)
    o, m = discs("S", op), discs("S", me)
    def sub(ok): return {B["S", "E", 0, p]: X[bit, p] for p in POS if ok(p)} | ({X[1, p]: X[3, p] for p in POS if ok(p)} if bit == 2 else {})
    rev([Rule(sub(lambda p: on(p, d, 2)), ahead=ahead({d: pick(B, lambda b, k, a, p: b == "S" and k == op and a >> i & 1)})) for i, d in enumerate(PLUS)] +
        [Rule(sub(lambda p: on(p, d, -k - 1)), back=behind(o, m, d, k)) for d in PLUS for k in range(1, 7)])

def look():
    """each square takes in the discs on the squares it looks at"""
    raw = {r: pick(P, lambda p, v: v % 6 == r) for r in (1, 2)}
    todo = [list(o) for o in OFF]; done = [0] * 64
    # give each pass as few different distances as possible: 1 and -1, then 8 and -8, then the rest
    plan = []
    near = lambda p: [(q - p, i) for i, q in enumerate(OFF[p])]
    order = [sorted(near(p), key=lambda t: (abs(t[0]) not in (1,), abs(t[0]) != 8, abs(t[0]) in (3, 24) or (p in (0, 7, 56, 63) and abs(t[0]) == 2), abs(t[0]))) for p in POS]
    for n in range(max(map(len, order))):
        rs = []
        for dist in sorted({o[n][0] for o in order if len(o) > n}):
            for r in (1, 2):
                sub = {g: P[p, v + 6 * 3 ** order[p][n][1] * r] for (p, v), g in P.items() if len(order[p]) > n and order[p][n][0] == dist and not v // (6 * 3 ** order[p][n][1]) % 3}
                ctx = [ALL] * (abs(dist) - 1) + [raw[r]]
                rs.append(Rule(sub, **{"ahead" if dist > 0 else "back": ctx}))
        rev(rs)

def weight(st, p, v):
    n = len(OFF[p]); own, rest, idx = v % 6, v // 6, v % 6
    for k in range(n): idx = idx * 3 + rest // 3 ** k % 3
    return WEIGHT[st][p][idx] % LEVELS

def add_up(mods, heads):
    """running totals from right to left, one remainder at a time; together the remainders give the total"""
    for m in mods:
        for_ = {r: next(e for e in range(0, LEVELS, LEVELS // m) if e % m == r) for r in range(1, m)}
        rev([Rule({g: VAL[(t + e) % LEVELS,] for (t,), g in VAL.items()} | heads(e), ahead=[pick(VAL, lambda t: t % m == r)]) for r, e in for_.items()])

def best(low, dead, stop):
    """of the totals in view, only the highest (or lowest) stay. One binary digit at a time, looking both ways"""
    for i in range(10, -1, -1):
        good = pick(K, lambda v: (v >> i & 1) != low); lose = {g: dead[i,] for (v,), g in K.items() if (v >> i & 1) == low}
        see = V(K) | {dead[i,]} | stop
        rev([Rule(lose, ahead=[good | {dead[i,]}])], see)
        fwd([Rule(lose, back=[good | {dead[i,]}])], see)

def answers():
    """a board for each of your answers to each of the font's moves. With no answer, the board itself is scored (HP), otherwise not (HX)"""
    multiple({g: [HG[p,]] + [LB[q,] for q in POS] + [HP] for (p,), g in HC.items()} | {g: [] for g in [DX, *D.values()]})
    copy(LB, lambda c, p: B["L", c, 0, p], forward=65, src=SRC["S"])
    find("L", "F", "U")
    some = pick(B, lambda b, k, a, p: b == "L" and k == "G")
    rev([Rule({HP: HX}, back=[some])], some | V(HG) | {HP, HX})
    spawn(lambda p: HL, {})
    copy(CB, lambda c, p: B["S", c, 0, p], forward=65, src=SRC["S"])
    anchor("S", "F", "U"); turn("S", "F", "U")

def step(n):
    moves = lambda f: pick(B, lambda b, k, a, p: b == "R" and k == "G" and f(p))
    chosen = lambda f: pick(C, lambda a, p: f(p))
    new = pick(NEW, lambda b, a, p: b == "R")
    def choose(col, row):
        """the typed (or chosen) square: narrow the moves down to a column, then a row"""
        for c in range(8):
            f = lambda p: p % 8 == c
            col(c, {B["R", "G", a, p]: C[a, p] for a in range(16) for p in POS if f(p)}, chosen(f), moves(f) | chosen(f))
        for r in range(8):
            f = lambda p: p // 8 == r
            row(r, {C[a, p]: NEW["R", a, p] for a in range(16) for p in POS if f(p)}, chosen(f))
    # ---- your move
    find("R", "F", "U")
    choose(lambda c, sub, marked, see: rev([Rule(sub, ahead=[{TI} | marked, {COLS[c,], TI} | marked])], see | T | TOK),
           lambda r, sub, see: rev([Rule(sub, ahead=[{TI}, V(COLS), {ROWS[r,]}])], see | T | TOK))
    rev([Rule({TI: TP}, back=[{HI}])], moves(lambda p: 1) | chosen(lambda p: 1) | new | T | {HI})
    rev([Rule({TI: TV}, back=[new]), Rule({TI: TL}, ahead=[V(COLS), V(ROWS)])], new | T | TOK | {HI})
    rev([Rule({g: DONE for g in V(ROWS)}, back=[V(COLS), {TV}]), Rule({g: DONE for g in V(COLS)}, back=[{TV}])], T | TOK)
    last = {B["R", "N", a, p]: B["R", "F", a, p] for a in range(16) for p in POS}
    rev([Rule(last, ahead=[{TV}])], set(last) | T)
    turn("R", "F", "U")
    # ---- a board for each of the font's moves
    boards = [LB[p,] for p in POS] + [DX] + [DB[p,] for p in POS] + [TM]
    multiple({TV: boards, TP: boards})
    copy(LB, lambda c, p: B["L", c, 0, p], back=64, src=SRC["R"])
    copy(DB, lambda c, p: D[c, p], back=129, src=SRC["R"])
    find("RL", "U", "F")
    spawn(lambda p: HC[p,], {})
    copy(CB, lambda c, p: B["S", c, 0, p], forward=65, src=SRCD)
    anchor("S", "U", "F"); turn("S", "U", "F")
    gone = {g: [] for g in [DX, *D.values()]}
    if DEPTH == 2: answers()
    else: multiple({g: [HG[p,], HL] for (p,), g in HC.items()} | gone)
    # ---- score every board: first who can move where. If nobody can, the game is over and only discs count
    me, op = ("U", "F") if DEPTH == 2 else ("F", "U")               # who has just moved on these boards, and who is next
    can_move(me, op, 1); can_move(op, me, 2)
    heads = {HL, HP, HX, HD, TM} | V(HG)
    rev([Rule({HL: HD, HP: HD}, ahead=[heads])], heads | V(X))
    worth = lambda ps: {g: VAL[{me: DISC, op: -DISC, "E": 0}[k] % LEVELS,] for (b, k, a, p), g in B.items() if b == "S" and k != "G" and p in ps}
    rev([Rule(worth({63}), back=[ALL] * 63 + [{HD}]), Rule(worth(range(63)), ahead=[V(VAL)])])
    single({g: P[p, {"E": 0, me: 1, op: 2}[k]] for (b, k, a, p), g in B.items() if b == "S" and k != "G"} | {g: P[p, 2 + f] for (f, p), g in X.items()})
    look()
    single({g: VAL[weight(stage(n), p, v),] for (p, v), g in P.items()} | {h: HS[0,] for h in (HL, HP, HD)})
    add_up(MODS, lambda e: {g: HS[(t + e) % LEVELS,] for (t,), g in HS.items()})
    multiple({g: [] for g in V(VAL) | {HX}} | {g: [K[(t + 858) % LEVELS,]] for (t,), g in HS.items()})
    # ---- your best answer to each move, then the move where that is worst for you
    if DEPTH == 2:
        best(False, KX, V(HG))
        rev([Rule({g: KX[11,] for g in V(K)}, ahead=[V(K)])], V(K) | V(HG))
    best(DEPTH == 2, KY, set())
    rev([Rule({HG[p,]: WIN[p,] for p in POS}, ahead=[V(K)])], V(K) | V(HG) | V(WIN))
    rev([Rule({g: KY[11,] for g in V(WIN)}, back=[V(WIN)])], V(WIN))
    # ---- play it on the real board
    choose(lambda c, sub, marked, see: rev([Rule(sub, ahead=[marked | pick(WIN, lambda p: p % 8 == c)])], see | V(WIN)),
           lambda r, sub, see: rev([Rule(sub, ahead=[pick(WIN, lambda p: p // 8 == r)])], see | V(WIN)))
    rev([Rule(last, ahead=[V(WIN)])], set(last) | V(WIN))
    turn("R", "U", "F", "N")
    multiple({g: [] for g in V(WIN) | V(HG) | V(K) | V(KX) | V(KY)} | {TM: [TI]})

Z = fam("Z", ("you", "font", "last", "can"), POS)                   # what is drawn
SCORE = fam("SCORE", "UF", range(65))
BLANK = alloc("BLANK")
def program(slots):
    ligature({tuple(CHR[x] for x in w): START for w in ("othello", "Othello", "OTHELLO")})
    single({CHR[x]: COLS[i,] for i in range(8) for x in ("abcdefgh"[i], "ABCDEFGH"[i])} | {CHR[str(r + 1)]: ROWS[r,] for r in range(8)})
    sp = CHR[" "]; ds = TOK | {START}
    rev([Rule({sp: DEL}, back=[ds]), Rule({sp: DEL}, back=[{sp}, ds])], free=False)
    # optional (feature ss01): a move with nothing before it starts a game, no "othello" needed
    with optional("ss01"):
        rev([Rule({g: g for g in V(COLS)}, back=[ALL]), Rule({COLS[c,]: FIRSTCOL[c,] for c in range(8)})], free=False)
        multiple({FIRSTCOL[c,]: [START, COLS[c,]] for c in range(8)})
    at = {27: "F", 36: "F", 28: "U", 35: "U"}
    multiple({START: [HI] + [B["R", at.get(p, "E"), 0, p] for p in POS] + [TI] + [PAD] * FREE})
    for n in range(slots): step(n)
    # ---- final touches: where you can play, the state of the game, the number of discs
    ends = pick(B, lambda b, k, a, p: b == "R" and k == "G")
    find("R", "U", "F")
    rev([Rule({TI: TMORE}, back=[ends])], ends | T | {HI})
    single({g: B["R", "E" if k == "G" else k, 0, p] for (b, k, a, p), g in B.items() if b == "R" and (a or k == "G")})
    find("R", "F", "U")
    rev([Rule({TI: TOVER, TMORE: TOUT}, back=[{HI}]), Rule({TMORE: TI})], ends | T | {HI})
    rev([Rule({TI: TOUT}, ahead=[V(COLS), V(ROWS)]), Rule({TI: TBAD}, ahead=[V(ROWS)]), Rule({TI: TBAD}, ahead=[V(COLS), V(COLS)])] + [Rule({TI: TCOL[c,]}, ahead=[{COLS[c,]}]) for c in range(8)], T | TOK)
    fwd([Rule({g: HIDE for g in TOK}, back=[T | {HIDE}])], T | TOK | {HIDE})
    multiple({t: [t] + sum(([QH[j, 0]] + [QB[j,]] * 64 for j in range(3)), []) for t in T})
    val = ((1, 0), (0, 1), (1, -1))
    rev([Rule({QB[j,]: VAL[val[j][i] % LEVELS,]}, back=[ALL] * (65 * (j + 1)) + [discs("R", c)]) for j in range(3) for i, c in enumerate("UF") if val[j][i]] + [Rule({g: VAL[0,] for g in V(QB)})])
    add_up(MODS[:2], lambda e: {g: QH[j, (t + e) % 132] for (j, t), g in QH.items()})
    diff = lambda f: {QH[2, t] for t in range(132) if f((t + 66) % 132 - 66)}
    rev([Rule({TOVER: TYOU}, ahead=[diff(lambda d: d > 0)]), Rule({TOVER: TFONT}, ahead=[diff(lambda d: d < 0)]), Rule({TOVER: TDRAW}, ahead=[diff(lambda d: d == 0)])], T | diff(lambda d: 1))
    rev([Rule({TI: TSTART}, ahead=[{QH[0, 2]}, {QH[1, 2]}])], T | pick(QH, lambda j, t: j < 2))
    show = {"U": "you", "F": "font", "N": "last", "G": "can"}
    single({g: Z[show[k], p] if k in show else BLANK for (b, k, a, p), g in B.items() if b == "R"} | {QH[j, n]: SCORE["UF"[j], n] for j in (0, 1) for n in range(65)})
    # spaces between moves vanish, but come back in ordinary text
    rev([Rule({DEL: sp}, back=[TOK])], free=False)
    single({COLS[c,]: CHR["abcdefgh"[c]] for c in range(8)} | {ROWS[r,]: CHR[str(r + 1)] for r in range(8)})
    multiple({g: [] for g in V(VAL) | V(QB) | {PAD, DONE, DEL, HIDE, BLANK} | pick(QH, lambda j, t: j == 2)})
