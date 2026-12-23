# YKI-018 — Speaking task: talk about your free time (SPK). VO text = script.
EPISODE = dict(
    id="YKI-018", series="SPK", slug="free-time", tag="SPEAKING SIMULATOR #5",
    title="Speaking task: talk about your free time",
    script_date="2026-12-23", qa="r1",
    rows=[
        ("1", "en", "Talking about hobbies in Finnish? Don't stop after one word."),
        ("2", "en", "Speaking practice, YKI style: your free time.", {"snap": True}),
        ("3a", "en", "Step one: say what you do."),
        ("3b", "fi", "Vapaa-ajalla käyn uimassa.", {"snap": True}),
        ("3c", "en", "In my free time, I go swimming."),
        ("4a", "en", "Step two: say how often."),
        ("4b", "fi", "Käyn uimahallissa kaksi kertaa viikossa.", {"snap": True}),
        ("4c", "en", "I go to the swimming pool twice a week."),
        ("5a", "en", "Step three: say why."),
        ("5b", "fi", "Se auttaa minua rentoutumaan. … Se auttaa minua rentoutumaan.", {"snap": True}),
        ("5c", "en", "It helps me relax."),
        ("R", "en", "Your turn: what do you do in your free time? Answer in Finnish in the comments!"),
        ("C", "en", "Follow for daily YKI prep."),
    ],
    hook=dict(row="1", lines=["Hobbies in Finnish?", "Say more than", "one word"]),
    cards=[
        dict(id="T", until="3a", visual="task card", lines=[
            dict(s="h", t="The task:", at="2"),
            dict(s="h", t="your free time", at="2"),
        ]),
        dict(id="S1", until="4a", visual="step counter 1; 'käyn' underlined", lines=[
            dict(s="h", t="1️⃣ WHAT?", at="3a"),
            dict(s="fi", t="Vapaa-ajalla {u:käyn} uimassa.", at="3b", sfx="pop"),
            dict(s="en", t="In my free time,", at="3c"),
            dict(s="en", t="I go swimming.", at="3c"),
        ]),
        dict(id="S2", until="5a", visual="step counter 2", lines=[
            dict(s="h", t="2️⃣ HOW OFTEN?", at="4a"),
            dict(s="fi", t="Käyn uimahallissa", at="4b", sfx="pop"),
            dict(s="fi", t="{u:kaksi kertaa viikossa}.", at="4b"),
            dict(s="en", t="I go to the swimming pool", at="4c"),
            dict(s="en", t="twice a week.", at="4c"),
        ]),
        dict(id="S3", until="R", visual="step counter 3", lines=[
            dict(s="h", t="3️⃣ WHY?", at="5a"),
            dict(s="fi", t="Se auttaa minua", at="5b", sfx="ding"),
            dict(s="fi", t="rentoutumaan.", at="5b"),
            dict(s="en", t="It helps me relax.", at="5c"),
        ]),
        dict(id="RC", until="C", pulse=True, visual="recap card", lines=[
            dict(s="q", t="What · How often · Why ✅", at="R"),
            dict(s="cp", t="Your turn: comment below 👇", at="R"),
            dict(s="keys", items=["1", "2", "3"], at="R"),
        ]),
    ],
    groups=[["T"], ["S1"], ["S2"], ["S3"], ["RC"]],
    illustrations=[
        dict(id="A", scene="free_task", under="T", size=(620, 280), at="2+free", until="3a"),
        dict(id="B", scene="twice_week", under="S2", size=(450, 240), at="4b", until="4c", cues={"two": "4b+kaksi"}),
        dict(id="C", scene="relax", under="S3", size=(340, 300), at="5b", until="5c"),
    ],
)
