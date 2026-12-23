# YKI-028 — Speaking: what to say when you don't understand (SPK). VO text = script.
EPISODE = dict(
    id="YKI-028", series="SPK", slug="when-you-dont-understand", tag="SPEAKING SIMULATOR #7",
    title="Speaking: what to say when you don't understand",
    script_date="2026-12-23", qa="r1",
    rows=[
        ("1", "en", "Didn't understand the Finnish? Don't switch to English yet."),
        ("2", "en", "Speaking practice: three polite questions.", {"snap": True}),
        ("3a", "en", "One: ask them to repeat."),
        ("3b", "fi", "Anteeksi, voisitteko toistaa? … Anteeksi, voisitteko toistaa?", {"snap": True}),
        ("3c", "en", "Sorry, could you repeat that?"),
        ("4a", "en", "Two: ask them to slow down."),
        ("4b", "fi", "Voisitteko puhua hitaammin? … Voisitteko puhua hitaammin?", {"snap": True}),
        ("4c", "en", "Could you speak more slowly?"),
        ("5a", "en", "Three: ask about one word."),
        ("5b", "fi", "Mitä tämä sana tarkoittaa? … Mitä tämä sana tarkoittaa?", {"snap": True}),
        ("5c", "en", "What does this word mean?"),
        ("R", "en", "Which one will you use today? Write it in Finnish in the comments!"),
        ("C", "en", "Follow for daily YKI prep."),
    ],
    hook=dict(row="1", lines=["Didn't get it?", "Stay in", "Finnish"]),
    cards=[
        dict(id="T", until="3a", visual="task card", lines=[
            dict(s="h", t="3 polite questions", at="2"),
            dict(s="h", t="when you're lost", at="2"),
        ]),
        dict(id="S1", until="4a", visual="step counter 1; 'voisitteko' underlined", lines=[
            dict(s="h", t="1️⃣ REPEAT", at="3a"),
            dict(s="fi", t="Anteeksi, {u:voisitteko}", at="3b", sfx="pop"),
            dict(s="fi", t="toistaa?", at="3b"),
            dict(s="en", t="Sorry, could you", at="3c"),
            dict(s="en", t="repeat that?", at="3c"),
        ]),
        dict(id="S2", until="5a", visual="step counter 2; 'Voisitteko' underlined", lines=[
            dict(s="h", t="2️⃣ SLOW DOWN", at="4a"),
            dict(s="fi", t="{u:Voisitteko} puhua", at="4b", sfx="pop"),
            dict(s="fi", t="hitaammin?", at="4b"),
            dict(s="en", t="Could you speak", at="4c"),
            dict(s="en", t="more slowly?", at="4c"),
        ]),
        dict(id="S3", until="R", visual="step counter 3", lines=[
            dict(s="h", t="3️⃣ ONE WORD", at="5a"),
            dict(s="fi", t="Mitä tämä sana", at="5b", sfx="ding"),
            dict(s="fi", t="tarkoittaa?", at="5b"),
            dict(s="en", t="What does this word mean?", at="5c"),
        ]),
        dict(id="RC", until="C", pulse=True, visual="recap card", lines=[
            dict(s="q", t="Repeat · Slower · Meaning ✅", at="R"),
            dict(s="cp", t="Your turn: comment below 👇", at="R"),
            dict(s="keys", items=["1", "2", "3"], at="R"),
        ]),
    ],
    groups=[["T"], ["S1"], ["S2"], ["S3"], ["RC"]],
    illustrations=[
        dict(id="A", scene="not_understood", under="T", size=(680, 280), at="2+polite", until="3a"),
        dict(id="B", scene="not_understood", under="S2", size=(680, 280), at="4b", until="4c"),
        dict(id="C", scene="understood", under="S3", size=(520, 270), at="5b", until="5c"),
    ],
)
