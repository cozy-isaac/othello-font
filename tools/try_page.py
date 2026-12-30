"""Open the local site in Chrome, type into the game and save screenshots to shots/.
usage: python3 tools/try_page.py index.html "d3" strong
setup: pip install playwright && playwright install chromium"""
import os, sys
from playwright.sync_api import sync_playwright
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
page, keys, level = (sys.argv[1:] + ["index.html", "d3", "quick"][len(sys.argv) - 1:])[:3]
os.makedirs(root + "/shots", exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get("CHROME"))
    for name, w, h, scheme in (("desktop", 1100, 800, "light"), ("phone-dark", 390, 780, "dark")):
        t = b.new_page(viewport={"width": w, "height": h}, color_scheme=scheme)
        t.goto("file://" + os.path.abspath(root + "/docs/" + page)); t.evaluate("document.fonts.ready"); t.wait_for_timeout(500)
        t.screenshot(path="%s/shots/%s-before.png" % (root, name))
        t.locator("#" + level).check(); t.locator("form.%s textarea" % level).focus(); t.keyboard.press("Control+End"); t.keyboard.type(keys); t.wait_for_timeout(500)
        assert t.evaluate("document.documentElement.scrollWidth <= innerWidth"), "page scrolls sideways"
        t.screenshot(path="%s/shots/%s.png" % (root, name), full_page=True)
print("saved shots/desktop.png and shots/phone-dark.png")
