"""Voice test for YKI Finnish Exam Prep: EN narration + native FI voice, concatenated MP3."""
import asyncio, sys, pathlib, edge_tts

OUT = pathlib.Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)

FI = ("fi-FI-NooraNeural", "-15%")

# (lang, text) — sample based on YKI-002 (Common Mistakes)
SEGMENTS = [
    ("en", "Ninety percent of YKI students say this wrong!"),
    ("en", "You want to say: I am cold. So you say..."),
    ("fi", "Minä olen kylmä."),
    ("en", "But that means: I am a cold person. Ouch! The correct way is..."),
    ("fi", "Minulla on kylmä."),
    ("fi", "Minulla on kylmä."),
    ("en", "Literally: at me, there is cold. Same with hot..."),
    ("fi", "Minulla on kuuma."),
    ("en", "Comment below: how do you say, I am hungry? Follow for daily YKI prep!"),
]

VARIANTS = {
    "A_Ava-female": ("en-US-AvaMultilingualNeural", "+0%"),
    "B_Andrew-male": ("en-US-AndrewMultilingualNeural", "+0%"),
}


async def tts(text, voice, rate):
    for attempt in range(5):
        try:
            buf = b""
            async for chunk in edge_tts.Communicate(text, voice, rate=rate).stream():
                if chunk["type"] == "audio":
                    buf += chunk["data"]
            return buf
        except Exception as e:
            print("retry", attempt + 1, voice, type(e).__name__)
            await asyncio.sleep(3 * (attempt + 1))
    raise RuntimeError(f"failed: {voice}")


async def main():
    for name, (en_voice, en_rate) in VARIANTS.items():
        if (OUT / f"voice-test_{name}.mp3").exists():
            continue
        audio = b""
        for lang, text in SEGMENTS:
            voice, rate = (en_voice, en_rate) if lang == "en" else FI
            audio += await tts(text, voice, rate)
        path = OUT / f"voice-test_{name}.mp3"
        path.write_bytes(audio)
        print(path, len(audio))


asyncio.run(main())
