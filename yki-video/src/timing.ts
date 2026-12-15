import type { Scene } from "./schema";

export const FPS = 30;
export const WIDTH = 1080;
export const HEIGHT = 1920;

const LEAD = 0.25; // nghỉ đầu mỗi cảnh (giây)
const GAP = 0.35; // nghỉ giữa hai câu đọc
const TAIL = 0.7; // nghỉ cuối cảnh

export type ScenePlan = {
  from: number; // frame bắt đầu cảnh trong video
  duration: number; // số frame của cảnh
  clipStarts: number[]; // frame bắt đầu từng clip, tính từ đầu cảnh
  clipFrames: number[];
  /** Với cảnh quiz: frame (tính từ đầu cảnh) bắt đầu đếm ngược */
  thinkStart?: number;
  thinkFrames?: number;
};

const f = (s: number) => Math.max(1, Math.round(s * FPS));

/** Cảnh quiz: clip 0–1 là câu hỏi, sau đó đếm ngược, clip 2+ là đáp án. */
export const QUIZ_REVEAL_CLIP = 2;

export function planScenes(scenes: Scene[]): { plans: ScenePlan[]; total: number } {
  const plans: ScenePlan[] = [];
  let cursor = 0;
  for (const scene of scenes) {
    let t = f(LEAD);
    const clipStarts: number[] = [];
    const clipFrames: number[] = [];
    let thinkStart: number | undefined;
    let thinkFrames: number | undefined;
    scene.clips.forEach((clip, i) => {
      if (scene.kind === "quiz" && i === QUIZ_REVEAL_CLIP) {
        thinkStart = t;
        thinkFrames = f(scene.thinkSeconds);
        t += thinkFrames;
      }
      clipStarts.push(t);
      const len = f(clip.seconds);
      clipFrames.push(len);
      t += len + (i < scene.clips.length - 1 ? f(GAP) : 0);
    });
    if (scene.kind === "quiz" && thinkStart === undefined) {
      thinkStart = t;
      thinkFrames = f(scene.thinkSeconds);
      t += thinkFrames;
    }
    const duration = t + f(TAIL);
    plans.push({ from: cursor, duration, clipStarts, clipFrames, thinkStart, thinkFrames });
    cursor += duration;
  }
  return { plans, total: Math.max(cursor, 1) };
}
