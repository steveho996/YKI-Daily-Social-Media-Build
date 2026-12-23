# YKI-003 — Speaking task: Kerro kodistasi (SPK). VO text = script, unchanged.
EPISODE = dict(
    id="YKI-003", series="SPK", slug="kerro-kodistasi", tag="SPEAKING SIMULATOR #1",
    title="Speaking task: Kerro kodistasi (Tell about your home)",
    script_date="2026-12-16, revision round 1 (R1-02)", qa="r1 (PASS 88)",
    rows=[
        ("1", "en", "Describe your home in Finnish, in three sentences."),
        ("2a", "en", "Speaking practice, YKI style. The task:"),
        ("2b", "fi", "Kerro kodistasi."),
        ("3a", "en", "Step one: where you live."),
        ("3b", "fi", "Asun kaksiossa Tampereella."),
        ("3c", "en", "Swap in your own city. Step two: what's inside."),
        ("3d", "fi", "Kodissani on olohuone, makuuhuone, keittiö ja pieni parveke.", {"snap": True}),  # QA g2 R1-02: word starts snapped to measured onsets
        ("3e", "en", "Living room, bedroom, kitchen and a small balcony."),
        ("4a", "en", "Step three: your opinion, plus a reason with"),
        ("4b", "fi", "koska. … koska."),
        ("4c", "fi", "Pidän kodistani, koska se on valoisa ja rauhallinen."),
        ("4d", "en", "I like my home because it's bright and peaceful."),
        ("R", "en", "Where, what, why. Now you: describe your home in one Finnish sentence in the comments!"),
        ("C", "en", "Follow for daily YKI prep."),
    ],
    hook=dict(row="1", lines=["Describe your home 🏠", "in 3 Finnish sentences"]),
    cards=[
        dict(id="T", until="3a", visual="'exam prompt' card", lines=[
            dict(s="h", t="The task:", at="2a"),
            dict(s="fi", t="Kerro kodistasi.", at="2b", sfx="pop"),
            dict(s="en", t="Tell about your home.", at="2b"),
        ]),
        dict(id="S1", until="3d", visual="step counter 1; city tip + step 2 label added at 3c (QA R1-01)", lines=[
            dict(s="h", t="1️⃣ WHERE", at="3a"),
            dict(s="fi", t="Asun kaksiossa Tampereella.", at="3b", sfx="pop"),
            dict(s="en", t="I live in a 2-room flat", at="3b"),
            dict(s="en", t="in Tampere", at="3b"),
            dict(s="q", t="Use YOUR city ✏️", at="3c"),
            dict(s="mix", t="Most cities: {y:-ssa (Turussa)}", at="3c"),
            dict(s="h", t="2️⃣ WHAT'S INSIDE", at="3c+Step"),
        ]),
        dict(id="S2", until="4a", visual="step counter 2; room icons pop one by one with the words; EN added under FI at 3e (QA R1-03)", lines=[
            dict(s="h", t="2️⃣ WHAT'S INSIDE", at="3d"),
            dict(s="fi", t="Kodissani on olohuone,", at="3d"),
            dict(s="fi", t="makuuhuone, keittiö", at="3d"),
            dict(s="fi", t="ja pieni parveke.", at="3d"),
            dict(s="icons", items=["🛋", "🛏", "🍳", "🌿"], at="3d",
                 items_at=["3d+olohuone", "3d+makuuhuone", "3d+keittiö", "3d+parveke"], items_sfx="pop"),
            dict(s="en", t="Living room, bedroom,", at="3e"),
            dict(s="en", t="kitchen, small balcony", at="3e"),
        ]),
        dict(id="S3", until="R", visual="step counter 3; 'koska' underlined; EN added under FI at 4d (QA R1-03)", lines=[
            dict(s="h", t="3️⃣ OPINION + REASON", at="4a"),
            dict(s="mix", t="{y:koska} = because", at="4b", sfx="pop"),
            dict(s="fi", t="Pidän kodistani, {u:koska}", at="4c", sfx="ding"),
            dict(s="fi", t="se on valoisa ja rauhallinen.", at="4c"),
            dict(s="en", t="I like my home because", at="4d"),
            dict(s="en", t="it's bright and peaceful", at="4d"),
        ]),
        dict(id="RC", until="C", pulse=True, visual="3 step icons recap (keycaps 1–3) pulse", lines=[
            dict(s="q", t="Where · What · Why ✅", at="R"),
            dict(s="cp", t="Your turn: comment below 👇", at="R"),
            dict(s="keys", items=["1", "2", "3"], at="R"),
        ]),
    ],
    groups=[["T"], ["S1"], ["S2"], ["S3"], ["RC"]],
    # OPT-IN illustration layer (v5, owner request 2026-12-19 after approving the YKI-002 v6 style). Scenes in tools/yki_illus.py.
    # box = reserved area (x0, y0, x1, y1): directly under its own card at the card's largest state during the scene
    # (+20 px), >= 20 px above the burned subtitle box; the scene exits before its card grows into the box.
    # Beats without a scene: 3c "Step two" label (154 px free); 3d/3e rooms — card S2's room icons (🛋 🛏 🍳 🌿) already
    # pop word by word, so the rooms are illustrated inside the card (a floor-plan scene was tried in preview and dropped:
    # at phone size it read as an empty box and only repeated the icons); 4d English translation (113 px free).
    illus_clearance="**≥ 20 px on every frame** (entrances, exits, sound waves and pops included) from drawn illustration pixels to cards (at their state on that frame), the burned subtitle box, the pill, the watermark and the hook text — verified on the export with a distance transform against the previous approved version (Render notes)",
    illus_size="main character/object ≥ 140 px tall in a strip of ≥ 180 px free height; otherwise the beat is skipped. Recall exception (QA g2 r5 / Brand Bible P12 rule 3): a scene that only re-uses vocabulary already shown ≥ 140 px earlier in the same video may use a ≥ 150 px strip with the main object ≥ 110 px (not needed in this video)",
    illus_motion="sub-element pops 0.6→1.02→1.00 over 0.25 s on their VO cue (max 1.02); idle float/bob 0.8 Hz, 2–3 px; sound waves (arcs) 0.83 Hz (1.2 s period), travelling 90–200 px and fading in/out like the YKI-002 ripple rings; one-off moves (exam rows filling, reading sweep, writing hand, pin drop/hop, puzzle snap) ≤ 0.6 s each and placed on the English cue, so the scene is calm during the Finnish key reads; **no fast loops (≥ 6 Hz) at all**; typing bubble dots 1.0 Hz / 6 px (YKI-002 used 1.6 Hz / 9 px); slow sun spin 10°/s. No SFX from illustrations",
    illus_vocab=". **New series vocabulary (2026-12-19, defined once in tools/yki_illus.py):** **learner** = the channel's neutral person — same flat bust as the mascot (#0B3D91 coat) with a white shirt collar and **no scarf**; the face emoji carries the meaning (🙂 neutral, 😌 calm); the mascot 🥶 + orange scarf stays reserved for `Minulla on…` sensations. **House** (navy roof, light brand-tint walls, warm door, windows that light warm #FDBA74) = home / koti; **apartment block** (brand mid-blue #3B63B0, window grid; lit windows = one flat) = where you live; **map pin** (navy, white centre) = this city; **spoken bubble** (light brand tint #D8E0ED, no dots) = something said aloud, vs the **typing bubble** (navy + dots) = write a comment (YKI-002 I10); **sound waves** (mid-blue arcs) = speaking; **warm heart** (orange gradient, never red) = I like; **puzzle pieces** = opinion + reason joined by koska; **sun** = the YKI-002 sun drawing, here = bright (valoisa)",
    illustrations=[
        dict(id="I1", scene="home_hook", box=(100, 1063, 880, 1400), at="1+home", until="2a",
             cues={"b1": "1+three", "b2": "1+sentences", "b3": 1.95}),
        dict(id="I2", scene="task_speak", box=(100, 981, 880, 1312), at="2a", until="3a", cues={"kerro": "2b"}),
        dict(id="I3", scene="where_live", box=(100, 877, 880, 1200), at="3a+where", until="3c",
             cues={"flat": "3b+kaksiossa", "city": "3b+Tampereella"}),
        dict(id="I4", scene="your_city", box=(100, 1071, 880, 1312), at="3c", until="3c+Step", cues={"hop": "3c+own"}),
        dict(id="I5", scene="koska_link", box=(100, 746, 880, 1000), at="4a+opinion", until="4c", cues={"koska": "4b"}),
        dict(id="I6", scene="like_home", box=(100, 965, 880, 1242), at="4c", until="4d",
             cues={"like": 0.12, "bright": "4c+valoisa", "calm": "4c+rauhallinen"}),
        dict(id="I7", scene="comment_learner", box=(100, 990, 880, 1242), at="R+Now", until="R>", cues={"write": 0.25}),
    ],
    qa_applied=[
        "R1-01 (Major): row 3c on-screen is 3 lines on the step-1 card: `Use YOUR city ✏️` / `Most cities: -ssa (Turussa)` (Finnish part `-ssa (Turussa)` on yellow) / `2️⃣ WHAT'S INSIDE` (appears with the words \"Step two\"). No VO change.",
        "R1-03: the yellow Finnish cards stay on screen while their English translation plays — card S2 (3d) gets `Living room, bedroom, / kitchen, small balcony` added beneath at 3e; card S3 (4c) gets `I like my home because / it's bright and peaceful` added beneath at 4d.",
        "R1-04: recap line 2 is `Your turn: comment below 👇`.",
        "SPK note: practice item is original, YKI style — VO says \"Speaking practice, YKI style\"; not presented as a real exam task.",
    ],
    questions=['None for the Planner (script wording unchanged).', 'For QA (illustrations): (1) the hook text shows the 🏠 emoji (red roof, outlined) while the scenes use the drawn flat house (navy roof) — two looks for "home" (text emoji vs illustration; drawn chosen per R4-05 "drawn props where a flat version exists") — acceptable? (2) the YKI-002 sun drawing is reused for "valoisa" (bright), not "hot" — OK as one look per concept? (3) the rooms beat has no scene (card icons already do it) — agree? (4) Gaps 45–68 px for I1/I5/I6 (Render notes) — tighten or keep?'],
    render_notes=['v5 (2026-12-19) = v4 + opt-in illustration layer (channel-owner request after approving the YKI-002 v6 style: "Approved, continue"), 7 scenes I1–I7 (see "Illustration style"), built to Brand Bible v1.2 §4 "Animated illustrations" (P12). Calendar status was APPROVED (not READY_TO_EDIT / REVISION_EDIT): assigned directly by the coordinator on the owner\'s request, as for the YKI-002 pilot; content-calendar.csv not touched. **Unchanged vs v4:** script wording, Finnish, VO, SRT, all timecodes and duration (46.620 s), cards (content, positions, animations, room icons), burned subtitles, hook, pill, watermark, end card, SFX (pop/ding only, no new SFX), music (none).', 'Beats skipped: 3c "Step two" label (154 px free < 180); 3d/3e rooms — card S2 already pops 🛋 🛏 🍳 🌿 word by word, so the rooms are illustrated inside the card (integrated, not duplicated); a floor-plan scene in the 200 px strip was built and previewed but dropped: at phone size it read as an empty box and only repeated the icons; 4d English translation (card S3 grows, 113 px free).', 'Finnish meaning checks (script glossary): kaksio = two-room flat → two windows of ONE flat light up (I3); Tampereella = in Tampere → the pin lands on that block, and on "Swap in your own city" it hops to another place (I4); koska = because → the opinion piece (heart = Pidän, I like) and the reason piece (?) snap together exactly on the first "koska" (I5); valoisa = bright → sun + windows light up on "valoisa"; rauhallinen = peaceful/quiet → the calm learner 😌 on "rauhallinen"; heart on "Pidän" (I6). Nothing in the pictures adds information that is not in the card.', '**v5 verification (Editor, 2026-12-19, own scripts):** ffprobe 1080×1920, 30/1 fps, h264 + aac 48 kHz 2 ch, 46.620 s, 12.1 Mbps; ebur128 −14.1 LUFS / −1.6 dBTP. **Audio bit-identical to v4:** decoded PCM MD5 (`ffmpeg -i X -map 0:a -f md5 -`) 2dfae26be7f0fa17c26649e56b8d5a49 and stream-copy MD5 (`ffmpeg -i X -map 0:a -c copy -f md5 -`) 339d6d65b3c67d8fd4c010e9a1aaf2ba, same for v4 and v5. **SRT byte-identical** to subtitles/archive/YKI-003_v4.srt (archived before this render; MD5 c0c98b9973771b7037c05f276766a578), validator OK (21 blocks).', '**Pixel diff v4→v5, all 1398 decoded frames (30 fps, any channel > 40):** 0 px changed outside the active illustration boxes (± 1 frame) except 3 frames / 112 px at 38.633, 43.633 and 43.700 s — a 1-px anti-aliased edge column (x530, y864–911) of the pulsing recap card, in frames where no illustration is visible. **Source-level proof:** every frame composed by the engine with and without the illustration layer, hashed with the active boxes masked out: **0 of 1399 frames differ** → H.264 encoder noise, not a content change.', '**Clearance on every frame (distance transform from each drawn illustration pixel, diff vs v4 > 24, to the nearest non-background pixel of v4 — cards at their state on that frame, subtitle box, hook, pill, watermark):** minimum **22 px** (I7 at 41.2 s, to card RC). Per scene: I1 80, I2 31, I3 23, I4 28, I5 69, I6 39, I7 22 px. Drawn extents (held + transitions): I1 x162–824 y1088–1362, I2 x210–790 y991–1288, I3 x374–605 y879–1195, I4 x224–769 y1082–1304, I5 x282–804 y794–953, I6 x185–842 y990–1225, I7 x263–698 y993–1225 — **all inside x60–920 / y250–1440 on every frame**. Engine per-frame bbox overlap check and safe-zone checks: PASS (see above).', 'Gap to own card (P12 rule 2, 20–40 px): every box starts exactly 20 px under its card at the card\'s largest state during the scene (hook: 20 px under the hook text). Measured from drawn pixels: I2 30, I3 22, I4 31, I7 23 px; I1 45 (hook), I6 45, I5 68 px (the puzzle is centred in its box; card S3 is 107 px shorter until the first "koska"). QA to say if I5/I6 should be tightened (scene offset only).', 'Motion (P12 rule 6): entrances 0.33 s on the cue word, exits 0.20 s on the beat change; layer scale ≤ 1.00, pops ≤ 1.02; idle bobs 0.8 Hz / 2–3 px; sound-wave arcs 0.83 Hz (fade out on "Kerro"); typing dots 1.0 Hz / 6 px; sun spin 10°/s; **no fast loops (≥ 6 Hz)**. The pops in I6 (heart, sun, 😌) land on their Finnish words during the 4c read — single ≤ 1.02 pops, no loops.', 'Engine changes in this round: see YKI-001 v7 render notes (static box check per card state, held + mid-entrance contact sheet, episode-configurable style rows, `bubble()` speed/amplitude). YKI-002 v6 unaffected, not re-rendered.', 'Human listening check: still required before SCHEDULED (audio bit-identical to v4, so one check covers v4 and v5).', '[v4 history] Safe-zone check, per frame (engine, exact drawn boxes incl. card panels, every frame at 30 fps, run during this render): PASS — 1399 frames; held-state violations: none; transitions crossing (<= 0.25 s, allowed): pill 2.00–2.23s (7 fr) bbox x-598–656 y262–334; max scale: card 1.020, end 1.018, hook 1.020, pill 1.000, subtitle 1.000, watermark 1.000', '[v4 history] Font swap only (this version): heading font Arial Black → Montserrat ExtraBold, body font Segoe UI Bold → Inter Bold, loaded from 00_Brand/assets/fonts/ (engine constants FONT_DIR / FONT_HEAD / FONT_BODY). Unchanged: script wording, Finnish, VO audio (same cached TTS clips and timeline), all timecodes and duration, nominal sizes (hook 88 px, subtitles 60 px, card styles), colours, positions, animations, SFX, music (none). Pilot-font exception (consistency log 2026-12-16) closed.', '[v4 history] Rewrap / size check vs v3: hook lines identical (`Describe` / `your home 🏠` / `in 3 Finnish` / `sentences`, 88 px); `se on valoisa ja rauhallinen.` (QA g2 r2 note) fits the 840 px card: auto-fit 56 px (v3: 54 px; box 750 of 760 px inner width); `Asun kaksiossa Tampereella.` stays at 52 px as in v3. Series pill `SPEAKING SIMULATOR #1` 635 → 598 px. Burned subtitles all 60 px, none shrunk; widest box 860 px = exactly the limit (`Asun kaksiossa Tampereella.`, x60–920; per-frame and pixel scans PASS).', '[v4 history] SRT byte-identical to the v3 SRT (archived as subtitles/archive/YKI-003_v3.srt).', '[v4 history] Font-check frames (Read and confirmed): exports/frames/YKI-003_SPK_kerro-kodistasi_v4_f1_hook.png, _f2_pill.png, _f3_fi-keittio-20.50s.png (keittiö card + FI subtitle, 🛋️ 🛏️ 🍳), _f4_dense-rooms-24.00s.png, _f5_widest-sub-11.50s.png, _f6_card-valoisa-33.00s.png (Pidän, koska underline, 2-line FI subtitle), _f7_recap-38.00s.png (✅ fallback, keycaps 1 2 3 drawn), _f8_end.png.'],
    revision_log=["| 2026-12-16 | 1 (first edit) | R1-01, R1-03, R1-04 | First edit/render; QA r1 Editor items applied (see list above). Internal pre-QA iteration: v1 recap comment line auto-shrank (comment-prompt style unified across videos). **v2 = version for QA.** |",
                  '| 2026-12-18 | 2 (Gate-2 r1 + Brand Bible v1.1) | R1-01, R1-02, Q5 (58 px floor) | v3: `keittiö` subtitle block and 🍳 pop aligned to the measured word onset (19.460 s; other 3 room pops re-checked and snapped); pop/pulse capped at 1.02 (engine-wide); subtitle 58 px floor + fail-loud; pill slide 7 fr; per-frame + pixel safe-zone checks: PASS. R1-03 is Planner-owned (glossary), no video change. **v3 = version for QA.** |',
                  '| 2026-12-18 | 3 (font swap, consistency-log pilot-font exception) | — (technical re-check) | v4: brand fonts Montserrat ExtraBold + Inter Bold replace the pilot fonts; font swap only (sizes, timings, audio unchanged; see Render notes for wraps). Per-frame + pixel safe-zone checks: PASS. **v4 = version for QA technical re-check.** |',
                  '| 2026-12-19 | 4 (owner request: illustrations, after YKI-002 v6 style approval) | — | v5: opt-in illustration layer, 7 scenes (I1 home + 3 spoken bubbles, I2 learner speaks → home bubble on "Kerro", I3 apartment block / 2 lit windows / Tampere pin, I4 pin hops to your own city, I5 opinion + reason puzzle snaps on "koska", I6 home + heart / sun / calm learner, I7 learner + comment bubble) to Brand Bible v1.2 P12; new series vocabulary (learner, house, apartment block, pin, spoken bubble, warm heart, puzzle); rooms beat left to the card icons. Audio bit-identical, SRT byte-identical to archive/YKI-003_v4.srt, 0 source-level changes outside the illustration boxes, clearance ≥ 22 px on every frame. **v5 = version for QA.** |'],
)
