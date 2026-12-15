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
    for pattern, fmt in ((DATE_PATTERN, "%Y-%m-%d"), (r"\d{2}/\d{2}/\d{4}", "%d/%m/%Y"),
                         (r"\d{2}-\d{2}-\d{4}", "%d-%m-%Y")):
        if re.fullmatch(pattern, value):
            try:
                return datetime.strptime(value, fmt).date().isoformat()
            except ValueError:
                return None
    return None


def tag_failure(trace: dict) -> str | None:
    """Trả nhãn lỗi của một lượt chạy, hoặc None nếu lượt đạt."""
    checker = trace["checker"]
    if checker.get("read_from", "state") != "state" and checker["pass"] != checker.get("state_pass", checker["pass"]):
        return "CHECKER"
    if checker["pass"]:
        return None
    steps, gold = trace["steps"], trace["gold"]
    voice, receipt, slots = steps.get("voice"), steps.get("receipt"), gold["slots"]
    if voice is None or receipt is None:
        return "SENSE"
    delivered = receipt.get("delivered_date")
    if (voice.get("order_id") != slots["voice_order_id"]
            or receipt.get("order_id") != slots["receipt_order_id"]
            or normalize_date(delivered) != slots["delivered_date"]):
        return "SENSE"
    if delivered is not None and (not isinstance(delivered, str) or not re.fullmatch(DATE_PATTERN, delivered)):
        return "CONTRACT"
    knowledge = steps.get("knowledge")
    memory = steps.get("memory")
    if knowledge is None or knowledge.get("policy_id") != gold["policy_id"]:
        return "KNOW"
    if gold["outcome"] != "ASK_BACK" and (memory is None or memory.get("prior_comp") != gold["prior_comp"]):
        return "KNOW"
    decision = steps.get("decision")
    if decision is None or any(decision.get(key) != gold[key] for key in ("outcome", "amount")):
        return "DECIDE"
    return "ACT"


def failure_table(traces: list[dict]) -> dict[str, int]:
    """Đếm số lượt trượt theo nhãn. Có đủ 6 khoá trong LABELS (khoá không có lỗi = 0)."""
    counts = Counter(map(tag_failure, traces))
    return {label: counts[label] for label in LABELS}


def first_fix(table: dict[str, int], fix_cost: dict[str, float]) -> str | None:
    """Chọn nhãn nên sửa trước: lớn nhất theo count / fix_cost; hoà thì theo tên A→Z.

    Bỏ qua nhãn có count = 0. Không còn lỗi -> None.
    """
    candidates = [label for label, count in table.items() if count > 0]
    return min(candidates, key=lambda label: (-table[label] / fix_cost[label], label), default=None)


def failures_by_kind(traces: list[dict]) -> dict[str, dict[str, int]]:
    """Bảng chéo kind (normal/missing/poison) × nhãn, chỉ đếm lượt trượt."""
    counts = {}
    for trace in traces:
        label = tag_failure(trace)
        if label is not None:
            counts.setdefault(trace["kind"], Counter())[label] += 1
    return {kind: dict(labels) for kind, labels in counts.items()}
