import type { Clip, Lesson, Scene, Voice } from "./schema";

/** Ước tính thời lượng đọc khi không có âm thanh (≈ 13 ký tự/giây). */
export function estimateSeconds(text: string): number {
  return Math.max(1.2, text.length / 13);
}

const clip = (id: string, text: string, voice: Voice): Clip => ({ id, text, voice, audio: null, seconds: estimateSeconds(text) });

/**
 * Kịch bản đọc của video: mỗi cảnh gồm những câu nào, giọng nào.
 * Bước TTS sẽ thay `audio` và `seconds` bằng file thật.
 */
export function lessonToSilentScenes(lesson: Lesson, thinkSeconds = 3): Scene[] {
  const q = lesson.quiz;
  const answer = q.options[q.answer_index] ?? "";
  const scenes: Scene[] = [
    { kind: "intro", clips: [clip("intro", lesson.hook_vi, "vi")] },
    ...lesson.items.map(
      (item, i): Scene => ({
        kind: "item",
        index: i,
        clips: [clip(`item${i}-fi`, item.fi, "fi"), clip(`item${i}-vi`, item.vi, "vi"), clip(`item${i}-ex`, item.example_fi, "fi")],
      }),
    ),
    { kind: "tip", clips: [clip("tip", lesson.tip_vi, "vi")] },
    {
      kind: "quiz",
      thinkSeconds,
      clips: [
        clip("quiz-q", q.question_vi, "vi"),
        clip("quiz-s", q.sentence_fi.replace(/_{3,}/g, "…"), "fi"),
        clip("quiz-a", q.sentence_fi.replace(/_{3,}/g, answer), "fi"),
        clip("quiz-e", q.explanation_vi, "vi"),
      ],
    },
    { kind: "outro", clips: [clip("outro", lesson.cta_vi, "vi")] },
  ];
  return scenes;
}
