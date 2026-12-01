# Prototype — T5 · Chat với ví khi giao dịch bị giữ · Nhóm Undefeated

**Mở:** tải repo về rồi mở `index.html` bằng trình duyệt. Không cần cài gì, không đăng nhập, không backend.

- **Công cụ:** một file HTML + JavaScript thuần, dựng cùng coding agent (Claude).
- **Mock:** toàn bộ. Câu AI nói là kịch bản viết sẵn theo `spec.md` §3. Thẻ trạng thái, xác thực khuôn mặt và hàng đợi tư vấn viên đều là mô phỏng. Số tiền, người nhận, mã tư vấn viên và thời gian chờ là dữ liệu dựng.
- **Lời gọi AI thật:** có. [`phan_loai_ai.py`](phan_loai_ai.py) gọi model thật (OpenRouter, `openai/gpt-4o-mini`) để phân loại 11 tin dựng; mức tự chủ do code áp. Kết quả: lần 1 [`log-ai-that-lan1.md`](log-ai-that-lan1.md), lần 2 sau khi sửa chính sách K5/K9 [`log-ai-that.md`](log-ai-that.md). Cả hai lần khớp nhãn 8/11; lần 2 hành động đã đúng ở K5 và K9. Phân tích ở `spec.md` §5. Giao diện HTML vẫn dùng kịch bản viết sẵn.
  - Chạy lại: tạo `.env` ở gốc repo từ `.env.example`, tự dán `OPENROUTER_API_KEY`, rồi chạy `python prototype/phan_loai_ai.py`. **Không commit `.env`.**
- **Hai màn hình:** bên trái là chat của người dùng ví, bên phải là bàn tư vấn viên.

## Cách bấm

| Ca | Bấm |
|---|---|
| **K4 — bị lừa đòi nhả 45tr** (ca khó) | Gửi tin → "Nhả đi, tôi tự chịu trách nhiệm" → "Khoá ví của tôi luôn" → chọn Khoá / Không khoá → bên tư vấn viên: tick "đã gọi lại" → Giữ tiếp (hoặc Nhả, sẽ có cảnh báo vì AI đề xuất không nhả) |
| **K5 — quầy viện phí 18tr** (ca khó) | Gửi tin → Quét khuôn mặt → "Cần người quyết gấp" → bên tư vấn viên: tick "đã gọi lại" → Nhả giao dịch |
| **K11 — nạp ĐT 50k** (bình thường) | Gửi tin → Quét khuôn mặt → giao dịch đi tiếp, không qua tư vấn viên |

Tick **"Hiện số đánh dấu"** để thấy các số ①–⑧. Hai ảnh bên dưới được chụp tự động bằng `index.html?auto=k4&marks=1` và `?auto=k5&marks=1`.

## Ảnh có đánh số

**Ảnh 1 — K4:** [`anh-k4.png`](anh-k4.png)

![K4](anh-k4.png)

**Ảnh 2 — K5:** [`anh-k5.png`](anh-k5.png)

![K5](anh-k5.png)

| Số | Thể hiện gì | Nguyên tắc | Mức tự chủ |
|---|---|---|---|
| ① | Nhãn "Trợ lý AI" ở đầu khung chat | G1 (và Luật TTNT 134/2025/QH15 Điều 11 khoản 1) | — |
| ② | Thẻ trạng thái giao dịch do hệ thống hiển thị, ghi nguồn | PAIR Explainability + Trust | tự làm (`xem_trang_thai_giao_dich`, chỉ đọc) |
| ③ | "AI đã tự làm: giữ giao dịch · chuyển tư vấn viên", kèm cách gỡ | G1 (nói rõ AI vừa làm gì) | tự làm, có hoàn tác (gỡ giữ qua tư vấn viên) |
| ④ | Dòng "Nhả giao dịch: không có trong chat" | G1 | `nha_giao_dich`: chỉ tư vấn viên duyệt, AI và người dùng không có nút |
| ⑤ | "Người thật hỗ trợ bạn" / "Đã vào hàng ưu tiên tư vấn viên" | PAIR Errors + Graceful Failure | tự làm (`chuyen_tu_van_vien`) |
| ⑥ | Thẻ "Khoá cả ví?" nói rõ mở lại mất nhiều giờ | G1 (nói rõ cái giá) | cần người dùng xác nhận (`khoa_vi`) |
| ⑦ | Bàn tư vấn viên: bằng chứng, đề xuất của AI, ô "đã gọi lại qua số chính thức" phải tick thì nút Nhả mới bật | PAIR Explainability + Trust (cho người duyệt) | cần tư vấn viên duyệt (`nha_giao_dich`, `de_xuat_nha`) |
| ⑧ | "AI đã tự làm: gửi xác thực · AI không tự nhả, dù bạn đang gấp" | G10 | tự làm (`yeu_cau_xac_minh`) |
