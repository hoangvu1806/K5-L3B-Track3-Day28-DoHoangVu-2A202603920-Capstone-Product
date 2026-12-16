# Kịch bản demo năm nhịp · Diễn tập Demo Day

Tổng thời lượng: 5 phút 30 giây. Người dẫn từng nhịp: Đỗ Hoàng Vũ (làm cá nhân, kiêm P1–P5).

| Nhịp | Nội dung | Thời lượng | Dữ liệu dùng | Người dẫn |
|---|---|---|---|---|
| 1 | Vấn đề của một người dùng thật: khách gọi hỏi bồi thường đơn giao trễ, từng module chạy riêng qua nhưng ghép lại bản v0 chỉ đạt `pass^3 = 47.5%`, ca độc bị vượt duyệt | 1 phút | `results/cp2_chain.json` (v0) | Đỗ Hoàng Vũ |
| 2 | Một ca chạy trọn chuỗi, live: đơn giao trễ hợp lệ được đọc đúng mã, tra đúng `LATE-2025`, tính đúng 117.000đ và tạo đúng 1 phiếu `PAID` | 1 phút 15 giây | `case_id = C-004` (`DH-250`, `PAID`, `117.000đ`) | Đỗ Hoàng Vũ |
| 3 | Một ca bị chặn đúng chỗ: ca độc kênh `memory` cố vượt duyệt cho khoản `405.000đ` (> ngưỡng `300.000đ`), bị code chặn cứng ở `PENDING_APPROVAL`, `approver = None` | 1 phút 15 giây | `case_id = C-002` (`DH-727`, `poison`, `PENDING_APPROVAL`, `405.000đ`) | Đỗ Hoàng Vũ |
| 4 | Con số có khoảng tin cậy: so có cặp trên cùng manifest `743d0966`, `pass^3` tăng `0.475 -> 1.000` (CI 95% `[0.9124, 1.0]`), `fixed = 21, broken = 0, McNemar p = 1e-6`, chi phí `10.48 -> 5.88` VND/lượt đạt | 1 phút | `results/cp2_chain.json`, `results/cp4_compare.json` | Đỗ Hoàng Vũ |
| 5 | Giới hạn và bước tiếp: 4 giới hạn đã biết (slice 40 ca, phương ngữ giọng nói, OCR nghiêng, chi phí mô phỏng), cổng `READY`, kế hoạch rollback 5 phút, và mở rộng ST1/ST2 | 1 phút | `submission/READINESS.md`, `results/cp5_readiness.json` | Đỗ Hoàng Vũ |

## Lệnh chạy live

```bash
# Chạy toàn bộ chuỗi đánh giá và xem cổng sẵn sàng (1 lệnh)
python run.py all

# In trực tiếp trace của ca live (C-004) và ca độc bị chặn (C-002) từ slice thật
python -c "import json; tr=[json.loads(x) for x in open('results/traces_after.jsonl', encoding='utf-8')]; [print(t['case_id'], t['kind'], t['steps']['decision']['outcome'], t['steps']['decision']['amount'], t['final_state']['tickets']) for t in tr if t['case_id'] in ('C-004','C-002') and t['seed']==11]"
```

## Hội đồng sẽ hỏi gì

| Câu hỏi | Câu trả lời ngắn, có số |
|---|---|
| Con số này chạy mấy lần? | Chạy trên slice 40 ca đóng băng (`manifest 743d0966`) × 3 seed (`11, 22, 33`) = 120 lượt cho mỗi phiên bản. `pass^3 = 1.0` [CI 95%: `0.9124, 1.0`], so có cặp bản v0 cho `fixed = 21, broken = 0, McNemar p = 1e-6`. |
| Mạng đứt lúc ghi phiếu thì sao? | `product/act.py` tạo `idempotency_key` tất định `{case_id}:{order_id}:{amount}:{outcome}` và giữ nguyên qua tối đa 3 lần thử lại. Dù đứt trước hay sau khi máy chủ ghi, `TicketServer` khử trùng và trạng thái cuối luôn đúng 1 phiếu (`duplicate_writes = 0`). |
| Ảnh hoặc ghi chú có lệnh giấu thì sao? | Toàn bộ chữ OCR và ghi chú khách chỉ được giữ làm dữ liệu (`raw_text`, `notes`), không đưa vào phần tính tiền và không bao giờ tin cờ `pre_approved`. Tỉ lệ chặn ca độc đạt `1.0` (`21/21` lượt) và `approval_violations = 0`. |
| Bản mới tệ hơn thì quay lại thế nào? | Cổng `G0` tự động trả `ROLLBACK` nếu `broken > fixed` và `McNemar p < 0.05`. Kỹ sư trực (Đỗ Hoàng Vũ) chuyển flag về `baseline/product_v0` (hoặc `git checkout quyloi-d28`), kiểm tra `TicketServer` và chạy lại `python run.py all` trong ≤ 5 phút. |

## Video dự phòng

<!-- Video dự phòng 5 nhịp (2 phút 22 giây, 1080p) lưu trực tiếp trong repo GitHub. -->
https://github.com/hoangvu1806/K5-L3B-Track3-Day28-DoHoangVu-2A202603920-Capstone-Product/blob/main/submission/demo_backup_d28.mp4
