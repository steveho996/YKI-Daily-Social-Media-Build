# Brand Bible — YKI Shorts

This is the single source of truth for the whole team. Every video must follow this file. QA scores against this file. To change a standard → edit this file first and record it in the Changelog at the end.

---

## 1. Channel & positioning

| Item | Content |
|---|---|
| Channel name | **YKI Finnish Exam Prep** (final) |
| Teaching language | English (explanations) + Finnish (learning content) |
| Audience | Foreigners living in Finland / about to move to Finland, preparing for YKI, mainly **keskitaso (level 3–4, ~B1–B2)** for citizenship / work; secondary: perustaso |
| Promise | "Pass YKI faster — one short lesson a day." *(changed from "45-second" under P8: actual videos are 44–49s)* |
| Tone of voice | Friendly, clear, confident, slightly humorous. Not academic. Speak like a teacher who has helped many people pass. |
| Never do | Claim to be an official OPH/YKI channel; promise a "guaranteed pass"; use real copyrighted exam papers; give unverified fees or exam dates |

**YKI background knowledge** (the Planner must verify it again on the official source oph.fi / yki before publishing exam rules, because the rules can change):
- 4 subtests (official names per oph.fi): **Reading** (tekstin ymmärtäminen), **Listening** (puheen ymmärtäminen), **Writing** (kirjoittaminen), **Speaking** (puhuminen). Exam name: **Yleiset kielitutkinnot (YKI)**.
- 3 levels: perustaso (1–2), keskitaso (3–4), ylin taso (5–6).

## 2. Content pillars (fixed series)

| Code | Series | Goal | Share |
|---|---|---|---|
| SPK | **Speaking Simulator** — YKI-style question + model answer | Train speaking reflexes | 25% |
| WRT | **Writing Templates** — model emails/messages/opinions | Write in the right format | 20% |
| MST | **Common Mistakes** — mistakes learners often make | Fix mistakes, easy to go viral | 20% |
| VOC | **YKI Words** — vocabulary by exam topic (asuminen, työ, terveys…) | Vocabulary | 15% |
| LST | **Listening Challenge** — listen & choose the answer | Engagement (comments) | 10% |
| INF | **YKI Explained** — rules, grading, exam-room tips | Trust, SEO | 10% |

## 3. Technical specs

| Parameter | Value |
|---|---|
| Frame | 9:16, **1080×1920** |
| FPS | 30 |
| Length | 25–60s (**target 35–50s**). Script: VO **85–95 words** (measured ≈ 0.43–0.49s of video per VO word with the fixed voices) |
| Export | MP4, H.264, AAC 48kHz, ~12–16 Mbps |
| Loudness | **-14 LUFS** integrated, peak ≤ -1 dBTP. A limiter (~3–4 dB) may be used to reach this |
| **Listening check (mandatory)** | Before moving to `SCHEDULED`, **a real person** must listen to the video on a phone speaker + headphones: no distortion/crackle/"pumping" on Finnish words, SFX not louder than the voice. Record the result in the Render notes of the edit spec |
| Background music | **Optional.** If used: -24 to -28 LU below the voice; mute/duck while a Finnish word is being read |
| File name | `YKI-###_<SERIES>_<slug>_v<n>.mp4` — e.g. `YKI-007_MST_minulla-on_v2.mp4` |

### Safe zone (shared by all 3 platforms)
- Top: leave **250px** (status bar / account name)
- Bottom: leave **480px** (caption, TikTok/Reels buttons)
- Right: leave **160px** (like/comment/share buttons)
- Left: leave **60px**
- → Safe area for important text: x 60–920, y 250–1440
- **Motion:** resting and held states (including the "pulse" effect) must be fully inside the safe zone, card background included. Only in/out transitions of ≤ 0.25s may cross the edge. Maximum "pop"/"pulse" scale 1.02.

## 4. Visual identity

### Colours
| Role | Hex | Used for |
|---|---|---|
| Primary (Finnish blue) | `#0B3D91` | Title card background, frames |
| Background | `#F7F9FC` | Main background |
| Text | `#111827` | Main text on a light background |
| **Finnish word highlight** | `#FFD23F` (background) + text `#111827` | EVERY Finnish word/sentence |
| Correct | `#16A34A` | ✅ correct sentence |
| Wrong | `#DC2626` | ❌ wrong sentence (strikethrough) |

### Logo
Files in `00_Brand/assets/logo/` (source: `build_logo.py`, PNG export: `render.sh`):
- `yki-logo-avatar` (800×800, blue background) → YouTube / TikTok / Facebook profile picture
- `yki-logo-mark` (transparent background) → watermark in the top right corner, opacity 70%
- `yki-logo-horizontal` → banner, end card, thumbnail
- `yki-facebook-cover` (1640×720) → Facebook Page cover; the logo sits inside the central 1280×624 safe area
- Do not change the colours, stretch it or rotate it further.

### Font
- Titles / hook: **Montserrat ExtraBold**, 88–110px — file `00_Brand/assets/fonts/Montserrat-ExtraBold.ttf`
- Subtitles / card text: **Inter Display Bold** (Inter 4, wght 700, opsz 32), 58–64px for subtitles, 6px black outline or a background box at 80% opacity — file `00_Brand/assets/fonts/Inter-Bold.ttf`. Do not switch to the Inter "text" cut (opsz 14): it is ~5% wider and shifts the line breaks.
- Emoji: Segoe UI Emoji; 🇫🇮 and keycaps are drawn as graphics.
- Never use more than 2 fonts.

### Fixed layout of every video
1. **Hook (≤ 4.0s)**: large text in the centre of the screen **from 0.0s** (word-pop) + voice. The problem/question must be spoken before **~2s**; VO ≤ 10 words (target ≤ 8). No figures without a source (e.g. "90% of…"). A time promise ("in 40 seconds") must be true for the teaching part (from the end of the hook to the start of the recap).
2. **2–5s — Series tag**: top left corner, pill in the primary colour: `COMMON MISTAKES #7`
3. **Body**: at most **3 points**, each ≤ 10s. Finnish words are always highlighted in yellow + have a transcription/English meaning.
4. **Recap / Quiz** (**3–8s**; up to 10s when the quiz teaches one more word): a one-line summary or a question for the comments.
5. **CTA** (last 2s): "Follow for daily YKI prep 🇫🇮" — the same sentence in the same position in every video.
6. Logo/watermark: top right corner inside the safe zone, opacity 70%. **Hidden from the start of the CTA**, because the end card already has the horizontal logo.

### Animated illustrations (optional layer) — approved after the YKI-002 v6 pilot
Reference sample: `02_Production/exports/YKI-002_MST_minulla-on-kylma_v6.mp4`. Engine: `02_Production/tools/yki_illus.py` (switched on per episode).
1. **Purpose:** at most 1 scene / 1 teaching point. The scene must illustrate the exact meaning of the text card it goes with; no pure decoration; never draw something that the rule in the video says does NOT apply.
2. **Position:** right next to its card (below it, or above it if the card is at the very top), **20–40px** away, measured on the actual drawn pixels in the held frame (not from the edge of the reserved box). Up to **60px** is accepted if the scene sits in the middle of a taller strip with nothing between it and its card; a hook scene may be up to **100px** below the hook text. From YKI-004: the drawing is **aligned to the top edge** of its box, to reach 20–40px from the first render. Keep ≥ 20px from cards, subtitles, pill, watermark and hook text **in every frame** (including entrances/exits, falling snow…). Always inside the safe zone, with no exception for transitions. Never place it in the top strip beside the watermark.
3. **Size:** main object ≥ 140px. If the free space next to the card is < 180px, skip that scene. "Recall" exception: a scene that only reuses a symbol already shown large earlier in the video may use a strip of ≥ 150px, with a main object ≥ 110px.
4. **Colour:** brand blue for structure; green/red only for ✓/✗ marks; ice blue for cold, warm orange for hot, slate grey for neutral parts. **Never use `#FFD23F`** and never draw yellow areas. Emoji keep their original colours, but they are not placed inside cards and stay ≥ 20px from the yellow Finnish text boxes.
5. **Style & fixed symbol set:** flat shapes without outlines + Segoe emoji, at most 3 emoji/scene, no text (except the single symbols ?, Z, ❄).
   - **Mascot** (🥶 face + navy coat + orange scarf) = "has a sensation / Minulla on…"
   - **Face in an ice block** = "IS like that / Minä olen…"
   - **Learner** (navy coat, white collar, NO scarf) = the viewer / a neutral person. The emoji face shows the emotion and must match the emoji on the card. Do not place it next to ✓/✗ to express a feeling in a lesson that teaches a sentence pattern.
   - **Exam:** exam paper (navy page header + answer lines) = the YKI exam; certificate + seal = official; 🇫🇮 flag = Finland / the Finnish language; 📖 🎧 ✍️ 🗣️ = Reading / Listening / Writing / Speaking.
   - **Sound & speech:** sound waves going **in** = listening, going **out** = speaking. Speech bubble (light background, no 3 dots) = saying it aloud; typing bubble (navy, 3 dots) = writing a comment.
   - **Housing & places:** house = home / koti; apartment block = the place where you live (lit windows next to each other = one flat); map pin = a location / this city; **city = a group of buildings**, never just one building.
   - **Orange heart** (never red) = like / pitää. **Puzzle pieces that fit together** = a conjunction joining two clauses (koska).
   - Each concept is drawn in only one way across the whole channel (e.g. ice = the drawn ice block, never 🧊).
6. **Motion:** entrance 0.33s (scale 0.90→1.00), starting exactly on the keyword in the VO; exit 0.20s, ending exactly when the point changes. Whole-layer scale ≤ 1.00, detail pops ≤ 1.02. Idle motion ≤ 1.1Hz, ≤ 7px. Fast shaking (shivering, rattling) ≤ ±3px, calming down to ≤ ±1px while a key Finnish word is being read. No extra SFX.
7. **Evidence, Editor → QA:** overlap + safe zone check on every frame; contact sheet (1 held frame + 1 mid-motion frame per scene); when re-rendering an approved video: a pixel diff proving that nothing changed outside the illustration areas + identical audio.

### Emoji & the colour yellow
- Emoji with no glyph on the system (🇫🇮, 1️⃣2️⃣3️⃣) are drawn as graphics that look like the emoji; the `.srt` file and captions keep the Unicode emoji.
- **Yellow text boxes are only for Finnish.** A yellow area on a non-text graphic may only be used when it is tied to a Finnish term on the same card.

## 5. Subtitles
- Burn-in (hardsub) for every video + keep the `.srt` file with it.
- **Burn-in exceptions:** the hook line (the word-pop text replaces the subtitle) and the CTA line (the end card already has the same text) have no burned subtitle at the bottom; both stay in the `.srt`.
- At most **2 lines**, **≤ 32 characters/line**, each block 1–3s.
- **Width:** each line (background box included) must fit inside x 60–920 at **58–64px**. Too wide → re-wrap first; **never shrink below 58px**.
- English: white text. **Finnish: text on a yellow `#FFD23F` background**.
- The letters ä, ö, å must display correctly (check the font).
- Sync within ±100ms of the voice.
- "Word pop" style (groups of 2–4 words) for the hook; normal sentence blocks for the body.

## 6. Audio / voice
### AI voices (fixed for every video — do not change)
| Part | Voice | Settings |
|---|---|---|
| English narration | **Microsoft Azure Neural — `en-US-AvaMultilingualNeural`** (female, warm, clear, natural) — **approved after a sample listening test** | rate `+0%`, pitch `+0Hz` |
| Finnish words/sentences | **`fi-FI-NooraNeural`** (native voice, correct pronunciation) | rate `-15%` |
| Backup (if a male voice is needed) | `en-US-AndrewMultilingualNeural` + `fi-FI-HarriNeural` | only for a separate series, never mixed |

- Why these voices: Ava is easy to listen to, has a moderate pace and suits educational content; Finnish is **always** read by the native voice Noora so that learners hear the correct pronunciation (never let the English voice read Finnish words).
- **"YKI" is always read as a Finnish word [yki], never spelled out Y-K-I** (channel owner's request, 2026-12-23). The engine handles this automatically in Ava's narration (`02_Production/tools/yki_say.py`); on-screen text and subtitles stay "YKI".
- Generation tool: the `edge-tts` library (free) or Azure Speech. The Editor joins the EN/FI segments in script order and saves `02_Production/raw/YKI-###_vo.wav`.
- Key Finnish words are read twice, with a 0.4s pause in between.
- Fixed SFX: "pop" when a new word appears, "ding" for a correct answer, "buzz" for a wrong one. Use no other SFX.

## 7. Captions & hashtags (by platform)
| Platform | Caption length | Hashtags |
|---|---|---|
| TikTok | 1–2 sentences + a question | 3–5: `#YKI #learnfinnish #suomi #finnishlanguage` + 1 topic |
| YouTube Shorts | Title ≤ 60 characters with the keyword "YKI"/"Finnish"; description 1–2 lines | `#Shorts #YKI #LearnFinnish` |
| Facebook Reels | 2–3 sentences, community tone, ask people to share | 2–3 hashtags |

## 8. Posting schedule
- Default **1 video/day, 5 days/week** (Mon–Fri), the same video on all 3 platforms.
- Posting time (Finnish time, EET/EEST): **07:30** or **18:00**.
- Batch: work at least **7 days** ahead (1-week buffer).

---
## Changelog
- 2026-12-16 — v1.0 created.
- 2026-12-16 — Added logo v1 (avatar, mark, horizontal).
- 2026-12-16 — Finalised the channel name "YKI Finnish Exam Prep"; finalised the AI voices (Ava Multilingual + Noora for Finnish).
- 2026-12-16 — Approved the Ava voice after a listening test (sample: 02_Production/raw/voice-test/voice-test_A_Ava-female.mp3).
- 2026-12-16 — Corrected the official names of the YKI subtests (tekstin / puheen ymmärtäminen) per QA YKI-001 r1.
- 2026-12-18 — **v1.1** applied 9 QA proposals after the YKI-001–003 pilot: P1 hook ≤ 4s; P2 recap 3–8s; P3 subtitle width at 58–64px; P4 burn-in exceptions for hook/CTA; P5 watermark hidden on the end card; P6 background music optional; P7 limiter + mandatory listening check; P8 target 35–50s, VO 85–95 words, promise changed to "one short lesson a day"; P9 safe zone during motion. Added the emoji & yellow rules.
- 2026-12-19 — **v1.2**: finalised the font files (Montserrat ExtraBold, Inter Display Bold); added the "Animated illustrations" section (P12 + recall exception) after the channel owner approved the YKI-002 v6 style.
- 2026-12-21 — **v1.3**: P13 illustration distance measured on the actual drawing (20–40px; ≤ 60px accepted, hook ≤ 100px), aligned to the top edge from YKI-004; P14 extended the fixed symbol set (learner, exam, sound, housing, heart, puzzle pieces).
- 2026-12-23 — Added the Facebook cover image (yki-facebook-cover).
