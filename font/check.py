"""Play random games through HarfBuzz and compare every board with the C++ reference engine.
usage: DEPTH=1 SLOTS=44 python3 check.py Othello.ttf 200      (needs solver/ref, see the Makefile)"""
import collections, concurrent.futures as cf, multiprocessing as mp, os, pickle, random, subprocess, sys, time
import uharfbuzz as hb
FONT, N, SLOTS = sys.argv[1], int(sys.argv[2]), int(os.environ.get("SLOTS", 34))
KEY = pickle.load(open(FONT.replace(".ttf", ".pkl"), "rb")); F = hb.Font(hb.Face(hb.Blob.from_file_path(FONT)))
STATE = {"TI": "play", "TL": "illegal", "TYOU": "over you", "TFONT": "over font", "TDRAW": "over draw", "TSTART": "play", "TOUT": "out of turns"}
def run(t, feat={}):
    b = hb.Buffer(); b.add_str(t); b.guess_segment_properties(); s = time.perf_counter(); hb.shape(F, b, feat); ms = 1000 * (time.perf_counter() - s)
    g, can, state, count, junk = ["."] * 64, [], None, {}, []
    for i in b.glyph_infos:
        k = KEY[i.codepoint]
        if k[0] == "Z" and k[1] == "can": can.append("abcdefgh"[k[2] % 8] + str(k[2] // 8 + 1))
        elif k[0] == "Z": g[k[2]] = {"you": "U", "font": "F", "last": "N"}[k[1]]
        elif k[0] == "STAT": state = STATE[k[1]]
        elif k[0] in STATE: state = STATE[k[0]]
        elif k[0] == "SCORE": count[k[1]] = k[2]
        elif k[0] not in ("HI", "BOARD"): junk.append(k)
    return ("".join(g), state, count.get("U"), count.get("F"), "".join(can) if state == "play" else "", tuple(junk)), ms
def ref(lines):
    out = subprocess.run([os.environ.get("REF", "solver/ref"), "weights.txt", str(SLOTS), os.environ.get("DEPTH", "2")], input="\n".join(lines) + "\n", capture_output=True, text=True).stdout.split("\n")[:-1]
    res = []
    for l in out:
        b, rest = l.split("|"); s, u, f, can = (rest.removesuffix(" full").split(" ") + [""])[:4]; u, f = int(u), int(f)
        if s == "over": s += " you" if u > f else " font" if f > u else " draw"
        res.append((b, s, u, f, can, (), l.endswith(" full")))
    return res
def job(seed):
    """grow a batch of games one move at a time, checking the font at every other step and at the end"""
    R = random.Random(seed); games = [""] * (N // JOBS or 1); live = set(range(len(games))); seen = collections.Counter(); bad = []; slow = collections.defaultdict(list)
    while live:
        want = ref(games); full = [w[-1] for w in want]; want = [w[:-1] for w in want]
        for i in list(live):
            g, w = games[i], want[i]; done = w[1] != "play"
            if done or R.random() < .25:
                got, ms = run(g, {"ss01": True}) if g and R.random() < .6 else run("othello " + " ".join(g[k:k + 2] for k in range(0, len(g), 2))); slow[len(g) // 2].append(ms); seen["boards"] += 1
                if got != w: bad.append((g, got, w))
            if done: live.discard(i); seen[w[1]] += 1; seen["longest"] = max(seen["longest"], len(g) // 2); continue
            if full[i] or not w[4]: live.discard(i); seen["ran out of turns"] += 1; continue
            can = [w[4][k:k + 2] for k in range(0, len(w[4]), 2)]
            corner = [c for c in can if c in ("a1", "a8", "h1", "h8")]
            games[i] += R.choice("abcdefgh") + R.choice("12345678") if R.random() < .004 else R.choice(corner or can)
    return seen, bad, slow
JOBS = min(10, os.cpu_count() or 1, N)
if __name__ == "__main__":
    with cf.ProcessPoolExecutor(JOBS, mp.get_context("spawn")) as pool: out = list(pool.map(job, range(JOBS)))
    tot = collections.Counter(); bad = []; slow = collections.defaultdict(list)
    for s, b, m in out:
        long = max(tot["longest"], s["longest"]); tot += s; tot["longest"] = long; bad += b
        for k, v in m.items(): slow[k] += v
    for g, got, want in bad[:3]: print(g, "\n font", got, "\n want", want)
    print("games", sum(v for k, v in tot.items() if k.startswith(("over", "ill"))), dict(tot), "mismatched", len(bad))
    print("ms by moves typed:", {k: round(sum(slow[k]) / len(slow[k])) for k in sorted(slow) if k % 5 == 0})
    sys.exit(bool(bad))
