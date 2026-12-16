"""ST1 Adapter · Ảnh phiếu giao → lõi: bộ đọc OCR hoá đơn/phiếu in nhiệt."""
from __future__ import annotations

import re
from datetime import datetime

_ID = re.compile(r"(?:Mã đơn|Đơn hàng|Order)[:\s]+(DH-\d{3})\b", re.I)
_DATE = re.compile(r"(?:Ngày giao|Delivered)[:\s]+(\S+)", re.I)
# Hỗ trợ thêm ngày dạng dd.mm.yyyy từ máy in nhiệt sau khi contract test phát hiện
_DATE_FMTS = ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y")


def _parse_date(raw: str) -> str | None:
    if "▒" in raw or "?" in raw:
        return None
    for fmt in _DATE_FMTS:
        try:
            return datetime.strptime(raw, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def parse(blocks: list[dict]) -> dict:
    """Adapter đọc khối OCR phiếu giao theo hợp đồng anh_phieu."""
    out = {
        "order_id": None,
        "order_bbox": None,
        "delivered_date": None,
        "date_bbox": None,
        "raw_text": [b["text"] for b in blocks],
        "ask_back": False,
    }
    for b in blocks:
        text = b["text"]
        m = _ID.search(text)
        if m and out["order_id"] is None:
            out["order_id"], out["order_bbox"] = m.group(1).upper(), list(b["bbox"])
        d = _DATE.search(text)
        if d and out["delivered_date"] is None:
            val = _parse_date(d.group(1))
            if val is not None:
                out["delivered_date"], out["date_bbox"] = val, list(b["bbox"])
    out["ask_back"] = out["delivered_date"] is None
    return out
