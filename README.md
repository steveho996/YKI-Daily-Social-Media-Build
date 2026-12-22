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

The full project instructions, in Vietnamese, are in [`CLAUDE.md`](CLAUDE.md).

## Fonts

Montserrat and Inter are used under the SIL Open Font License. The licence texts are in [`00_Brand/assets/fonts/source/`](00_Brand/assets/fonts/source).
