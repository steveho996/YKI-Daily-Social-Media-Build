# YKI mỗi ngày: tự động tạo video Shorts học tiếng Phần Lan

Gõ chủ đề → Claude soạn bài → tạo giọng đọc Phần Lan + Việt → Remotion dựng video motion dọc 1080×1920 (~50–60 giây), kèm sẵn tiêu đề, mô tả, hashtag để đăng.

```
"Đi khám bác sĩ"
   │  Claude API (claude-opus-5-5, structured output)
   ▼
lesson.json  ── 4 từ/cụm từ + câu ví dụ + mẹo thi + quiz
   │  edge-tts (giọng fi-FI-NooraNeural, vi-VN-HoaiMyNeural)
   ▼
public/audio/day-XX/*.mp3   (đo thời lượng thật để khớp hình với tiếng)
   │  Remotion (React)
   ▼
out/day-XX/video.mp4 + caption.txt
```

## Cấu trúc một video

| Cảnh | Nội dung | Giọng đọc |
|---|---|---|
| Mở đầu | Ngày N · chủ đề FI/VI · cấp độ · phần thi · câu hook | Việt |
| Từ 1–4 | Từ Phần Lan → nghĩa Việt → câu ví dụ (từ đang học được tô màu) | Phần Lan → Việt → Phần Lan |
| Mẹo thi | "VINKKI": một mẹo làm bài YKI | Việt |
| Quiz | Câu có chỗ trống, 3 lựa chọn, đếm ngược 3 giây, hiện đáp án + giải thích | Việt + Phần Lan |
| Kết | Kêu gọi đăng ký kênh | Việt |

## Cài đặt (một lần)

Cần: **Node.js 20+**, **Python 3** (cho giọng đọc).

```bash
cd yki-video
npm install
pip install edge-tts          # giọng đọc Microsoft Edge, miễn phí

# Đăng nhập Claude API (chọn 1):
ant auth login                # đăng nhập bằng trình duyệt (tài khoản Claude Console)
# hoặc: export ANTHROPIC_API_KEY=sk-ant-...   (tạo key tại console.anthropic.com)
```

Lần render đầu tiên, Remotion tự tải trình duyệt headless của nó (chỉ một lần).

## Dùng

```bash
# 1) Gõ chủ đề → ra video
npm run make -- --topic "Đi khám bác sĩ" --day 4

# 2) Tạo cả tuần theo kế hoạch 30 ngày có sẵn
npm run make -- --plan topics/yki-30-days.csv --from 1 --to 7

# 3) Chỉ soạn bài (lesson.json) để xem/sửa trước, chưa render
npm run make -- --plan topics/yki-30-days.csv --from 1 --to 30 --lesson-only

# 4) Render từ file bài học đã sửa tay (không gọi Claude)
npm run make -- --lesson out/day-04/lesson.json

# 5) Xem trước và chỉnh giao diện trực tiếp trong trình duyệt
npm run studio
```

Kết quả nằm trong `out/day-XX/`:
- `video.mp4`: video để đăng YouTube Shorts / TikTok / Reels
- `lesson.json`: nội dung bài học (sửa được rồi render lại bằng `--lesson`)
- `caption.txt`: tiêu đề + mô tả + hashtag

### Tuỳ chọn

| Tuỳ chọn | Ý nghĩa | Mặc định |
|---|---|---|
| `--topic "..."` | Chủ đề (tiếng Việt hoặc Phần Lan) | |
| `--day N` | Số ngày trong series | 1 |
| `--level` | `perustaso` / `keskitaso` / `ylin taso` | `keskitaso` |
| `--part` | `puhuminen` / `kirjoittaminen` / `tekstin ymmärtäminen` / `puheen ymmärtäminen` | Claude tự chọn |
| `--plan file.csv --from A --to B` | Tạo hàng loạt theo kế hoạch | |
| `--lesson file.json` | Dùng bài học có sẵn | |
| `--tts edge\|espeak\|none` | Giọng đọc. `espeak` chạy offline nhưng giọng máy; `none` là video không tiếng | `edge` |
| `--channel "Tên kênh"` | Tên kênh hiện trên video | `YKI mỗi ngày` |
| `--music nhac.mp3` | Nhạc nền (âm lượng nhỏ, lặp lại). Chỉ dùng nhạc bạn có quyền dùng | không |
| `--lesson-only` | Chỉ soạn bài, không render | |
| `--model` | Model Claude | `claude-opus-5-5` |

Biến môi trường để đổi giọng: `YKI_VOICE_FI` (ví dụ `fi-FI-HarriNeural` giọng nam), `YKI_VOICE_VI` (ví dụ `vi-VN-NamMinhNeural`), `YKI_RATE_FI` (tốc độ đọc Phần Lan, mặc định `-12%`).

## Tuỳ biến

- **Giao diện, màu, hiệu ứng:** `src/YkiShort.tsx` (bảng màu `C` ở đầu file). Chạy `npm run studio` để xem thay đổi ngay.
- **Nhịp video (khoảng nghỉ, thời gian đếm ngược):** `src/timing.ts`, `src/silent.ts`.
- **Cách Claude soạn bài (giọng văn, độ khó):** lời nhắc `SYSTEM` trong `scripts/generate-lesson.ts`.
- **Cấu trúc bài học:** `src/schema.ts`.
- **Kế hoạch chủ đề:** `topics/yki-30-days.csv` (không dùng dấu phẩy trong ô).

## Lưu ý trước khi đăng

- **Kiểm tra lại tiếng Phần Lan** trong `lesson.json` trước khi đăng, nhất là những tuần đầu. Claude viết khá chuẩn nhưng vẫn có thể sai, mà kênh dạy tiếng thì cần chính xác.
- **YouTube:** nội dung kiểu này được kiếm tiền nếu có giá trị giáo dục thật. Đừng đăng hàng loạt video gần như giống hệt nhau; nên thỉnh thoảng thêm giọng thật của bạn hoặc cảnh quay ở Phần Lan.
- **Chi phí Claude:** mỗi bài là một lần gọi API ngắn, chỉ tốn vài xu USD. Giọng edge-tts và Remotion miễn phí cho cá nhân (Remotion yêu cầu giấy phép trả phí với công ty từ 4 người trở lên).
- Font Be Vietnam Pro (giấy phép OFL) được đóng gói sẵn trong `public/fonts`, nên render không cần mạng.
