"""Emit one canonical, location-independent Pass 3.3 Unified evidence document to stdout."""
import json
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dunya_ii_pass3.controls import ast_noun_free_audit, graduated_p3, need, pass3_files, pins
from dunya_ii_pass3.courts_p3 import (
    run_38_trajectory_gauntlet_court,
    run_bucket2_fixes_court,
    run_five_benchmarks_court,
    run_pass3_3_tamim_mulching_congealed_work_and_facseamile_court,
    run_r3_contracts_and_discriminants_court,
    run_remont_continuous_laws_court,
    run_unlocks_and_brakes_court,
    run_wave_g_bifurcation_and_horizon_court,
)
from dunya_ii_pass3.ledger import AUTH
from dunya_ii_pass3.schedules_p3 import run_matched_21d_schedules_p3
from dunya_ii_pass3.audit_p33_seams import (
    blocked, contract, critical, edges, exercise, horizon,
    masks, proposed_mask, resolutions, tipped_choice, visible, work,
)


def verify():
    roots = pins()
    sources = pass3_files()
    ast_audit = ast_noun_free_audit()
    with tempfile.TemporaryDirectory(prefix='dunya-ii-pass3-') as scratch:
        directory = Path(scratch)
        (directory / 'p33_seams').mkdir(parents=True, exist_ok=True)
        result = dict(
            auth=AUTH,
            architecture_admission='CLOSED__SOURCEFREE_PRE_ADMISSION_BUILD',
            trees=roots,
            sources=sources,
            ast_noun_free_audit=ast_audit,
            bucket2_fixes=run_bucket2_fixes_court(directory / 'bucket2'),
            unlocks_and_brakes=run_unlocks_and_brakes_court(),
            schedules_21d_p3=run_matched_21d_schedules_p3(directory / 'schedules_21d'),
            benchmarks_bm1_to_bm5=run_five_benchmarks_court(directory / 'benchmarks'),
            gauntlet_30_figures=run_38_trajectory_gauntlet_court(),
            r3_contracts_and_discriminants=run_r3_contracts_and_discriminants_court(),
            remont_continuous_laws=run_remont_continuous_laws_court(),
            wave_g_bifurcation_and_horizon=run_wave_g_bifurcation_and_horizon_court(),
            pass3_3_tamim_mulching_congealed_work_and_facseamile=run_pass3_3_tamim_mulching_congealed_work_and_facseamile_court(),
            astra_p33_seams_audit={
                p.__name__: exercise(p, directory / 'p33_seams')
                for p in (horizon, blocked, critical, resolutions, tipped_choice, proposed_mask, masks, contract, edges, visible, work)
            },
            inherited_graduated=graduated_p3(),
        )
    need(sources == pass3_files(), 'Pass 3 candidate changed during verification')
    need(roots == pins(), 'control, Pass 1, or Pass 2 identity drifted')
    return result


if __name__ == '__main__':
    print(json.dumps(verify(), sort_keys=True, ensure_ascii=False, allow_nan=False, indent=2))
