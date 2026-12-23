# YKI-016 — YKI goes digital in 2027: what changes (INF). VO text = script. Source: oph.fi (see script).
EPISODE = dict(
    id="YKI-016", series="INF", slug="digital-yki-2027", tag="YKI EXPLAINED #2",
    title="YKI goes digital in 2027: what changes and what stays",
    script_date="2026-12-23", qa="r1",
    rows=[
        ("1", "en", "Taking YKI in 2027? You'll do it on a computer."),
        ("2a", "en", "From the start of 2027, all Finnish YKI tests are digital. In Finnish:"),
        ("2b", "fi", "digitesti. … digitesti."),
        ("3a", "en", "First: where? You still go to a test centre."),
        ("3b", "en", "You don't need your own computer."),
        ("4a", "en", "Second: the tasks. They're similar to the paper test."),
        ("4b", "en", "So keep practising all four skills."),
        ("5a", "en", "Third: try the system before your test day."),
        ("5b", "en", "The official website has practice tests. They're only for practice, so you won't get a grade."),
        ("R", "en", "Computer or paper: which do you prefer? Tell us in the comments!"),
        ("C", "en", "Follow for daily YKI prep."),
    ],
    hook=dict(row="1", lines=["YKI in 2027?", "It's on a", "computer now"]),
    cards=[
        dict(id="A", until="3a", visual="fact card", lines=[
            dict(s="h", t="From the start of 2027:", at="2a"),
            dict(s="h", t="all Finnish YKI = digital", at="2a", size=46),
            dict(s="mix", t="{y:digitesti} = digital test", at="2b", sfx="pop"),
        ]),
        dict(id="S1", until="4a", visual="step counter 1", lines=[
            dict(s="h", t="1️⃣ WHERE?", at="3a"),
            dict(s="en", t="At a test centre", at="3a+still"),
            dict(s="en", t="No own computer needed", at="3b"),
        ]),
        dict(id="S2", until="5a", visual="step counter 2", lines=[
            dict(s="h", t="2️⃣ THE TASKS", at="4a"),
            dict(s="en", t="Similar to the paper test", at="4a+similar"),
            dict(s="en", t="Keep practising all 4 skills", at="4b"),
        ]),
        dict(id="S3", until="R", visual="step counter 3 + source line", lines=[
            dict(s="h", t="3️⃣ TRY THE SYSTEM", at="5a"),
            dict(s="en", t="Practice tests: oph.fi", at="5b", sfx="ding"),
            dict(s="en", t="Practice only: no grade", at="5b+only"),
        ]),
        dict(id="RC", until="C", pulse=True, visual="question card + source", lines=[
            dict(s="q", t="Computer or paper? 🤔", at="R"),
            dict(s="cp", t="Comment below 👇", at="R"),
            dict(s="en", t="Source: oph.fi (Dec 2026)", at="R"),
        ]),
    ],
    groups=[["A"], ["S1"], ["S2"], ["S3"], ["RC"]],
    illustrations=[
        dict(id="A", scene="digital_test", under="A", size=(700, 290), at="2b", until="3a"),
        dict(id="B", scene="test_centre", under="S1", size=(720, 240), at="3a+still", until="4a"),
        dict(id="C", scene="same_tasks", under="S2", size=(720, 240), at="4a+similar", until="5a"),
    ],
)
