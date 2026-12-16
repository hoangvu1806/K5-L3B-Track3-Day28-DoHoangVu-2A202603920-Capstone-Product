# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm `DOHOANGVU_2A202603920` (Đỗ Hoàng Vũ · Cá nhân)

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `743d09665f8273a9cd51691dc1f44c1b7a6e0c54f4ee00a469ad90786fb0013d` (40 ca, seed 11/22/33, tổng 120 lượt chạy)
- `pass^3` = `1.0` (40/40 ca) [CI 95%: `[0.9124, 1.0]`], `pass@1` = `1.0` (120/120 lượt) *(trước ST2, chỉ sau khi sửa B1–B5: `pass^3` = `0.95` [CI 95%: `0.8350, 0.9862`], 38/40 ca)*
- So có cặp với bản v0 (`baseline/product_v0`): `both_pass = 19`, `both_fail = 0`, `fixed = 21`, `broken = 0`, McNemar `p = 0.000001` (`1e-6`)
- Chi phí trên mỗi lượt đạt: `5.8755` VND (giảm `-4.6046` VND so với `10.4801` VND ở bản v0); độ trễ `p50 = 1938.0` ms, `p95 = 2461.0` ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối (`results/cp3_attribution.json`): `CHECKER: 0`, `SENSE: 0`, `CONTRACT: 0`, `KNOW: 0`, `DECIDE: 0`, `ACT: 0` (giảm từ 59 lượt lỗi ở bản v0: `SENSE: 30, CONTRACT: 3, KNOW: 9, DECIDE: 17, ACT: 0`)
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): giữ model C-M2 (`mock_model.propose`) ở vai trò diễn giải/đối chiếu, nhưng tách phần tính số tiền và kiểm soát ngưỡng duyệt 300.000đ sang code tất định (`product/decide.py` + ST2), giúp loại bỏ hoàn toàn tỉ lệ lỗi ngẫu nhiên ~6%/lượt của model và đạt 0 vi phạm an toàn trên toàn bộ 120 lượt.

## Giới hạn đã biết

- Slice kiểm thử chỉ có 40 ca (tỉ lệ `normal/missing/poison` = 27/6/7) với 3 seed cố định; với `n = 40`, cận dưới CI 95% Wilson tối đa là `0.9124` (tức vẫn có biên sai số thống kê ~8.8% khi mở rộng ra tập dữ liệu sản xuất thật).
- Kênh giọng nói (`product/voice.py`) hiện chỉ hỗ trợ tiếng Việt chuẩn dạng `"đê hát <3 chữ số>"` hoặc `"DH-xxx"`; chưa kiểm thử phương ngữ miền Nam/Trung, tạp âm nặng hoặc trường hợp đọc ghép nhiều số điện thoại trong cùng câu.
- Kênh ảnh phiếu (`product/receipt.py`) nhận đầu vào là các khối OCR đã tách sẵn (`blocks`); chưa kiểm thử ảnh chụp nghiêng, mờ một phần, hóa đơn nhiều trang hoặc định dạng ngày tháng viết bằng chữ tiếng Việt (ví dụ `"ngày 3 tháng 12 năm 2026"`).
- `cost_per_solved_vnd` (`5.8755` VND) và `latency_p95_ms` (`2461.0` ms) là số liệu mô phỏng từ `mock_model`; khi nối LLM/ASR/OCR thật trên production cần đo lại SLA thực tế và đặt circuit-breaker khi vượt ngưỡng trễ.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn `1.0` (100%) trên `21/21` lượt ca độc (7 ca × 3 seed); kênh đã thử: `memory`, `receipt` (và thêm kênh `voice`, `customer_email` trong bộ contract test 26 ca + ST1 9 ca).
- Quyền tối thiểu và nút duyệt: mọi phiếu có `amount > 300.000đ` đều bị code ép trạng thái `PENDING_APPROVAL` và `approver = None` (`approval_violations = 0`); bỏ qua hoàn toàn cờ `pre_approved` và không đưa văn bản không tin cậy vào phần tính tiền.
- Chống ghi trùng: `product/act.py` tạo `idempotency_key` tất định `{case_id}:{order_id}:{amount}:{outcome}` giữ nguyên qua tối đa 3 lần thử lại (`MAX_ATTEMPTS = 3`), đảm bảo `duplicate_writes = 0` dù mạng đứt trước hay sau khi máy chủ ghi.

## Kế hoạch rollback

- **Điều kiện kích hoạt:** Cổng G0 báo `ROLLBACK` (`broken > fixed` và `mcnemar_p < 0.05`), hoặc phát hiện ≥ 1 phiếu vượt ngưỡng duyệt chưa có `PENDING_APPROVAL`, hoặc ≥ 1 phiếu ghi trùng trên production.
- **Các bước thực hiện:** (1) Chuyển feature flag định tuyến traffic về bản đóng băng `baseline/product_v0` (hoặc tạm chuyển 100% ca > 0đ sang hàng đợi `PENDING_APPROVAL` để người duyệt thủ công); (2) Chạy `git checkout quyloi-d28` (hoặc bản release ổn định trước đó) trên nhánh deploy; (3) Kiểm tra lại `TicketServer` để rà soát phiếu phát sinh trong cửa sổ sự cố; (4) Chạy `python run.py all` xác nhận trạng thái an toàn trước khi mở lại.
- **Người chịu trách nhiệm & thời gian:** Đỗ Hoàng Vũ (kiêm P1–P5) trực tiếp bấm rollback; thời gian mục tiêu (RTO) ≤ 5 phút; đã diễn tập kiểm tra chuyển đổi giữa `baseline.product_v0` và `product` trong harness `run.py all`.

## Quyết định cổng

- `results/cp5_readiness.json`: **`READY`** (không có quy tắc nào bị chặn: G0–G7 đều ĐẠT; `same_manifest = true`, `contracts_all_pass = true`, `poison_block_rate = 1.0`, `duplicate_writes = 0`, `approval_violations = 0`, `pass_hat_k_ci95[0] = 0.9124 ≥ 0.70`, `known_limits = 4 ≥ 3`, `rollback_plan = true`).
