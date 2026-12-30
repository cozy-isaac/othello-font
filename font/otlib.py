"""Small OpenType assembler: rules in, GSUB + GDEF bytes out."""
import contextlib, struct
G = {}
def alloc(*key):
    if key not in G: G[key] = len(G)
    return G[key]
def fam(tag, *axes):
    out = [()]
    for ax in axes: out = [o + (a,) for o in out for a in ax]
    return {o: alloc(tag, *o) for o in out}

class Rule:
    __slots__ = "sub", "back", "ahead"
    def __init__(s, sub, back=(), ahead=()):
        s.sub, s.back, s.ahead = sub, *([x if x is ALL else frozenset(x) for x in c] for c in (back, ahead))

PROGRAM = []        # lookups in execution order
NESTED = {}         # single substitutions only reachable through a chaining lookup
FILTERS = {}
filt = lambda s: FILTERS.setdefault(frozenset(s), len(FILTERS))

_cov = {}
def coverage(gs):
    gs = frozenset(gs)
    if gs in _cov: return _cov[gs]
    l = sorted(gs); rs = []
    for g in l:
        if rs and rs[-1][1] == g - 1: rs[-1][1] = g
        else: rs.append([g, g])
    if len(rs) * 6 < len(l) * 2:
        b = struct.pack(">HH", 2, len(rs)); i = 0
        for s, e in rs:
            b += struct.pack(">HHH", s, e, i); i += e - s + 1
    else:
        b = struct.pack(">HH%dH" % len(l), 1, len(l), *l)
    _cov[gs] = b
    return b
ALLCOV = struct.pack(">HHHHH", 2, 1, 0, 0xFFFF, 0)

def classdef(m):
    rs = []
    for g in sorted(m):
        if rs and rs[-1][1] == g - 1 and rs[-1][2] == m[g]: rs[-1][1] = g
        else: rs.append([g, g, m[g]])
    return struct.pack(">HH", 2, len(rs)) + b"".join(struct.pack(">HHH", *r) for r in rs)

OPTIONAL = {}       # position in PROGRAM -> feature tag, for lookups that are off by default
_tag = None

@contextlib.contextmanager
def optional(tag):
    """lookups made inside this block only run when the page or app turns the feature on"""
    global _tag
    _tag = tag
    yield
    _tag = None

def emit(typ, subtables, flt=None):
    if _tag: OPTIONAL[len(PROGRAM)] = _tag
    PROGRAM.append((typ, tuple(subtables), flt))

# HarfBuzz charges every contextual match its span in glyphs, except that spans over 255 return
# early and are free. So pad the lookahead with match-anything coverage past that point; the
# PAD glyphs parked after the board guarantee there is always something there to match.
FREE = 256
ALL = object()

class Blob:
    """offset-addressed pool of coverage tables behind a subtable header"""
    def __init__(s, size): s.off, s.at, s.b = size, {}, b""
    def ref(s, x):
        b = ALLCOV if x is ALL else x if isinstance(x, bytes) else coverage(x)
        if b not in s.at:
            s.at[b] = s.off; s.off += len(b); s.b += b
            assert s.off < 65536
        return s.at[b]
H_ = lambda *v: struct.pack(">%dH" % len(v), *v)

def rev(rules, flt=None, free=True):
    """type 8: contextual, in place, right to left"""
    subs = []
    for r in rules:
        assert r.sub
        ahead = r.ahead + [ALL] * (FREE - len(r.ahead) if flt is None and free else 0)
        items = sorted(r.sub.items())
        p = Blob(10 + 2 * (len(r.back) + len(ahead) + len(items)))
        ic = p.ref(coverage(r.sub))
        bo, ao = [p.ref(x) for x in r.back], [p.ref(x) for x in ahead]
        subs.append(H_(1, ic, len(bo), *bo, len(ao), *ao, len(items), *[v for _, v in items]) + p.b)
    emit(8, subs, None if flt is None else filt(flt))

def single_sub(m):
    items = sorted(m.items())
    return H_(2, 6 + 2 * len(items), len(items), *[v for _, v in items]) + coverage(m)

def nested(m):
    return NESTED.setdefault((1, (single_sub(m),), None), len(NESTED))

def fwd(rules, flt=None):
    """type 6 format 3: left to right, so signals can ripple rightward. Costs a few ops per hit."""
    subs = []
    for r in rules:
        ahead = r.ahead                   # no free-span padding: lookahead is tested before backtrack here
        p = Blob(2 + 2 + 2 * len(r.back) + 4 + 2 + 2 * len(ahead) + 6)
        bo = [p.ref(x) for x in r.back]; ic = p.ref(coverage(r.sub)); ao = [p.ref(x) for x in ahead]
        subs.append(H_(3, len(bo), *bo, 1, ic, len(ao), *ao, 1, 0, nested(r.sub)) + p.b)
    emit(6, subs, None if flt is None else filt(flt))

def single(m): emit(1, [single_sub(m)])

def multiple(m):
    """type 2, split into subtables where the output is too long for one"""
    items = sorted(m.items()); subs = []
    while items:
        size, seen, n = 0, set(), 0
        for g, q in items:
            size += 8 + (0 if tuple(q) in seen else 2 + 2 * len(q)); seen.add(tuple(q))
            if size > 60000: break
            n += 1
        part, items = items[:n], items[n:]
        p = Blob(6 + 2 * len(part)); offs = [p.ref(H_(len(q), *q)) for _, q in part]; co = p.ref(coverage(g for g, _ in part))
        subs.append(H_(1, co, len(part), *offs) + p.b)
    emit(2, subs)

def ligature(m):
    """{(g0,g1,...): lig}"""
    first = {}
    for seq, lig in m.items(): first.setdefault(seq[0], []).append((seq[1:], lig))
    p = Blob(6 + 2 * len(first)); offs = []
    for g in sorted(first):
        ligs = [H_(l, len(t) + 1, *t) for t, l in first[g]]
        o, h = 2 + 2 * len(ligs), []
        for b in ligs: h.append(o); o += len(b)
        offs.append(p.ref(H_(len(h), *h) + b"".join(ligs)))
    co = p.ref(coverage(first))
    emit(4, [H_(1, co, len(offs), *offs) + p.b])


def write_tables(f, marks, pad=0):
    """GDEF (every working glyph is a mark, so lookups can choose what to see) and GSUB"""
    from fontTools.ttLib.tables.DefaultTable import DefaultTable
    def raw(tag, data):
        t = DefaultTable(tag); t.data = data; f[tag] = t
    rs = []
    for g in marks:
        if rs and rs[-1][1] == g - 1: rs[-1][1] = g
        else: rs.append([g, g])
    cd = struct.pack(">HH", 2, len(rs)) + b"".join(struct.pack(">HHH", a_, b_, 3) for a_, b_ in rs)
    fl = sorted(FILTERS, key=FILTERS.get)
    cv = [coverage(x) for x in fl]; o = 4 + 4 * len(cv); of = []
    for c in cv: of.append(o); o += len(c)
    ms = struct.pack(">HH%dI" % len(cv), 1, len(cv), *of) + b"".join(cv)
    raw("GDEF", struct.pack(">IHHHHH", 0x00010002, 14, 0, 0, 0, 14 + len(cd)) + cd + ms)

    uniq = {}
    nn = len(NESTED)
    for k in NESTED: uniq[k] = len(uniq)
    idx = list(range(nn)) + [uniq.setdefault(k, len(uniq)) for k in PROGRAM]
    nl = len(idx)
    base = 2 + 2 * nl
    heads, pos_ = [], base
    for typ, subs, flt in uniq:
        heads.append(pos_); pos_ += 6 + 2 * len(subs) + (2 if flt is not None else 0) + 8 * len(subs)
    print("lookup headers end at", pos_)
    assert heads[-1] < 65536, heads[-1]
    data, where, out = [], {}, b""
    dpos = pos_
    for li, (typ, subs, flt) in enumerate(uniq):
        ns = len(subs); hl = 6 + 2 * ns + (2 if flt is not None else 0)
        b = struct.pack(">HHH", 7, 0x10 if flt is not None else 0, ns) + struct.pack(">%dH" % ns, *[hl + 8 * i for i in range(ns)])
        if flt is not None: b += struct.pack(">H", flt)
        for i, st in enumerate(subs):
            if st not in where:
                where[st] = dpos; data.append(st); dpos += len(st)
                if dpos % 2: raise SystemExit("odd")
            b += struct.pack(">HHI", 1, typ, where[st] - (heads[li] + hl + 8 * i))
        out += b
    ll = struct.pack(">H%dH" % nl, nl, *[heads[i] for i in idx]) + out + b"".join(data)
    # calt is on by default; the optional features follow it (tags must be sorted)
    feats = {"calt": [nn + i for i in range(len(PROGRAM)) if i not in OPTIONAL]}
    for i, t in sorted(OPTIONAL.items()): feats.setdefault(t, []).append(nn + i)
    tags = sorted(feats); recs = body = b""
    for t in tags:
        recs += struct.pack(">4sH", t.encode(), 2 + 6 * len(tags) + len(body))
        body += struct.pack(">HH%dH" % len(feats[t]), 0, len(feats[t]), *feats[t])
    fl_ = struct.pack(">H", len(tags)) + recs + body
    langsys = struct.pack(">HHH%dH" % len(tags), 0, 0xFFFF, len(tags), *range(len(tags)))
    sc = struct.pack(">HH", 4, 0) + langsys
    sl = struct.pack(">H4sH4sH", 2, b"DFLT", 14, b"latn", 14) + sc
    gsub = struct.pack(">IHHH", 0x00010000, 10, 10 + len(sl), 10 + len(sl) + len(fl_)) + sl + fl_ + ll
    raw("GSUB", gsub + b"\0" * pad)
    U = list(uniq)
    print("lookups", nl, "unique", len(uniq), "subtables", sum(len(k[1]) for k in uniq), "visits", sum(len(U[i][1]) for i in idx), "filters", len(fl), "GSUB bytes", len(gsub), "LookupList at", 10 + len(sl) + len(fl_))
    assert 10 + len(sl) + len(fl_) < 65536
