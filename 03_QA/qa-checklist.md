# QA Checklist — YKI Shorts

Severity: **C** = Critical (tự động FAIL) · **M** = Major · **m** = Minor. PASS = ≥ 85/100 và 0 Critical.

## Gate 1 — Script & captions

### A. Educational accuracy (30)
- [ ] C — Mọi từ/câu tiếng Phần Lan đúng chính tả, đủ ä/ö
- [ ] C — Ngữ pháp đúng (cách/case, chia động từ, trật tự từ), tự nhiên với người bản xứ
- [ ] C — Thông tin thể lệ YKI có nguồn chính thức + ngày kiểm tra; không bịa số
- [ ] C — Không dùng đề thi thật có bản quyền; không tự nhận là kênh chính thức
- [ ] M — Nghĩa tiếng Anh chính xác; ví dụ đúng trình độ đã ghi
- [ ] M — Không còn mục [VERIFY] mở

### B. Hook & retention (15)
- [ ] M — Hook: chữ trên màn hình từ 0.0s, vấn đề được nói trước ~2s, VO ≤ 10 từ (mục tiêu ≤ 8), toàn bộ ≤ 4s
- [ ] M — Lời hứa ở hook được giải quyết trong video
- [ ] m — Có "nhịp": đổi hình/chữ ít nhất mỗi 2–3s

### C. Structure & clarity (10)
- [ ] M — Đúng bố cục: Hook → Series tag → ≤3 ý → Recap/Quiz → CTA
- [ ] M — VO 85–95 từ (video ≈35–50s), không quá 60s; recap 3–8s (≤10s nếu quiz dạy thêm từ)
- [ ] m — Mỗi dòng có on-screen text tương ứng, ≤ 32 ký tự/dòng

### G. Captions (5)
- [ ] M — Có đủ 3 phiên bản TikTok / YouTube / Facebook
- [ ] m — Tiêu đề YouTube ≤ 60 ký tự, có "YKI" hoặc "Finnish"
- [ ] m — Hashtag đúng số lượng theo Brand Bible; có câu hỏi tương tác

## Gate 2 — Video / Edit spec / SRT

### D. Brand consistency (15)
- [ ] M — Font, màu, size đúng Brand Bible
- [ ] M — Series tag, watermark, CTA cùng vị trí & câu chữ như các video trước
- [ ] M — Chỉ dùng SFX pop / ding / buzz
- [ ] m — Animation in/out thống nhất

### E. Subtitles (15)
- [ ] C — File SRT hợp lệ (đánh số, timecode, không chồng lấn)
- [ ] M — ≤ 2 dòng, ≤ 32 ký tự/dòng, mỗi khối 1–3s
- [ ] M — Tiếng Phần Lan được highlight vàng; ä/ö hiển thị đúng
- [ ] M — Khớp giọng ±100ms (khi đã có audio)
- [ ] M — Nội dung phụ đề khớp 100% với kịch bản đã duyệt

### F. Technical (10)
- [ ] C — Không có chữ ngoài safe zone (x 60–920, y 250–1440)
- [ ] C — Độ dài 25–60s; có CTA cuối
- [ ] M — 1080×1920, 30fps, H.264/AAC
- [ ] M — Loudness ≈ -14 LUFS, peak ≤ -1 dBTP; nhạc không lấn giọng
- [ ] M — Đã có kết quả kiểm tra nghe của người thật (loa điện thoại + tai nghe) trước khi SCHEDULED
- [ ] M — Phụ đề 58–64px, nằm trong x 60–920; pop/pulse ≤ 1.02 và không vượt safe zone khi đứng yên
- [ ] m — Tên file đúng quy ước, version tăng dần
