import { z } from "zod";

// Nội dung một bài học YKI. Claude sinh ra đúng cấu trúc này (structured outputs),
// hoặc bạn tự viết file JSON theo cấu trúc này (xem examples/day-01.json).
export const LessonSchema = z.object({
  day: z.number().int().describe("Số thứ tự ngày trong series, ví dụ 12"),
  topic_fi: z.string().describe("Chủ đề bằng tiếng Phần Lan, ngắn gọn, ví dụ 'Lääkärissä'"),
  topic_vi: z.string().describe("Chủ đề bằng tiếng Việt, ví dụ 'Đi khám bác sĩ'"),
  level: z
    .enum(["perustaso", "keskitaso", "ylin taso"])
    .describe("Cấp độ YKI. Mặc định keskitaso (B1–B2, mức cần cho quốc tịch)"),
  exam_part: z
    .enum(["puhuminen", "kirjoittaminen", "tekstin ymmärtäminen", "puheen ymmärtäminen"])
    .describe("Phần thi YKI mà bài học này luyện"),
  hook_vi: z.string().describe("Câu mở đầu tiếng Việt gây tò mò, tối đa 12 từ"),
  items: z
    .array(
      z.object({
        fi: z.string().describe("Từ hoặc cụm từ tiếng Phần Lan, tối đa 4 từ"),
        vi: z.string().describe("Nghĩa tiếng Việt, ngắn gọn"),
        example_fi: z.string().describe("Câu ví dụ tiếng Phần Lan tự nhiên, tối đa 10 từ, có chứa đúng cụm 'fi'"),
        example_vi: z.string().describe("Dịch câu ví dụ sang tiếng Việt"),
      }),
    )
    .describe("Đúng 4 từ/cụm từ hữu ích nhất cho phần thi này"),
  tip_vi: z.string().describe("Một mẹo làm bài thi YKI cụ thể, tiếng Việt, tối đa 25 từ"),
  quiz: z.object({
    question_vi: z.string().describe("Câu hỏi tiếng Việt, ví dụ 'Điền từ đúng vào chỗ trống'"),
    sentence_fi: z.string().describe("Câu tiếng Phần Lan có đúng một chỗ trống viết là ___"),
    options: z.array(z.string()).describe("Đúng 3 lựa chọn ngắn"),
    answer_index: z.number().int().describe("Chỉ số (0, 1 hoặc 2) của đáp án đúng"),
    explanation_vi: z.string().describe("Giải thích ngắn vì sao đúng, tối đa 15 từ"),
  }),
  cta_vi: z.string().describe("Lời kêu gọi theo dõi kênh, tiếng Việt, tối đa 10 từ"),
});

export type Lesson = z.infer<typeof LessonSchema>;

// Kiểm tra thêm những ràng buộc mà JSON schema của structured outputs không diễn đạt được.
export function checkLesson(lesson: Lesson): string[] {
  const problems: string[] = [];
  if (lesson.items.length < 3 || lesson.items.length > 5) problems.push(`items cần 3–5 mục, đang có ${lesson.items.length}`);
  if (lesson.quiz.options.length !== 3) problems.push(`quiz.options cần đúng 3 lựa chọn`);
  if (lesson.quiz.answer_index < 0 || lesson.quiz.answer_index >= lesson.quiz.options.length)
    problems.push(`quiz.answer_index nằm ngoài khoảng`);
  if (!lesson.quiz.sentence_fi.includes("___")) problems.push(`quiz.sentence_fi phải chứa ___`);
  return problems;
}

// ---- Timeline: kết quả bước TTS, được truyền vào Remotion làm props ----

export type Voice = "fi" | "vi";

export type Clip = {
  id: string;
  text: string;
  voice: Voice;
  /** Đường dẫn trong thư mục public/ (dùng với staticFile), hoặc null nếu không có âm thanh. */
  audio: string | null;
  /** Thời lượng tính bằng giây (đo từ file âm thanh, hoặc ước tính). */
  seconds: number;
};

export type Scene =
  | { kind: "intro"; clips: Clip[] }
  | { kind: "item"; index: number; clips: Clip[] }
  | { kind: "tip"; clips: Clip[] }
  | { kind: "quiz"; clips: Clip[]; thinkSeconds: number }
  | { kind: "outro"; clips: Clip[] };

export type VideoProps = {
  lesson: Lesson;
  scenes: Scene[];
  channelName: string;
  /** Nhạc nền tuỳ chọn, đường dẫn trong public/ */
  music: string | null;
};
