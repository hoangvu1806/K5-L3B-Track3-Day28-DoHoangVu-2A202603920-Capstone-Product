"""ST1 Adapter · Giọng nói → lõi: bộ chuẩn hoá ASR tiếng Việt cho kênh tổng đài."""
from __future__ import annotations

import re

WORD2DIGIT = {
    "không": "0", "linh": "0", "lẻ": "0",
    "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4", "tư": "4",
    "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9",
}
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số", "mã", "đơn", "nhé", "ạ"}
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_SPOKEN_PREFIX = re.compile(r"đê\s+hát", re.I)
_TOKEN = re.compile(r"[^\s,.!?;:]+")


def parse(transcript: str) -> dict:
    """Adapter chuẩn hoá transcript ASR tổng đài theo hợp đồng giong_noi."""
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    candidates: list[tuple[int, str, float, str]] = []

    for m in _WRITTEN.finditer(transcript):
        candidates.append((m.start(), f"DH-{m.group(2)}", 0.95, m.group(0)))

    low = transcript.lower()
    for m in _SPOKEN_PREFIX.finditer(low):
        digits: list[str] = []
        end_pos = m.end()
        for tm in _TOKEN.finditer(low, m.end()):
            tok = tm.group(0)
            if tok in WORD2DIGIT:
                digits.append(WORD2DIGIT[tok])
                end_pos = tm.end()
            elif tok in FILLERS:
                end_pos = tm.end()
            else:
                break
            if len(digits) == 3:
                break
        if len(digits) == 3:
            candidates.append((m.start(), "DH-" + "".join(digits), 0.82, transcript[m.start():end_pos]))

    if candidates:
        candidates.sort(key=lambda x: x[0])
        _, oid, conf, span = candidates[-1]
        out.update(order_id=oid, confidence=conf, evidence=span, ask_back=False)
    return out
