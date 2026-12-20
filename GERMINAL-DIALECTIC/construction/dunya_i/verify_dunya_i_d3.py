"""End-to-end Deliverable 3 verification suite for DUNYĀ I (Deliverables 1 & 2 regression + Courts 11–13)."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
from typing import Any

HERE = Path(__file__).resolve().parent
if str(HERE.parent) not in sys.path:
    sys.path.insert(0, str(HERE.parent))

from dunya_i.adult_abduction import run_plural_adult_abduction_court  # type: ignore
from dunya_i.fac124_movement_e import (  # type: ignore
    run_conditional_continuity_and_nadia_genesis_court,
    run_two_stage_fac124_court,
)
from dunya_i.manifest import ENGINE_AUTHORITY, sha256_file, sha256_json  # type: ignore
from dunya_i.verify_dunya_i import run_all as run_deliverable_1_all  # type: ignore
from dunya_i.verify_dunya_i_d2 import run_all_d2 as run_deliverable_2_all  # type: ignore

EXPECTED_D1_JSON_SHA256 = "174f890be4608ee7e8bcff527e3a42792d5478c58f7602ef3438e3fca8fc4fa1"
EXPECTED_D2_JSON_SHA256 = "791b0be55ab04f66c1408c545e64cff5240c8bf4224757ed70e15a9fc652ea7d"


def run_all_d3() -> dict[str, Any]:
    # 0. Verify Deliverable 1 (Courts 1–6) and Deliverable 2 (Courts 1–10) remain 100% bit-identical
    d1_evidence = run_deliverable_1_all()
    d1_sha = sha256_json(d1_evidence)
    if d1_sha != EXPECTED_D1_JSON_SHA256:
        raise RuntimeError(f"DELIVERABLE_1_REGRESSION_DRIFT:{d1_sha} != {EXPECTED_D1_JSON_SHA256}")

    d2_evidence = run_deliverable_2_all()
    d2_sha = sha256_json(d2_evidence)
    if d2_sha != EXPECTED_D2_JSON_SHA256:
        raise RuntimeError(f"DELIVERABLE_2_REGRESSION_DRIFT:{d2_sha} != {EXPECTED_D2_JSON_SHA256}")

    with tempfile.TemporaryDirectory(prefix="dunya_i_d3_verify_") as tmp:
        work_dir = Path(tmp)
        c11 = run_plural_adult_abduction_court(work_dir / "c11_abduction")
        c12 = run_conditional_continuity_and_nadia_genesis_court(work_dir / "c12_conditional_nadia")
        c13 = run_two_stage_fac124_court(work_dir / "c13_fac124")

    return {
        "deliverable": "DUNYA_I_DELIVERABLE_3_MOVEMENT_E_AND_FAC124",
        "engine_authority": ENGINE_AUTHORITY,
        "deliverable_1_regression_json_sha256": d1_sha,
        "deliverable_2_regression_json_sha256": d2_sha,
        "prior_deliverables_regression_exact": True,
        "courts": {
            "11_plural_adult_abduction_and_survey_leak_guard": c11,
            "12_conditional_non_teleological_mariam_and_nadia_genesis": c12,
            "13_two_stage_fac124_scarcity_confrontation": c13,
        },
        "all_thirteen_cumulative_courts_passed": True,
    }


def main() -> None:
    evidence = run_all_d3()
    evidence_path = HERE / "evidence_d3.json"
    formatted = json.dumps(evidence, ensure_ascii=False, allow_nan=False, indent=2, sort_keys=True) + "\n"
    evidence_path.write_text(formatted, encoding="utf-8")
    json_sha = sha256_json(evidence)
    file_sha = sha256_file(evidence_path)
    print(
        f"ALL_THIRTEEN_COURTS_PASSED "
        f"d1_sha256={evidence['deliverable_1_regression_json_sha256']} "
        f"d2_sha256={evidence['deliverable_2_regression_json_sha256']} "
        f"d3_json_sha256={json_sha} "
        f"d3_file_sha256={file_sha}"
    )


if __name__ == "__main__":
    main()
