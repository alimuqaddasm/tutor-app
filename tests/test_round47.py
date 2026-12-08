"""Round 47 (8 Dec, app v78): Read, the whole script on one page, Prepare's view on a phone.
  1. On a phone, Prepare opens Read: every part one under the other, a bar of parts to jump to, nothing recorded.
  2. Steps goes back to one screen at a time and the phone remembers it; Read in Prepare's bar comes back.
  3. After the lesson opens from Read. The desktop and the tablet still open Prepare as before.
Run:  python tests/runtest.py tests/test_round47.py      (own server on :8768, pretend GitHub, nothing is written)"""
import http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fakegh import FakeGH

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8768), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
B = "http://localhost:8768/index.html"; res = []
def ok(name, cond, extra=""):
    res.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + ((" | " + str(extra)) if extra != "" and not cond else ""))
INIT = "localStorage.setItem('tutor.token','fake-token'); localStorage.setItem('tutor.device','r47'); localStorage.setItem('tutor.test','1');"
LID = "2031-04-07-chem"   # a Monday
SCRIPT = {"title": "Read Test", "subject": "chem", "date": LID[:10], "status": "ready", "phases": [
    {"id": "q", "name": "Quiz: Warm Start", "blocks": [{"type": "quiz", "id": "quiz", "items": [{"id": "r1", "q": "First question", "a": "First answer", "star": True}, {"id": "r2", "q": "Second question", "a": "Second answer", "star": True}]}]},
    {"id": "n", "name": "New: Benzene", "blocks": [{"type": "steps", "items": [{"kind": "say", "html": "Benzene is a flat ring"}, {"kind": "draw", "html": "Draw the delocalised ring"}]}]},
    {"id": "p", "name": "Practice: Exam Questions", "blocks": [{"type": "text", "html": "<p>Some practice notes for Ali, long enough to be a note on its own line.</p>"}]}]}

try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="msedge")
        def ctx(w, h):
            fake = FakeGH(); fake.extra["students/UK-1/lessons/%s/script.json" % LID] = json.dumps(SCRIPT).encode()
            c = b.new_context(viewport={"width": w, "height": h}, service_workers="block", is_mobile=w < 700, has_touch=w < 700)
            c.add_init_script(INIT); c.route("https://api.github.com/**", fake.route); c.route("**/*workers.dev/**", lambda r: r.abort())
            p = c.new_page(); errs = []; p.on("pageerror", lambda e: errs.append(str(e)))
            return fake, c, p, errs
        fake, c, p, errs = ctx(390, 844)
        p.goto(B + "#/lesson/" + LID); p.wait_for_selector(".readv", timeout=60000); p.wait_for_timeout(1000)
        ok("phone: Prepare opens Read", p.evaluate("location.hash").endswith("/read"), p.evaluate("location.hash"))
        txt = p.inner_text(".readv")
        ok("  every part is on the page, in order", txt.find("Warm Start") < txt.find("Benzene") < txt.find("Exam Questions") and txt.find("Warm Start") >= 0)
        ok("  the parts bar has a chip per part", p.locator(".rjump a").count() == 3, p.locator(".rjump a").count())
        ok("  quiz questions and steps are all there", "First question" in txt and "Second question" in txt and "Draw the delocalised ring" in txt)
        ok("  no verdict buttons and no ticks on show", not p.locator(".readv .ctl:visible, .readv .tick:visible").count())
        sw = p.evaluate("document.documentElement.scrollWidth"); ok("  no sideways scroll", sw <= 390, sw)
        p.locator(".rjump a").nth(2).click(); p.wait_for_timeout(600)
        top = p.evaluate("document.getElementById('rp-p').getBoundingClientRect().top")
        ok("a part chip jumps to that part, under the bar", 40 < top < 200, top)
        ok("  and shows as the current one", p.locator(".rjump a").nth(2).get_attribute("aria-current") == "true")
        p.locator(".rpart .btn[data-ans], .rpart [data-ans]").first.click() if p.locator(".rpart [data-ans]").count() else None
        p.wait_for_timeout(300)
        ok("nothing was saved by reading", not fake.puts, list(fake.puts)[:2])
        p.locator(".rend [data-readafter]").click(); p.wait_for_selector("#fbform", timeout=10000)
        ok("After the lesson opens from Read", p.locator(".seg.used").count() == 1)
        p.goto(B + "#/lesson/" + LID + "/read"); p.wait_for_selector(".readv"); p.wait_for_timeout(600)
        p.locator(".rtop [data-steps]").click(); p.wait_for_selector(".teach3", timeout=10000); p.wait_for_timeout(600)
        ok("Steps opens one screen at a time", "/read" not in p.evaluate("location.hash") and p.locator(".teach3").count() == 1)
        p.goto(B + "#/"); p.wait_for_selector(".home"); p.goto(B + "#/lesson/" + LID); p.wait_for_selector(".teach3"); p.wait_for_timeout(800)
        ok("  the phone remembers Steps: Prepare stays on screens", not p.evaluate("location.hash").endswith("/read"))
        ok("  Prepare's bar has Read on a phone", p.locator(".tmini a[data-readv]").is_visible())
        p.locator(".tmini a[data-readv]").click(); p.wait_for_selector(".readv", timeout=10000); p.wait_for_timeout(300)
        p.goto(B + "#/"); p.wait_for_selector(".home"); p.goto(B + "#/lesson/" + LID); p.wait_for_selector(".readv", timeout=10000)
        ok("  Read in the bar makes Read the phone's choice again", p.evaluate("location.hash").endswith("/read"))
        # round 2 (Ali's photos of 8 Dec): verdicts you can see on a phone, nothing floating in Prepare
        p.goto(B + "#/lesson/" + LID); p.wait_for_selector(".teach3, .readv"); p.wait_for_timeout(300)
        p.evaluate("localStorage.setItem('tutor.prepview', 'steps')"); p.goto(B + "#/"); p.wait_for_selector(".home"); p.goto(B + "#/lesson/" + LID); p.wait_for_selector(".teach3"); p.wait_for_timeout(600)
        for _ in range(3): p.locator(".tfoot .btn.next").click(); p.wait_for_timeout(500)
        ok("Prepare on a phone: no verdict strip over the screen", not p.locator(".ctl.big.vrail:visible").count())
        ok("  and Teach is in the top bar", p.locator(".tmini > a.btn.pri").is_visible())
        p.goto(B + "#/lesson/" + LID + "/teach"); p.wait_for_selector(".teach3"); p.wait_for_timeout(800)
        p.locator("#clkgo").click(); p.wait_for_timeout(500)
        for _ in range(3):
            if p.locator(".ctl.big.vrail:visible").count(): break
            p.locator(".tfoot .btn.next").click(); p.wait_for_timeout(600)
        labs = p.evaluate("[...document.querySelectorAll('.ctl.big.vrail .vlab')].filter(e => e.offsetWidth).map(e => e.textContent)")
        ok("Teach on a phone: the verdicts carry their names", all(x in labs for x in ("Right", "Partly", "Wrong", "Wording", "Terminology", "No answer", "Note")), labs)
        big = p.evaluate("(() => { const r = document.querySelector('.ctl.big.vrail .vr-right').getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)]; })()")
        ok("  Right is a big target", big[0] >= 100 and big[1] >= 44, big)
        dock = p.evaluate("(() => { const v = document.querySelector('.ctl.big.vrail').getBoundingClientRect(), f = document.querySelector('.tfoot').getBoundingClientRect(), c = document.querySelector('.chunk.cur').getBoundingClientRect(); return { dockBottom: v.bottom, footTop: f.top, right: v.right }; })()")
        ok("  the dock sits above the bottom bar, inside the screen", dock["dockBottom"] <= dock["footTop"] + 1 and dock["right"] <= 390, dock)
        p.locator(".ctl.big.vrail .vr-partly").tap(); p.wait_for_timeout(300)
        p.locator(".ctl.big.vrail .vr-more").tap(); p.wait_for_timeout(300)
        p.locator(".vrmenu input[data-note]").fill("Half right"); p.wait_for_timeout(500)
        ans = json.loads(p.evaluate("__t('JSON.stringify(L.session.answers)')"))
        ok("  Partly and a note are saved on the question", any(a.get("v") == "partly" and a.get("note") == "Half right" for a in ans.values()), ans)
        ok("no script error on the phone", not errs, errs[:2])
        c.close()
        for w in (1440, 800):
            fake, c, p, errs = ctx(w, 900)
            p.goto(B + "#/lesson/" + LID); p.wait_for_selector(".teach3", timeout=60000); p.wait_for_timeout(800)
            ok("%d px: Prepare opens as before, no Read button" % w, not p.evaluate("location.hash").endswith("/read") and not p.locator(".tmini a[data-readv]").is_visible())
            c.close()
        b.close()
finally:
    srv.shutdown()
print("\n%d of %d passed" % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
