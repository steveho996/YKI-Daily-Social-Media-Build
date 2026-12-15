import { spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync, mkdirSync } from "node:fs";
import path from "node:path";
import { parseMedia } from "@remotion/media-parser";
import { nodeReader } from "@remotion/media-parser/node";
import type { Scene, Voice } from "../src/schema";

export type TtsProvider = "edge" | "espeak" | "none";

// Giọng Microsoft Edge TTS (miễn phí, chất lượng tốt). Đổi bằng biến môi trường nếu muốn.
const EDGE_VOICES: Record<Voice, string> = {
  fi: process.env.YKI_VOICE_FI ?? "fi-FI-NooraNeural",
  vi: process.env.YKI_VOICE_VI ?? "vi-VN-HoaiMyNeural",
};
// Đọc tiếng Phần Lan chậm hơn một chút cho người học.
const EDGE_RATE: Record<Voice, string> = {
  fi: process.env.YKI_RATE_FI ?? "-12%",
  vi: process.env.YKI_RATE_VI ?? "+5%",
};

function run(cmd: string, args: string[]): Promise<void> {
  return new Promise((resolve, reject) => {
    const p = spawn(cmd, args, { stdio: ["ignore", "ignore", "pipe"] });
    let err = "";
    p.stderr.on("data", (d) => (err += d));
    p.on("error", (e) => reject(new Error(`Không chạy được '${cmd}': ${e.message}`)));
    p.on("close", (code) => (code === 0 ? resolve() : reject(new Error(`${cmd} thoát với mã ${code}: ${err.slice(-500)}`))));
  });
}

async function synth(provider: Exclude<TtsProvider, "none">, text: string, voice: Voice, file: string) {
  if (provider === "edge") {
    await run("edge-tts", ["--voice", EDGE_VOICES[voice], `--rate=${EDGE_RATE[voice]}`, "--text", text, "--write-media", file]);
  } else {
    await run("espeak-ng", ["-v", voice, "-s", voice === "fi" ? "135" : "150", "-w", file, text]);
  }
}

async function durationSeconds(file: string): Promise<number> {
  const { slowDurationInSeconds } = await parseMedia({
    src: file,
    reader: nodeReader,
    fields: { slowDurationInSeconds: true },
    acknowledgeRemotionLicense: true,
  });
  return slowDurationInSeconds;
}

/**
 * Tạo file giọng đọc cho từng câu và cập nhật thời lượng thật.
 * File được đặt trong public/<publicSubdir>/ để Remotion đọc bằng staticFile().
 * File đã có (cùng nội dung, cùng giọng) sẽ được dùng lại.
 */
export async function voiceScenes(scenes: Scene[], provider: TtsProvider, publicDir: string, publicSubdir: string): Promise<Scene[]> {
  if (provider === "none") return scenes;
  const outDir = path.join(publicDir, publicSubdir);
  mkdirSync(outDir, { recursive: true });
  const ext = provider === "edge" ? "mp3" : "wav";

  const jobs = scenes.flatMap((s) => s.clips).map((clip) => async () => {
    const key = createHash("sha1").update(`${provider}|${clip.voice}|${EDGE_VOICES[clip.voice]}|${EDGE_RATE[clip.voice]}|${clip.text}`).digest("hex").slice(0, 10);
    const name = `${clip.id}-${key}.${ext}`;
    const file = path.join(outDir, name);
    if (!existsSync(file)) await synth(provider, clip.text, clip.voice, file);
    clip.audio = `${publicSubdir}/${name}`;
    clip.seconds = await durationSeconds(file);
  });

  // Chạy tối đa 4 câu cùng lúc
  for (let i = 0; i < jobs.length; i += 4) await Promise.all(jobs.slice(i, i + 4).map((job) => job()));
  return scenes;
}
