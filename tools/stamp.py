"""Put a fingerprint of each font in the address the page loads it from, so browsers never show an old copy."""
import hashlib, os, re
docs = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "")
page = open(docs + "index.html", encoding="utf-8").read()
for f in ("Othello.woff2", "OthelloStrong.woff2"):
    mark = hashlib.sha256(open(docs + f, "rb").read()).hexdigest()[:8]
    page, n = re.subn(r"url\(%s(\?v=\w+)?\)" % re.escape(f), "url(%s?v=%s)" % (f, mark), page)
    assert n == 1, "the page should load %s exactly once" % f
    print(f, "fingerprint", mark)
open(docs + "index.html", "w", encoding="utf-8").write(page)
