<p align="center">
  <img src="00_Brand/assets/logo/yki-logo-horizontal-2000.png" alt="YKI Finnish Exam Prep" width="480">
</p>

# YKI Finnish Exam Prep

Short vertical videos that help people prepare for the **YKI test** (*Yleiset kielitutkinnot*, Finland's official language test for adults). Lessons are explained in English, and everything you need to learn is in Finnish.

This repository holds the scripts, brand rules, quality reviews and Python renderer behind the channel. The videos are made for Facebook Reels, TikTok and YouTube Shorts.

> This is an independent study channel. It is not run by or connected to the Finnish National Agency for Education (OPH) or the official YKI test.

## Episodes

| Episode | Series | Topic | Status |
|---|---|---|---|
| YKI-001 | YKI Explained | What is YKI? The four parts | [Posted on Facebook](https://www.facebook.com/reel/2233859904674100/) |
| YKI-002 | Common Mistakes | *Minä olen kylmä* vs *Minulla on kylmä* | Approved |
| YKI-003 | Speaking Simulator | *Kerro kodistasi* (tell about your home) | Approved |
| YKI-004 | YKI Words | 6 housing words | Approved |
| YKI-005 | Writing Templates | Cancelling a meeting with a friend | Approved |
| YKI-006 | Speaking Simulator | Speaking task: Complain politely in a shop | Made, waiting for the listening check |
| YKI-007 | Listening Challenge | Listening challenge: train station announcement | Made, waiting for the listening check |
| YKI-008 | Common Mistakes | Partitive mistake: Juon kahvi vs Juon kahvia | Made, waiting for the listening check |
| YKI-009 | Writing Templates | Formal email template: complaint to the building manager | Made, waiting for the listening check |
| YKI-010 | Speaking Simulator | Giving your opinion: Mielestäni... / Minun mielestäni... | Made, waiting for the listening check |
| YKI-011 | YKI Words | 6 health words for YKI (terveys) | Made, waiting for the listening check |
| YKI-012 | Common Mistakes | Pidän kahvi vs Pidän kahvista (I like coffee) | Made, waiting for the listening check |
| YKI-013 | Writing Templates | Message template: tell your teacher you can't come to class | Made, waiting for the listening check |
| YKI-014 | Listening Challenge | Listening challenge: a voicemail from the dentist | Made, waiting for the listening check |
| YKI-015 | Speaking Simulator | Speaking task: call and book a doctor's appointment | Made, waiting for the listening check |
| YKI-016 | YKI Explained | YKI goes digital in 2027: what changes and what stays | Made, waiting for the listening check |
| YKI-017 | YKI Words | 6 work words for YKI (työ) | Made, waiting for the listening check |
| YKI-018 | Speaking Simulator | Speaking task: talk about your free time | Made, waiting for the listening check |
| YKI-019 | Common Mistakes | Menen kaupassa vs Menen kauppaan (going to / being at) | Made, waiting for the listening check |
| YKI-020 | Writing Templates | Informal message template: invite a friend to your birthday party | Made, waiting for the listening check |
| YKI-021 | Listening Challenge | Listening challenge: a shop closing announcement | Made, waiting for the listening check |
| YKI-022 | YKI Words | 6 bus and train words for YKI (matkustaminen) | Made, waiting for the listening check |
| YKI-023 | Common Mistakes | Kaksi auto vs kaksi autoa (numbers + partitive) | Made, waiting for the listening check |
| YKI-024 | Speaking Simulator | Speaking task: tell about your weekend (past tense) | Made, waiting for the listening check |
| YKI-025 | Writing Templates | Message template: ask a seller about a used bike | Made, waiting for the listening check |
| YKI-026 | YKI Explained | After the YKI test: results and certificate | Made, waiting for the listening check |
| YKI-027 | YKI Words | 6 weather words for YKI (sää) | Made, waiting for the listening check |
| YKI-028 | Speaking Simulator | Speaking: what to say when you don't understand | Made, waiting for the listening check |
| YKI-029 | Common Mistakes | Minä ei puhu vs En puhu (the negative verb) | Made, waiting for the listening check |
| YKI-030 | Writing Templates | Feedback template: write to a restaurant | Made, waiting for the listening check |
| YKI-031 | Listening Challenge | Listening challenge: a weather forecast | Made, waiting for the listening check |
| YKI-032 | YKI Words | 6 food shopping words for YKI (ruokakauppa) | Made, waiting for the listening check |
| YKI-033 | Common Mistakes | Rakastan sinä vs Rakastan sinua (I love you) | Made, waiting for the listening check |
| YKI-034 | Speaking Simulator | Speaking task: introduce yourself | Made, waiting for the listening check |
| YKI-035 | Writing Templates | Message template: tell your boss you're sick | Made, waiting for the listening check |

Status as of 23 December 2026. The [content calendar](01_Planning/content-calendar.csv) lists upcoming topics, and the [publish log](04_Published/publish-log.csv) records what has been posted.

## How an episode is made

```
Idea → Script → Script review → Edit and render → Video review → Approved → Posted
          ↑___________________ fixes from review ___________________|
```

Three Claude Code agents do the work. Their instructions are in [`.claude/agents/`](.claude/agents).

| Agent | Does |
|---|---|
| `content-planner` | Ideas, scripts, captions and the calendar |
| `motion-video-editor` | Edit spec, subtitles, motion graphics and the render |
| `qa-reviewer` | Reviews the script, then the video. A video needs at least 85 points and no critical errors |

A person must also listen to each video before it is scheduled.

## What is in the repository

| Folder | Contents |
|---|---|
| [`00_Brand/`](00_Brand) | [Brand bible](00_Brand/brand-bible.md), logo, fonts and sound effects |
| [`01_Planning/`](01_Planning) | Scripts, captions and the content calendar |
| [`02_Production/`](02_Production) | Renderer, edit specs, subtitles and saved voice clips |
| [`03_QA/`](03_QA) | Checklist, reviews and consistency log |
| [`04_Published/`](04_Published) | Publish log |
| [`templates/`](templates) | Blank script, edit spec and review templates |

Finished videos are stored in Google Drive, not in Git.

## Render a video

You need Python 3 and a Debian or Ubuntu system. The setup script installs ffmpeg, the emoji font and the Python packages.

```bash
bash 02_Production/tools/setup_cloud.sh
cd 02_Production/tools

# Check every frame without making a video
python3 yki_engine.py YKI-001 --version 8 --check

# Render to 02_Production/exports/
python3 yki_engine.py YKI-001 --version 8
```

A render also rewrites that episode's subtitles and edit spec. For a trial that leaves the project files alone, copy the voice clips to another folder and use `--out-root`:

```bash
mkdir -p /tmp/yki-trial/raw
cp -r ../raw/YKI-001_clips /tmp/yki-trial/raw/
python3 yki_engine.py YKI-001 --version 8 --out-root /tmp/yki-trial
```

- **Output:** 1080×1920, 30 fps, H.264 video and AAC audio at −14 LUFS.
- **Voices:** Ava for English and Noora for Finnish, through `edge-tts`. New scripts need access to `speech.platform.bing.com`. Episodes 001 to 005 use the clips saved in this repository.
- **Emoji:** Linux uses Noto Color Emoji and Windows uses Segoe UI Emoji, so the emoji artwork differs slightly.
- **New episodes:** each one is described in a file in [`02_Production/tools/episodes/`](02_Production/tools/episodes).

## Posting

An n8n workflow posts to Facebook at 18:00 Finnish time, Monday to Friday, starting on 4 January 2027. Each time, it takes the video with the lowest episode number from a Google Drive folder and uses the matching `.txt` file as the caption. It follows episode order, not the dates in the calendar.

TikTok and YouTube are not automated.

## Working rules

- Check the spelling (especially ä and ö) and grammar of all Finnish text before a script is approved.
- Give an official source and the date checked for any test fees, dates or rules.
- Never reuse an episode number.
- Never commit tokens or passwords.

The full project instructions are in [`CLAUDE.md`](CLAUDE.md).

## Fonts

Montserrat and Inter are used under the SIL Open Font License. The licence texts are in [`00_Brand/assets/fonts/source/`](00_Brand/assets/fonts/source).
