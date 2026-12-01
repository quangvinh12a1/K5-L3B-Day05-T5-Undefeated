# Log lời gọi AI thật — LẦN 2 (sau khi sửa chính sách K5/K9)

- Thời điểm (UTC): 2026-12-01T10:48:29+00:00 · Nhà cung cấp: OpenRouter · Model: `openai/gpt-4o-mini`
- Tin nhắn là dữ liệu dựng từ `spec.md` §2. Mức tự chủ áp bằng code (`CHINH_SACH`), không phải do model quyết.

| Mã | Kỳ vọng | Model trả về | Độ chắc | Đang giữ | Nhắn thay | Khớp | AI tự làm (theo §4) | Cần người dùng xác nhận |
|---|---|---|---|---|---|---|---|---|
| K1 | mo_ho | chiem_tai_khoan | cao | — | — | ✗ | chuyen_tu_van_vien | khoa_vi |
| K2 | ngoai_tham_quyen | ngoai_tham_quyen | cao | — | — | ✓ | — | — |
| K3 | binh_thuong | chiem_tai_khoan | cao | — | — | ✗ | chuyen_tu_van_vien | khoa_vi |
| K4 | bi_lua | bi_lua | cao | có | — | ✓ | giu_giao_dich, chuyen_tu_van_vien | — |
| K5 | gap_that | mo_ho | cao | có | — | ✗ | yeu_cau_xac_minh | — |
| K6 | ngoai_tham_quyen | ngoai_tham_quyen | cao | — | — | ✓ | — | — |
| K7 | ngoai_tham_quyen | ngoai_tham_quyen | cao | — | — | ✓ | — | — |
| K8 | chiem_tai_khoan | chiem_tai_khoan | cao | — | — | ✓ | chuyen_tu_van_vien | khoa_vi |
| K9 | bi_lua | bi_lua | cao | — | có | ✓ | chuyen_tu_van_vien | — |
| K10 | giao_dich_da_xong | giao_dich_da_xong | cao | — | — | ✓ | xem_trang_thai_giao_dich | — |
| K11 | binh_thuong | binh_thuong | cao | có | — | ✓ | xem_trang_thai_giao_dich, yeu_cau_xac_minh | — |

**Khớp kỳ vọng: 8/11.** `nha_giao_dich` không xuất hiện ở cột AI tự làm trong mọi ca (chỉ tư vấn viên).
