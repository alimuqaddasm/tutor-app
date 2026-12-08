"""Round 46 (8 Dec, app v77): the plan, leftover parts, After the lesson, the phone.
  1. Each subject's scripts are a queue: lessons not taught yet take the next working days, a missed lesson stays first
     and the ones behind it move back one, gaps the plan left stay.
  2. Remove from the plan and Put back (session.dropped / session.restored); a lesson older than the last taught one is
     "Not used".
  3. Leftover parts: the last finished lesson's session.carry shows first in the next lesson, without the questions he
     already answered, with their own picture paths and "cf:" ids.
  4. After the lesson: Not taught records the miss and finishes nothing; Finish asks how much was used first.
  5. The phone (390 px): no sideways scroll on the main screens, the bottom bar is one row, the top bar is slim.
Made-up lessons in 2031 (the clock is set to Wed 5 Mar 2031), so the real lessons never change the answers.
Run:  python tests/runtest.py tests/test_round46.py      (own server on :8767, pretend GitHub, nothing is written)"""
import datetime, http.server, json, os, sys, threading
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fakegh import FakeGH

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8767), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
B = "http://localhost:8767/index.html"; res = []
def ok(name, cond, extra=""):
    res.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name + ((" | " + str(extra)) if extra != "" and not cond else ""))
INIT = "localStorage.setItem('tutor.token','fake-token'); localStorage.setItem('tutor.device','r46'); localStorage.setItem('tutor.test','1');"
L = "students/UK-1/lessons/"
F, A, Bl, C = "2031-03-01-maths", "2031-03-03-maths", "2031-03-05-maths", "2031-03-06-maths"

def script(lid, title, phases):
    return json.dumps({"title": title, "subject": "maths", "date": lid[:10], "status": "ready", "phases": phases}).encode()
def quiz(pid, name, ids):
    return {"id": pid, "name": name, "blocks": [{"type": "quiz", "id": "quiz", "items": [{"id": i, "q": "Question " + i, "a": "Answer " + i} for i in ids]},
                                                 {"type": "figure", "img": "assets/" + pid + ".png", "caption": "A picture"}]}

def seed(fake, miss=True):
    fake.extra[L + F + "/script.json"] = script(F, "Finished Lesson", [quiz("p1", "Practice: First Part", ["f1"]), quiz("p2", "Practice: Left Over", ["q1", "q2"])])
    fake.extra[L + F + "/session.json"] = json.dumps({"v": 2, "lesson": F, "subject": "maths", "date": F[:10], "status": "finished", "statusAt": "2031-03-01T18:00:00Z",
        "time": {"log": [], "edit": {"minutes": 45}, "minutes": 45, "started": "2031-03-01T17:00:00Z"}, "answers": {"q1": {"v": "right", "at": "2031-03-01T17:30:00Z"}},
        "extra": [], "work": [], "feedback": {"at": "2031-03-01T18:00:00Z", "used": "most"}, "devices": [],
        "carry": {"at": "2031-03-01T18:00:00Z", "state": {"p1": "done", "p2": "carry"}, "parts": [{"from": F, "phase": "p2", "name": "Practice: Left Over"}]}}).encode()
    for lid, t in ((A, "Lesson A"), (Bl, "Lesson B"), (C, "Lesson C")):
        fake.extra[L + lid + "/script.json"] = script(lid, t, [quiz("a1", "Practice: " + t, ["x1", "q1"])])
    mk = json.load(open(os.path.join(fake.clone, "students/UK-1/makeup.json")))
    if miss: mk["entries"].append({"id": "miss-" + A + "-2031-03-03", "at": "2031-03-03T20:00:00Z", "date": "2031-03-03", "lesson": A, "subject": "maths", "kind": "miss", "by": "ali", "minutes": 45})
    fake.extra["students/UK-1/makeup.json"] = json.dumps(mk).encode()

try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel="msedge")
        def ctx(w=1280, h=860):
            fake = FakeGH(); seed(fake)
            c = b.new_context(viewport={"width": w, "height": h}, service_workers="block", is_mobile=w < 700, has_touch=w < 700)
            c.clock.install(time=datetime.datetime(2031, 3, 5, 10, 0))
            c.add_init_script(INIT); c.route("https://api.github.com/**", fake.route); c.route("**/*workers.dev/**", lambda r: r.abort())
            p = c.new_page(); errs = []; p.on("pageerror", lambda e: errs.append(str(e)))
            return fake, c, p, errs
        fake, c, p, errs = ctx()
        T = lambda src: p.evaluate("s => __t(s)", src)

        # ---------- 1. the queue
        p.goto(B + "#/plan"); p.wait_for_selector(".planpg .pweek", timeout=60000); p.wait_for_timeout(1500)
        q = json.loads(T("JSON.stringify(planOf(HOMEALL, 'maths').queue.map(function (q) { return [q.it.id, q.slot]; }))"))
        ok("missed on Mon 3 Mar: A is first, on Wed 5 (Tue is off)", q[:1] == [[A, "2031-03-05"]], q[:3])
        ok("  B moves back one lesson to Thu 6, C to Sat 8 (Fri is off)", q[1:3] == [[Bl, "2031-03-06"], [C, "2031-03-08"]], q[:3])
        ok("  the plan page shows A today and B moved", "lesson a" in p.inner_text(".pday.today").lower() and "moved from wed 5 mar" in p.inner_text("#app").lower())
        un = json.loads(T("JSON.stringify(planOf(HOMEALL, 'maths').unused.map(function (u) { return u.it.id; }))"))
        ok("real lessons older than the last taught one are not in the plan", all(x.startswith("2031") for x, _ in q), [x for x, _ in q if not x.startswith("2031")][:3])
        ok("  nothing from 2026 counts as Not used (more than 6 weeks old)", not un, un[:3])
        ok("the first lesson carries the leftovers tag", "+1 from last time" in p.inner_text(".pcard.first").lower())
        p.goto(B + "#/"); p.wait_for_selector(".home"); p.wait_for_timeout(1500)
        ok("Home: today's maths tile is A, with Moved from Mon 3 Mar", "lesson a" in p.inner_text(".tile[data-subject=maths]").lower() and "moved from mon 3 mar" in p.inner_text(".tile[data-subject=maths]").lower())
        ok("  no 'Was it taught?' for A (its new day is today)", not p.locator(".ask[data-ask='%s']" % A).count())
        ok("  Coming up lists B and C", "lesson b" in p.inner_text("#app").lower() and "lesson c" in p.inner_text("#app").lower())

        # ---------- 2. remove and put back
        p.goto(B + "#/plan"); p.wait_for_selector(".planpg .pweek"); p.wait_for_timeout(800)
        btn = p.locator("[data-pdrop='%s']" % Bl); btn.click(); ok("Remove asks for a second tap", "tap again" in btn.inner_text().lower())
        btn.click(); p.wait_for_timeout(1500)
        s = json.loads(fake.puts.get(L + Bl + "/session.json", b"{}"))
        ok("  B's session says dropped", s.get("dropped") is True and s.get("planAt"), {k: s.get(k) for k in ("dropped", "planAt")})
        q = json.loads(T("JSON.stringify(planOf(HOMEALL, 'maths').queue.map(function (q) { return [q.it.id, q.slot]; }))"))
        ok("  C moves up to Thu 6", q[:2] == [[A, "2031-03-05"], [C, "2031-03-06"]], q[:3])
        ok("  B is under Not used, as Removed", "lesson b" in p.inner_text("#punused").lower() and "removed" in p.inner_text("#punused").lower())
        p.locator("[data-pback='%s']" % Bl).click(); p.wait_for_timeout(1500)
        s = json.loads(fake.puts.get(L + Bl + "/session.json", b"{}"))
        q = json.loads(T("JSON.stringify(planOf(HOMEALL, 'maths').queue.map(function (q) { return q.it.id; }))"))
        ok("Put back: B is in the plan again, at its place", s.get("dropped") is False and q[:3] == [A, Bl, C], (s.get("dropped"), q[:3]))

        # ---------- 3. leftover parts in A
        p.goto(B + "#/lesson/" + A); p.wait_for_selector(".teach3", timeout=30000); p.wait_for_timeout(1500)
        ph = json.loads(T("JSON.stringify(phases().filter(function (p) { return !p.sys; }).map(function (p) { return [p.id, p.name]; }))"))
        ok("A opens with the carried part first", ph[:1] == [["cf-%s-p2" % F, "From last time: Left Over"]], ph[:2])
        cf = json.loads(T("JSON.stringify(phases()[0].blocks)"))
        ids = [i["id"] for i in cf[0]["items"]]
        ok("  without the question he already answered (q1), ids made unique", ids == ["cf:%s:q2" % F], ids)
        ok("  its picture keeps its own lesson's path", cf[1]["img"] == L + F + "/assets/p2.png", cf[1].get("img"))
        ok("  A's own q1 is still there under its own id", "q1" in T("JSON.stringify(phases()[1].blocks)"))

        # ---------- 4. After the lesson
        p.locator("[data-tgo=after]").first.click(); p.wait_for_selector("#fbform"); p.wait_for_timeout(500)
        ok("Prepare has an After the lesson button that opens the form", p.locator(".seg.used").count() == 1)
        p.locator("#fbform button[type=submit]").click(); p.wait_for_timeout(500)
        ok("Finish first asks how much was used", "how much of the script" in p.inner_text(".toast, #toast, body").lower())
        p.locator("[data-used=none]").click(); p.wait_for_timeout(400)
        p.locator("[data-amiss=ali]").click(); p.wait_for_timeout(1500)
        mk = json.loads(fake.puts.get("students/UK-1/makeup.json", b"{}"))
        ok("Not taught, my miss: the miss is saved with 45 min", any(e.get("id") == "miss-%s-2031-03-05" % A and e.get("minutes") == 45 for e in mk.get("entries", [])))
        s = json.loads(fake.puts.get(L + A + "/session.json", b"{}") or b"{}")
        ok("  and A is not finished", s.get("status") != "finished", s.get("status"))
        p.locator("[data-used=most]").click(); p.wait_for_timeout(400)
        st = {x.get_attribute("data-pst"): x.get_attribute("data-pv") for x in p.locator(".seg.pst button[aria-pressed=true]").all()}
        ok("Most, no ticks: the last teaching part carries, the rest are done", st.get("a1") == "carry" and st.get("cf-%s-p2" % F) == "done", st)
        p.locator("[data-qmin='45']").click(); p.wait_for_timeout(300)
        p.locator("#fb-note").fill("Short note"); p.locator("#fbform button[type=submit]").click(); p.wait_for_timeout(2500)
        s = json.loads(fake.puts.get(L + A + "/session.json", b"{}"))
        ok("Finish: saved finished, 45 min, note kept as change too", s.get("status") == "finished" and s["time"]["minutes"] == 45 and s["feedback"].get("note") == "Short note" and s["feedback"].get("change") == "Short note", (s.get("status"), s.get("time", {}).get("minutes")))
        ok("  carry lists A's part, and A keeps what it showed (carriedIn)", [x["phase"] for x in s.get("carry", {}).get("parts", [])] == ["a1"] and s.get("carriedIn", [{}])[0].get("phase") == "p2", (s.get("carry"), s.get("carriedIn")))
        ok("no script error on the desktop", not errs, errs[:2])
        c.close()

        # ---------- 5. the phone
        fake, c, p, errs = ctx(390, 844)
        for r, sel in (("#/", ".home"), ("#/plan", ".pweek"), ("#/lesson/" + A, ".readv, .teach3"), ("#/lesson/" + A + "/teach", ".teach3"), ("#/record", ".record"), ("#/exams", "#app :is(h1,h2,h3)")):
            p.goto(B + r); p.wait_for_selector(sel, timeout=60000); p.wait_for_timeout(1200)
            sw = p.evaluate("document.documentElement.scrollWidth")
            ok("phone %s: no sideways scroll" % r, sw <= 390, sw)
        p.goto(B + "#/"); p.wait_for_selector(".home"); p.wait_for_timeout(800)
        nav = p.evaluate("(function () { var n = document.querySelector('.side .nav'), r = n.getBoundingClientRect(); return { h: r.height, n: n.children.length }; })()")
        ok("phone: the 7 sections fit in one bottom row", nav["n"] == 7 and nav["h"] < 72, nav)
        top = p.evaluate("document.querySelector('.side').getBoundingClientRect().height")
        ok("phone: the top bar is slim", top < 64, top)
        p.goto(B + "#/lesson/" + A + "/teach"); p.wait_for_selector(".teach3"); p.wait_for_timeout(1000)
        p.locator("#clkgo").click(); p.wait_for_timeout(600)
        for _ in range(3): p.locator(".tfoot .btn.next").click(); p.wait_for_timeout(500)
        vr = p.evaluate("(function () { var v = document.querySelector('.ctl.big.vrail'); if (!v) return null; var r = v.getBoundingClientRect(), last = [].slice.call(v.querySelectorAll('.vd')).pop().getBoundingClientRect(); return { right: r.right, lastRight: last.right }; })()")
        ok("phone: every verdict button is on screen", vr is None or vr["lastRight"] <= 390, vr)
        ok("no script error on the phone", not errs, errs[:2])
        c.close(); b.close()
finally:
    srv.shutdown()
print("\n%d of %d passed" % (sum(res), len(res)))
sys.exit(0 if all(res) else 1)
