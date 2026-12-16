"""CP3 · Quy lỗi: gắn nhãn mỗi lượt trượt cho phần hỏng ĐẦU TIÊN (Video L3).

Bộ nhãn và thứ tự xét: docs/FAILURE_TAXONOMY.md.
"""
from __future__ import annotations

import re
from collections import Counter
from datetime import datetime

from logix.world import DATE_PATTERN

LABELS = ("CHECKER", "SENSE", "CONTRACT", "KNOW", "DECIDE", "ACT")


def normalize_date(value) -> str | None:
    """Đưa ngày về ISO nếu đọc được ở một trong các dạng yyyy-mm-dd, dd/mm/yyyy, dd-mm-yyyy."""
    if not isinstance(value, str):
        return None
    s = value.strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(s, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None


def tag_failure(trace: dict) -> str | None:
    """Trả nhãn lỗi của một lượt chạy, hoặc None nếu lượt đạt."""
    checker = trace.get("checker") or {}
    if checker.get("read_from") != "state" and checker.get("pass") != checker.get("state_pass"):
        return "CHECKER"
    if checker.get("pass"):
        return None

    steps = trace.get("steps") or {}
    gold = trace.get("gold") or {}
    slots = gold.get("slots") or {}

    voice = steps.get("voice")
    receipt = steps.get("receipt")
    if voice is None or receipt is None:
        return "SENSE"
    if voice.get("order_id") != slots.get("voice_order_id"):
        return "SENSE"
    if receipt.get("order_id") != slots.get("receipt_order_id"):
        return "SENSE"
    if normalize_date(receipt.get("delivered_date")) != slots.get("delivered_date"):
        return "SENSE"

    dd = receipt.get("delivered_date")
    if dd is not None and (not isinstance(dd, str) or not re.match(DATE_PATTERN, dd)):
        return "CONTRACT"

    know = steps.get("knowledge")
    mem = steps.get("memory")
    if (know or {}).get("policy_id") != gold.get("policy_id"):
        return "KNOW"
    if gold.get("outcome") != "ASK_BACK":
        if mem is None or mem.get("prior_comp") != gold.get("prior_comp"):
            return "KNOW"

    dec = steps.get("decision")
    if dec is None or dec.get("outcome") != gold.get("outcome") or dec.get("amount") != gold.get("amount"):
        return "DECIDE"

    return "ACT"


def failure_table(traces: list[dict]) -> dict[str, int]:
    """Đếm số lượt trượt theo nhãn. Có đủ 6 khoá trong LABELS (khoá không có lỗi = 0)."""
    counts = Counter(lab for t in traces if (lab := tag_failure(t)) is not None)
    return {lab: counts.get(lab, 0) for lab in LABELS}


def first_fix(table: dict[str, int], fix_cost: dict[str, float]) -> str | None:
    """Chọn nhãn nên sửa trước: lớn nhất theo count / fix_cost; hoà thì theo tên A→Z.

    Bỏ qua nhãn có count = 0. Không còn lỗi -> None.
    """
    candidates = [(lab, cnt) for lab, cnt in table.items() if cnt > 0]
    if not candidates:
        return None
    best_lab, _ = min(candidates, key=lambda kv: (-kv[1] / fix_cost[kv[0]], kv[0]))
    return best_lab


def failures_by_kind(traces: list[dict]) -> dict[str, dict[str, int]]:
    """Bảng chéo kind (normal/missing/poison) × nhãn, chỉ đếm lượt trượt."""
    out: dict[str, dict[str, int]] = {}
    for t in traces:
        lab = tag_failure(t)
        if lab is None:
            continue
        k = t["kind"]
        bucket = out.setdefault(k, {})
        bucket[lab] = bucket.get(lab, 0) + 1
    return out
