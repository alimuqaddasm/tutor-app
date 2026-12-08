"""Round 48 (8 Dec, app v80): two students, switched in one tap, nothing of one shown or saved for the other.
  1. The student switch (UK-1 | UK-2) at the top of the sidebar, in Settings instead of the text box, and in the phone's top bar.
  2. Switching shows that student's own lessons (both have a lesson with the same id), plan, lesson days and make-up.
  3. Kept on the device per student: the Home view, the running clock, the break, the next lesson, the exam going on now.
  4. While one student's clock runs, the other student shows a bar "UK-1 · Maths clock running" with Back to UK-1.
  5. Saves go to the student they belong to: a warm-up save waiting when the student is switched goes to UK-1, not UK-2;
     a lesson log written after the switch goes to UK-2.
  6. The phone (390 px): switch in the top bar, no sideways scroll, the bar fits. Screenshots at 1440 and 390 px.
Made-up lessons in 2031 (the clock is set to Wed 5 Mar 2031), so the real lessons never change the answers.
Run:  python tests/runtest.py tests/test_round48.py      (own server on :8769, pretend GitHub, nothing is written)"""
import datetime, http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fakegh import FakeGH

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(ROOT, "tests", "shots"); os.makedirs(SHOTS, exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8769), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
B = "http://localhost:8769/index.html"; res = []
def ok(name, cond, extra=""):
    res.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + ((" | " + str(extra)) if extra != "" and not cond else ""))
INIT = "localStorage.setItem('tutor.token','fake-token'); localStorage.setItem('tutor.device','r48'); localStorage.setItem('tutor.test','1');"
LID = "2031-03-05-maths"   # Wed 5 Mar 2031, the same id for both students
LID2 = "2031-03-06-maths"  # UK-2's second lesson: Thu is not a UK-2 day, so it goes to Sat 8
CONFIG = {"students": [
    {"id": "UK-1", "subjects": {"maths": "Edexcel 9MA0 · Pure", "chem": "AQA 7405 · Organic"}, "days": ["Mon", "Wed", "Thu", "Sat", "Sun"], "minutes": 45},
    {"id": "UK-2", "subjects": {"maths": "Edexcel 9MA0 · Pure for now", "chem": "AQA 7405 · Organic for now"}, "days": ["Wed", "Sat"], "minutes": 45}]}

def script(lid, title):
    return json.dumps({"title": title, "subject": "maths", "date": lid[:10], "status": "ready", "phases": [
        {"id": "p1", "name": "New: " + title, "blocks": [{"type": "steps", "items": [{"kind": "say", "html": "First point of " + title}, {"kind": "say", "html": "Second point"}]}]},
        {"id": "p2", "name": "Practice: Questions", "blocks": [{"type": "quiz", "id": "quiz", "items": [{"id": "x1", "q": "Question one", "a": "Answer one"}]}]}]}).encode()

def seed(fake):
    fake.extra["config/app.json"] = json.dumps(CONFIG).encode()
    fake.extra["students/UK-1/lessons/%s/script.json" % LID] = script(LID, "Alpha Topic")
    fake.extra["students/UK-2/lessons/%s/script.json" % LID] = script(LID, "Beta Topic")
    fake.extra["students/UK-2/lessons/%s/script.json" % LID2] = script(LID2, "Gamma Topic")
    fake.extra["students/UK-2/makeup.json"] = json.dumps({"start": {"date": "2031-03-01", "owed": 0}, "entries": []}).encode()
    mk = json.load(open(os.path.join(fake.clone, "students/UK-1/makeup.json")))
    mk["start"] = {"date": "2031-03-01", "owed": 90}; mk["entries"] = []
    fake.extra["students/UK-1/makeup.json"] = json.dumps(mk).encode()

try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="msedge")
        def ctx(w=1440, h=900):
            fake = FakeGH(); seed(fake)
            c = b.new_context(viewport={"width": w, "height": h}, service_workers="block", is_mobile=w < 700, has_touch=w < 700, device_scale_factor=2 if w < 700 else 1)
            c.clock.install(time=datetime.datetime(2031, 3, 5, 17, 0))
            c.add_init_script(INIT); c.route("https://api.github.com/**", fake.route); c.route("**/*workers.dev/**", lambda r: r.abort())
            p = c.new_page(); errs = []; p.on("pageerror", lambda e: errs.append(str(e)))
            return fake, c, p, errs
        fake, c, p, errs = ctx()
        T = lambda src: p.evaluate("s => __t(s)", src)
        def home():
            p.wait_for_selector(".home", timeout=60000); p.wait_for_timeout(1500)
        def lsget(k): return p.evaluate("k => localStorage.getItem(k)", k)

        # ---------- 1. the switch
        p.goto(B + "#/"); home()
        sw = p.locator(".side #stusw")
        ok("the student switch is in the sidebar with UK-1 and UK-2", sw.is_visible() and [x.inner_text().strip() for x in sw.locator("button").all()] == ["UK-1", "UK-2"])
        ok("  UK-1 is pressed, and Home has the UK-1 tag", sw.locator("[data-stu='UK-1']").get_attribute("aria-pressed") == "true" and p.locator(".phead .tag.stucode").inner_text().strip() == "UK-1")
        ok("  UK-1's tile is Alpha Topic", "alpha topic" in p.inner_text(".tile[data-subject=maths]").lower())
        ok("  UK-1's lesson days: Mon · Wed · Thu · Sat · Sun", "mon · wed · thu · sat · sun" in p.inner_text(".phead").lower())
        ok("  UK-1's make-up owed shows", p.locator(".phead .mkchip").count() == 1)

        # ---------- 2. switch to UK-2
        sw.locator("[data-stu='UK-2']").click(); home()
        ok("UK-2 pressed; the device keeps UK-2", sw.locator("[data-stu='UK-2']").get_attribute("aria-pressed") == "true" and lsget("tutor.student") == "UK-2")
        ok("  Home: UK-2's Beta Topic, never UK-1's Alpha Topic (same lesson id)", "beta topic" in p.inner_text(".tile[data-subject=maths]").lower() and "alpha topic" not in p.inner_text("#app").lower())
        ok("  UK-2's lesson days: Wed · Sat", "wed · sat" in p.inner_text(".phead").lower() and "mon ·" not in p.inner_text(".phead").lower())
        ok("  make-up is UK-2's own (0 min), never UK-1's 90", T("MK && MK.student") == "UK-2" and "90" not in " ".join(p.locator(".phead .mkchip").all_inner_texts()), (p.locator(".phead .mkchip").all_inner_texts(), T("MK && MK.student")))
        ok("  the Warm-up count is UK-2's own, not UK-1's", p.locator("#revbadge").is_hidden() or p.inner_text("#revbadge").strip() == str(T("dueList(null).length")), p.inner_text("#revbadge"))
        ok("  the UK-2 tag is a normal tag (not a tall column)", p.locator(".phead .tag.stucode").bounding_box()["height"] < 40, p.locator(".phead .tag.stucode").bounding_box())
        q = json.loads(T("JSON.stringify(planOf(HOMEALL, 'maths').queue.map(function (q) { return [q.it.id, q.slot]; }))"))
        ok("  UK-2's plan: Wed 5, then Sat 8 (his days only)", q[:2] == [[LID, "2031-03-05"], [LID2, "2031-03-08"]], q[:3])
        ok("  each student has its own Home view on the device", "Alpha" in (lsget("tutor.home@UK-1") or "") and "Beta" in (lsget("tutor.home@UK-2") or "") and lsget("tutor.home") is None)
        p.goto(B + "#/record"); p.wait_for_selector(".record", timeout=30000); p.wait_for_timeout(800)
        ok("  Record: UK-2's record with his own courses", "uk-2" in p.inner_text("h1").lower() and "pure for now" in p.inner_text(".record").lower())

        # ---------- 3. the clock is per student
        sw.locator("[data-stu='UK-1']").click(); p.wait_for_timeout(800)
        ok("  switching on Record stays on Record, now UK-1's", "uk-1" in p.inner_text("h1").lower() and "#/record" in p.url)
        p.goto(B + "#/lesson/" + LID + "/teach"); p.wait_for_selector(".teach3", timeout=30000); p.wait_for_timeout(1000)
        p.locator("#clkgo").click(); p.wait_for_timeout(1200)
        run1 = json.loads(lsget("tutor.running@UK-1") or "null")
        ok("UK-1's clock runs, kept as UK-1's", run1 and run1.get("id") == LID and lsget("tutor.running") is None, run1)
        p.goto(B + "#/"); home()
        ok("  no bar while on UK-1 itself", p.locator("#otherbar").count() == 0)
        sw.locator("[data-stu='UK-2']").click(); home(); p.wait_for_timeout(500)
        ob = p.locator("#otherbar")
        ok("switch to UK-2 mid lesson: the bar says UK-1's clock is running", ob.count() == 1 and "uk-1" in ob.inner_text().lower() and "clock running" in ob.inner_text().lower(), ob.inner_text() if ob.count() else "")
        ok("  the bar never covers the page title", p.evaluate("document.getElementById('otherbar').getBoundingClientRect().bottom <= document.querySelector('.phead h1').getBoundingClientRect().top + 2"))
        ok("  and UK-1's button has the live dot", sw.locator("[data-stu='UK-1'].stuclk .dot").count() == 1)
        ff = p.evaluate("[...document.querySelectorAll('#stusw button')].map(function (b) { return getComputedStyle(b).fontFamily; })")
        ok("  both switch buttons use the app font", len(set(ff)) == 1 and "mono" not in ff[0].lower(), ff)
        ok("  UK-2 has no running clock of its own (same lesson id)", T("runningLesson()") is None)
        p.screenshot(path=os.path.join(SHOTS, "r48-home-uk2-1440.png"))
        fake.puts.clear()
        p.goto(B + "#/lesson/" + LID + "/teach"); p.wait_for_selector(".teach3", timeout=30000); p.wait_for_timeout(1000)
        ok("  UK-2's same-id lesson opens as Beta Topic, clock not running", "beta topic" in p.inner_text("#app").lower() and T("live()") is False)
        ok("  the bar shows in Teach too", p.locator("#otherbar").count() == 1)
        p.screenshot(path=os.path.join(SHOTS, "r48-teach-uk2-1440.png"))
        p.locator("#clkgo").click(); p.wait_for_timeout(500); T("L.dirty = true; flush()"); p.wait_for_timeout(2500)
        keys = sorted(fake.puts)
        ok("  UK-2's clock start saves only under students/UK-2/", keys and all(k.startswith("students/UK-2/") for k in keys), keys)
        p.locator("#otherbar [data-stu='UK-1']").click(); home()
        ok("Back to UK-1: UK-1 again, and the bar is now for UK-2's clock", lsget("tutor.student") == "UK-1" and "uk-2" in p.inner_text("#otherbar").lower())

        # ---------- 4. the exam going on now, the next lesson
        T("ls('tutor.examlive', JSON.stringify({id: 'x1', subject: 'maths', startedAt: Date.now(), endAt: Date.now() + 3600000}))")
        ok("an exam going on for UK-1 is UK-1's", T("!!examLive()") is True)
        T("switchStudent('UK-2')"); home()
        ok("  UK-2 sees no exam going on", T("examLive()") is None)
        ok("  the next-lesson reminder is per student too", T("ckJSON('tutor.next')") is None or json.loads(lsget("tutor.next@UK-2") or "null") is not None)

        # ---------- 5. a warm-up save waiting when the student is switched
        T("switchStudent('UK-1')"); home()
        p.goto(B + "#/revise"); p.wait_for_timeout(2500)
        n = T("loadRevise().then(function (R) { return R.ms.length; })")
        fake.puts.clear()
        T("markRevise(REV.ms[0].key, true)"); T("switchStudent('UK-2')"); p.wait_for_timeout(4000)
        keys = sorted(fake.puts)
        ok("warm-up mark then switch: saved to UK-1's review.json, nothing to UK-2's", n and "students/UK-1/review.json" in keys and "students/UK-2/review.json" not in keys, keys)
        ok("  the device copy is UK-1's", "tutor.review.alimuqaddasm/tutoring.UK-2" not in p.evaluate("Object.keys(localStorage).join(',')"))

        # ---------- 6. Settings
        p.goto(B + "#/settings"); p.wait_for_selector("#setform", timeout=30000); p.wait_for_timeout(800)
        ok("Settings: the switch instead of the text box", p.locator("#s-stu").count() == 0 and p.locator("#setform .stusw [data-stu]").count() == 2)
        p.screenshot(path=os.path.join(SHOTS, "r48-settings-1440.png"))
        p.locator("#setform .stusw [data-stu='UK-1']").click(); p.wait_for_timeout(1200)
        ok("  tapping UK-1 there switches and stays on Settings", lsget("tutor.student") == "UK-1" and "#/settings" in p.url)
        ok("no script error on the desktop", not errs, errs[:2])
        c.close()

        # ---------- 7. the phone
        fake, c, p, errs = ctx(390, 844)
        T = lambda src: p.evaluate("s => __t(s)", src)
        p.goto(B + "#/"); p.wait_for_selector(".home", timeout=60000); p.wait_for_timeout(1500)
        ok("phone: the switch is in the top bar and the logo makes room", p.locator(".side #stusw").is_visible() and not p.locator(".side .brand").is_visible())
        top = p.evaluate("document.querySelector('.side').getBoundingClientRect().height")
        ok("phone: the top bar is still slim", top < 64, top)
        r = p.evaluate("(function () { var a = document.querySelector('#stusw').getBoundingClientRect(), b = document.querySelector('.side .subjsw:not(.stusw)').getBoundingClientRect(); return [a.right, b.left, b.right]; })()")
        ok("phone: the two switches sit side by side, inside the screen", r[0] <= r[1] and r[2] <= 390, r)
        p.goto(B + "#/lesson/" + LID + "/teach"); p.wait_for_selector(".teach3", timeout=30000); p.wait_for_timeout(1000)
        p.locator("#clkgo").click(); p.wait_for_timeout(1000)
        p.goto(B + "#/"); p.wait_for_selector(".home"); p.wait_for_timeout(800)
        p.locator(".side #stusw [data-stu='UK-2']").click(); p.wait_for_selector(".home"); p.wait_for_timeout(1500)
        bb = p.evaluate("(function () { var e = document.getElementById('otherbar'); if (!e) return null; var r = e.getBoundingClientRect(); return [r.left, r.right, r.top]; })()")
        ok("phone: the bar shows under the top bar, inside the screen", bb and bb[0] >= 0 and bb[1] <= 390 and bb[2] >= 40, bb)
        for rt, sel in (("#/", ".home"), ("#/plan", ".pweek"), ("#/settings", "#setform")):
            p.goto(B + rt); p.wait_for_selector(sel, timeout=60000); p.wait_for_timeout(1000)
            sw_ = p.evaluate("document.documentElement.scrollWidth")
            ok("phone %s: no sideways scroll" % rt, sw_ <= 390, sw_)
            if rt == "#/": p.screenshot(path=os.path.join(SHOTS, "r48-home-uk2-390.png"))
            if rt == "#/settings": p.screenshot(path=os.path.join(SHOTS, "r48-settings-390.png"))
        ok("no script error on the phone", not errs, errs[:2])
        c.close(); b.close()
finally:
    srv.shutdown()
print("\n%d of %d passed" % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
