# YKI-020 — Informal message template: invite a friend to your birthday (WRT). VO text = script.
EPISODE = dict(
    id="YKI-020", series="WRT", slug="birthday-invitation", tag="WRITING TEMPLATES #4",
    title="Informal message template: invite a friend to your birthday party",
    script_date="2026-12-23", qa="r1",
    rows=[
        ("1", "en", "Birthday soon? Invite your friend in Finnish."),
        ("2", "en", "YKI-style writing practice: an invitation to a friend.", {"snap": True}),
        ("3a", "en", "Step one: say hi and what's happening."),
        ("3b", "fi", "Moi Sanna!"),
        ("3c", "fi", "Minulla on synttärit lauantaina.", {"snap": True}),
        ("3d", "en", "My birthday party is on Saturday."),
        ("4a", "en", "Step two: invite, and give the time."),
        ("4b", "fi", "Tuletko juhliin kello kuusi? … Tuletko juhliin kello kuusi?", {"snap": True}),
        ("4c", "en", "Will you come to the party at six?"),
        ("5a", "en", "Step three: ask for an answer."),
        ("5b", "fi", "Vastaa perjantaihin mennessä!", {"snap": True}),
        ("5c", "en", "Reply by Friday!"),
        ("5d", "fi", "Terveisin Mika"),
        ("R", "en", "Here's the whole message. Change the day and time, and comment your version!", {"extra_gap": 1.5}),
        ("C", "en", "Follow for daily YKI prep."),
    ],
    hook=dict(row="1", lines=["Birthday soon?", "Invite a friend", "in Finnish"]),
    cards=[
        dict(id="T", until="3a", visual="task card", lines=[
            dict(s="h", t="The task: an invitation", at="2"),
            dict(s="h", t="to a friend", at="2"),
        ]),
        dict(id="S1", until="4a", visual="step counter 1", lines=[
            dict(s="h", t="1️⃣ HI + THE NEWS", at="3a"),
            dict(s="fi", t="Moi Sanna!", at="3b", sfx="pop"),
            dict(s="en", t="Hi Sanna!", at="3b"),
            dict(s="fi", t="Minulla on synttärit", at="3c", sfx="pop"),
            dict(s="fi", t="lauantaina.", at="3c"),
            dict(s="en", t="My birthday party", at="3d"),
            dict(s="en", t="is on Saturday.", at="3d"),
        ]),
        dict(id="S2", until="5a", visual="step counter 2; 'Tuletko' underlined", lines=[
            dict(s="h", t="2️⃣ INVITE + TIME", at="4a"),
            dict(s="fi", t="{u:Tuletko} juhliin", at="4b", sfx="pop"),
            dict(s="fi", t="kello kuusi?", at="4b"),
            dict(s="en", t="Will you come to", at="4c"),
            dict(s="en", t="the party at six?", at="4c"),
        ]),
        dict(id="S3", until="R", visual="step counter 3", lines=[
            dict(s="h", t="3️⃣ ASK FOR A REPLY", at="5a"),
            dict(s="fi", t="Vastaa perjantaihin", at="5b", sfx="pop"),
            dict(s="fi", t="mennessä!", at="5b"),
            dict(s="en", t="Reply by Friday!", at="5c"),
            dict(s="fi", t="Terveisin Mika", at="5d", sfx="pop"),
            dict(s="en", t="Best wishes, Mika", at="5d"),
        ]),
        dict(id="RC", until="C", visual="full message, Finnish only; held still, no pulse", lines=[
            dict(s="fi_block", t="Moi Sanna!\nMinulla on synttärit\nlauantaina. {u:Tuletko}\njuhliin kello kuusi?\n"
                                 "Vastaa perjantaihin\nmennessä!\nTerveisin Mika", at="R", sfx="ding"),
            dict(s="cp", t="Your turn: comment below 👇", at="R"),
        ]),
    ],
    groups=[["T"], ["S1"], ["S2"], ["S3"], ["RC"]],
    illustrations=[
        dict(id="A", scene="party_task", under="T", size=(560, 250), at="2+invitation", until="3a"),
        dict(id="B", scene="six_clock", under="S2", size=(300, 230), at="4b", until="4c"),
    ],
)
