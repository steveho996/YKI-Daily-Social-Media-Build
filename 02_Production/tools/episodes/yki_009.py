# YKI-009 — Formal email: complaint to the building manager (WRT). VO text = script.
EPISODE = dict(
    id="YKI-009", series="WRT", slug="email-building-manager", tag="WRITING TEMPLATES #2",
    title="Formal email template: complaint to the building manager",
    script_date="2026-12-23", qa="r1",
    rows=[
        ("1", "en", "Heating broken? Email your building manager in Finnish."),
        ("2", "en", "YKI-style writing practice: a formal complaint.", {"snap": True}),
        ("3a", "en", "Step one: greet, then name the problem."),
        ("3b", "fi", "Hyvä isännöitsijä!"),
        ("3c", "fi", "Asuntoni patteri on ollut rikki viikon.", {"snap": True}),
        ("3d", "en", "My flat's radiator has been broken for a week."),
        ("4a", "en", "Step two: ask politely."),
        ("4b", "fi", "Voisitteko lähettää huollon paikalle? … Voisitteko lähettää huollon paikalle?", {"snap": True}),
        ("4c", "en", "Could you send maintenance? This is the formal \"you\"."),
        ("5a", "en", "Step three: close formally."),
        ("5b", "fi", "Ystävällisin terveisin"),
        ("5c", "en", "Kind regards."),
        ("R", "en", "Here's the whole email. What's broken in your flat? Comment your version!", {"extra_gap": 1.5}),
        ("C", "en", "Follow for daily YKI prep."),
    ],
    hook=dict(row="1", lines=["Heating broken?", "Write a formal", "Finnish email"]),
    cards=[
        dict(id="T", until="3a", visual="task card", lines=[
            dict(s="h", t="The task:", at="2"),
            dict(s="h", t="a formal complaint", at="2"),
        ]),
        dict(id="S1", until="4a", visual="step counter 1", lines=[
            dict(s="h", t="1️⃣ GREET + PROBLEM", at="3a"),
            dict(s="fi", t="Hyvä isännöitsijä!", at="3b", sfx="pop"),
            dict(s="en", t="Dear building manager,", at="3b"),
            dict(s="fi", t="Asuntoni patteri on ollut", at="3c", sfx="pop"),
            dict(s="fi", t="rikki viikon.", at="3c"),
            dict(s="en", t="My flat's radiator has been", at="3d"),
            dict(s="en", t="broken for a week.", at="3d"),
        ]),
        dict(id="S2", until="5a", visual="step counter 2; 'Voisitteko' underlined", lines=[
            dict(s="h", t="2️⃣ ASK POLITELY", at="4a"),
            dict(s="fi", t="{u:Voisitteko} lähettää", at="4b", sfx="pop"),
            dict(s="fi", t="huollon paikalle?", at="4b"),
            dict(s="en", t="Could you send maintenance?", at="4c"),
        ]),
        dict(id="S3", until="R", visual="step counter 3; the name is on screen only", lines=[
            dict(s="h", t="3️⃣ CLOSE FORMALLY", at="5a"),
            dict(s="fi", t="Ystävällisin terveisin", at="5b", sfx="pop"),
            dict(s="en", t="Kind regards", at="5c"),
            dict(s="fi", t="Mika Virtanen", at="5c"),
        ]),
        dict(id="RC", until="C", visual="full message, Finnish only; held still, no pulse", lines=[
            dict(s="fi_block", t="Hyvä isännöitsijä!\nAsuntoni patteri on ollut\nrikki viikon.\n{u:Voisitteko} lähettää\n"
                                 "huollon paikalle?\nYstävällisin terveisin\nMika Virtanen", at="R", sfx="ding"),
            dict(s="cp", t="Your turn: comment below 👇", at="R"),
        ]),
    ],
    groups=[["T"], ["S1"], ["S2"], ["S3"], ["RC"]],
    illustrations=[
        dict(id="A", scene="email_task", under="T", size=(680, 280), at="2+formal", until="3a"),
        dict(id="B", scene="fix_radiator", under="S2", size=(700, 300), at="4b", until="4c", cues={"fix": "4b+huollon"}),
    ],
)
