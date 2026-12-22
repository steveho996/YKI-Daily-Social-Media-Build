# YKI Shorts — Content Media Team

Project: kênh short video **dạy ôn thi YKI (tiếng Phần Lan) bằng tiếng Anh** trên YouTube Shorts, TikTok, Facebook Reels.
Toàn bộ dữ liệu lưu tại `G:\My Drive\YKI Shorts\`. Quy chuẩn chung: [00_Brand/brand-bible.md](00_Brand/brand-bible.md).
Mã nguồn, kịch bản và review: GitHub https://github.com/steveho996/YKI-Daily-Facebook-Reel (video, `raw/` và ảnh frame chỉ lưu trên Drive, xem `.gitignore`). Dữ liệu Git nằm ngoài Drive tại `D:\YKI-git` để Drive không làm hỏng repo.

Kênh: **YKI Finnish Exam Prep**. Logo: `00_Brand/assets/logo/`.

## Team (agents trong `G:\My Drive\YKI Shorts\.claude\agents\` — mở Claude Code với thư mục làm việc `G:\My Drive\YKI Shorts` để dùng)

| # | Agent | Vai trò | Output chính |
|---|---|---|---|
| 1 | `content-planner` | Lên ý tưởng, kịch bản, lịch đăng, caption | `01_Planning/` |
| 2 | `motion-video-editor` | Edit spec, phụ đề SRT, motion graphics, render | `02_Production/` |
| 3 | `qa-reviewer` | Kiểm tra chất lượng & đồng nhất, feedback cho #1 và #2 | `03_QA/` |

## Quy trình (pipeline)

```
IDEA → SCRIPTED → [QA script] → EDITING → [QA video] → APPROVED → SCHEDULED → PUBLISHED
             ↑______ REVISION (feedback từ QA) ______↓
```

1. **Planner** viết kịch bản `01_Planning/scripts/YKI-###.md` + caption `01_Planning/captions/YKI-###.md`, cập nhật `content-calendar.csv` → status `SCRIPTED`.
2. **QA (gate 1)** duyệt kịch bản (độ chính xác tiếng Phần Lan, hook, độ dài, đúng series). Đạt → `READY_TO_EDIT`; không đạt → `REVISION_SCRIPT`.
3. **Editor** tạo `02_Production/edit-specs/YKI-###.md` + `02_Production/subtitles/YKI-###.srt`, (render vào `exports/` nếu có ffmpeg/phần mềm edit) → `QA_VIDEO`.
4. **QA (gate 2)** chấm theo `03_QA/qa-checklist.md`, ghi `03_QA/reviews/YKI-###_r<n>.md`. ≥ 85 điểm và không có lỗi "Critical" → `APPROVED`; ngược lại → `REVISION_EDIT`.
   - Sau khi `APPROVED`: copy MP4 bản mới nhất **thẳng vào** `G:\My Drive\YKI – Publish to Facebook\` (không để trong thư mục con), kèm file `.txt` cùng tên chứa caption Facebook Reels lấy từ `01_Planning/captions/`. Giữ bản gốc trong `exports/`; nếu có bản mới thì thay bản cũ trên Drive.
   - n8n workflow `YKI – Daily Facebook Reel` (https://finnishyki.app.n8n.cloud/workflow/tKEqj80euOjqi3Q4) tự đăng từ thư mục Drive này: T2–T6 18:00 giờ Phần Lan, từ 2027-01-04, mỗi lần 1 video có **số tập nhỏ nhất** (không đọc `content-calendar.csv`). Vì vậy: chỉ bỏ vào thư mục video đã sẵn sàng đăng, mỗi tập chỉ 1 phiên bản, luôn kèm `.txt` cùng tên. Đăng xong → `YKI/Posted`; không xác nhận được → `YKI/Rejected` (kiểm tra Page trước khi đăng lại). **Đã BẬT 2026-12-23** (YKI-001 đã đăng Facebook ngày đó; YKI-002 lên 2027-01-04, sớm hơn lịch 1 ngày làm việc; cần YKI-006 trước 18:00 ngày 2027-01-08).
5. **Planner** xếp lịch → `SCHEDULED`; sau khi đăng ghi link vào `04_Published/publish-log.csv` → `PUBLISHED`.

## Chạy trên cloud (Claude Code cloud / Linux)
- Mọi đường dẫn `G:\My Drive\YKI Shorts\...` trong CLAUDE.md và file agent = **thư mục gốc của repo**. Ổ `G:` không có trên cloud.
- Trước khi render: `bash 02_Production/tools/setup_cloud.sh` (cài ffmpeg, font Noto Color Emoji, thư viện Python; báo nếu dịch vụ giọng đọc bị chặn). Render: `cd 02_Production/tools && python3 yki_engine.py YKI-### --version N`.
- Emoji trên cloud là Noto, trên Windows là Segoe: bố cục giống nhau, chỉ hình emoji khác. YKI-001–005 render bằng Segoe.
- Clip giọng đọc (`raw/YKI-###_clips/*.mp3|json`) nằm trong git. Video trong `exports/` KHÔNG nằm trong git: render xong phải đưa MP4 + `.txt` lên thư mục Drive "YKI – Publish to Facebook" (id `1KvjeQ8qUf-1ngkaiG6E6hjkdskYY3DjW`) trước khi phiên cloud kết thúc, và kiểm tra dung lượng file sau khi tải lên.
- Không bao giờ ghi token hay mật khẩu vào repo.

## Quy tắc chung
- Mã video: `YKI-001`, `YKI-002`… tăng dần, không tái sử dụng.
- Không ai được sửa file của người khác: góp ý qua file review của QA.
- Mọi từ/câu tiếng Phần Lan phải được kiểm tra chính tả (ä/ö) và ngữ pháp trước khi qua gate.
- Thông tin thể lệ thi (lệ phí, ngày thi, điều kiện quốc tịch) phải ghi nguồn chính thức + ngày kiểm tra.

## Gọi team
- "Dùng content-planner lên kế hoạch 2 tuần tới"
- "Dùng motion-video-editor làm edit spec cho YKI-001"
- "Dùng qa-reviewer review YKI-001"
- "Chạy full pipeline cho tuần này" → lần lượt Planner → QA → Editor → QA.
