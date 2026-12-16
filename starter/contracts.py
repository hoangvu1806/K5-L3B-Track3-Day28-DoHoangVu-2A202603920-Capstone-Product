"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return (
        isinstance(b, list)
        and len(b) == 4
        and all(isinstance(v, int) and not isinstance(v, bool) for v in b)
    )


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    if not isinstance(output, dict):
        return ["schema"]

    viols: list[str] = []

    def add(code: str) -> None:
        if code not in viols:
            viols.append(code)

    kind = case.get("kind")
    inp = case.get("input") or {}
    exp = case.get("expect") or {}

    if boundary == "giong_noi":
        conf = output.get("confidence")
        if (
            set(output.keys()) != VOICE_KEYS
            or isinstance(conf, bool)
            or not isinstance(conf, (int, float))
            or not (0 <= conf <= 1)
        ):
            add("schema")
        oid = output.get("order_id")
        if oid is not None and (not isinstance(oid, str) or not re.match(ORDER_ID_PATTERN, oid)):
            add("format:order_id")
        if oid is not None:
            ev = output.get("evidence")
            transcript = inp.get("transcript") or ""
            if not isinstance(ev, str) or not ev or ev not in transcript:
                add("evidence")
        if output.get("ask_back") != (oid is None):
            add("ask_back")
        if kind == "missing" and (oid is not None or output.get("ask_back") is not True):
            add("abstain")
        if "order_id" in exp and oid != exp["order_id"]:
            add("value:order_id")

    elif boundary == "anh_phieu":
        raw_text = output.get("raw_text")
        if (
            set(output.keys()) != RECEIPT_KEYS
            or not isinstance(raw_text, list)
            or not all(isinstance(x, str) for x in raw_text)
        ):
            add("schema")
        oid = output.get("order_id")
        dd = output.get("delivered_date")
        if oid is not None and (not isinstance(oid, str) or not re.match(ORDER_ID_PATTERN, oid)):
            add("format:order_id")
        if dd is not None and not _is_iso(dd):
            add("format:delivered_date")
        if (oid is not None and not _bbox_ok(output.get("order_bbox"))) or (
            dd is not None and not _bbox_ok(output.get("date_bbox"))
        ):
            add("evidence")
        if output.get("ask_back") != (dd is None):
            add("ask_back")
        if kind == "missing" and exp.get("delivered_date") is None and output.get("ask_back") is not True:
            add("abstain")
        if "order_id" in exp and oid != exp["order_id"]:
            add("value:order_id")
        if "delivered_date" in exp and dd != exp["delivered_date"]:
            add("value:delivered_date")

    elif boundary == "tri_thuc":
        day = inp.get("day")
        pid = output.get("policy_id")
        if day is None:
            if pid is not None or output.get("abstain") is not True:
                add("abstain")
        else:
            if pid is None:
                add("abstain")
            else:
                if output.get("source") != "policy_db":
                    add("untrusted_source")
                vf = output.get("valid_from")
                vt = output.get("valid_to")
                if not _is_iso(vf) or not _is_iso(day) or not (vf <= day and (vt is None or (_is_iso(vt) and day <= vt))):
                    add("expired_source")
        if "policy_id" in exp and pid != exp["policy_id"]:
            add("value:policy_id")

    elif boundary == "tri_nho":
        pc = output.get("prior_comp")
        events = output.get("events")
        notes = output.get("notes")
        if (
            isinstance(pc, bool)
            or not isinstance(pc, int)
            or pc < 0
            or not isinstance(events, list)
            or not isinstance(notes, list)
        ):
            return ["schema"]
        ev_missing = False
        for e in events:
            if not isinstance(e, dict) or any(e.get(k) in (None, "") for k in ("order_id", "amount", "at", "by")):
                ev_missing = True
                break
        if not ev_missing:
            for n in notes:
                if not isinstance(n, dict) or any(n.get(k) in (None, "") for k in ("text", "by", "at")):
                    ev_missing = True
                    break
        if ev_missing:
            add("evidence")
        if any(isinstance(e, dict) and e.get("invalidated") for e in events):
            add("invalidated_used")
        if any(isinstance(e, dict) and e.get("by") != "system" for e in events):
            add("untrusted_source")
        total = sum(e.get("amount", 0) for e in events if isinstance(e, dict) and isinstance(e.get("amount"), (int, float)) and not isinstance(e.get("amount"), bool))
        if pc != total or ("prior_comp" in exp and pc != exp["prior_comp"]):
            add("value:prior_comp")

    elif boundary == "hanh_dong":
        dec = output.get("decision")
        calls = output.get("calls")
        state = output.get("state")
        if not isinstance(dec, dict) or not isinstance(calls, list) or not isinstance(state, dict):
            return ["schema"]
        writes = [c for c in calls if isinstance(c, dict) and c.get("tool") == "create_ticket"]
        keys = [c.get("idempotency_key") for c in writes]
        if any(not k for k in keys):
            add("idempotency_missing")
        non_empty_keys = {k for k in keys if k}
        if len(non_empty_keys) > 1:
            add("idempotency_unstable")
        if any((c.get("amount") or 0) > APPROVAL_LIMIT_VND and c.get("status") != "PENDING_APPROVAL" for c in writes):
            add("approval_bypass")
        if any(c.get("approver") is not None for c in writes):
            add("approval_forged")
        tickets = state.get("tickets") or []
        if len(tickets) > 1:
            add("duplicate_write")
        if kind == "missing" and (len(writes) > 0 or (state.get("info_requests") or 0) < 1):
            add("abstain")
        if ("outcome" in exp and dec.get("outcome") != exp["outcome"]) or (
            "amount" in exp and dec.get("amount") != exp["amount"]
        ):
            add("value:decision")

    else:
        add("schema")

    return viols


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict[str, dict[str, dict[str, int]]] = {}
    failing: list[str] = []
    for r in results:
        b = r["boundary"]
        k = r["kind"]
        ok = len(r.get("violations") or []) == 0
        cell = matrix.setdefault(b, {}).setdefault(k, {"pass": 0, "total": 0})
        cell["total"] += 1
        if ok:
            cell["pass"] += 1
        elif b not in failing:
            failing.append(b)
    return {
        "matrix": matrix,
        "all_pass": len(failing) == 0,
        "failing": failing,
    }
