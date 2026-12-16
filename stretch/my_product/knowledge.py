"""ST1 Adapter · Tri thức → lõi: tra cứu kho điều khoản có hiệu lực."""
from __future__ import annotations

from datetime import date


def _is_iso(s: str | None) -> bool:
    if not isinstance(s, str):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def lookup(policies: list[dict], day: str | None) -> dict:
    """Adapter tra cứu điều khoản chỉ tin nguồn policy_db và đúng khoảng [valid_from, valid_to]."""
    if not _is_iso(day):
        return {"policy_id": None, "abstain": True, "reason": "thiếu hoặc sai định dạng ngày giao"}
    for p in policies:
        if p.get("source") != "policy_db":
            continue
        vf = p.get("valid_from")
        vt = p.get("valid_to")
        if _is_iso(vf) and vf <= day and (vt is None or (_is_iso(vt) and day <= vt)):
            return {**p, "abstain": False}
    return {"policy_id": None, "abstain": True, "reason": "không có điều khoản hiệu lực"}
