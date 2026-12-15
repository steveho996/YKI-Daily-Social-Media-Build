import Anthropic from "@anthropic-ai/sdk";
import { betaZodOutputFormat } from "@anthropic-ai/sdk/helpers/beta/zod";
import { LessonSchema, checkLesson, type Lesson } from "../src/schema";

const SYSTEM = `Bạn là giáo viên tiếng Phần Lan giàu kinh nghiệm luyện thi YKI (Yleiset kielitutkinnot) cho người Việt.
Bạn soạn nội dung cho một video ngắn dọc (YouTube Shorts / Reels, khoảng 45–60 giây) trong series "học YKI mỗi ngày".

Yêu cầu nội dung:
- Tiếng Phần Lan phải chuẩn, tự nhiên, đúng ngữ pháp và đúng biến cách; ưu tiên ngôn ngữ dùng thật trong đời sống và trong bài thi YKI.
- Chọn từ/cụm từ thực sự hữu ích cho phần thi được nêu, phù hợp cấp độ.
- Câu ví dụ ngắn (tối đa 10 từ) để đọc kịp trong video, và chứa đúng cụm từ đang học.
- Nghĩa tiếng Việt ngắn, dễ hiểu, không dịch word-by-word.
- Câu hỏi quiz kiểm tra đúng điểm ngữ pháp/từ vựng của bài; 3 lựa chọn đều hợp lý, chỉ một đáp án đúng.
- Mẹo thi phải cụ thể, thực tế (cách làm bài, lỗi hay gặp), không chung chung.
- Không dùng emoji. Giọng văn thân thiện, gọn.`;

export type GenerateOptions = {
  topic: string;
  day: number;
  level?: Lesson["level"];
  examPart?: Lesson["exam_part"];
  model?: string;
};

export async function generateLesson(opts: GenerateOptions): Promise<Lesson> {
  const client = new Anthropic();
  const parts = [
    `Ngày ${opts.day} của series.`,
    `Chủ đề: ${opts.topic}`,
    `Cấp độ: ${opts.level ?? "keskitaso"}.`,
    opts.examPart ? `Phần thi: ${opts.examPart}.` : "Tự chọn phần thi phù hợp nhất với chủ đề.",
    "Soạn bài học theo đúng cấu trúc JSON được yêu cầu, với đúng 4 mục trong items và đúng 3 lựa chọn trong quiz.",
  ];

  let feedback = "";
  for (let attempt = 1; attempt <= 2; attempt++) {
    const response = await client.beta.messages.parse({
      model: opts.model ?? "claude-opus-5-5",
      max_tokens: 16000,
      betas: ["server-side-fallback-2026-07-01"],
      fallbacks: "default",
      output_config: { effort: "medium", format: betaZodOutputFormat(LessonSchema) },
      system: SYSTEM,
      messages: [{ role: "user", content: parts.join("\n") + feedback }],
    });

    if (response.stop_reason === "refusal") {
      throw new Error(`Claude từ chối tạo bài học: ${response.stop_details?.explanation ?? "không rõ lý do"}`);
    }
    if (response.stop_reason === "max_tokens") {
      throw new Error("Câu trả lời bị cắt do max_tokens");
    }
    const lesson = response.parsed_output;
    if (!lesson) throw new Error("Không đọc được JSON bài học từ câu trả lời");

    lesson.day = opts.day;
    const problems = checkLesson(lesson);
    if (problems.length === 0) return lesson;
    if (attempt === 2) throw new Error(`Bài học không hợp lệ: ${problems.join("; ")}`);
    feedback = `\n\nLần trước bài học có lỗi, hãy sửa: ${problems.join("; ")}.`;
  }
  throw new Error("unreachable");
}
