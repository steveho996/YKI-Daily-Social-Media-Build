# Brand Bible — YKI Shorts

Đây là "nguồn sự thật duy nhất" (single source of truth) cho cả team. Mọi video phải tuân theo file này. QA chấm điểm dựa trên file này. Muốn thay đổi quy chuẩn → sửa file này trước, ghi vào Changelog cuối file.

---

## 1. Kênh & định vị

| Mục | Nội dung |
|---|---|
| Tên kênh | **YKI Finnish Exam Prep** (đã chốt) |
| Ngôn ngữ giảng dạy | English (giải thích) + Finnish (nội dung học) |
| Khán giả | Người nước ngoài ở Phần Lan / sắp sang Phần Lan, ôn YKI chủ yếu **keskitaso (level 3–4, ~B1–B2)** cho quốc tịch / việc làm; phụ: perustaso |
| Lời hứa | "Pass YKI faster — one short lesson a day." *(đổi từ "45-second" theo P8: video thực tế 44–49s)* |
| Giọng điệu | Thân thiện, rõ ràng, tự tin, hơi hài hước. Không hàn lâm. Nói như một người thầy đã giúp nhiều người đỗ. |
| Tuyệt đối tránh | Tự nhận là kênh chính thức của OPH/YKI; hứa "đảm bảo đỗ"; dùng đề thi thật có bản quyền; thông tin lệ phí/ngày thi chưa kiểm chứng |

**Kiến thức nền YKI** (Planner phải kiểm chứng lại trên nguồn chính thức oph.fi / yki trước khi đăng thông tin thể lệ, vì thể lệ có thể thay đổi):
- 4 phần thi (tên chính thức theo oph.fi): **Reading** (tekstin ymmärtäminen), **Listening** (puheen ymmärtäminen), **Writing** (kirjoittaminen), **Speaking** (puhuminen). Tên kỳ thi: **Yleiset kielitutkinnot (YKI)**.
- 3 cấp: perustaso (1–2), keskitaso (3–4), ylin taso (5–6).

## 2. Content pillars (các series cố định)

| Mã | Series | Mục tiêu | Tỷ trọng |
|---|---|---|---|
| SPK | **Speaking Simulator** — câu hỏi kiểu YKI + câu trả lời mẫu | Luyện phản xạ nói | 25% |
| WRT | **Writing Templates** — mẫu email/tin nhắn/ý kiến | Viết đúng format | 20% |
| MST | **Common Mistakes** — lỗi người học hay mắc | Sửa lỗi, dễ viral | 20% |
| VOC | **YKI Words** — từ vựng theo chủ đề thi (asuminen, työ, terveys…) | Từ vựng | 15% |
| LST | **Listening Challenge** — nghe & chọn đáp án | Tương tác (comment) | 10% |
| INF | **YKI Explained** — thể lệ, cách chấm, mẹo phòng thi | Niềm tin, SEO | 10% |

## 3. Quy cách kỹ thuật

| Thông số | Giá trị |
|---|---|
| Khung hình | 9:16, **1080×1920** |
| FPS | 30 |
| Độ dài | 25–60s (**mục tiêu 35–50s**). Kịch bản: VO **85–95 từ** (đo thực tế ≈ 0.43–0.49s video / 1 từ VO với giọng cố định) |
| Xuất file | MP4, H.264, AAC 48kHz, ~12–16 Mbps |
| Loudness | **-14 LUFS** integrated, peak ≤ -1 dBTP. Được dùng limiter (~3–4 dB) để đạt mức này |
| **Kiểm tra nghe (bắt buộc)** | Trước khi chuyển `SCHEDULED`, **một người thật** phải nghe video trên loa điện thoại + tai nghe: không méo/rè/"bơm" âm ở từ Finnish, SFX không to hơn giọng. Ghi kết quả vào Render notes của edit spec |
| Nhạc nền | **Không bắt buộc.** Nếu dùng: -24 đến -28 LU dưới giọng; tắt/ducking khi có từ Finnish đang được đọc |
| Tên file | `YKI-###_<SERIES>_<slug>_v<n>.mp4` — vd `YKI-007_MST_minulla-on_v2.mp4` |

### Safe zone (dùng chung cho cả 3 nền tảng)
- Trên: chừa **250px** (thanh trạng thái / tên tài khoản)
- Dưới: chừa **480px** (caption, nút TikTok/Reels)
- Phải: chừa **160px** (nút like/comment/share)
- Trái: chừa **60px**
- → Vùng an toàn cho chữ quan trọng: x 60–920, y 250–1440
- **Chuyển động:** trạng thái đứng yên và giữ (kể cả hiệu ứng "pulse") phải nằm hoàn toàn trong safe zone, tính cả nền thẻ. Chỉ chuyển cảnh vào/ra ≤ 0.25s được phép vượt mép. Độ phóng "pop"/"pulse" tối đa 1.02.

## 4. Nhận diện hình ảnh

### Màu
| Vai trò | Hex | Dùng cho |
|---|---|---|
| Primary (Finnish blue) | `#0B3D91` | Nền thẻ tiêu đề, khung |
| Background | `#F7F9FC` | Nền chính |
| Text | `#111827` | Chữ chính trên nền sáng |
| **Finnish word highlight** | `#FFD23F` (nền) + chữ `#111827` | MỌI từ/câu tiếng Phần Lan |
| Correct | `#16A34A` | ✅ câu đúng |
| Wrong | `#DC2626` | ❌ câu sai (gạch ngang) |

### Logo
File trong `00_Brand/assets/logo/` (nguồn: `build_logo.py`, xuất PNG: `render.sh`):
- `yki-logo-avatar` (800×800, nền xanh) → ảnh đại diện YouTube / TikTok / Facebook
- `yki-logo-mark` (nền trong suốt) → watermark góc trên phải, opacity 70%
- `yki-logo-horizontal` → banner, end card, thumbnail
- `yki-facebook-cover` (1640×720) → ảnh bìa trang Facebook; logo nằm trong vùng an toàn giữa 1280×624
- Không đổi màu, không kéo giãn, không xoay thêm.

### Font
- Tiêu đề / hook: **Montserrat ExtraBold**, 88–110px — file `00_Brand/assets/fonts/Montserrat-ExtraBold.ttf`
- Phụ đề / chữ trong thẻ: **Inter Display Bold** (Inter 4, wght 700, opsz 32), 58–64px cho phụ đề, viền đen 6px hoặc box nền 80% opacity — file `00_Brand/assets/fonts/Inter-Bold.ttf`. Không đổi sang bản Inter "text" (opsz 14): rộng hơn ~5%, làm lệch xuống dòng.
- Emoji: Segoe UI Emoji; 🇫🇮 và keycap vẽ thành hình.
- Không dùng quá 2 font.

### Bố cục cố định của mỗi video
1. **Hook (≤ 4.0s)**: chữ lớn giữa màn hình **từ 0.0s** (word-pop) + giọng nói. Vấn đề/câu hỏi phải được nói ra trước **~2s**; VO ≤ 10 từ (mục tiêu ≤ 8). Không dùng số liệu không có nguồn (vd "90% of…"). Lời hứa thời gian ("in 40 seconds") phải đúng với phần dạy (từ hết hook đến đầu recap).
2. **2–5s — Series tag**: góc trên trái, pill màu primary: `COMMON MISTAKES #7`
3. **Body**: tối đa **3 ý**, mỗi ý ≤ 10s. Từ Finnish luôn highlight vàng + có phiên âm/nghĩa tiếng Anh.
4. **Recap / Quiz** (**3–8s**; tối đa 10s khi câu đố dạy thêm 1 từ): tóm 1 dòng hoặc câu hỏi cho comment.
5. **CTA** (2s cuối): "Follow for daily YKI prep 🇫🇮" — cùng 1 câu, cùng vị trí ở mọi video.
6. Logo/watermark: góc trên phải trong safe zone, opacity 70%. **Ẩn từ lúc bắt đầu CTA** vì end card đã có logo ngang.

### Minh họa hoạt hình (lớp tùy chọn) — duyệt sau pilot YKI-002 v6
Tham khảo mẫu: `02_Production/exports/YKI-002_MST_minulla-on-kylma_v6.mp4`. Engine: `02_Production/tools/yki_illus.py` (bật theo từng episode).
1. **Mục đích:** tối đa 1 cảnh / 1 ý dạy. Cảnh phải minh họa đúng nghĩa của thẻ chữ đi cùng; không trang trí suông; không bao giờ vẽ thứ mà quy tắc trong video nói là KHÔNG áp dụng.
2. **Vị trí:** đặt ngay cạnh thẻ của nó (dưới, hoặc trên nếu thẻ ở trên cùng), cách **20–40px**, đo trên phần hình vẽ thật ở khung hình giữ (không đo mép ô dành sẵn). Chấp nhận tới **60px** nếu cảnh nằm giữa một dải cao hơn và không có gì xen giữa nó với thẻ; cảnh hook chấp nhận tới **100px** dưới chữ hook. Từ YKI-004: hình được **căn sát mép trên** của ô, để đạt 20–40px ngay từ lần render đầu. Cách thẻ, phụ đề, pill, watermark, chữ hook ≥ 20px **ở mọi khung hình** (kể cả lúc vào/ra, tuyết rơi…). Luôn nằm trong safe zone, không có ngoại lệ chuyển cảnh. Không đặt ở dải trên cạnh watermark.
3. **Kích thước:** vật chính ≥ 140px. Nếu chỗ trống cạnh thẻ < 180px thì bỏ cảnh đó. Ngoại lệ "nhắc lại": cảnh chỉ dùng lại ký hiệu đã xuất hiện lớn trước đó trong video được dùng dải ≥ 150px, vật chính ≥ 110px.
4. **Màu:** xanh brand cho cấu trúc; xanh lá/đỏ chỉ cho dấu ✓/✗; xanh băng cho lạnh, cam ấm cho nóng, xám slate làm nền. **Không bao giờ dùng `#FFD23F`**, không vẽ mảng vàng. Emoji giữ màu gốc nhưng không nằm trong thẻ và cách hộp chữ Phần Lan vàng ≥ 20px.
5. **Phong cách & bộ ký hiệu cố định:** hình phẳng không viền + emoji Segoe, tối đa 3 emoji/cảnh, không chữ (trừ ký hiệu đơn ?, Z, ❄).
   - **Mascot** (mặt 🥶 + áo khoác navy + khăn cam) = "có cảm giác / Minulla on…"
   - **Mặt trong khối băng** = "LÀ như vậy / Minä olen…"
   - **Người học** (áo khoác navy, cổ trắng, KHÔNG khăn) = người xem / người trung tính. Mặt emoji thể hiện cảm xúc và phải khớp emoji trên thẻ. Không đặt cạnh ✓/✗ để diễn tả cảm giác trong bài dạy mẫu câu.
   - **Kỳ thi:** tờ bài thi (đầu trang navy + các dòng trả lời) = kỳ thi YKI; chứng chỉ + con dấu = chính thức; cờ 🇫🇮 = Phần Lan / tiếng Phần Lan; 📖 🎧 ✍️ 🗣️ = Đọc / Nghe / Viết / Nói.
   - **Âm thanh & lời nói:** sóng âm đi **vào** = nghe, đi **ra** = nói. Bong bóng nói (nền nhạt, không có 3 chấm) = nói thành tiếng; bong bóng gõ chữ (navy, 3 chấm) = viết bình luận.
   - **Nhà ở & nơi chốn:** ngôi nhà = nhà / koti; tòa chung cư = nơi bạn sống (các cửa sổ sáng cạnh nhau = một căn hộ); ghim bản đồ = địa điểm / thành phố này; **thành phố = một nhóm tòa nhà**, không bao giờ chỉ một tòa.
   - **Trái tim cam** (không dùng đỏ) = thích / pitää. **Mảnh ghép khớp nhau** = liên từ nối hai vế (koska).
   - Mỗi khái niệm chỉ vẽ một kiểu trong cả kênh (vd băng = khối băng vẽ, không dùng 🧊).
6. **Chuyển động:** vào 0.33s (scale 0.90→1.00) bắt đầu đúng từ khóa trong VO; ra 0.20s kết thúc đúng lúc đổi ý. Scale cả lớp ≤ 1.00, pop chi tiết ≤ 1.02. Chuyển động nền ≤ 1.1Hz, ≤ 7px. Rung nhanh (run, lắc) ≤ ±3px và dịu xuống ≤ ±1px khi đang đọc từ Phần Lan trọng tâm. Không thêm SFX.
7. **Bằng chứng Editor → QA:** kiểm tra chồng lấn + safe zone từng khung hình; contact sheet (1 khung giữ + 1 khung giữa chuyển động mỗi cảnh); nếu render lại video đã duyệt: pixel diff chứng minh không đổi gì ngoài vùng minh họa + âm thanh giống hệt.

### Emoji & màu vàng
- Emoji không có glyph trên hệ thống (🇫🇮, 1️⃣2️⃣3️⃣) được vẽ thành hình đồ họa giống emoji; file `.srt` và caption giữ emoji Unicode.
- **Hộp chữ vàng chỉ dành cho tiếng Phần Lan.** Ô màu vàng trên đồ họa không phải chữ chỉ được dùng khi nó gắn với một thuật ngữ Phần Lan trên cùng thẻ.

## 5. Phụ đề (subtitle)
- Burn-in (hardsub) cho mọi video + giữ file `.srt` đi kèm.
- **Ngoại lệ burn-in:** dòng hook (chữ word-pop đã thay phụ đề) và dòng CTA (end card đã có cùng chữ) không burn phụ đề dưới; cả hai vẫn có trong `.srt`.
- Tối đa **2 dòng**, **≤ 32 ký tự/dòng**, mỗi khối 1–3s.
- **Độ rộng:** mỗi dòng (cả box nền) phải nằm trong x 60–920 ở cỡ **58–64px**. Quá rộng → xuống dòng lại trước; **không bao giờ thu nhỏ dưới 58px**.
- Tiếng Anh: chữ trắng. **Tiếng Phần Lan: chữ trên nền vàng `#FFD23F`**.
- Dấu ä, ö, å phải hiển thị đúng (kiểm tra font).
- Đồng bộ lệch tối đa ±100ms so với giọng.
- Kiểu "word pop" (từng cụm 2–4 từ) cho hook; khối câu bình thường cho body.

## 6. Âm thanh / giọng
### Giọng AI (cố định cho mọi video — không đổi)
| Phần | Voice | Thông số |
|---|---|---|
| Lời giảng tiếng Anh | **Microsoft Azure Neural — `en-US-AvaMultilingualNeural`** (nữ, ấm, rõ, tự nhiên) — **đã duyệt qua bản nghe thử** | rate `+0%`, pitch `+0Hz` |
| Từ/câu tiếng Phần Lan | **`fi-FI-NooraNeural`** (giọng bản xứ, phát âm chuẩn) | rate `-15%` |
| Dự phòng (nếu cần giọng nam) | `en-US-AndrewMultilingualNeural` + `fi-FI-HarriNeural` | chỉ dùng cho series riêng, không trộn |

- Lý do chọn: Ava dễ nghe, tốc độ vừa phải, hợp nội dung giáo dục; tiếng Phần Lan **luôn** do giọng bản xứ Noora đọc để người học nghe đúng phát âm (không để giọng tiếng Anh đọc từ Phần Lan).
- **"YKI" luôn đọc như một từ tiếng Phần Lan [yki], không đánh vần Y-K-I** (yêu cầu của chủ kênh 2026-12-23). Engine tự xử lý trong lời Ava (`02_Production/tools/yki_say.py`); chữ trên màn hình và phụ đề vẫn là "YKI".
- Công cụ tạo: thư viện `edge-tts` (miễn phí) hoặc Azure Speech. Editor ghép từng đoạn EN/FI theo thứ tự kịch bản, lưu `02_Production/raw/YKI-###_vo.wav`.
- Từ Finnish trọng tâm đọc 2 lần, nghỉ 0.4s giữa 2 lần.
- SFX cố định: "pop" khi hiện từ mới, "ding" khi đáp án đúng, "buzz" khi sai. Không dùng SFX khác.

## 7. Caption & hashtag (theo nền tảng)
| Nền tảng | Độ dài caption | Hashtag |
|---|---|---|
| TikTok | 1–2 câu + câu hỏi | 3–5: `#YKI #learnfinnish #suomi #finnishlanguage` + 1 chủ đề |
| YouTube Shorts | Tiêu đề ≤ 60 ký tự có từ khóa "YKI"/"Finnish"; mô tả 1–2 dòng | `#Shorts #YKI #LearnFinnish` |
| Facebook Reels | 2–3 câu, giọng cộng đồng, kêu gọi share | 2–3 hashtag |

## 8. Lịch đăng
- Mặc định **1 video/ngày, 5 ngày/tuần** (T2–T6), cùng video đăng cả 3 nền tảng.
- Giờ đăng (giờ Phần Lan, EET/EEST): **07:30** hoặc **18:00**.
- Batch: làm trước tối thiểu **7 ngày** (buffer 1 tuần).

---
## Changelog
- 2026-12-16 — v1.0 khởi tạo.
- 2026-12-16 — Thêm logo v1 (avatar, mark, horizontal).
- 2026-12-16 — Chốt tên kênh "YKI Finnish Exam Prep"; chốt giọng AI (Ava Multilingual + Noora cho tiếng Phần Lan).
- 2026-12-16 — Duyệt giọng Ava sau nghe thử (mẫu: 02_Production/raw/voice-test/voice-test_A_Ava-female.mp3).
- 2026-12-16 — Sửa tên chính thức các phần thi YKI (tekstin / puheen ymmärtäminen) theo QA YKI-001 r1.
- 2026-12-18 — **v1.1** áp dụng 9 đề xuất QA sau pilot YKI-001–003: P1 hook ≤ 4s; P2 recap 3–8s; P3 độ rộng phụ đề 58–64px; P4 ngoại lệ burn-in hook/CTA; P5 ẩn watermark ở end card; P6 nhạc nền không bắt buộc; P7 limiter + kiểm tra nghe bắt buộc; P8 mục tiêu 35–50s, VO 85–95 từ, lời hứa đổi thành "one short lesson a day"; P9 safe zone khi chuyển động. Thêm quy tắc emoji & màu vàng.
- 2026-12-19 — **v1.2**: chốt file font (Montserrat ExtraBold, Inter Display Bold); thêm mục "Minh họa hoạt hình" (P12 + ngoại lệ nhắc lại) sau khi chủ kênh duyệt phong cách YKI-002 v6.
- 2026-12-21 — **v1.3**: P13 khoảng cách minh họa đo trên hình vẽ thật (20–40px; chấp nhận ≤ 60px, hook ≤ 100px), căn sát mép trên từ YKI-004; P14 bổ sung bộ ký hiệu cố định (người học, kỳ thi, âm thanh, nhà ở, trái tim, mảnh ghép).
- 2026-12-23 — Thêm ảnh bìa Facebook (yki-facebook-cover).
