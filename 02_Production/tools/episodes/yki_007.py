# YKI-007 — Listening challenge: train station announcement (LST). VO text = script.
ANN = "Hyvät matkustajat! Juna Tampereelle on kymmenen minuuttia myöhässä. Juna lähtee raiteelta kuusi."
EPISODE = dict(
    id="YKI-007", series="LST", slug="train-announcement", tag="LISTENING CHALLENGE #1",
    title="Listening challenge: train station announcement",
    script_date="2026-12-23", qa="r1",
    rows=[
        ("1", "en", "Can you understand this Finnish train announcement?"),
        ("2", "en", "YKI-style listening practice. How late, and which track?"),
        ("3", "fi", ANN, {"snap": True, "no_burn": True, "extra_gap": 0.8}),
        ("4a", "en", "Three key words. Late:"),
        ("4b", "fi", "myöhässä. … myöhässä."),
        ("4c", "en", "Leaves:"),
        ("4d", "fi", "lähtee. … lähtee."),
        ("4e", "en", "From track:"),
        ("4f", "fi", "raiteelta. … raiteelta."),
        ("5a", "en", "Now listen again."),
        ("5b", "fi", ANN, {"snap": True}),
        ("5c", "en", "It's B: ten minutes late, from track six."),
        ("R", "en", "Did you get it the first time? Tell me in the comments!"),
        ("C", "en", "Follow for daily YKI prep."),
    ],
    hook=dict(row="1", lines=["Understand this", "Finnish train", "announcement?"]),
    cards=[
        dict(id="Q", until="4a", visual="question card with three options; stays up during the first listen; no Finnish text and no subtitle", lines=[
            dict(s="h", t="How late? Which track?", at="2"),
            dict(s="q", t="A  6 min late · track 10", at="2+How"),
            dict(s="q", t="B  10 min late · track 6", at="2+How"),
            dict(s="q", t="C  10 min late · track 16", at="2+How"),
        ]),
        dict(id="K1", until="4c", visual="key word 1", lines=[
            dict(s="h", t="1️⃣ KEY WORD", at="4a"),
            dict(s="fi", t="myöhässä", at="4b", sfx="pop"),
            dict(s="en", t="late", at="4b"),
        ]),
        dict(id="K2", until="4e", visual="key word 2", lines=[
            dict(s="h", t="2️⃣ KEY WORD", at="4c"),
            dict(s="fi", t="lähtee", at="4d", sfx="pop"),
            dict(s="en", t="leaves / departs", at="4d"),
        ]),
        dict(id="K3", until="5a", visual="key word 3", lines=[
            dict(s="h", t="3️⃣ KEY WORD", at="4e"),
            dict(s="fi", t="raiteelta", at="4f", sfx="pop"),
            dict(s="en", t="from track (raide = track)", at="4f"),
        ]),
        dict(id="L2", until="R", pad_y=20, gap=9, visual="second listen with text; EN and answer added at 5c", lines=[
            dict(s="h", t="Listen again 🎧", at="5a"),
            dict(s="fi", t="Hyvät matkustajat!", at="5b", sfx="pop"),
            dict(s="en", t="Dear passengers!", at="5b"),
            dict(s="fi", t="Juna Tampereelle on", at="5b+Juna", sfx="pop"),
            dict(s="fi", t="10 minuuttia myöhässä.", at="5b+Juna"),
            dict(s="fi", t="Juna lähtee raiteelta 6.", at="5b+lähtee"),
            dict(s="en", t="Train to Tampere: 10 min late,", at="5c"),
            dict(s="en", t="leaves from track 6", at="5c"),
            dict(s="q", t="✅ Answer: B", at="5c", sfx="ding"),
        ]),
        dict(id="RC", until="C", pulse=True, visual="recap card", lines=[
            dict(s="q", t="Did you get it first time? 🤔", at="R"),
            dict(s="cp", t="Comment below 👇", at="R"),
        ]),
    ],
    groups=[["Q"], ["K1"], ["K2"], ["K3"], ["L2"], ["RC"]],
    illustrations=[
        dict(id="A", scene="station_listen", under="Q", size=(780, 290), at="3", until="4a"),
        dict(id="B1", scene="late_clock", under="K1", size=(300, 230), at="4b", until="4c"),
        dict(id="B2", scene="train_leaves", under="K2", size=(780, 230), at="4d", until="4e"),
        dict(id="B3", scene="train_track", under="K3", size=(780, 240), at="4f", until="5a"),
    ],
)
