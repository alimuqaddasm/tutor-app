Browser tests for the Tutor Desk (Playwright + Microsoft Edge). They serve this folder on localhost:8765,
sign in with the GitHub CLI's token (`gh auth token`), read the real data repo, and block every write
(PUT/POST/DELETE to api.github.com), so nothing in the data changes.

    pip install playwright && python -m playwright install msedge
    python tests/test_teach.py     # Teach v4: preview vs live, Skip, outline, quiz picker, figures, Student view, phone
    python tests/stress.py         # timings, 200+ rapid Teach steps, every route, resize, offline
    python tests/runtest.py tests/test_tryout.py    # try-out mode sends nothing; a suggestion is the only write; normal mode still saves (13 checks)
    python tests/test_suggestions_1oct.py   # Ali's 12 suggestions of 1 Oct
    python tests/test_bugs_round10.py       # round 10 bug hunt: 24 PASS/FAIL checks (exit 1 on a FAIL); saves go to a pretend GitHub inside the test
    python tests/test_round11.py            # round 11 (2 Oct): I-skipped-it, Taught/Next/Skip, student swipe/arrows, missed lessons + make-up time (27 checks)
    python tests/test_round12.py            # round 12 (2 Oct): page stays at top, steady top bar, try-out dot, folded maths hints, instant suggestions (13 checks)
    python tests/test_round13.py            # round 13 (2 Oct): pictures preload in Teach, exam-paper maths font, try-out glow + label (6 checks)
    python tests/test_round14.py            # round 14 (2 Oct): Try-out button, plain dot, make-up chip, Side panel / Floating card layouts with no scrolling (15 checks)
    python tests/test_round15.py            # round 15 (2 Oct): Flip layout, question and answer screens with no scrolling (8 checks)
    python tests/test_round16.py            # round 16 (2 Oct): Flip is the default; week dots only for taught lessons (2 checks)
    python tests/runtest.py tests/test_round17.py   # round 17 (6 Oct): fix mic notes (Heard box + editable notes), short lessons ask whose doing it was (18 checks)
    python tests/runtest.py tests/test_round24.py   # round 24 (11 Oct): Teach clock bar, questions on the exam page, picture-only questions, MCQ letters (29 checks; needs the local exam server)
    python tests/runtest.py tests/test_round25.py   # round 25 (11 Oct): typed questions with cropped figures, swipe between zoomed questions on the exam page (12 checks; needs the local exam server)
    python tests/runtest.py tests/test_round26.py   # round 26 (11 Oct): typed questions set out like the paper (number boxes, marks, option boxes, Edexcel parts, figure in place), on the Exams page before the start too (29 checks)
    python tests/runtest.py tests/test_round28.py   # round 28 (11 Oct night): exam time is lesson time, stray taps, save in one commit, Claude's marks as a table, side by side with pull-out question and mark scheme, the rail on a short screen (30 checks; needs the local exam server)
    python tests/runtest.py tests/test_round29.py   # round 29 (12 Oct): a growing board is one screen for Ali; "Next line" adds a line on his screen (12 checks)
    python tests/runtest.py tests/test_round30.py   # round 30 (14 Oct, app v54): the board builds piece by piece for Ali too, pieces write in, the next piece faint for Ali, the question alone first, step labels, his-turn hints line by line (20 checks)
    python tests/runtest.py tests/test_round31.py   # round 31 (16 Oct, app v57): camera on past-paper and problem-set questions, Student view arranges 2 to 4 questions by shape, chips never cover the question, End lesson in Teach (24 checks)
    python tests/test_round32.py            # round 32 (17 Oct, app v58): clear-cut auto-checker marks accepted on their own; the message counts only saved marks; a mark Ali is typing is never overwritten (11 checks; needs the local exam server)
    python tests/test_offline_list.py       # every ?v= file index.html and exam.html ask for is in the sw.js offline list (no browser needed)
    python tests/runtest.py tests/test_round33.py   # round 33 (17 Oct, app v60): the pen on Student view: S Pen writes, a finger still swipes, rub out, Keep or Clear ink when you move on, Pen and finger, never saved (26 checks)
    python tests/runtest.py tests/test_round34.py   # round 34 (17 Oct, app v61): the pen like Samsung Notes: 8 colours, highlighter, sizes, Undo and Redo, straight lines, the S Pen button however the tablet reports it, also pressed while the pen hovers, including the S7 FE way (tip down, no pressure): an eraser the moment the button is pressed, a pen again when let go (v71) (51 checks)
    python tests/runtest.py tests/test_round35.py   # round 35 (18 Oct, app v63): the teaching canvas, phase 1: Student view is a page; Teach adds questions through the exam server; place, move to top, remove, answers in Teach; ink moves and goes with its question; drag, resize, pages, Clear canvas (40 checks; needs the local exam server)
    python tests/runtest.py tests/test_round36.py   # round 36 (18 Oct, app v64): canvas phase 2: pieces in the script (heading, equation, structure, text), solution lines dropped under their question, Type a piece in Teach (26 checks; needs the local exam server)
    python tests/runtest.py tests/test_round37.py   # round 37 (18 Oct, app v66): the eraser like Samsung Notes (Whole line or Area, sizes, both kept on the device, a circle while erasing), no writing in the air, the pen draws only the new piece of a line (23 checks)
    python tests/runtest.py tests/test_round38.py   # round 38 (18 Oct, app v69): Record pen under More: 8 seconds of every pen, touch, mouse and key event, folded and ready to copy, to find how his S Pen button reports (18 checks)
    python tests/runtest.py tests/test_round39.py   # round 39 (21 Oct, app v72): the camera on a question opens a card on the button: paste (Ctrl+V), drop or Choose photo, a picture of the question, the saved photos at once, Teach keys paused; His work page takes a pasted photo (34 checks)
    python tests/runtest.py tests/test_round40.py   # round 40 (21 Oct, app v72): no 'Hard:' on his screens, zoom on Student view (Questions and canvas), End lesson opens After the lesson as a card in Teach, every question (video ones too) in the His work list (20 checks)
    python tests/test_round41.py                    # round 41 (21 Oct): the warm-up deck on his assignment link: 15 cards, right or wrong after the last, his tries saved (21 checks; needs the local exam server)
    python tests/runtest.py tests/test_round42.py   # round 42 (21 Oct): warm-up card review in Exams: filter, edit, approve, reject, Save to tutoring repo, Send to his deck, his tries on each card (17 checks; needs the local exam server)
    python tests/runtest.py tests/test_round44.py   # round 44 (11 Nov, app v74, exams v32): speed: the file list is downloaded only when GitHub changed, home drawn once, cleaned text remembered in Teach, the offline shell serves versioned files from the saved copy, Exams screens show from the copy kept on the device (22 checks; own server on :8766; the 6 Exams checks need the local exam server and are skipped without it)
    python tests/runtest.py tests/test_round45.py   # round 45 (13 Nov, app v75, exams v33): the second speed pass: nothing is downloaded back after a save, Home opens from the view kept on the device and changes only what differs, the Teach outline stays on screen and always matches a new build, Record drawn once, morph(), one trip for an exam button (56 checks; own server on :8766; the 14 Exams checks need the local exam server and are skipped without it)
    python tests/runtest.py tests/test_round46.py   # round 46 (8 Dec, app v77): the plan as a queue (a miss moves the rest back), Remove and Put back, carried parts From last time, After the lesson (how much used, Not taught, parts), the phone at 390 px (36 checks; own server on :8767)
    python tests/runtest.py tests/test_round47.py   # round 47 (8 Dec, app v78): Read, the whole script on one page: a phone opens Prepare as Read, part chips jump, nothing recorded, Steps remembered, desktop and tablet unchanged (17 checks; own server on :8768)
    python tests/runtest.py tests/test_round48.py   # round 48 (8 Dec, app v80): two students: the UK-1 | UK-2 switch (sidebar, Settings, phone top bar), each student's own lessons, plan days, make-up, warm-up, Home view, clock, break, next lesson and exam on the device; the bar while the other student's clock runs; saves go to their own student (42 checks; own server on :8769)
    cd worker && npx vitest run test/full.test.js   # ?full=1: the exam comes back with the answer to a change (7 tests)
    cd worker && npx vitest run test/warmup.test.js # the deck and the phone push on the exam server (8 tests)

Screenshots go to ./v4shots and ./v3shots (create them first) and tests/shots.
On Windows run with PYTHONIOENCODING=utf-8, or printing ★ crashes the console.

The tests read the real lessons, which change as Ali teaches; checks compare against what is already there, never against an empty lesson.
Since v23 the default Teach layout is Flip; tests written for the Classic page set tutor.layout = classic in their browser.

Exam section (needs a local exam server, nothing touches GitHub or the real server):

    cd worker && npm install && npx vitest run                 # server: timer, extensions, time up, autosave, uploads, access (60 tests)
    cd worker && npx wrangler d1 migrations apply tutor-exams --local
    echo TEACHER_PASSWORD=local-test > worker/.dev.vars
    (cd worker && npx wrangler dev --port 8787 --local) &      # the exam server on this machine
    python -m http.server 8765 &                               # the app
    python tests/test_exam.py         # student page + phone page: live start, +5 live, offline, pictures, drawing, QR, time up, hand in (32 checks)
    python tests/test_exams_tab.py    # Exams tab: load from repo, time suggestion, link, start, + minutes, lock, mark, save to repo (33 checks)
    python tests/test_exams_tryout.py # Try-out: practice exams do everything, real exams are look-only, nothing goes to GitHub (26 checks)
    python tests/test_batch1_exam.py  # 5 Oct fixes: refused save kept and shown, hung request recovers, two tabs, lock with unsent work, no cdnjs (11 checks)
    python tests/test_round18.py      # 7 Oct: Compare (answer beside mark scheme), Student view (read-only, follows him), time on each question (26 checks)
    python tests/test_round19.py      # 7 Oct: tick the mark-scheme marks (M1, A2...) in Compare; mark follows the ticks; saved and in result.json (13 checks)
    python tests/test_round20.py      # 7 Oct: Claude's marks (claude-marks.json) on the Mark page and in Compare, Accept and Accept all (12 checks)
    python tests/test_round22.py      # 8 Oct: assignment from the design canvas: days open 12 h apart, one phone QR, stopwatch, finish choice, practice after, notes with what to study (30 checks)
    python tests/test_round23.py      # 8 Oct: Try-out practice copy of a real assignment (made on the server); the real one never changes (12 checks)

Running without a GitHub token (Linux, Mac, cloud sessions): tests/fakegh.py is a pretend GitHub that serves a clone of
the tutoring repo (next to this repo as ../tutoring, or set TUTORING_CLONE) and keeps every write in memory.

    python tests/runtest.py tests/test_teach.py     # any older test, with GitHub replaced (CHROMIUM_PATH picks a Chromium)
    python tests/test_batch1_lessons.py             # 5 Oct fixes: notes in Flip, preview, mistyped address, taken date, minutes (16 checks)
    python tests/test_video_v37.py                  # 6 Oct (v37): lesson videos in Plan, Teach and the Student view; parts question full width (8 checks)
    python tests/test_flip_5oct.py                  # Flip card of 5 Oct: answer on the front when it fits, mark scheme first on the back (17 checks)
    python tests/test_quickflow.py                  # Quick flow of 5 Oct: one quiz board, merged section screens, notes behind an i, make-up log, maths video list, paper fonts (23 checks)
    python tests/test_paper_5oct.py                 # Question text set like the papers, arrows between zoomed pages, After the lesson pre-filled (11 checks)
    python tests/test_sayit.py                      # Say it: the mic in the icons on the right (and M) writes the note; nothing in preview (7 checks)
    python tests/test_topbar_5oct.py                # Teach top bar in one slim row, the ⋯ menu, Preview label, quick flow as the default (11 checks)
    python tests/test_vrail_5oct.py                 # marking icons down the right edge: a tick opens the next question, a cross stays; the ⋯ menu; 1024 and phone widths, Solid or Soft tiles (24 checks)
    python tests/test_slider_5oct.py                # exam questions part by part: paper-twin text, marks per part add up, A turns one part over; round buttons on picture questions too (34 checks)

Since 5 Oct quick flow is the app's default. tests/fakegh.py starts every test browser in step by step unless the
test sets tutor.flow itself, because the older tests were written for it.

The maths and QR checks load KaTeX and the QR library from cdnjs, so they need internet.
    python tests/runtest.py tests/test_round43.py   # round 43 (23 Oct): warm-up in step with the holiday pack: a wrong multiple choice becomes a picture card when he finishes the section, letters A to D, right letter never on his page (12 checks; needs the local exam server)

Run on Linux: start the app yourself (`python -m http.server 8765` in this folder), then `python tests/runtest.py tests/<file>`.

`test_round45.py` check "no lesson file was fetched for it" (Record) fails the same way on `main` before round 48 (8 Dec): two November scripts are fetched again.

`test_round17.py` (18 checks) and `test_tryout.py` (13 checks) were brought up to date with the redesigned Teach page on 11 Nov 2026.
`test_exams_tryout.py` had two checks written for the old Exams screens (the list shows the short title; a look-only exam has no boxes to type in). Fixed 11 Nov 2026 (26 checks; needs the local exam server).

Known to fail on `main` (13 Nov 2026: all 52 browser test files were run for the first time in one go; these 12 fail the
same way on `main` and after the round 45 speed work, with the same pass and fail counts). They were written for screens
that have since changed and need bringing up to date, like round 17 and try-out were:
`test_batch1_lessons.py`, `test_paper_5oct.py`, `test_quickflow.py`, `test_round11.py`, `test_round16.py`, `test_round18.py`,
`test_round19.py`, `test_slider_5oct.py`, `test_suggestions_1oct.py`, `test_topbar_5oct.py`, `test_video_v37.py`, `test_vrail_5oct.py`.
(`test_teach.py` and `stress.py` print values and have no PASS or FAIL lines.)
