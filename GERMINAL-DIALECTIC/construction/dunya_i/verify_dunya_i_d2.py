"""End-to-end Deliverable 2 verification suite for DUNYĀ I (Deliverable 1 regression + Courts 7–10)."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE.parent) not in sys.path:
    sys.path.insert(0, str(HERE.parent))

from dunya_i.cultural_contrasts import run_cultural_contrasts_court  # type: ignore
from dunya_i.grounding_c118 import run_c118_seven_case_court  # type: ignore
from dunya_i.manifest import ENGINE_AUTHORITY, sha256_file, sha256_json  # type: ignore
from dunya_i.tacit_and_compression import (  # type: ignore
    run_routines_and_formative_compression_comparison,
    run_tacit_non_instrumental_confrontation,
)
from dunya_i.verify_dunya_i import run_all as run_deliverable_1_all  # type: ignore

EXPECTED_D1_JSON_SHA256 = "174f890be4608ee7e8bcff527e3a42792d5478c58f7602ef3438e3fca8fc4fa1"


def run_all_d2() -> dict[str, Any]:
    # 0. Verify Deliverable 1 (Checks 1–6) remains 100% bit-identical
    d1_evidence = run_deliverable_1_all()
    d1_sha = sha256_json(d1_evidence)
    if d1_sha != EXPECTED_D1_JSON_SHA256:
        raise RuntimeError(f"DELIVERABLE_1_REGRESSION_DRIFT:{d1_sha} != {EXPECTED_D1_JSON_SHA256}")

    with tempfile.TemporaryDirectory(prefix="dunya_i_d2_verify_") as tmp:
        work_dir = Path(tmp)
        c7 = run_c118_seven_case_court(work_dir / "c7_c118")
        c8 = run_cultural_contrasts_court(work_dir / "c8_doc25")
        c9 = run_tacit_non_instrumental_confrontation(work_dir / "c9_tacit")
        c10 = run_routines_and_formative_compression_comparison(work_dir / "c10_compression")

    return {
        "deliverable": "DUNYA_I_DELIVERABLE_2_MOVEMENTS_B_AND_C",
        "engine_authority": ENGINE_AUTHORITY,
        "deliverable_1_regression_json_sha256": d1_sha,
        "deliverable_1_regression_exact": True,
        "courts": {
            "7_c118_seven_case_grounding_and_institutional_closure": c7,
            "8_doc25_cultural_and_power_field_counterhistories": c8,
            "9_tacit_non_instrumental_confrontation": c9,
            "10_germ_routines_and_formative_compression_comparison": c10,
        },
        "all_ten_cumulative_courts_passed": True,
    }


def main() -> None:
    evidence = run_all_d2()
    evidence_path = HERE / "evidence_d2.json"
    formatted = json.dumps(evidence, ensure_ascii=False, allow_nan=False, indent=2, sort_keys=True) + "\n"
    evidence_path.write_text(formatted, encoding="utf-8")
    json_sha = sha256_json(evidence)
    file_sha = sha256_file(evidence_path)
    print(f"ALL_TEN_COURTS_PASSED d1_sha256={evidence['deliverable_1_regression_json_sha256']} d2_json_sha256={json_sha} d2_file_sha256={file_sha}")


if __name__ == "__main__":
    main()
