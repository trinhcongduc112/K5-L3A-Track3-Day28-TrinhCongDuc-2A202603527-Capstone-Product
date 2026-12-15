"""Đo ST2 so với kết quả CP4 trước ST2 trên cùng manifest."""
import argparse
import json
from pathlib import Path

from starter.compare import compare_runs

ROOT = Path(__file__).resolve().parents[1]


def read(folder: Path, filename: str) -> dict:
    return json.loads((folder / filename).read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline_results", type=Path)
    args = parser.parse_args()
    current_dir = ROOT / "results"
    before = read(args.baseline_results, "cp2_chain.json")
    after = read(current_dir, "cp2_chain.json")
    frozen = (ROOT / "data/my_slice/manifest.sha256").read_text(encoding="utf-8").strip()
    compare = compare_runs(before["after"], after["after"], before["manifest_sha256"],
                           after["manifest_sha256"], frozen)
    if not compare["same_manifest"] or before["after"]["k"] != after["after"]["k"]:
        parser.error("Cần cùng manifest và số seed.")
    result = {"manifest_sha256": frozen, "k": after["after"]["k"], "comparison": compare}
    for label, folder, chain in (("before", args.baseline_results, before), ("after", current_dir, after)):
        result[label] = {
            "summary": chain["after"],
            "failures": read(folder, "cp3_attribution.json")["after"]["table"],
        }
    (current_dir / "stretch_st2.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
