# YKI-019 — Menen kaupassa vs Menen kauppaan (going to / being at) (MST). VO text = script.
EPISODE = dict(
    id="YKI-019", series="MST", slug="menen-kauppaan", tag="COMMON MISTAKES #4",
    title="Menen kaupassa vs Menen kauppaan (going to / being at)",
    script_date="2026-12-23", qa="r1",
    rows=[
        ("1", "en", "Going to the shop in Finland? Fix this mistake."),
        ("2a", "fi", "Menen kaupassa."),
        ("2b", "en", "Not quite. That ending means you're already inside."),
        ("3a", "en", "You're moving to the shop, so say:"),
        ("3b", "fi", "Menen kauppaan. … Menen kauppaan."),
        ("3c", "en", "I'm going to the shop."),
        ("4a", "en", "Already there? Now use the other ending:"),
        ("4b", "fi", "Olen kaupassa. … Olen kaupassa."),
        ("4c", "en", "I'm at the shop."),
        ("5a", "en", "Same with the library:"),
        ("5b", "fi", "Menen kirjastoon."),
        ("5c", "fi", "Olen kirjastossa."),
        ("R1", "en", "Quiz time! School in Finnish is"),
        ("R2", "fi", "koulu."),
        ("R3", "en", "So how do you say \"I'm going to school\"? Write it in the comments!"),
        ("C", "en", "Follow for daily YKI prep."),
    ],
    hook=dict(row="1", lines=["Going to the shop?", "Fix this Finnish", "mistake"]),
    cards=[
        dict(id="W", until="3a", visual="wrong sentence: red strike-through + ❌", lines=[
            dict(s="fi_wrong", t="Menen kaupassa.", at="2a", sfx="buzz"),
            dict(s="mix", t="{y:-ssa} = already inside", at="2b"),
        ]),
        dict(id="H", until="4a", anim="slide", visual="right sentence for movement", lines=[
            dict(s="h", t="Moving TO the shop", at="3a"),
            dict(s="fi_right", t="Menen kauppaan.", at="3b", sfx="ding"),
            dict(s="en", t="I'm going to the shop.", at="3c"),
        ]),
        dict(id="K", until="5a", visual="right sentence for location", lines=[
            dict(s="h", t="Already AT the shop", at="4a"),
            dict(s="fi_right", t="Olen kaupassa.", at="4b", sfx="ding"),
            dict(s="en", t="I'm at the shop.", at="4c"),
        ]),
        dict(id="N", until="R1", visual="second pair", lines=[
            dict(s="h", t="The library 👇", at="5a"),
            dict(s="fi", t="Menen kirjasto{u:on}.", at="5b", sfx="pop"),
            dict(s="en", t="I'm going to the library.", at="5b"),
            dict(s="fi", t="Olen kirjasto{u:ssa}.", at="5c", sfx="pop"),
            dict(s="en", t="I'm at the library.", at="5c"),
        ]),
        dict(id="Q", until="C", visual="quiz card", lines=[
            dict(s="h", t="Quiz 🤔 school =", at="R1"),
            dict(s="mix", t="{y:koulu} = school", at="R2", sfx="pop"),
        ]),
        dict(id="Q2", until="C", visual="blank sentence card", lines=[
            dict(s="q", t='Say "I\'m going to school"', at="R3"),
            dict(s="cp", t="Comment below 👇", at="R3"),
            dict(s="fi", t="Menen _____.", at="R3"),
        ]),
    ],
    groups=[["W"], ["H"], ["K"], ["N"], ["Q", "Q2"]],
    illustrations=[
        dict(id="A", scene="go_shop", under="H", size=(720, 250), at="3b", until="4a"),
        dict(id="B", scene="at_shop", under="K", size=(580, 240), at="4b", until="5a"),
    ],
)
