"""Chạy bộ contract test ST1 trên stretch/my_product và ghi results/stretch_contracts.json."""
from __future__ import annotations

import json
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
if str(LAB) not in sys.path:
    sys.path.insert(0, str(LAB))

from logix.contract_runner import run_all
from logix.harness import load_parts
from starter.contracts import check_contract, contract_matrix


def run_stretch() -> dict:
    cases = json.loads((LAB / "stretch" / "contract_cases.json").read_text(encoding="utf-8"))
    parts = load_parts("stretch.my_product")
    rows = []
    for r in run_all(cases, parts):
        viol = ["crash"] if r["error"] else check_contract(r["boundary"], r["output"], r["case"])
        rows.append({
            "id": r["id"],
            "boundary": r["boundary"],
            "kind": r["kind"],
            "violations": viol,
            "error": r["error"],
            "note": r["case"]["note"],
        })
    return {"matrix": contract_matrix(rows), "cases": rows}


if __name__ == "__main__":
    res = run_stretch()
    out_path = LAB / "results" / "stretch_contracts.json"
    out_path.parent.mkdir(exist_ok=True)
    out_path.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    m = res["matrix"]
    print(f"ST1 all_pass={m['all_pass']}  failing={m['failing']}")
    for r in res["cases"]:
        status = "ĐẠT" if not r["violations"] else "TRƯỢT: " + ", ".join(r["violations"])
        print(f"  {r['id']:<24} {status}")
