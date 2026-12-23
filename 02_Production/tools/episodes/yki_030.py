# YKI-030 — Feedback template: a restaurant visit (WRT). VO text = script.
EPISODE = dict(
    id="YKI-030", series="WRT", slug="restaurant-feedback", tag="WRITING TEMPLATES #6",
    title="Feedback template: write to a restaurant",
    script_date="2026-12-23", qa="r1",
    rows=[
        ("1", "en", "Good food, slow service? Give feedback in Finnish."),
        ("2", "en", "YKI-style writing practice: feedback to a restaurant.", {"snap": True}),
        ("3a", "en", "Step one: say when you visited."),
        ("3b", "fi", "Hei!"),
        ("3c", "fi", "Kävin ravintolassanne lauantaina.", {"snap": True}),
        ("3d", "en", "I visited your restaurant on Saturday."),
        ("4a", "en", "Step two: the good and the bad."),
        ("4b", "fi", "Ruoka oli erinomaista, mutta palvelu oli hidasta.", {"snap": True}),
        ("4c", "en", "The food was excellent, but the service was slow."),
        ("5a", "en", "Step three: say what you hope for."),
        ("5b", "fi", "Toivon, että palvelu paranee.", {"snap": True}),
        ("5c", "en", "I hope the service gets better."),
        ("5d", "fi", "Ystävällisin terveisin"),
        ("R", "en", "Here's the whole message. What was good or bad? Comment your version!", {"extra_gap": 1.8}),
        ("C", "en", "Follow for daily YKI prep."),
    ],
    hook=dict(row="1", lines=["Good food,", "slow service?", "Say it in Finnish"]),
    cards=[
        dict(id="T", until="3a", visual="task card", lines=[
            dict(s="h", t="The task: feedback", at="2"),
            dict(s="h", t="to a restaurant", at="2"),
        ]),
        dict(id="S1", until="4a", visual="step counter 1", lines=[
            dict(s="h", t="1️⃣ YOUR VISIT", at="3a"),
            dict(s="fi", t="Hei!", at="3b", sfx="pop"),
            dict(s="fi", t="Kävin ravintolassanne", at="3c", sfx="pop"),
            dict(s="fi", t="lauantaina.", at="3c"),
            dict(s="en", t="I visited your restaurant", at="3d"),
            dict(s="en", t="on Saturday.", at="3d"),
        ]),
        dict(id="S2", until="5a", visual="step counter 2; 'mutta' underlined", lines=[
            dict(s="h", t="2️⃣ GOOD + BAD", at="4a"),
            dict(s="fi", t="Ruoka oli erinomaista,", at="4b", sfx="pop"),
            dict(s="fi", t="{u:mutta} palvelu oli hidasta.", at="4b"),
            dict(s="en", t="The food was excellent, but", at="4c"),
            dict(s="en", t="the service was slow.", at="4c"),
        ]),
        dict(id="S3", until="R", visual="step counter 3; 'Toivon, että' underlined", lines=[
            dict(s="h", t="3️⃣ YOUR WISH + CLOSE", at="5a"),
            dict(s="fi", t="{u:Toivon, että} palvelu", at="5b", sfx="pop"),
            dict(s="fi", t="paranee.", at="5b"),
            dict(s="en", t="I hope the service", at="5c"),
            dict(s="en", t="gets better.", at="5c"),
            dict(s="fi", t="Ystävällisin terveisin", at="5d", sfx="pop"),
            dict(s="en", t="Kind regards", at="5d"),
        ]),
        dict(id="RC", until="C", visual="full message, Finnish only; held still, no pulse", lines=[
            dict(s="fi_block", t="Hei!\nKävin ravintolassanne\nlauantaina. Ruoka oli\nerinomaista, {u:mutta} palvelu\n"
                                 "oli hidasta. {u:Toivon, että}\npalvelu paranee.\nYstävällisin terveisin\nMika Virtanen", at="R", sfx="ding"),
            dict(s="cp", t="Your turn: comment below 👇", at="R"),
        ]),
    ],
    groups=[["T"], ["S1"], ["S2"], ["S3"], ["RC"]],
    illustrations=[
        dict(id="A", scene="restaurant_task", under="T", size=(600, 240), at="2+feedback", until="3a"),
        dict(id="B", scene="good_slow", under="S2", size=(660, 230), at="4b", until="4c", cues={"slow": "4b+hidasta"}),
    ],
)
