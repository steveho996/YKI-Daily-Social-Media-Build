# YKI-034 — Speaking task: introduce yourself (SPK). VO text = script.
EPISODE = dict(
    id="YKI-034", series="SPK", slug="introduce-yourself", tag="SPEAKING SIMULATOR #8",
    title="Speaking task: introduce yourself",
    script_date="2026-12-23", qa="r1",
    rows=[
        ("1", "en", "Introduce yourself in Finnish. More than just your name!"),
        ("2", "en", "Speaking practice, YKI style: tell about yourself.", {"snap": True}),
        ("3a", "en", "Step one: where you're from."),
        ("3b", "fi", "Olen Maria, ja olen kotoisin Espanjasta.", {"snap": True}),
        ("3c", "en", "I'm Maria, and I'm from Spain."),
        ("4a", "en", "Step two: how long you've lived here."),
        ("4b", "fi", "Olen asunut Suomessa kolme vuotta.", {"snap": True}),
        ("4c", "en", "I've lived in Finland for three years."),
        ("5a", "en", "Step three: why you study Finnish."),
        ("5b", "fi", "Opiskelen suomea, koska haluan työskennellä täällä.", {"snap": True}),
        ("5c", "en", "I study Finnish because I want to work here."),
        ("R", "en", "Your turn: where are you from? Answer in Finnish in the comments!"),
        ("C", "en", "Follow for daily YKI prep."),
    ],
    hook=dict(row="1", lines=["Introduce yourself", "in Finnish", "in 3 steps"]),
    cards=[
        dict(id="T", until="3a", visual="task card", lines=[
            dict(s="h", t="The task:", at="2"),
            dict(s="h", t="tell about yourself", at="2"),
        ]),
        dict(id="S1", until="4a", visual="step counter 1; 'kotoisin' underlined", lines=[
            dict(s="h", t="1️⃣ FROM WHERE?", at="3a"),
            dict(s="fi", t="Olen Maria, ja olen", at="3b", sfx="pop"),
            dict(s="fi", t="{u:kotoisin} Espanjasta.", at="3b"),
            dict(s="en", t="I'm Maria, and", at="3c"),
            dict(s="en", t="I'm from Spain.", at="3c"),
        ]),
        dict(id="S2", until="5a", visual="step counter 2; 'Olen asunut' underlined", lines=[
            dict(s="h", t="2️⃣ HOW LONG?", at="4a"),
            dict(s="fi", t="{u:Olen asunut} Suomessa", at="4b", sfx="pop"),
            dict(s="fi", t="kolme vuotta.", at="4b"),
            dict(s="en", t="I've lived in Finland", at="4c"),
            dict(s="en", t="for three years.", at="4c"),
        ]),
        dict(id="S3", until="R", visual="step counter 3; 'koska' underlined", lines=[
            dict(s="h", t="3️⃣ WHY FINNISH?", at="5a"),
            dict(s="fi", t="Opiskelen suomea, {u:koska}", at="5b", sfx="ding"),
            dict(s="fi", t="haluan työskennellä täällä.", at="5b"),
            dict(s="en", t="I study Finnish because", at="5c"),
            dict(s="en", t="I want to work here.", at="5c"),
        ]),
        dict(id="RC", until="C", pulse=True, visual="recap card", lines=[
            dict(s="q", t="From · How long · Why ✅", at="R"),
            dict(s="cp", t="Your turn: comment below 👇", at="R"),
            dict(s="keys", items=["1", "2", "3"], at="R"),
        ]),
    ],
    groups=[["T"], ["S1"], ["S2"], ["S3"], ["RC"]],
    illustrations=[
        dict(id="A", scene="introduce", under="T", size=(680, 280), at="2+tell", until="3a"),
        dict(id="B", scene="in_finland", under="S2", size=(520, 230), at="4b", until="4c"),
    ],
)
