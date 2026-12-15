/**
 * Gõ chủ đề → ra video.
 *
 *   npm run make -- --topic "Đi khám bác sĩ" --day 12
 *   npm run make -- --lesson examples/day-01.json
 *   npm run make -- --plan topics/yki-30-days.csv --from 1 --to 7
 *
 * Xem README.md để biết tất cả tuỳ chọn.
 */
import { copyFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { parseArgs } from "node:util";
import { bundle } from "@remotion/bundler";
import { renderMedia, selectComposition } from "@remotion/renderer";
import { LessonSchema, checkLesson, type Lesson, type VideoProps } from "../src/schema";
import { lessonToSilentScenes } from "../src/silent";
import { generateLesson } from "./generate-lesson";
import { voiceScenes, type TtsProvider } from "./tts";

const ROOT = path.resolve(__dirname, "..");
const PUBLIC_DIR = path.join(ROOT, "public");

const { values: args } = parseArgs({
  options: {
    topic: { type: "string" },
    day: { type: "string" },
    level: { type: "string" },
    part: { type: "string" },
    lesson: { type: "string" },
    plan: { type: "string" },
    from: { type: "string" },
    to: { type: "string" },
    tts: { type: "string", default: "edge" },
    channel: { type: "string", default: process.env.YKI_CHANNEL ?? "YKI mỗi ngày" },
    music: { type: "string" },
    out: { type: "string", default: path.join(ROOT, "out") },
    "lesson-only": { type: "boolean", default: false },
    model: { type: "string" },
  },
});

type Job = { day: number; topic?: string; level?: Lesson["level"]; part?: Lesson["exam_part"]; lessonFile?: string };

function readPlan(file: string): Job[] {
  const lines = readFileSync(file, "utf8").split(/\r?\n/).filter((l) => l.trim() && !l.startsWith("#"));
  const [header, ...rows] = lines;
  const cols = header.split(",").map((c) => c.trim());
  return rows.map((row) => {
    const cells = row.split(",").map((c) => c.trim());
    const get = (name: string) => cells[cols.indexOf(name)] || undefined;
    return {
      day: Number(get("day")),
      topic: get("topic"),
      part: get("exam_part") as Job["part"],
      level: get("level") as Job["level"],
    };
  });
}

function jobs(): Job[] {
  if (args.lesson) return [{ day: 0, lessonFile: args.lesson }];
  if (args.plan) {
    const from = Number(args.from ?? 1);
    const to = Number(args.to ?? from);
    return readPlan(args.plan).filter((j) => j.day >= from && j.day <= to);
  }
  if (args.topic) {
    return [{ day: Number(args.day ?? 1), topic: args.topic, level: args.level as Job["level"], part: args.part as Job["part"] }];
  }
  console.error('Cần một trong: --topic "chủ đề" | --lesson file.json | --plan file.csv');
  process.exit(1);
}

function captionText(lesson: Lesson, channel: string): string {
  const words = lesson.items.map((i) => `• ${i.fi} = ${i.vi}`).join("\n");
  return [
    `Tiêu đề: YKI ngày ${lesson.day}: ${lesson.topic_fi} (${lesson.topic_vi}) #shorts`,
    "",
    "Mô tả:",
    `${lesson.hook_vi}`,
    "",
    words,
    "",
    `Mẹo thi: ${lesson.tip_vi}`,
    "",
    `Theo dõi ${channel} để luyện YKI ${lesson.level} mỗi ngày.`,
    "",
    "#YKI #suomenkieli #hocTiengPhanLan #tiengphanlan #learnfinnish #suomi #Finland",
  ].join("\n");
}

let bundleUrl: string | null = null;
async function getBundle() {
  if (!bundleUrl) {
    console.log("• Đóng gói Remotion…");
    bundleUrl = await bundle({ entryPoint: path.join(ROOT, "src/index.ts"), publicDir: PUBLIC_DIR });
  }
  return bundleUrl;
}

async function makeOne(job: Job) {
  // 1) Nội dung bài học
  let lesson: Lesson;
  if (job.lessonFile) {
    lesson = LessonSchema.parse(JSON.parse(readFileSync(job.lessonFile, "utf8")));
    const problems = checkLesson(lesson);
    if (problems.length) throw new Error(`${job.lessonFile}: ${problems.join("; ")}`);
  } else {
    console.log(`• Ngày ${job.day}: Claude đang soạn bài "${job.topic}"…`);
    lesson = await generateLesson({ topic: job.topic!, day: job.day, level: job.level, examPart: job.part, model: args.model });
  }

  const slug = `day-${String(lesson.day).padStart(2, "0")}`;
  const outDir = path.join(args.out!, slug);
  mkdirSync(outDir, { recursive: true });
  writeFileSync(path.join(outDir, "lesson.json"), JSON.stringify(lesson, null, 2));
  writeFileSync(path.join(outDir, "caption.txt"), captionText(lesson, args.channel!));
  console.log(`  ✓ ${path.relative(process.cwd(), path.join(outDir, "lesson.json"))}`);
  if (args["lesson-only"]) return;

  // 2) Giọng đọc
  const tts = args.tts as TtsProvider;
  if (!["edge", "espeak", "none"].includes(tts)) throw new Error(`--tts phải là edge | espeak | none`);
  console.log(`• Tạo giọng đọc (${tts})…`);
  const scenes = await voiceScenes(lessonToSilentScenes(lesson), tts, PUBLIC_DIR, `audio/${slug}`);

  // 3) Nhạc nền (tuỳ chọn)
  let music: string | null = null;
  if (args.music) {
    if (!existsSync(args.music)) throw new Error(`Không thấy file nhạc ${args.music}`);
    mkdirSync(path.join(PUBLIC_DIR, "music"), { recursive: true });
    const name = path.basename(args.music);
    copyFileSync(args.music, path.join(PUBLIC_DIR, "music", name));
    music = `music/${name}`;
  }

  // 4) Render
  const inputProps: VideoProps = { lesson, scenes, channelName: args.channel!, music };
  const serveUrl = await getBundle();
  const browserExecutable = process.env.REMOTION_BROWSER_EXECUTABLE || null;
  const composition = await selectComposition({ serveUrl, id: "YkiShort", inputProps, browserExecutable });
  const outFile = path.join(outDir, "video.mp4");
  console.log(`• Render ${(composition.durationInFrames / composition.fps).toFixed(1)} giây video…`);
  let last = -1;
  await renderMedia({
    serveUrl,
    composition,
    inputProps,
    codec: "h264",
    outputLocation: outFile,
    browserExecutable,
    onProgress: ({ progress }) => {
      const pct = Math.floor(progress * 10) * 10;
      if (pct !== last) {
        last = pct;
        process.stdout.write(`  ${pct}%`);
      }
    },
  });
  console.log(`\n  ✓ ${path.relative(process.cwd(), outFile)}`);
}

(async () => {
  const list = jobs();
  if (list.length === 0) {
    console.error("Không có ngày nào trong khoảng --from/--to");
    process.exit(1);
  }
  for (const job of list) {
    try {
      await makeOne(job);
    } catch (e) {
      const msg = (e as Error).message;
      console.error(`✗ Ngày ${job.day}: ${msg}`);
      if (/authentication|api key|apiKey|x-api-key/i.test(msg)) {
        console.error("  → Chưa đăng nhập Claude API. Chạy `ant auth login` hoặc đặt biến ANTHROPIC_API_KEY (xem README).");
      }
      if (/edge-tts/.test(msg)) console.error("  → Cài giọng đọc: pip install edge-tts");
      process.exitCode = 1;
    }
  }
})();
