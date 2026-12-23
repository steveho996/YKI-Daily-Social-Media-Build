# YKI-024 — Speaking task: tell about your weekend (past tense) (SPK). VO text = script.
EPISODE = dict(
    id="YKI-024", series="SPK", slug="weekend", tag="SPEAKING SIMULATOR #6",
    title="Speaking task: tell about your weekend (past tense)",
    script_date="2026-12-23", qa="r1",
    rows=[
        ("1", "en", "What did you do last weekend? Say it in Finnish."),
        ("2", "en", "Speaking practice, YKI style: last weekend.", {"snap": True}),
        ("3a", "en", "Step one: where were you?"),
        ("3b", "fi", "Viikonloppuna kävin ystäväni luona.", {"snap": True}),
        ("3c", "en", "At the weekend, I visited my friend."),
        ("4a", "en", "Step two: what did you do?"),
        ("4b", "fi", "Teimme ruokaa ja katsoimme elokuvan.", {"snap": True}),
        ("4c", "en", "We cooked and watched a film."),
        ("5a", "en", "Step three: how was it?"),
        ("5b", "fi", "Meillä oli tosi hauskaa! … Meillä oli tosi hauskaa!", {"snap": True}),
        ("5c", "en", "We had a lot of fun!"),
        ("R", "en", "Your turn: what did you do last weekend? Answer in Finnish in the comments!"),
        ("C", "en", "Follow for daily YKI prep."),
    ],
    hook=dict(row="1", lines=["Your weekend", "in Finnish?", "Say this"]),
    cards=[
        dict(id="T", until="3a", visual="task card", lines=[
            dict(s="h", t="The task:", at="2"),
            dict(s="h", t="your last weekend", at="2"),
        ]),
        dict(id="S1", until="4a", visual="step counter 1; past-tense verb underlined", lines=[
            dict(s="h", t="1️⃣ WHERE?", at="3a"),
            dict(s="fi", t="Viikonloppuna {u:kävin}", at="3b", sfx="pop"),
            dict(s="fi", t="ystäväni luona.", at="3b"),
            dict(s="en", t="At the weekend,", at="3c"),
            dict(s="en", t="I visited my friend.", at="3c"),
        ]),
        dict(id="S2", until="5a", visual="step counter 2; past-tense verbs underlined", lines=[
            dict(s="h", t="2️⃣ WHAT?", at="4a"),
            dict(s="fi", t="{u:Teimme} ruokaa ja", at="4b", sfx="pop"),
            dict(s="fi", t="{u:katsoimme} elokuvan.", at="4b"),
            dict(s="en", t="We cooked and", at="4c"),
            dict(s="en", t="watched a film.", at="4c"),
        ]),
        dict(id="S3", until="R", visual="step counter 3", lines=[
            dict(s="h", t="3️⃣ HOW WAS IT?", at="5a"),
            dict(s="fi", t="Meillä {u:oli} tosi hauskaa!", at="5b", sfx="ding"),
            dict(s="en", t="We had a lot of fun!", at="5c"),
        ]),
        dict(id="RC", until="C", pulse=True, visual="recap card", lines=[
            dict(s="q", t="Where · What · How was it ✅", at="R"),
            dict(s="cp", t="Your turn: comment below 👇", at="R"),
            dict(s="keys", items=["1", "2", "3"], at="R"),
        ]),
    ],
    groups=[["T"], ["S1"], ["S2"], ["S3"], ["RC"]],
    illustrations=[
        dict(id="A", scene="weekend_task", under="T", size=(700, 290), at="2+last", until="3a"),
        dict(id="B", scene="cook_film", under="S2", size=(580, 220), at="4b", until="4c", cues={"film": "4b+elokuvan"}),
        dict(id="C", scene="fun", under="S3", size=(530, 280), at="5b", until="R"),
    ],
)
