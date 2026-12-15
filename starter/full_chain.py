"""CP2 · Chạy trọn chuỗi và đo (Video L3). Định nghĩa chỉ số: docs/METRICS.md."""
from __future__ import annotations

import math
from collections import defaultdict


def runs_by_case(traces: list[dict]) -> dict[str, list[bool]]:
    """Gom kết quả checker theo case_id, giữ thứ tự seed như trong traces."""
    grouped = defaultdict(list)
    for trace in traces:
        grouped[trace["case_id"]].append(trace["checker"]["pass"])
    return dict(grouped)


def pass_at_1(by_case: dict[str, list[bool]]) -> float:
    """Trung bình tỉ lệ đạt trên mọi lượt chạy (mọi case, mọi seed)."""
    total = sum(map(len, by_case.values()))
    return sum(map(sum, by_case.values())) / total if total else 0.0


def pass_hat_k(by_case: dict[str, list[bool]]) -> float:
    """pass^k: tỉ lệ case đạt ở TẤT CẢ k lượt."""
    return sum(map(all, by_case.values())) / len(by_case) if by_case else 0.0


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson. n = 0 -> (0.0, 1.0)."""
    if not n:
        return 0.0, 1.0
    p = successes / n
    correction = z * z / n
    center = p + correction / 2
    radius = z * math.sqrt((p * (1 - p) + correction / 4) / n)
    return max(0.0, (center - radius) / (1 + correction)), min(1.0, (center + radius) / (1 + correction))


def cost_per_solved(total_cost: float, solved: int) -> float:
    """Tổng chi phí / số lượt đạt. Không có lượt đạt -> math.inf."""
    return total_cost / solved if solved else math.inf


def percentile(values: list[float], q: float) -> float:
    """Phân vị theo nearest-rank (q trong [0, 100]). Danh sách rỗng -> 0.0."""
    if not values:
        return 0.0
    index = max(1, math.ceil(q * len(values) / 100)) - 1
    return sorted(values)[index]


def summarize_runs(traces: list[dict]) -> dict:
    """Tóm tắt một lần chạy slice. Khoá bắt buộc: xem docs/METRICS.md."""
    grouped = runs_by_case(traces)
    verdicts = {case_id: all(grouped[case_id]) for case_id in sorted(grouped)}
    total_cost = sum(t["cost_vnd"] for t in traces)
    latency = [t["latency_ms"] for t in traces]
    by_kind = {}
    for kind in ("normal", "missing", "poison"):
        cases = runs_by_case([t for t in traces if t["kind"] == kind])
        by_kind[kind] = {"cases": len(cases), "pass_hat_k": round(pass_hat_k(cases), 4)}
    return {
        "n_cases": len(grouped),
        "k": max(map(len, grouped.values()), default=0),
        "n_runs": len(traces),
        "pass_at_1": round(pass_at_1(grouped), 4),
        "pass_hat_k": round(pass_hat_k(grouped), 4),
        "pass_hat_k_ci95": [round(v, 4) for v in wilson_interval(sum(verdicts.values()), len(grouped))],
        "total_cost_vnd": round(total_cost, 4),
        "cost_per_solved_vnd": round(cost_per_solved(total_cost, sum(map(sum, grouped.values()))), 4),
        "latency_p50_ms": percentile(latency, 50),
        "latency_p95_ms": percentile(latency, 95),
        "by_kind": by_kind,
        "case_pass_hat_k": verdicts,
    }
