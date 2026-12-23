# YKI-023 — kaksi auto vs kaksi autoa (numbers + partitive) (MST). VO text = script.
EPISODE = dict(
    id="YKI-023", series="MST", slug="kaksi-autoa", tag="COMMON MISTAKES #5",
    title="Kaksi auto vs kaksi autoa (numbers + partitive)",
    script_date="2026-12-23", qa="r1",
    rows=[
        ("1", "en", "Counting things in Finnish? Don't forget this ending."),
        ("2a", "fi", "kaksi auto."),
        ("2b", "en", "Not quite. After two, three, four and so on, the word needs an ending."),
        ("3a", "en", "Two cars. Add A:", {"keep": ["Add A:"]}),
        ("3b", "fi", "kaksi autoa. … kaksi autoa."),
        ("4a", "en", "Same with books and euros:"),
        ("4b", "fi", "kolme kirjaa."),
        ("4c", "fi", "viisi euroa."),
        ("5a", "en", "But with one, there's no ending:"),
        ("5b", "fi", "yksi auto."),
        ("5c", "en", "One car."),
        ("R1", "en", "Quiz time! House in Finnish is"),
        ("R2", "fi", "talo."),
        ("R3", "en", "So how do you say \"four houses\"? Write it in the comments!"),
        ("C", "en", "Follow for daily YKI prep."),
    ],
    hook=dict(row="1", lines=["Counting in", "Finnish? Watch", "the ending"]),
    cards=[
        dict(id="W", until="3a", visual="wrong form: red strike-through + ❌", lines=[
            dict(s="fi_wrong", t="kaksi auto", at="2a", sfx="buzz"),
            dict(s="en", t="two cars: ending missing", at="2b"),
        ]),
        dict(id="H", until="4a", anim="slide", visual="right form", lines=[
            dict(s="mix", t="2, 3, 4… + word + {y:-a / -ä}", at="3a"),
            dict(s="fi_right", t="kaksi autoa", at="3b", sfx="ding"),
            dict(s="en", t="two cars", at="3b"),
        ]),
        dict(id="K", until="5a", visual="two more examples", lines=[
            dict(s="h", t="Same ending 👇", at="4a"),
            dict(s="fi", t="kolme kirja{u:a}", at="4b", sfx="pop"),
            dict(s="en", t="three books (kirja)", at="4b"),
            dict(s="fi", t="viisi euro{u:a}", at="4c", sfx="pop"),
            dict(s="en", t="five euros (euro)", at="4c"),
        ]),
        dict(id="N", until="R1", visual="exception: one", lines=[
            dict(s="h", t="But with 1: no ending", at="5a"),
            dict(s="fi", t="yksi auto", at="5b", sfx="pop"),
            dict(s="en", t="one car", at="5b"),
        ]),
        dict(id="Q", until="C", visual="quiz card", lines=[
            dict(s="h", t="Quiz 🤔 house =", at="R1"),
            dict(s="mix", t="{y:talo} = house", at="R2", sfx="pop"),
        ]),
        dict(id="Q2", until="C", visual="blank card", lines=[
            dict(s="q", t='Say "four houses"', at="R3"),
            dict(s="cp", t="Comment below 👇", at="R3"),
            dict(s="fi", t="neljä _____", at="R3"),
        ]),
    ],
    groups=[["W"], ["H"], ["K"], ["N"], ["Q", "Q2"]],
    illustrations=[
        dict(id="A", scene="two_cars", under="H", size=(520, 220), at="3b", until="4a"),
        dict(id="B", scene="books_euros", under="K", size=(720, 220), at="4b", until="5a", cues={"euro": "4c+euroa"}),
        dict(id="C", scene="one_car", under="N", size=(300, 220), at="5b", until="R1"),
    ],
)
