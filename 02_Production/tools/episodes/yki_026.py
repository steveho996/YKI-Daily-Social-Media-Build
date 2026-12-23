# YKI-026 — After the YKI test: results and certificate (INF). VO text = script. Source: oph.fi (see script).
EPISODE = dict(
    id="YKI-026", series="INF", slug="after-the-test", tag="YKI EXPLAINED #3",
    title="After the YKI test: results and certificate",
    script_date="2026-12-23", qa="r1",
    rows=[
        ("1", "en", "You took the YKI test. What happens now?"),
        ("2a", "en", "First: you wait. The assessment takes about two months."),
        ("2b", "en", "So plan ahead if you have a deadline. Then you get a certificate. In Finnish:"),
        ("2c", "fi", "todistus. … todistus."),
        ("3a", "en", "Second: you get a separate grade for each of the four parts."),
        ("3b", "en", "On the intermediate test, three or four is a pass."),
        ("4a", "en", "Below three in one part? That doesn't mean the whole test is rejected."),
        ("5a", "en", "Third: your certificate never expires."),
        ("5b", "en", "But an employer can still ask you to show your Finnish again."),
        ("R", "en", "Are you waiting for your results? Tell us in the comments!"),
        ("C", "en", "Follow for daily YKI prep."),
    ],
    hook=dict(row="1", lines=["YKI test done?", "What happens", "now"]),
    cards=[
        dict(id="S1", until="3a", visual="step counter 1", lines=[
            dict(s="h", t="1️⃣ THE WAIT", at="2a"),
            dict(s="en", t="Results: about 2 months", at="2a+about"),
            dict(s="mix", t="{y:todistus} = certificate", at="2c", sfx="pop"),
        ]),
        dict(id="S2", until="5a", visual="step counter 2", lines=[
            dict(s="h", t="2️⃣ YOUR GRADES", at="3a"),
            dict(s="en", t="1 grade for each of 4 parts", at="3a+separate"),
            dict(s="en", t="Intermediate: 3 or 4 = pass", at="3b", sfx="ding"),
            dict(s="en", t="Below 3 in one part?", at="4a"),
            dict(s="en", t="The other parts still count", at="4a+That"),
        ]),
        dict(id="S3", until="R", visual="step counter 3", lines=[
            dict(s="h", t="3️⃣ THE CERTIFICATE", at="5a"),
            dict(s="en", t="It never expires", at="5a+never", sfx="ding"),
            dict(s="en", t="Employers may test you again", at="5b"),
        ]),
        dict(id="RC", until="C", pulse=True, visual="question card + source", lines=[
            dict(s="q", t="Waiting for results? 🤔", at="R"),
            dict(s="cp", t="Comment below 👇", at="R"),
            dict(s="en", t="Source: oph.fi (Dec 2026)", at="R"),
        ]),
    ],
    groups=[["S1"], ["S2"], ["S3"], ["RC"]],
    illustrations=[
        dict(id="A", scene="two_months", under="S1", size=(760, 230), at="2a+about", until="2c"),
        dict(id="B", scene="certificate_ok", under="S3", size=(660, 250), at="5a+never", until="R"),
    ],
)
