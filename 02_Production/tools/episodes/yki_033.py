# YKI-033 — Rakastan sinä vs Rakastan sinua (love + partitive) (MST). VO text = script.
EPISODE = dict(
    id="YKI-033", series="MST", slug="rakastan-sinua", tag="COMMON MISTAKES #7",
    title="Rakastan sinä vs Rakastan sinua (I love you)",
    script_date="2026-12-23", qa="r1",
    rows=[
        ("1", "en", "Saying \"I love you\" in Finnish? Get the ending right."),
        ("2a", "fi", "Rakastan sinä."),
        ("2b", "en", "Not quite. After \"I love\", the person or thing changes its form."),
        ("3a", "en", "So \"you\" becomes:"),
        ("3b", "fi", "Rakastan sinua. … Rakastan sinua."),
        ("3c", "en", "I love you."),
        ("4a", "en", "Same with music and winter:"),
        ("4b", "fi", "Rakastan musiikkia."),
        ("4c", "fi", "Rakastan talvea."),
        ("5a", "en", "It's the same form as in \"I drink coffee\":"),
        ("5b", "fi", "Juon kahvia."),
        ("R1", "en", "Quiz time! Finland in Finnish is"),
        ("R2", "fi", "Suomi."),
        ("R3", "en", "So how do you say \"I love Finland\"? Write it in the comments!"),
        ("C", "en", "Follow for daily YKI prep."),
    ],
    hook=dict(row="1", lines=['"I love you"', "in Finnish?", "Fix the ending"]),
    cards=[
        dict(id="W", until="3a", visual="wrong sentence: red strike-through + ❌", lines=[
            dict(s="fi_wrong", t="Rakastan sinä.", at="2a", sfx="buzz"),
            dict(s="en", t="I love you: wrong form", at="2b"),
        ]),
        dict(id="H", until="4a", anim="slide", visual="right sentence", lines=[
            dict(s="mix", t="{y:sinä} → {y:sinua}", at="3a+becomes"),
            dict(s="fi_right", t="Rakastan sinua.", at="3b", sfx="ding"),
            dict(s="en", t="I love you.", at="3c"),
        ]),
        dict(id="K", until="5a", visual="two more examples", lines=[
            dict(s="h", t="Same with things 👇", at="4a"),
            dict(s="fi", t="Rakastan musiikki{u:a}.", at="4b", sfx="pop"),
            dict(s="en", t="I love music.", at="4b"),
            dict(s="fi", t="Rakastan talve{u:a}.", at="4c", sfx="pop"),
            dict(s="en", t="I love winter. (talvi)", at="4c"),
        ]),
        dict(id="N", until="R1", visual="link to YKI-008", lines=[
            dict(s="h", t="The same form as in", at="5a"),
            dict(s="fi", t="Juon kahvi{u:a}.", at="5b", sfx="pop"),
            dict(s="en", t="I drink coffee.", at="5b"),
        ]),
        dict(id="Q", until="C", visual="quiz card", lines=[
            dict(s="h", t="Quiz 🤔 Finland =", at="R1"),
            dict(s="mix", t="{y:Suomi} = Finland", at="R2", sfx="pop"),
        ]),
        dict(id="Q2", until="C", visual="blank sentence card", lines=[
            dict(s="q", t='Say "I love Finland"', at="R3"),
            dict(s="cp", t="Comment below 👇", at="R3"),
            dict(s="fi", t="Rakastan _____.", at="R3"),
        ]),
    ],
    groups=[["W"], ["H"], ["K"], ["N"], ["Q", "Q2"]],
    illustrations=[
        dict(id="A", scene="love_you", under="H", size=(660, 270), at="3b", until="4a"),
        dict(id="B", scene="music_snow", under="K", size=(580, 220), at="4b", until="5a", cues={"winter": "4c+talvea"}),
        dict(id="C", scene="coffee_some", under="N", size=(460, 280), at="5b", until="R1"),
    ],
)
