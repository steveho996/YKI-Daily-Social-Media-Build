# YKI Shorts — Content Media Team

Project: a short-video channel that **teaches YKI exam prep (Finnish) in English** on YouTube Shorts, TikTok and Facebook Reels.
All data is stored in `G:\My Drive\YKI Shorts\`. Shared standards: [00_Brand/brand-bible.md](00_Brand/brand-bible.md).
Source code, scripts and reviews: GitHub https://github.com/steveho996/YKI-Daily-Facebook-Reel (videos, `raw/` and frame images are kept on Drive only, see `.gitignore`). The Git data sits outside Drive in `D:\YKI-git` so that Drive cannot corrupt the repo.

Channel: **YKI Finnish Exam Prep**. Logo: `00_Brand/assets/logo/`.

## Team (agents in `G:\My Drive\YKI Shorts\.claude\agents\` — open Claude Code with the working directory `G:\My Drive\YKI Shorts` to use them)

| # | Agent | Role | Main output |
|---|---|---|---|
| 1 | `content-planner` | Ideas, scripts, posting schedule, captions | `01_Planning/` |
| 2 | `motion-video-editor` | Edit spec, SRT subtitles, motion graphics, render | `02_Production/` |
| 3 | `qa-reviewer` | Checks quality and consistency, gives feedback to #1 and #2 | `03_QA/` |

## Process (pipeline)

```
IDEA → SCRIPTED → [QA script] → EDITING → [QA video] → APPROVED → SCHEDULED → PUBLISHED
             ↑______ REVISION (feedback from QA) ______↓
```

1. **Planner** writes the script `01_Planning/scripts/YKI-###.md` and the caption `01_Planning/captions/YKI-###.md`, and updates `content-calendar.csv` → status `SCRIPTED`.
2. **QA (gate 1)** reviews the script (accuracy of the Finnish, hook, length, correct series). Pass → `READY_TO_EDIT`; fail → `REVISION_SCRIPT`.
3. **Editor** creates `02_Production/edit-specs/YKI-###.md` and `02_Production/subtitles/YKI-###.srt` (and renders to `exports/` if ffmpeg or editing software is available) → `QA_VIDEO`.
4. **QA (gate 2)** scores against `03_QA/qa-checklist.md` and writes `03_QA/reviews/YKI-###_r<n>.md`. A score of ≥ 85 with no "Critical" errors → `APPROVED`; otherwise → `REVISION_EDIT`.
   - **Since 2026-12-23 Claude makes, checks and approves the videos itself (owner's instruction).** No human listening check is needed before posting. Claude cannot hear audio, so every approval must say that the sound was only measured, not listened to.
   - After `APPROVED`: copy the newest MP4 **directly into** `G:\My Drive\YKI – Publish to Facebook\` (not into a subfolder), with a `.txt` file of the same name that contains the Facebook Reels caption from `01_Planning/captions/`. Keep the original in `exports/`; if there is a new version, replace the old one on Drive.
   - The n8n workflow `YKI – Daily Facebook Reel` (https://finnishyki.app.n8n.cloud/workflow/tKEqj80euOjqi3Q4) posts from this Drive folder automatically: Mon–Fri at 18:00 Finnish time, from 2026-12-25, one video each time, the one with the **lowest episode number** (it does not read `content-calendar.csv`). So: put only videos that are ready to post in the folder, only one version per episode, and always with a `.txt` of the same name. Posted → `YKI/Posted`; could not be confirmed → `YKI/Rejected` (check the Page before posting again). **SWITCHED ON 2026-12-23** (YKI-001 and YKI-002 were posted to Facebook that day; YKI-003 goes out on 2026-12-25; YKI-020, the last one in the folder, on 2027-01-19).
   - **n8n stops every run after 3 minutes** (measured 2026-12-27; the 60-minute limit in the workflow settings does not help), so never use long waits. The live check of the Facebook Reel is therefore a separate workflow, `YKI – Confirm Facebook Reel` (https://finnishyki.app.n8n.cloud/workflow/d7q4jBu7SiJBEpWJ), Mon–Fri at 18:15: it reads the rows with status `checking` in the n8n table `yki_facebook_log` and marks them `posted`, or moves the files to `YKI/Rejected` before YouTube runs at 18:30.
   - The n8n workflow `YKI – Daily YouTube Short` (https://finnishyki.app.n8n.cloud/workflow/yQWBBYMnXuiS1ZEp) was **SWITCHED ON 2026-12-23** (YKI-001 was uploaded by hand that day; YKI-002 went up early on 2026-12-24; YKI-003 is next, on 2026-12-25). It uses the owner's own Google Cloud app, project `yki-youtube`: the owner reported it "In production" on 2026-12-23. If uploads stop with a sign-in error, check that status, then sign in again in n8n. Mon–Fri at 18:30 it takes the lowest episode in `YKI/Posted` that is not in the n8n table `yki_youtube_log` and uploads it as a public video to https://www.youtube.com/@YKIExamPrep. Title and description come from `01_Planning/captions/` on the `main` branch, so captions must be merged into `main` first. Status `retry` is tried again on the next run; `failed` or `uploading` is not (check the channel, then delete the row).
   - The n8n workflow `YKI – Daily Instagram Reel` (https://finnishyki.app.n8n.cloud/workflow/GPc8CC4avnC6Wd9a) was built on 2026-12-25 at the owner's request (post to Facebook and Instagram). **KEEP IT OFF, or every video is posted to Instagram twice**: the owner linked Instagram to the Facebook Page and confirmed on 2026-12-27 that the scheduled Facebook post of YKI-003 also appeared on Instagram. It is only a backup if that sharing stops; it would first need a token with `instagram_basic` and `instagram_content_publish`. If switched on, it works like this: Mon–Fri at 19:00 it takes the lowest episode from YKI-003 in `YKI/Posted` that is not in the n8n table `yki_instagram_log` and posts it with the Facebook caption. A failure before publishing leaves no row and is tried again on the next run; `failed` or `publishing` is not (check the account, then delete the row).
5. **Planner** schedules the video → `SCHEDULED`; after posting, records the link in `04_Published/publish-log.csv` → `PUBLISHED`.

## Running in the cloud (Claude Code cloud / Linux)
- Every path `G:\My Drive\YKI Shorts\...` in CLAUDE.md and the agent files = **the root folder of the repo**. The `G:` drive does not exist in the cloud.
- Before rendering: `bash 02_Production/tools/setup_cloud.sh` (installs ffmpeg, the Noto Color Emoji font and the Python libraries; reports if the voice service is blocked). Render: `cd 02_Production/tools && python3 yki_engine.py YKI-### --version N`.
- Emoji are Noto in the cloud and Segoe on Windows: the layout is the same, only the emoji artwork differs. YKI-001–005 were rendered with Segoe.
- **Never add anything from `02_Production/raw/` to git (owner's instruction, 2026-12-23).** New voice clips are kept on Drive only, so save them there before the cloud session ends. The clips of YKI-001–035 were added earlier and are still in git: do not commit changes to them, and do not remove them without asking (a `git pull` would then delete them from the owner's PC). The videos in `exports/` are NOT in git: after rendering, the MP4 and `.txt` must be uploaded to the Drive folder "YKI – Publish to Facebook" (id `1KvjeQ8qUf-1ngkaiG6E6hjkdskYY3DjW`) before the cloud session ends, and the size and MD5 must be checked after the upload.
- Upload from the cloud: use the n8n helper `YKI – Upload to publish folder` (https://finnishyki.app.n8n.cloud/workflow/5WcJWAv98w6TrL1c). Publish it, send each file as the plain request body (`curl -X POST -H 'Content-Type: video/mp4' -T FILE "ADDRESS?name=FILE"`) to the address in its `Receive file` step, compare the returned `md5` with the local file, then unpublish it. Send **one video at a time, 15 minutes apart**: n8n has little memory, and closer uploads stopped or crashed it after about three videos on 2026-12-23. Never upload close to 18:00–18:45 Finnish time, when the posting workflows run. After an error, check the Drive folder before sending again. Never write the address in the repo.
- Never write tokens or passwords to the repo.

## General rules
- Video codes: `YKI-001`, `YKI-002`… always increasing, never reused.
- Nobody edits another member's files: give feedback through the QA review file.
- Every Finnish word and sentence must be checked for spelling (ä/ö) and grammar before it passes a gate.
- Information about exam rules (fees, exam dates, citizenship requirements) must state the official source and the date it was checked.

## Calling the team
- "Use content-planner to plan the next 2 weeks"
- "Use motion-video-editor to make the edit spec for YKI-001"
- "Use qa-reviewer to review YKI-001"
- "Run the full pipeline for this week" → Planner → QA → Editor → QA, in order.
