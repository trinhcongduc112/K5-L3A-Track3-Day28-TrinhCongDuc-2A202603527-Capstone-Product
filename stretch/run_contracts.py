"""Chạy ST1 trước/sau bằng cùng contract matrix của Day 28."""
import argparse
import json
import sys
from pathlib import Path
from types import SimpleNamespace

from logix.contract_runner import run_all
from logix.harness import load_parts
from starter.contracts import check_contract, contract_matrix

ROOT = Path(__file__).resolve().parents[1]


def evaluate(cases: list[dict], parts: dict) -> dict:
    rows = run_all(cases, parts)
    for row in rows:
        row["violations"] = check_contract(row["boundary"], row["output"], row["case"])
    return {**contract_matrix(rows), "cases": rows}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for day in (18, 25, 26):
        parser.add_argument(f"--day{day}", type=Path)
    args = parser.parse_args()
    for day, source_dir in ((18, "lab/src"), (25, "src"), (26, "src")):
        explicit = getattr(args, f"day{day}")
        candidates = [explicit] if explicit else sorted(ROOT.parent.glob(f"*Day{day}*"))
        matches = [path / source_dir for path in candidates if (path / source_dir).is_dir()]
        if len(matches) != 1:
            parser.error(f"Cần đúng một checkout N{day}. Dùng --day{day} PATH.")
        sys.path.insert(0, str(matches[0].resolve()))

    cases = json.loads((ROOT / "stretch/contract_cases.json").read_text(encoding="utf-8"))
    parts = load_parts("stretch.my_product")
    before = {**parts, "receipt": SimpleNamespace(parse=parts["receipt"].parse_before)}
    results = {"before": evaluate(cases, before), "after": evaluate(cases, parts)}
    path = ROOT / "results/stretch_contracts.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for stage, result in results.items():
        failing = [row["id"] for row in result["cases"] if row["violations"]]
        print(f"{stage}: {len(cases) - len(failing)}/{len(cases)}, trượt: {failing}")
    return 0 if results["after"]["all_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
