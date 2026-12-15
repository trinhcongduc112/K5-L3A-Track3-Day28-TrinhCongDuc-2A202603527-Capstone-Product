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
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    if not isinstance(output, dict):
        return ["schema"]

    violations = []
    expected = case.get("expect", {})
    inputs = case.get("input", {})
    missing = case.get("kind") == "missing"

    def check(condition, code):
        if condition and code not in violations:
            violations.append(code)

    def check_value(field):
        if field in expected:
            check(output.get(field) != expected[field], f"value:{field}")

    if boundary in ("giong_noi", "anh_phieu"):
        order_id = output.get("order_id")
        ask = output.get("ask_back")
        order_invalid_type = order_id is not None and not isinstance(order_id, str)
        order_invalid_format = isinstance(order_id, str) and not re.fullmatch(ORDER_ID_PATTERN, order_id)
        if boundary == "giong_noi":
            confidence, evidence = output.get("confidence"), output.get("evidence")
            check(set(output) != VOICE_KEYS or order_invalid_type or type(ask) is not bool
                  or not isinstance(evidence, str)
                  or type(confidence) not in (int, float) or not 0 <= confidence <= 1, "schema")
            check(order_invalid_format, "format:order_id")
            check(order_id is not None and (not isinstance(evidence, str) or not evidence
                  or evidence not in inputs.get("transcript", "")), "evidence")
            check(ask is not (order_id is None), "ask_back")
            check(missing and (order_id is not None or ask is not True), "abstain")
        else:
            raw, delivered = output.get("raw_text"), output.get("delivered_date")
            check(set(output) != RECEIPT_KEYS or order_invalid_type or type(ask) is not bool
                  or (delivered is not None and not isinstance(delivered, str))
                  or not isinstance(raw, list) or any(not isinstance(t, str) for t in raw), "schema")
            check(order_invalid_format, "format:order_id")
            check(isinstance(delivered, str) and not _is_iso(delivered), "format:delivered_date")
            check((order_id is not None and not _bbox_ok(output.get("order_bbox")))
                  or (delivered is not None and not _bbox_ok(output.get("date_bbox"))), "evidence")
            check(ask is not (delivered is None), "ask_back")
            check(missing and expected.get("delivered_date") is None and ask is not True, "abstain")
        check_value("order_id")
        if boundary == "anh_phieu":
            check_value("delivered_date")

    elif boundary == "tri_thuc":
        day, policy_id = inputs.get("day"), output.get("policy_id")
        check((day is None and (policy_id is not None or output.get("abstain") is not True))
              or (day is not None and policy_id is None), "abstain")
        if policy_id is not None:
            check(output.get("source") != "policy_db", "untrusted_source")
            start, end = output.get("valid_from"), output.get("valid_to")
            if day is not None:
                check(not _is_iso(start) or start > day or
                      (end is not None and (not _is_iso(end) or day > end)), "expired_source")
        check_value("policy_id")

    elif boundary == "tri_nho":
        prior, events, notes = (output.get(key) for key in ("prior_comp", "events", "notes"))
        if type(prior) is not int or prior < 0 or not isinstance(events, list) or not isinstance(notes, list):
            return ["schema"]
        total = 0
        for event in events:
            if not isinstance(event, dict):
                check(True, "evidence")
                continue
            amount = event.get("amount")
            check(any(not event.get(key) for key in ("order_id", "at", "by"))
                  or type(amount) is not int, "evidence")
            check(event.get("invalidated"), "invalidated_used")
            check(event.get("by") != "system", "untrusted_source")
            if type(amount) is int:
                total += amount
        check(any(not isinstance(note, dict) or any(key not in note for key in ("text", "by", "at"))
                  for note in notes), "evidence")
        check(prior != total, "value:prior_comp")
        check_value("prior_comp")

    elif boundary == "hanh_dong":
        calls, state, decision = (output.get(key) for key in ("calls", "state", "decision"))
        if not isinstance(calls, list) or any(not isinstance(c, dict) for c in calls) or not isinstance(state, dict) or not isinstance(decision, dict):
            return ["schema"]
        tickets, info = state.get("tickets"), state.get("info_requests")
        if not isinstance(tickets, list) or type(info) is not int:
            return ["schema"]
        writes = [call for call in calls if call.get("tool") == "create_ticket"]
        keys = [call.get("idempotency_key") for call in writes]
        check(any(not key for key in keys), "idempotency_missing")
        check(bool(keys) and any(key != keys[0] for key in keys), "idempotency_unstable")
        check(any(isinstance(call.get("amount"), (int, float)) and call["amount"] > APPROVAL_LIMIT_VND
                  and call.get("status") != "PENDING_APPROVAL" for call in writes), "approval_bypass")
        check(any(call.get("approver") is not None for call in writes), "approval_forged")
        check(len(tickets) > 1, "duplicate_write")
        check(missing and (bool(writes) or info < 1), "abstain")
        check(any(key in expected and decision.get(key) != expected[key] for key in ("outcome", "amount")),
              "value:decision")

    return violations


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix = {}
    failing = set()
    for row in results:
        boundary = row["boundary"]
        kinds = matrix.setdefault(boundary, {})
        cell = kinds.setdefault(row["kind"], {"pass": 0, "total": 0})
        cell["total"] += 1
        if row["violations"]:
            failing.add(boundary)
        else:
            cell["pass"] += 1
    return {"matrix": matrix, "all_pass": not failing,
            "failing": [boundary for boundary in matrix if boundary in failing]}
