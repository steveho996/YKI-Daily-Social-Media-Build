# YKI-031 — Listening challenge: a weather forecast (LST). VO text = script.
EPISODE = dict(
    id="YKI-031", series="LST", slug="weather-forecast", tag="LISTENING CHALLENGE #4",
    title="Listening challenge: a weather forecast",
    script_date="2026-12-23", qa="r1",
    rows=[
        ("1", "en", "Can you understand a Finnish weather forecast?"),
        ("2", "en", "YKI-style listening practice. What's the weather tomorrow?"),
        ("3", "fi", "Huomenna sataa lunta. Lämpötila on noin viisi astetta pakkasta.", {"snap": True, "no_burn": True, "extra_gap": 0.8}),
        ("4a", "en", "Three key phrases. It's snowing:"),
        ("4b", "fi", "sataa lunta. … sataa lunta."),
        ("4c", "en", "Five degrees:"),
        ("4d", "fi", "viisi astetta. … viisi astetta."),
        ("4e", "en", "And below zero:"),
        ("4f", "fi", "pakkasta. … pakkasta."),
        ("5a", "en", "Now listen again."),
        ("5b", "fi", "Huomenna sataa lunta. Lämpötila on noin viisi astetta pakkasta.", {"snap": True, "keep": ["Huomenna sataa lunta.", "Lämpötila on noin"]}),
        ("5c", "en", "It's B: snow tomorrow, and about minus five degrees."),
        ("R", "en", "Did you get it the first time? Tell me in the comments!"),
        ("C", "en", "Follow for daily YKI prep."),
    ],
    hook=dict(row="1", lines=["Understand a", "Finnish weather", "forecast?"]),
    cards=[
        dict(id="Q", until="4a", visual="question card with three options; stays up during the first listen; no Finnish text and no subtitle", lines=[
            dict(s="h", t="The weather tomorrow?", at="2"),
            dict(s="q", t="A  Rain, +5 °C", at="2+What's"),
            dict(s="q", t="B  Snow, −5 °C", at="2+What's"),
            dict(s="q", t="C  Snow, −15 °C", at="2+What's"),
        ]),
        dict(id="K1", until="4c", visual="key phrase 1", lines=[
            dict(s="h", t="1️⃣ KEY WORDS", at="4a"),
            dict(s="fi", t="sataa lunta", at="4b", sfx="pop"),
            dict(s="en", t="it's snowing / it will snow", at="4b"),
        ]),
        dict(id="K2", until="4e", visual="key phrase 2", lines=[
            dict(s="h", t="2️⃣ KEY WORDS", at="4c"),
            dict(s="fi", t="viisi astetta", at="4d", sfx="pop"),
            dict(s="en", t="five degrees", at="4d"),
        ]),
        dict(id="K3", until="5a", visual="key word 3", lines=[
            dict(s="h", t="3️⃣ KEY WORD", at="4e"),
            dict(s="fi", t="pakkasta", at="4f", sfx="pop"),
            dict(s="en", t="below zero (minus)", at="4f"),
        ]),
        dict(id="L2", until="R", pad_y=20, gap=9, visual="second listen with text; EN and answer added at 5c", lines=[
            dict(s="h", t="Listen again 🎧", at="5a"),
            dict(s="fi", t="Huomenna sataa lunta.", at="5b", sfx="pop"),
            dict(s="fi", t="Lämpötila on noin", at="5b+Lämpötila"),
            dict(s="fi", t="viisi astetta pakkasta.", at="5b+Lämpötila"),
            dict(s="en", t="It will snow tomorrow.", at="5c"),
            dict(s="en", t="It will be about −5 °C.", at="5c"),
            dict(s="q", t="✅ Answer: B", at="5c", sfx="ding"),
        ]),
        dict(id="RC", until="C", pulse=True, visual="recap card", lines=[
            dict(s="q", t="Did you get it first time? 🤔", at="R"),
            dict(s="cp", t="Comment below 👇", at="R"),
        ]),
    ],
    groups=[["Q"], ["K1"], ["K2"], ["K3"], ["L2"], ["RC"]],
    illustrations=[
        dict(id="A", scene="radio_listen", under="Q", size=(780, 280), at="3", until="4a"),
        dict(id="B", scene="snow", under="K1", size=(300, 220), at="4b", until="4c"),
    ],
)
