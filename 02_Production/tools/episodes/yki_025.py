# YKI-025 — Message template: ask a seller about a used bike (WRT). VO text = script.
EPISODE = dict(
    id="YKI-025", series="WRT", slug="used-bike", tag="WRITING TEMPLATES #5",
    title="Message template: ask a seller about a used bike",
    script_date="2026-12-23", qa="r1",
    rows=[
        ("1", "en", "Buying a used bike? Write to the seller in Finnish."),
        ("2", "en", "YKI-style writing practice: a message to a seller.", {"snap": True}),
        ("3a", "en", "Step one: ask if it's still for sale."),
        ("3b", "fi", "Hei!"),
        ("3c", "fi", "Onko polkupyörä vielä myynnissä?", {"snap": True}),
        ("3d", "en", "Is the bike still for sale?"),
        ("4a", "en", "Step two: ask about its condition."),
        ("4b", "fi", "Onko se hyvässä kunnossa?", {"snap": True}),
        ("4c", "en", "Is it in good condition?"),
        ("5a", "en", "Step three: ask to see it."),
        ("5b", "fi", "Voinko tulla katsomaan sitä huomenna?", {"snap": True}),
        ("5c", "en", "Can I come and see it tomorrow?"),
        ("5d", "fi", "Terveisin Mika"),
        ("R", "en", "Here's the whole message. What would you buy? Comment your version!", {"extra_gap": 1.5}),
        ("C", "en", "Follow for daily YKI prep."),
    ],
    hook=dict(row="1", lines=["Buying a used", "bike? Write this", "in Finnish"]),
    cards=[
        dict(id="T", until="3a", visual="task card", lines=[
            dict(s="h", t="The task: a message", at="2"),
            dict(s="h", t="to a seller", at="2"),
        ]),
        dict(id="S1", until="4a", visual="step counter 1; 'Onko' underlined", lines=[
            dict(s="h", t="1️⃣ STILL FOR SALE?", at="3a"),
            dict(s="fi", t="Hei!", at="3b", sfx="pop"),
            dict(s="en", t="Hi!", at="3b"),
            dict(s="fi", t="{u:Onko} polkupyörä", at="3c", sfx="pop"),
            dict(s="fi", t="vielä myynnissä?", at="3c"),
            dict(s="en", t="Is the bike still for sale?", at="3d"),
        ]),
        dict(id="S2", until="5a", visual="step counter 2; 'Onko' underlined", lines=[
            dict(s="h", t="2️⃣ CONDITION", at="4a"),
            dict(s="fi", t="{u:Onko} se hyvässä kunnossa?", at="4b", sfx="pop"),
            dict(s="en", t="Is it in good condition?", at="4c"),
        ]),
        dict(id="S3", until="R", visual="step counter 3; 'Voinko' underlined", lines=[
            dict(s="h", t="3️⃣ CAN I SEE IT?", at="5a"),
            dict(s="fi", t="{u:Voinko} tulla katsomaan", at="5b", sfx="pop"),
            dict(s="fi", t="sitä huomenna?", at="5b"),
            dict(s="en", t="Can I come and see it", at="5c"),
            dict(s="en", t="tomorrow?", at="5c"),
            dict(s="fi", t="Terveisin Mika", at="5d", sfx="pop"),
            dict(s="en", t="Regards, Mika", at="5d"),
        ]),
        dict(id="RC", until="C", visual="full message, Finnish only; held still, no pulse", lines=[
            dict(s="fi_block", t="Hei!\n{u:Onko} polkupyörä vielä\nmyynnissä? {u:Onko} se\nhyvässä kunnossa?\n"
                                 "{u:Voinko} tulla katsomaan\nsitä huomenna?\nTerveisin Mika", at="R", sfx="ding"),
            dict(s="cp", t="Your turn: comment below 👇", at="R"),
        ]),
    ],
    groups=[["T"], ["S1"], ["S2"], ["S3"], ["RC"]],
    illustrations=[
        dict(id="A", scene="bike_ad", under="T", size=(580, 250), at="2+message", until="3a"),
    ],
)
