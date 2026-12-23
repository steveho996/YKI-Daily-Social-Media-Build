# YKI-006 — Complain politely in a shop (SPK). VO text = script.
EPISODE = dict(
    id="YKI-006", series="SPK", slug="complain-in-a-shop", tag="SPEAKING SIMULATOR #2",
    title="Speaking task: complain politely in a shop",
    script_date="2026-12-23", qa="r1",
    rows=[
        ("1", "en", "Bought something broken? Complain politely in Finnish."),
        ("2", "en", "Speaking practice, YKI style: your new jacket is broken.", {"snap": True}),
        ("3a", "en", "Step one: open politely."),
        ("3b", "fi", "Anteeksi, minulla on ongelma.", {"snap": True}),
        ("3c", "en", "Excuse me, I have a problem."),
        ("4a", "en", "Step two: say what happened."),
        ("4b", "fi", "Ostin tämän takin eilen, mutta vetoketju on rikki.", {"snap": True}),
        ("4c", "en", "I bought this jacket yesterday, but the zip is broken."),
        ("5a", "en", "Step three: ask, don't demand."),
        ("5b", "fi", "Voisinko vaihtaa sen uuteen? … Voisinko vaihtaa sen uuteen?", {"snap": True}),
        ("5c", "en", "Could I exchange it for a new one?"),
        ("R", "en", "Your turn: what's broken? Complain politely in one Finnish sentence in the comments!"),
        ("C", "en", "Follow for daily YKI prep."),
    ],
    hook=dict(row="1", lines=["Broken item?", "Complain in", "polite Finnish"]),
    cards=[
        dict(id="T", until="3a", visual="task card", lines=[
            dict(s="h", t="The task: your new", at="2"),
            dict(s="h", t="jacket is broken", at="2"),
        ]),
        dict(id="S1", until="4a", visual="step counter 1", lines=[
            dict(s="h", t="1️⃣ OPEN POLITELY", at="3a"),
            dict(s="fi", t="Anteeksi, minulla on ongelma.", at="3b", sfx="pop"),
            dict(s="en", t="Excuse me, I have a problem.", at="3c"),
        ]),
        dict(id="S2", until="5a", visual="step counter 2", lines=[
            dict(s="h", t="2️⃣ WHAT HAPPENED", at="4a"),
            dict(s="fi", t="Ostin tämän takin eilen,", at="4b", sfx="pop"),
            dict(s="fi", t="mutta vetoketju on rikki.", at="4b"),
            dict(s="en", t="I bought this jacket yesterday,", at="4c"),
            dict(s="en", t="but the zip is broken.", at="4c"),
        ]),
        dict(id="S3", until="R", visual="step counter 3; 'Voisinko' underlined", lines=[
            dict(s="h", t="3️⃣ ASK, DON'T DEMAND", at="5a"),
            dict(s="fi", t="{u:Voisinko} vaihtaa sen uuteen?", at="5b", sfx="ding"),
            dict(s="en", t="Could I exchange it", at="5c"),
            dict(s="en", t="for a new one?", at="5c"),
        ]),
        dict(id="RC", until="C", pulse=True, visual="recap card", lines=[
            dict(s="q", t="Open · Explain · Ask ✅", at="R"),
            dict(s="cp", t="Your turn: comment below 👇", at="R"),
            dict(s="keys", items=["1", "2", "3"], at="R"),
        ]),
    ],
    groups=[["T"], ["S1"], ["S2"], ["S3"], ["RC"]],
    illustrations=[
        dict(id="A", scene="broken_jacket", under="T", size=(680, 260), at="2+jacket", until="3a"),
        dict(id="B", scene="shop_talk", under="S1", size=(760, 260), at="3b", until="4a"),
        dict(id="C", scene="swap_jacket", under="S3", size=(740, 230), at="5b", until="5c", cues={"swap": "5b+vaihtaa", "new": "5b+uuteen"}),
    ],
)
