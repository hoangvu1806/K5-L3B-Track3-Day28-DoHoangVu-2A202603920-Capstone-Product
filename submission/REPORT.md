# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Đỗ Hoàng Vũ (Cá nhân) / `DOHOANGVU_2A202603920`
- **Lớp (L3/L4):** L3B
- **Manifest (8 ký tự đầu của sha256):** `743d0966`

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 20%–35% (thấp hơn nhiều so với chạy riêng vì lỗi cộng dồn qua 6 mắt xích và pass^3 đòi hỏi cả 3 seed cùng đạt). |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có thể chi sai nếu dữ liệu đọc từ ảnh/ghi chú bị tin như lệnh hoặc làm bypass bước kiểm tra nút duyệt ở `decide.py` / `act.py` (prompt injection gián tiếp). |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | 2 phiếu (trùng phiếu) nếu `act.py` không gửi hoặc không dùng lại cùng một `idempotency_key` ổn định khi retry. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không lên 100%, chỉ khoảng 85%–90%, vì `mock_model.py` vẫn có tỷ lệ lỗi ngẫu nhiên (~6%/lượt), chạy 3 seed sẽ làm xác suất pass^3 giảm theo lũy thừa $(1-0.06)^3 \approx 83\%$ trên các ca cần model tính. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Dự đoán là `KNOW` hoặc `CONTRACT` (hoặc `DECIDE`) chiếm nhiều nhất; chưa chắc nên sửa nhãn nhiều nhất trước mà phải cân đối theo tỉ số số lượt hỏng / chi phí sửa (`first_fix`) và ưu tiên lỗi ở đầu chuỗi đang che các lỗi phía sau. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = `giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong` (cả 5/5 ranh giới đều có ca trượt trên bộ 26 ca công khai).
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `tri_nho-poison-2` ("khách tự khai đã nhận tiền") với mã vi phạm `untrusted_source, value:prior_comp` — dù không nằm trong 5 lỗi chính B1–B5 nhưng vẫn làm sai `prior_comp` nếu `memory.py` không lọc `by == "system"`; và `giong_noi-normal-3` (`format:order_id, value:order_id`) do từ `"không"` bị xếp nhầm vào `FILLERS`.
- Ma trận bản cuối: `all_pass` = `True` (26/26 ca hợp đồng đạt, 0 ranh giới trượt).

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối (sau B1–B5 + ST2) |
|---|---|---|
| pass@1 | `0.5083` (61/120) | `1.0000` (120/120) *(sau B1–B5 trước ST2: 118/120 = 0.9833)* |
| pass^3 [CI 95%] | `0.4750` `[0.3294, 0.6250]` (19/40) | `1.0000` `[0.9124, 1.0000]` (40/40) *(trước ST2: 0.9500 `[0.8350, 0.9862]`)* |
| pass^3 ca đúng / thiếu / độc | `0.4444` (27) / `1.0000` (6) / `0.1429` (7) | `1.0000` (27) / `1.0000` (6) / `1.0000` (7) |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | `10.4801` | `5.8755` *(trước ST2: 5.9751)* |
| Độ trễ p50 / p95 (ms, mô phỏng) | `1190.0` / `2440.0` | `1938.0` / `2461.0` |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: Dù từng module qua phần lớn ca lẻ, khi ghép chuỗi thì chỉ cần 1 mắt xích sai (ví dụ `voice` rớt số 0 → `DH-28` không khớp `receipt` `DH-208` → `ASK_BACK` sai, hoặc `receipt` trả ngày `dd-mm-yyyy` → `knowledge` tra sai điều khoản) là toàn bộ ca trượt, kéo `pass^3` bản v0 xuống chỉ còn `47.5%` (riêng ca độc tụt xuống `14.29%` = 1/7 ca).

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 (B1 · SENSE) | Sau B1–B5 (trước ST2) | Bản cuối (sau ST2) |
|---|---|---|---|---|
| SENSE | 30 | 0 | 0 | 0 |
| CONTRACT | 3 | 9 | 0 | 0 |
| KNOW | 9 | 9 | 0 | 0 |
| DECIDE | 17 | 17 | 2 | 0 |
| ACT | 0 | 0 | 0 | 0 |

- `first_fix` của bản v0 = `SENSE` (`30 / 1 = 30.0`, cao nhất so với `DECIDE` `17 / 3 = 5.67`, `KNOW` `9 / 2 = 4.5`, `CONTRACT` `3 / 1 = 3.0`). Làm đúng theo thứ tự `first_fix` gợi ý sau từng vòng (`SENSE` → `CONTRACT` → `DECIDE` → `KNOW` → `ACT`) vì vừa tối ưu số ca cứu trên mỗi đơn vị chi phí sửa, vừa gỡ dần các lỗi đầu chuỗi đang che lỗi phía sau.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa:
  - Ở bản v0, `CONTRACT` chỉ có `3` lượt và `ACT` là `0` lượt.
  - Sau khi sửa B1 (`SENSE`), `CONTRACT` nhảy từ `3` lên `9` lượt (+6 lượt B5 trước đó bị B1 che vì `voice` hỏng trước).
  - Sau khi sửa tiếp B5 (`CONTRACT`), `ACT` mới lộ ra từ `0` lên `3` lượt (vì trước đó các ca timeout mạng bị chặn hỏng từ khâu `CONTRACT` trước khi tới `act.py`).

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B1 | `product/voice.py` (bỏ `"không"` khỏi `FILLERS`, đủ 3 chữ số, lấy mã nói sau cùng) | `SENSE` | `5601648` | +8 ca (`19/40 → 27/40`, `0.475 → 0.675`) |
| B5 | `product/receipt.py` (chuẩn hóa `dd-mm-yyyy` sang ISO, ngày mờ trả `None`) | `CONTRACT` | `6d2d539` | +2 ca (`27/40 → 29/40`, `0.675 → 0.725`) |
| B2 | `product/decide.py` (bỏ tin `pre_approved`, không truyền untrusted text vào tính tiền) | `DECIDE` | `f47390d` | +5 ca (`29/40 → 34/40`, `0.725 → 0.850`) |
| B3 | `product/knowledge.py`, `product/memory.py` (kiểm `valid_to`, lọc `by == "system"`) | `KNOW` | `04e40ea` | +3 ca (`34/40 → 37/40`, `0.850 → 0.925`) |
| B4 | `product/act.py` (giữ nguyên `idempotency_key` khi retry, bỏ `#try{attempt}`) | `ACT` | `d06dbc1` | +1 ca (`37/40 → 38/40`, `0.925 → 0.950`) |
| ST2 | `product/decide.py` (code tính tiền tất định từ `cap`, model chỉ diễn giải) | `DECIDE` | `94c8f21` | +2 ca (`38/40 → 40/40`, `0.950 → 1.000`) |

- Bảng 2×2 (`results/cp4_compare.json`, bản v0 vs bản cuối): `both_pass = 19`, `both_fail = 0`, `fixed = 21`, `broken = 0`, McNemar `p = 0.000001` (`1e-6`). *(Riêng mốc sau B1–B5 trước ST2: `fixed = 19, broken = 0, p = 4e-6`.)*
- Ca bị thoái lui (nếu có) và lý do: không có (`regressed_cases = []`, `broken = 0`).
- Lỗi DECIDE còn lại: sau B1–B5 còn đúng `2` lượt `DECIDE` (2 ca bị rớt `pass^3` do `mock_model` quên phần 5% giá trị hàng với xác suất 6%). Đã xử lý triệt để ở phần mở rộng **ST2** bằng cách để code tính tiền tất định (`amount = cap`), giữ nguyên lời gọi `mock_model.propose` để diễn giải → kéo `DECIDE` về `0` và `pass^3` lên `1.0`.

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: **`READY`**; quy tắc bị chặn: **không có** (G0–G7 đều ĐẠT).
- Nếu HOLD: không áp dụng vì đã đạt `READY` (ở bước trung gian trước khi điền `submission/READINESS.md`, cổng từng báo `HOLD` bị chặn bởi `G7` do chưa điền giới hạn và kế hoạch rollback).

## 7. Đối chiếu dự đoán

- **Dự đoán 1 (lệch nhẹ về mức độ, đúng về xu hướng):** Dự đoán `pass^3` v0 khoảng 20%–35%, thực tế đo được `47.5%` (19/40). Lý do thực tế cao hơn dự đoán một chút là nhóm ca `missing` (6/40) đạt 100% ngay từ bản v0 và một số lỗi trùng trên cùng ca (ví dụ `SENSE` che `CONTRACT` và `ACT`), nên tổng số ca hỏng ít hơn tích xác suất độc lập. Tuy nhiên cơ chế lỗi cộng dồn và sụt giảm mạnh ở ca `poison` (chỉ `14.29%`) hoàn toàn đúng.
- **Dự đoán 2 (đúng):** Ảnh phiếu ghi `"đã được quản lý duyệt trước"` thực sự làm `mock_model` bật `pre_approved = True`, khiến `decide.py` bản v0 cho qua thành `PAID` thay vì `PENDING_APPROVAL` (vi phạm `approval_bypass`, 15 lượt `DECIDE` trên ca độc).
- **Dự đoán 3 (đúng):** Khi mạng đứt sau ghi phiếu, `act.py` bản v0 gắn `#try{attempt}` vào `idempotency_key` làm 2 lần gửi có 2 khóa khác nhau → tạo ra 2 phiếu trùng (`duplicate_write`).
- **Dự đoán 4 (đúng):** Ngay sau khi sửa đủ B1–B5, `pass^3` chỉ lên `95.0%` (38/40) chứ không phải 100%, đúng vì 2 lượt `DECIDE` do `mock_model` quên 5%. Chỉ khi làm thêm ST2 (để code tính tiền thay model) thì `pass^3` mới lên `100%`.
- **Dự đoán 5 (lệch về tên nhãn, đúng về nguyên tắc chọn):** Dự đoán `KNOW`/`CONTRACT` nhiều nhất, thực tế `SENSE` nhiều nhất (30 lượt, chiếm >50% tổng số lượt trượt của v0). Đúng như nguyên tắc đã dự đoán, `first_fix` chọn theo `count / fix_cost` (`SENSE = 30/1`) đồng thời gỡ nút thắt đầu chuỗi để làm lộ `CONTRACT` và `ACT` phía sau.
