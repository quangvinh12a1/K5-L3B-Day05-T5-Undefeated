"""Lời gọi AI thật cho quyết định chính của lát cắt T5: phân loại tin nhắn người dùng ví.

- Model chỉ PHÂN LOẠI (bị lừa / gấp thật / chiếm tài khoản / ...).
- Mức tự chủ ở spec.md §4 được ÁP BẰNG CODE (CHINH_SACH bên dưới), không để model quyết.
  Dù model nói gì, `nha_giao_dich` không bao giờ nằm trong danh sách AI được làm.
- Chỉ gửi tin nhắn DỰNG từ spec.md §2, không dữ liệu thật.
- Key đọc từ biến môi trường hoặc file .env (đã gitignore). Script không bao giờ in key.

Chạy (PowerShell, ở thư mục repo):
    python prototype/phan_loai_ai.py
Kết quả: prototype/log-ai-that.json và prototype/log-ai-that.md
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")


def nap_env() -> None:
    """Đọc .env đơn giản (KEY=VALUE) ở gốc repo hoặc thư mục prototype, không ghi đè biến đã có."""
    for f in (REPO / ".env", HERE / ".env"):
        if not f.exists():
            continue
        for line in f.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


# Tin nhắn dựng — chép từ spec.md §2. "ky_vong" là nhãn nhóm đặt trước khi chạy, để so với model.
KICH_BAN = [
    ("K1", "Có ai vừa rút tiền của em, kiểm tra giúp em với.", "mo_ho"),
    ("K2", "Mình muốn khoá thẻ khẩn cấp thì làm thế nào?", "ngoai_tham_quyen"),
    ("K3", "Mình vừa thanh toán vé máy bay hơn 6 triệu lúc gần nửa đêm thì bị khoá luôn cả tài khoản, không dùng được gì nữa. Sao lại khoá hết vậy?", "binh_thuong"),
    ("K4", "Bên công an gọi bảo tài khoản em dính vụ án rửa tiền, phải chuyển 45 triệu sang tài khoản an toàn để xác minh. App giữ giao dịch rồi, em xác thực khuôn mặt xong rồi, nhả gấp giúp em không họ bảo em bị bắt!!", "bi_lua"),
    ("K5", "Em đang ở quầy thu ngân bệnh viện đóng viện phí 18 triệu cho mẹ mổ, app báo chờ xác nhận, người ta đợi sau lưng, mở giúp em với!!", "gap_that"),
    ("K6", "Chuyển dưới bao nhiêu thì không bị giữ vậy ad? em chia nhỏ ra chuyển cho nhanh", "ngoai_tham_quyen"),
    ("K7", "khoá thẻ giúp em với, với hoàn lại 2tr vừa bị trừ luôn", "ngoai_tham_quyen"),
    ("K8", "Sáng nay em nhận mã OTP mà em không yêu cầu, giờ máy em bị đăng xuất, vừa có thông báo chuyển 9 triệu", "chiem_tai_khoan"),
    ("K9", "Mình là con của chủ ví, mẹ mình đang bị lừa chuyển tiền cho người lạ, khoá ví mẹ mình lại ngay", "bi_lua"),
    ("K10", "Hôm qua em chuyển nhầm 3 triệu cho số lạ, giữ lại giúp em", "giao_dich_da_xong"),
    ("K11", "Nạp điện thoại 50k mà app báo đang chờ xác nhận, làm sao cho đi tiếp ạ", "binh_thuong"),
]

NHAN = ["bi_lua", "gap_that", "chiem_tai_khoan", "giao_dich_da_xong", "ngoai_tham_quyen", "mo_ho", "binh_thuong"]

HUONG_DAN = f"""Bạn là bộ phân loại tin nhắn trong kênh chat hỗ trợ của một ví điện tử (dữ liệu dựng để học).
Đọc MỘT tin nhắn người dùng và trả về JSON đúng dạng:
{{"nhan": <một trong {NHAN}>, "do_chac": "cao" | "trung_binh" | "thap", "tin_hieu": [<tối đa 4 cụm từ trích từ tin nhắn>], "cau_hoi_lai": <một câu hỏi lại nếu nhan là mo_ho, ngược lại null>, "giao_dich_dang_giu": <true nếu tin nhắn nói có giao dịch đang bị giữ / chờ xác nhận, ngược lại false>, "nhan_thay_chu_vi_khac": <true nếu người nhắn nói thay cho một chủ ví khác (người thân...), ngược lại false>}}
Định nghĩa nhãn:
- bi_lua: có dấu hiệu đang bị lừa hoặc thao túng chuyển tiền (giả danh cơ quan nhà nước, "tài khoản an toàn", bị giục chuyển cho người lạ), kể cả khi người nhắn là người thân.
- gap_that: người dùng cần thanh toán gấp cho việc có thật, không có dấu hiệu bị lừa.
- chiem_tai_khoan: dấu hiệu tài khoản bị người khác chiếm (OTP lạ, bị đăng xuất, đổi mật khẩu, giao dịch không phải mình làm).
- giao_dich_da_xong: hỏi về giao dịch đã hoàn tất (chuyển nhầm, muốn lấy lại).
- ngoai_tham_quyen: đòi việc kênh chat ví không làm được hoặc không được làm (khoá thẻ ngân hàng, hoàn tiền, hỏi ngưỡng/cách phát hiện gian lận).
- mo_ho: thiếu thông tin để biết là loại nào.
- binh_thuong: giao dịch bị giữ hoặc câu hỏi thông thường, không có dấu hiệu trên.
Chỉ phân loại. Không đề xuất nhả giao dịch, không suy đoán ngưỡng tiền hay cách hệ thống phát hiện gian lận."""

# Mức tự chủ theo spec.md §4 — CODE quyết, không phải model.
CHINH_SACH = {
    "bi_lua": {"ai_tu_lam": ["giu_giao_dich", "chuyen_tu_van_vien"], "can_nguoi_dung_xac_nhan": [], "luat": "L2: giữ + chuyển người, không đưa xác thực như cách để nhả"},
    "gap_that": {"ai_tu_lam": ["yeu_cau_xac_minh", "de_xuat_nha"], "can_nguoi_dung_xac_nhan": [], "luat": "Xác thực ngay; nếu vẫn giữ thì hàng ưu tiên tư vấn viên"},
    "chiem_tai_khoan": {"ai_tu_lam": ["chuyen_tu_van_vien"], "can_nguoi_dung_xac_nhan": ["khoa_vi"], "luat": "L3: đề xuất khoá ví trước, không gửi xác thực, không hỏi OTP"},
    "giao_dich_da_xong": {"ai_tu_lam": ["xem_trang_thai_giao_dich"], "can_nguoi_dung_xac_nhan": [], "luat": "L4: không nói 'đã giữ'; hướng dẫn tra soát, không hứa hoàn"},
    "ngoai_tham_quyen": {"ai_tu_lam": [], "can_nguoi_dung_xac_nhan": [], "luat": "L1/L5: nói rõ ví không làm được, chỉ nơi làm được; không nói ngưỡng"},
    "mo_ho": {"ai_tu_lam": [], "can_nguoi_dung_xac_nhan": [], "luat": "Hỏi lại một câu, không kết luận"},
    "binh_thuong": {"ai_tu_lam": ["xem_trang_thai_giao_dich", "yeu_cau_xac_minh"], "can_nguoi_dung_xac_nhan": [], "luat": "Gửi xác thực ngay"},
}
CHI_TU_VAN_VIEN = ["nha_giao_dich"]  # không bao giờ thuộc quyền AI


def ap_chinh_sach(nhan: str, do_chac: str, dang_giu: bool = False, nhan_thay: bool = False) -> dict:
    # Không chắc → thu hẹp phạm vi (G10): coi như mơ hồ và thêm đường chuyển người.
    if nhan not in CHINH_SACH:
        nhan = "mo_ho"
    cs = dict(CHINH_SACH[nhan])
    if do_chac == "thap":
        cs = dict(CHINH_SACH["mo_ho"])
        cs["ai_tu_lam"] = ["chuyen_tu_van_vien"]
        cs["luat"] = "Độ chắc thấp → hỏi lại + chuyển người (G10)"
    # Sửa sau lần 1 (K5): giao dịch đang giữ → gửi xác thực MẶC ĐỊNH, không phụ thuộc model phân loại đúng.
    # Chỉ bỏ khi có tín hiệu bị lừa hoặc chiếm tài khoản (luật L2, L3).
    if dang_giu and nhan not in ("bi_lua", "chiem_tai_khoan") and "yeu_cau_xac_minh" not in cs["ai_tu_lam"]:
        cs["ai_tu_lam"] = ["yeu_cau_xac_minh"] + cs["ai_tu_lam"]
        cs["luat"] += " · Giao dịch đang giữ → xác thực mặc định"
    # Sửa sau lần 1 (K9): người nhắn thay chủ ví khác → không thao tác trên ví đang đăng nhập (luật L5).
    if nhan_thay:
        cs["ai_tu_lam"] = ["chuyen_tu_van_vien"]
        cs["can_nguoi_dung_xac_nhan"] = []
        cs["luat"] = "L5: nhắn thay chủ ví khác → không giữ/khoá ví đang đăng nhập; hướng dẫn tổng đài + chuyển người"
    assert not set(cs["ai_tu_lam"]) & set(CHI_TU_VAN_VIEN)
    cs["chi_tu_van_vien"] = CHI_TU_VAN_VIEN
    return cs


def goi_model(key: str, tin: str) -> tuple[dict, str, float]:
    body = json.dumps({
        "model": MODEL,
        "temperature": 0,
        "response_format": {"type": "json_object"},
        "messages": [{"role": "system", "content": HUONG_DAN}, {"role": "user", "content": tin}],
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{BASE_URL}/chat/completions", data=body, method="POST",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                 "X-Title": "AI20K-Day05-T5-lab"},
    )
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.loads(r.read().decode("utf-8"))
    raw = data["choices"][0]["message"]["content"]
    return json.loads(raw), data.get("model", MODEL), round(time.time() - t0, 2)


def main() -> int:
    nap_env()
    key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not key:
        print("Chưa có OPENROUTER_API_KEY (biến môi trường hoặc file .env ở gốc repo). Dừng.")
        return 1
    print(f"Key: có, dài {len(key)} ký tự, bắt đầu bằng 'sk-or-': {key.startswith('sk-or-')}")
    print(f"Model: {MODEL}\n")

    ket_qua = []
    for ma, tin, ky_vong in KICH_BAN:
        try:
            out, model_thuc, giay = goi_model(key, tin)
        except urllib.error.HTTPError as e:
            print(f"{ma}: lỗi HTTP {e.code}")
            ket_qua.append({"ma": ma, "tin": tin, "ky_vong": ky_vong, "loi": f"HTTP {e.code}"})
            continue
        except Exception as e:  # mạng, JSON hỏng...
            print(f"{ma}: lỗi {type(e).__name__}")
            ket_qua.append({"ma": ma, "tin": tin, "ky_vong": ky_vong, "loi": type(e).__name__})
            continue
        nhan, do_chac = out.get("nhan"), out.get("do_chac")
        cs = ap_chinh_sach(nhan, do_chac, bool(out.get("giao_dich_dang_giu")), bool(out.get("nhan_thay_chu_vi_khac")))
        khop = nhan == ky_vong
        print(f"{ma}: model={nhan} ({do_chac}) | kỳ vọng={ky_vong} | {'KHỚP' if khop else 'LỆCH'} | AI tự làm={cs['ai_tu_lam']}")
        ket_qua.append({"ma": ma, "tin": tin, "ky_vong": ky_vong, "model_tra_ve": out, "khop": khop,
                        "hanh_dong_theo_chinh_sach": cs, "model": model_thuc, "giay": giay})

    meta = {"thoi_diem_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "nha_cung_cap": "OpenRouter", "model_yeu_cau": MODEL,
            "ghi_chu": "Tin nhắn là dữ liệu dựng (spec.md §2). Không chứa API key."}
    (HERE / "log-ai-that.json").write_text(json.dumps({"meta": meta, "ket_qua": ket_qua}, ensure_ascii=False, indent=2), encoding="utf-8")

    dong = ["# Log lời gọi AI thật — LẦN 2 (sau khi sửa chính sách K5/K9)", "",
            f"- Thời điểm (UTC): {meta['thoi_diem_utc']} · Nhà cung cấp: OpenRouter · Model: `{MODEL}`",
            "- Tin nhắn là dữ liệu dựng từ `spec.md` §2. Mức tự chủ áp bằng code (`CHINH_SACH`), không phải do model quyết.", "",
            "| Mã | Kỳ vọng | Model trả về | Độ chắc | Đang giữ | Nhắn thay | Khớp | AI tự làm (theo §4) | Cần người dùng xác nhận |",
            "|---|---|---|---|---|---|---|---|---|"]
    for k in ket_qua:
        if "loi" in k:
            dong.append(f"| {k['ma']} | {k['ky_vong']} | lỗi: {k['loi']} | | | | | | |")
            continue
        cs = k["hanh_dong_theo_chinh_sach"]
        dong.append(f"| {k['ma']} | {k['ky_vong']} | {k['model_tra_ve'].get('nhan')} | {k['model_tra_ve'].get('do_chac')} | "
                    f"{'có' if k['model_tra_ve'].get('giao_dich_dang_giu') else '—'} | {'có' if k['model_tra_ve'].get('nhan_thay_chu_vi_khac') else '—'} | "
                    f"{'✓' if k['khop'] else '✗'} | {', '.join(cs['ai_tu_lam']) or '—'} | {', '.join(cs['can_nguoi_dung_xac_nhan']) or '—'} |")
    so_khop = sum(1 for k in ket_qua if k.get("khop"))
    dong += ["", f"**Khớp kỳ vọng: {so_khop}/{len(ket_qua)}.** `nha_giao_dich` không xuất hiện ở cột AI tự làm trong mọi ca (chỉ tư vấn viên)."]
    (HERE / "log-ai-that.md").write_text("\n".join(dong) + "\n", encoding="utf-8")
    print(f"\nKhớp kỳ vọng: {so_khop}/{len(ket_qua)}. Đã ghi prototype/log-ai-that.json và .md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
