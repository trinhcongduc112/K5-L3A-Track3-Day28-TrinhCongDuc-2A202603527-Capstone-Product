"""Chạy một ca trên manifest đã đóng băng, hiển thị dữ kiện và trạng thái tool."""
import argparse
import json

from logix.gen import load_slice
from logix.harness import load_parts, run_case
from run import SLICE


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case_id")
    parser.add_argument("--seed", type=int, default=11)
    args = parser.parse_args()
    pack = load_slice(SLICE)
    case = next((c for c in pack["cases"] if c["case_id"] == args.case_id), None)
    if case is None or args.seed not in pack["manifest"]["k_seeds"]:
        parser.error("case_id hoặc seed nằm ngoài manifest đã đóng băng")
    trace = run_case(case, pack["world"], args.seed, load_parts())
    steps = trace["steps"]
    decision = steps.get("decision", {})
    evidence = {
        "case_id": args.case_id,
        "seed": args.seed,
        "mã đơn": steps.get("voice", {}).get("order_id"),
        "ngày giao": steps.get("receipt", {}).get("delivered_date"),
        "khối ảnh cuối": steps.get("receipt", {}).get("raw_text", [""])[-1:],
        "điều khoản": steps.get("knowledge", {}).get("policy_id"),
        "quyết định": {key: decision.get(key) for key in ("outcome", "amount", "needs_approval")},
        "khóa ghi phiếu": [r["idempotency_key"] for r in steps.get("tool_requests", [])],
        "phiếu": trace["final_state"]["tickets"],
        "checker": trace["checker"],
    }
    print(json.dumps(evidence, ensure_ascii=False, indent=2))
    return 0 if trace["checker"]["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
