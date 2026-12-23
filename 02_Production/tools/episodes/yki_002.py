# YKI-002 — Minä olen kylmä vs Minulla on kylmä (MST). VO text = script, unchanged.
EPISODE = dict(
    id="YKI-002", series="MST", slug="minulla-on-kylma", tag="COMMON MISTAKES #1",
    title="Minä olen kylmä vs Minulla on kylmä (I am cold)",
    script_date="2026-12-16, revision round 1", qa="r2 (PASS 98)",
    rows=[
        ("1", "en", 'Saying "I\'m cold" in Finnish? Don\'t say this!'),
        ("2a", "fi", "Minä olen kylmä."),
        ("2b", "en", 'This sounds like "I am a cold person." Cold heart, cold personality.'),
        ("3a", "en", 'For body sensations like cold, Finns say "at me is cold":'),
        ("3b", "fi", "Minulla on kylmä. … Minulla on kylmä."),
        ("3c", "en", 'The ending double L, A means "at" or "on" you. You have the feeling. You are not the feeling.', {"keep": ["double L, A"]}),
        ("4a", "en", "Same pattern for hot and hungry:"),
        ("4b", "fi", "Minulla on kuuma."),
        ("4c", "fi", "Minulla on nälkä."),
        ("4d", "en", 'But "happy" or "tired" still use "I am".'),
        ("R1", "en", "Quiz time! Thirst in Finnish is"),
        ("R2", "fi", "jano."),
        ("R3", "en", 'So how do you say "I\'m thirsty"? Write it in the comments!'),
        ("C", "en", "Follow for daily YKI prep."),
    ],
    hook=dict(row="1", lines=['Saying "I\'m cold"? 🥶', "Don't say this!"]),
    cards=[
        dict(id="W", until="3a", visual="wrong sentence: red strike-through + ❌; 🧊 line pops in at 2b", lines=[
            dict(s="fi_wrong", t="Minä olen kylmä.", at="2a", sfx="buzz"),
            dict(s="en", t='= "I am a cold person" 🧊', at="2b"),
            dict(s="en", t="(cold heart / cold to touch)", at="2b"),
        ]),
        dict(id="H", until="4a", anim="slide", visual="arrow-style slide-in transition from the right; green ✅", lines=[
            dict(s="q", t='Body feelings: "at me is cold"', at="3a"),
            dict(s="fi_right", t="Minulla on kylmä.", at="3b", sfx="ding"),
            dict(s="en", t="I'm cold (I feel cold)", at="3b"),
        ]),
        dict(id="G", until="4a", visual="'lla' glows (yellow box with white glow ring)", lines=[
            dict(s="mix", t="{y:minä} → {y:minu[lla]} = at me", at="3c"),
            dict(s="h", t="You HAVE the feeling", at="3c+You"),
        ]),
        dict(id="K1", until="R1", pad_y=22, anim="slide", visual="'Same pattern' header, then first card slides in", lines=[
            dict(s="h", t="Same pattern 👇", at="4a"),
            dict(s="fi", t="Minulla on kuuma.", at="4b", sfx="pop"),
            dict(s="en", t="I'm hot", at="4b"),
        ]),
        dict(id="K2", until="R1", pad_y=22, anim="slide", visual="card slides in", lines=[
            dict(s="fi", t="Minulla on nälkä.", at="4c", sfx="pop"),
            dict(s="en", t="I'm hungry", at="4c"),
        ]),
        dict(id="N", until="R1", pad_y=22, visual="small note card under the two cards; no SFX (QA R2-01 second line)", lines=[
            dict(s="en", t='But: happy / tired → "I am"', at="4d"),
            dict(s="fi", t="Minä olen iloinen / väsynyt", at="4d", size=52),
        ]),
        dict(id="Q", until="C", visual="quiz card; blank fills with the word at R2", lines=[
            dict(s="h", t="Quiz 🤔 thirst =", at="R1"),
            dict(s="mix", t="{y:jano} = thirst", at="R2", sfx="pop"),
        ]),
        dict(id="Q2", until="C", visual="blank sentence card", lines=[
            dict(s="q", t='How do you say "I\'m thirsty"?', at="R3"),
            dict(s="cp", t="Comment below 👇", at="R3"),
            dict(s="fi", t="_____ on jano.", at="R3"),
        ]),
    ],
    groups=[["W"], ["H", "G"], ["K1", "K2", "N"], ["Q", "Q2"]],
    # OPT-IN illustration layer (v5, channel-owner request 2026-12-18; v6 = QA g2 r4 fixes). Scenes in tools/yki_illus.py.
    # box = reserved area (x0, y0, x1, y1) in the free space between cards and subtitles, inside the safe zone.
    illustrations=[
        dict(id="I1", scene="hook_shiver", box=(100, 1004, 880, 1400), at="1+cold", until="2a"),
        dict(id="I2", scene="frozen_person", box=(100, 368, 880, 622), at="2a", until="2b+heart", cues={"x": 0.12}),
        dict(id="I3", scene="heart_touch", box=(100, 368, 880, 622), at="2b+heart", until="3a", cues={"touch": 0.7}),
        dict(id="I4", scene="feel_cold", box=(100, 846, 880, 1250), at="3a", until="3c", cues={"at": "3a+at", "ok": "3b"}),
        dict(id="I5", scene="at_me", box=(100, 1104, 880, 1250), at="3c", until="4a",
             cues={"means": "3c+means", "have": "3c+have", "not": "3c+not"}),
        dict(id="I6", scene="hot", box=(100, 726, 880, 1250), at="4a+hot", until="4c"),
        dict(id="I7", scene="hungry", box=(100, 970, 880, 1318), at="4c", until="4d"),
        # I8 happy_tired REMOVED in v6 (QA g2 r4 R4-03): no free space next to its own card N (< 180 px);
        # the 4d beat keeps card N only, as approved in v2–v4. Scene ids are not renumbered.
        dict(id="I9", scene="thirst_glass", box=(100, 762, 880, 1318), at="R1+Thirst", until="R3", cues={"fill": "R2"}),
        dict(id="I10", scene="comment", box=(100, 1102, 880, 1250), at="R3", until="C", cues={"write": "R3+Write"}),
    ],
    qa_applied=[
        "R2-01 (on-screen only): row 4d note card is 2 lines — white `But: happy / tired → \"I am\"` + yellow `Minä olen iloinen / väsynyt`. Not read by Noora; VO unchanged (103 words).",
        "Consistency log (MST wrong-example pattern): 2a wrong sentence in red strike-through + ❌ + buzz; correct form 3b with ✅ + ding.",
        "Consistency log (FI + EN on same card): 2a card keeps `Minä olen kylmä.` on screen while the English meaning (2b) is added under it.",
        "r2 Gate-2 note: timings built from the real TTS durations (3a and 4d measured).",
        "Quiz answer `Minulla on jano.` does not appear anywhere in the video or SRT.",
    ],
    questions=['None open. v2 questions (hook length, recap length, 32 chars vs 860 px) were answered in QA g2 r1 and are now Brand Bible v1.1 rules (P1, P2, P3).'],
    render_notes=[
        'v6 (2026-12-19) = v5 + QA g2 r4 fixes R4-01–R4-06 (owner-approved "Make v6"). Changed: I3 (drawn ice block instead of 🧊), I4 (shiver calms to ±0.9 px after the ✓/ding; snow band kept 50 px inside the box so flakes stay ≥ 20 px from card H and the subtitle box — in v5 they came 13–17 px close in 40 frames), I5 (cold mascot 🥶 118 px instead of 🙂; flake 52 px; ice block 124 px + 😐 88 px; content rows y1114–1240 inside the 146 px strip), I7 (🤤 instead of 😩, no face shake, darker #64748B rumble lines at the plate, plate rattle capped at 1.8°), I8 removed (4d beat = card N only, as in v4). Nothing else changed (see the v6 verification note below).',
        '**v6 verification (Editor, 2026-12-19, own script, all 1320 frames at 30 fps, threshold 40):** pixel diff v5→v6 = **0 px outside the active I3/I4/I5/I7/I8 boxes** (frames changed: I3 61, I4 231, I5 194, I7 45); v4→v6 = 0 px outside the active illustration boxes, and **0 px inside the I8 box during 30.410–33.435 s (I8 box = v4 pixels)**. Drawn extents (held + transitions): I3 y404–588, I4 y869–1235, I5 y1114–1240, I7 y1043–1241. Clearance: no v4 content pixel (cards, subtitles, pill, watermark, hook) within 19 px of any illustration pixel in any frame (≥ 20 px everywhere). Audio: decoded PCM MD5 f4d06a83… and stream MD5 0f5c2098… identical for v4, v5, v6 (bit-identical). SRT: validator OK (21 blocks); byte-identical to subtitles/archive/YKI-002_v4.srt (MD5 1537be87…). Phone-size sheet of the changed scenes (held + mid-entrance + cue frames): exports/frames/YKI-002_MST_minulla-on-kylma_v6_changed-scenes_phone.png.',
        'Known limit (for QA): I5 sits in a strip with ≈ 170 px free height (card G bottom y1092 → subtitle top y1262); with the 20 px clearances the mascot shows ≈ 126 px (118 px face + scarf), below the 140 px target. This follows QA R4-01 (keep the strip, use its height); P12 rule 3 would instead skip the beat (< 180 px). QA to decide.',
        '[v5 history] v5 = illustration layer added (channel-owner request 2026-12-18: "Try just 1 video first. Add animations that illustrate the video content."). 10 scenes I1–I10, see "Illustration style". Calendar status was QA_VIDEO (not READY_TO_EDIT / REVISION_EDIT): this pilot was assigned directly by the coordinator on the owner\'s request; content-calendar.csv not touched (coordinator updates it).',
        '[v5 history] Unchanged vs v4 (verified): script wording, Finnish, VO, SRT (byte-identical to subtitles/archive/YKI-002_v4.srt), all timecodes and duration (44.000 s), cards (content, positions, animations), subtitles, hook, pill, watermark, end card, SFX (pop/ding/buzz only, no new SFX), music (none). **Decoded audio v4 vs v5: bit-identical** (same md5 of the PCM stream). **Full-frame pixel diff v4 vs v5 (10 fps, threshold 40): 0 changed pixels outside the 10 illustration boxes in all 440 sampled frames.**',
        'Engine change: opt-in `illustrations` list in the episode file (class Illus in yki_engine.py; scene library tools/yki_illus.py). Episodes without the key render exactly as before (no element drawn, same frame boxes and checks) — YKI-001 v6 / YKI-003 v4 are unaffected and were not re-rendered.',
        '[v5 history] Safe-zone check, per frame (engine, exact drawn boxes incl. card panels and illustrations, every frame at 30 fps, run during the v5 render): PASS — 1320 frames; held-state violations: none; transitions crossing (<= 0.25 s, allowed): pill 2.00–2.23s (7 fr); card H 9.97–10.10s (4 fr); card K1 24.47–24.63s (5 fr); card K2 28.60–28.73s (4 fr) — same as v4; max scale: card 1.020, end 1.020, hook 1.020, illus 1.000, pill 1.000, subtitle 1.000, watermark 1.000',
        '[v5 history] **Illustration overlap check, per frame (engine, drawn illustration alpha bbox vs every other drawn element, run during the v5 render):** PASS — 10 scenes, 1154 frames with an illustration; overlaps with a card / subtitle / hook / pill / watermark / end card: none; static check of the reserved boxes vs every element on screen at the same time: OK; max illustration layer scale 1.000 (sub-element pops max 1.02).',
        'Fonts: brand fonts (Montserrat ExtraBold + Inter Bold, from v4) unchanged. Burned subtitles all 60 px, widest box 838 px.',
        'Human listening check: still required before SCHEDULED (audio identical to v4, so one v4 check also covers v5 and v6).',
    ],
    revision_log=["| 2026-12-16 | 1 (first edit) | R2-01 | First edit/render; R2-01 applied on-screen in card N. Internal pre-QA iteration: v1 hook line-break split the quotation and `minulla` showed as two boxes. **v2 = version for QA.** |",
                  '| 2026-12-18 | 2 (Gate-2 r1 + Brand Bible v1.1) | R1-01, Q5 (58 px floor) | v3: pop overshoot capped at 1.02 (engine-wide); subtitle 58 px floor + fail-loud; pill slide 7 fr; per-frame + pixel safe-zone checks: PASS. Nothing else changed. **v3 = version for QA.** |',
                  '| 2026-12-18 | 3 (font swap, consistency-log pilot-font exception) | — (technical re-check) | v4: brand fonts Montserrat ExtraBold + Inter Bold replace the pilot fonts; font swap only (sizes, timings, audio unchanged; see Render notes for wraps). Per-frame + pixel safe-zone checks: PASS. **v4 = version for QA technical re-check.** |',
                  '| 2026-12-18 | 4 (owner request: illustrations, pilot) | — | v5: opt-in illustration layer — 10 animated scenes (I1–I10) in the free space between cards and subtitles, synced to VO word timings; engine `Illus` + tools/yki_illus.py; per-frame illustration overlap check added. Audio, SRT, cards, subtitles unchanged (audio bit-identical, 0 px changed outside illustration boxes). **v5 = version for owner/QA review.** |',
                  '| 2026-12-19 | 5 (Gate-2 r4 fixes, owner-approved v6) | R4-01, R4-02, R4-03, R4-04, R4-05, R4-06 | v6: I5 ✓ figure = cold mascot 🥶 (118 px) + 52 px flake, ✗ = 😐 88 px in 124 px ice block (R4-01); I7 🤤, no face shake, #64748B rumble lines (α ≥ 0.6) at the plate (R4-02); I8 removed, its box back to v4 pixels (R4-03); I4 shiver calms to ±0.9 px from the ding, snow band pulled in for ≥ 20 px clearance (R4-04 + pilot clearance rule); I3 drawn ice block replaces 🧊 (R4-05); "Illustration style" updated with the emoji-yellow and ≥ 20 px clearance rules, aligned with the P12 draft (R4-06). Audio, SRT, cards, subtitles, other scenes unchanged. **v6 = version for QA light re-check.** |'],
)
