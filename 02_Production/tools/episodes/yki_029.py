# YKI-029 — Minä ei puhu vs En puhu (negative verb) (MST). VO text = script.
EPISODE = dict(
    id="YKI-029", series="MST", slug="en-puhu", tag="COMMON MISTAKES #6",
    title="Minä ei puhu vs En puhu (the negative verb)",
    script_date="2026-12-23", qa="r1",
    rows=[
        ("1", "en", "Saying \"I don't\" in Finnish? Many learners get this wrong."),
        ("2a", "fi", "Minä ei puhu suomea."),
        ("2b", "en", "Not quite. In Finnish, the word \"not\" changes with the person."),
        ("3a", "en", "For \"I\", it starts with E, N:", {"keep": ["E, N:"]}),
        ("3b", "fi", "En puhu suomea. … En puhu suomea."),
        ("3c", "en", "I don't speak Finnish."),
        ("4a", "en", "Now \"you\", and \"he\" or \"she\":"),
        ("4b", "fi", "Et puhu suomea."),
        ("4c", "fi", "Hän ei puhu suomea."),
        ("5a", "en", "The main verb stays the same every time."),
        ("R1", "en", "Quiz time! \"I understand\" in Finnish is"),
        ("R2", "fi", "ymmärrän."),
        ("R3", "en", "So how do you say \"I don't understand\"? Write it in the comments!"),
        ("C", "en", "Follow for daily YKI prep."),
    ],
    hook=dict(row="1", lines=['"I don\'t…"', "in Finnish?", "Fix this mistake"]),
    cards=[
        dict(id="W", until="3a", visual="wrong sentence: red strike-through + ❌", lines=[
            dict(s="fi_wrong", t="Minä ei puhu suomea.", at="2a", sfx="buzz"),
            dict(s="en", t="wrong person", at="2b"),
        ]),
        dict(id="H", until="4a", anim="slide", visual="right sentence", lines=[
            dict(s="mix", t="I don't = {y:en}", at="3a"),
            dict(s="fi_right", t="En puhu suomea.", at="3b", sfx="ding"),
            dict(s="en", t="I don't speak Finnish.", at="3c"),
        ]),
        dict(id="K", until="R1", visual="other persons; rule added at 5a", lines=[
            dict(s="h", t="You, he, she 👇", at="4a"),
            dict(s="fi", t="{u:Et} puhu suomea.", at="4b", sfx="pop"),
            dict(s="en", t="You don't speak Finnish.", at="4b"),
            dict(s="fi", t="Hän {u:ei} puhu suomea.", at="4c", sfx="pop"),
            dict(s="en", t="He/she doesn't speak Finnish.", at="4c"),
            dict(s="mix", t="{y:en / et / ei} + {y:puhu}", at="5a"),
        ]),
        dict(id="Q", until="C", visual="quiz card", lines=[
            dict(s="h", t="Quiz 🤔 I understand =", at="R1"),
            dict(s="fi", t="ymmärrän", at="R2", sfx="pop"),
        ]),
        dict(id="Q2", until="C", visual="blank card", lines=[
            dict(s="q", t='Say "I don\'t understand"', at="R3"),
            dict(s="cp", t="Comment below 👇", at="R3"),
            dict(s="fi", t="_____ _____.", at="R3"),
        ]),
    ],
    groups=[["W"], ["H"], ["K"], ["Q", "Q2"]],
    illustrations=[
        dict(id="A", scene="dont_speak", under="H", size=(320, 280), at="3b", until="4a"),
    ],
)
