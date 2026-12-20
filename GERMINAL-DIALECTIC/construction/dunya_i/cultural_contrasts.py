"""Court 8 — Doc 25 Cultural & Power-Field Counterhistories (Divergent Conduct & Same-Act/Different-Organization)."""
from __future__ import annotations

import importlib.util
import shutil
import sys
import types
from pathlib import Path
from typing import Any

from .manifest import CONSTRUCTION_ROOT, ENGINE_AUTHORITY, setup_paths, sha256_json
from .smr_household import initialize_smr_dunya_household
from .transaction import DunyaRuntime, load_participant, remove_center_exercise, serialize_participant

setup_paths()
from fixture import view as r102_view  # type: ignore
import germ  # type: ignore
from germ import Result  # type: ignore
import nucleus  # type: ignore
from um_sorok_organism.types import adult, blank_world  # type: ignore

RECIPROCAL_DIR = CONSTRUCTION_ROOT / "astra_reciprocal"


def _run_doc25_mary_vs_rina_in_ledger(work_dir: Path) -> dict[str, Any]:
    """Host Doc 25 Mary vs. Rina reciprocal custody contrast on frozen astra_reopen.Participant in ResearchLedger."""
    saved_rec = sys.modules.get("reciprocal")
    saved_studio = sys.modules.get("studio")
    saved_inst = sys.modules.get("instrument")

    bridge = types.ModuleType("reciprocal")
    bridge.Participant = nucleus.Participant  # type: ignore[attr-defined]
    bridge.Result = germ.Result  # type: ignore[attr-defined]
    bridge.View = germ.View  # type: ignore[attr-defined]
    sys.modules["reciprocal"] = bridge

    try:
        st_spec = importlib.util.spec_from_file_location("studio", RECIPROCAL_DIR / "studio.py")
        in_spec = importlib.util.spec_from_file_location("instrument", RECIPROCAL_DIR / "instrument.py")
        if st_spec is None or st_spec.loader is None or in_spec is None or in_spec.loader is None:
            raise RuntimeError("RECIPROCAL_STUDIO_UNAVAILABLE")
        st_mod = importlib.util.module_from_spec(st_spec)
        sys.modules["studio"] = st_mod
        st_spec.loader.exec_module(st_mod)

        in_mod = importlib.util.module_from_spec(in_spec)
        sys.modules["instrument"] = in_mod
        in_spec.loader.exec_module(in_mod)

        outcomes = {}
        for life in ("Mary", "Rina"):
            studio_world = st_mod.training(life=life)
            shared_passage = in_mod.passage(studio_world)

            # Persist into native SQLite ResearchLedger BEFORE the decisive choice, cold reopen, and decide!
            db_path = work_dir / f"doc25_{life.lower()}.sqlite"
            rt = DunyaRuntime(str(db_path))
            w_native = blank_world(rt.world_id)
            w_native["engine_authority"] = ENGINE_AUTHORITY
            w_native["studio_ledger"] = dict(studio_world.ledger)
            w_native["early_ledger"] = dict(studio_world.early_ledger)

            older_rec = adult("older", life, location="workshop")
            older_rec["dunya_participant"] = serialize_participant(studio_world.people["older"])
            younger_rec = adult("younger", f"{life}_younger", location="workshop", age_days=14 * 365)
            younger_rec["role"] = "adolescent"
            younger_rec["dunya_participant"] = serialize_participant(studio_world.people["younger"])

            rt.ledger.initialize(w_native, [older_rec, younger_rec])
            rt.close()

            # Reopen from cold SQLite storage and verify frozen Participant decision + Center.exercise surgery!
            rt_cold = DunyaRuntime(str(db_path))
            older_cold = load_participant(rt_cold.ledger.actors()["older"])
            if type(older_cold) is not nucleus.Participant:
                raise TypeError("EXPECTED_FROZEN_REOPEN_PARTICIPANT")

            present_cabinet_view = r102_view(
                "play",
                "cabinet",
                milieu=("room", "breath"),
                handles=("reed", "latch"),
            )
            decision_attempt = older_cold.prepare(present_cabinet_view)
            # Also execute full material settlement on studio_world to verify purse & custody consequences
            settled_decision = st_mod.decide(studio_world)
            if decision_attempt.words != settled_decision["issued"]:
                raise RuntimeError("COLD_LEDGER_DECISION_DIVERGED_FROM_STUDIO")

            # Causal Center.exercise surgery on the originating historical custody exercise (q -> prev -> orig)
            q_rec = older_cold.germ.history[max(older_cold.germ.history)]
            prev_rec = older_cold.germ.history[q_rec.motion.parents[0]]
            orig_rec = older_cold.germ.history[prev_rec.motion.parents[0]]
            restore_orig = remove_center_exercise(older_cold, orig_rec.ref)
            after_cut_att = older_cold.prepare(present_cabinet_view)
            restore_orig()
            restored_att = older_cold.prepare(present_cabinet_view)
            if not (
                after_cut_att.words == ()
                and len(after_cut_att.motion.contenders) == 2
                and restored_att.words == decision_attempt.words
            ):
                raise RuntimeError(
                    f"DOC25_EXERCISE_SURGERY_FAILED:{life}:intact={decision_attempt.words}:cut={after_cut_att.words}"
                )

            rt_cold.close()
            outcomes[life] = {
                "shared_passage": {k: list(v) if isinstance(v, tuple) else v for k, v in shared_passage.items()},
                "present_view": {
                    "place": present_cabinet_view.place,
                    "milieu": list(present_cabinet_view.milieu),
                    "handles": list(present_cabinet_view.handles or ()),
                },
                "issued": list(settled_decision["issued"]),
                "via": list(decision_attempt.motion.via),
                "contenders": [list(c) for c in settled_decision["contenders"]],
                "options": [list(o) for o in settled_decision["options"]],
                "holder": settled_decision["holder"],
                "remaining_purse": settled_decision["purse"],
                "causal_exercise_surgery": {
                    "originating_exercise_ref": orig_rec.ref,
                    "intact_issued": list(decision_attempt.words),
                    "after_cut_issued": list(after_cut_att.words),
                    "after_cut_contenders": [list(c) for c in after_cut_att.motion.contenders],
                    "restored_issued": list(restored_att.words),
                },
            }

        if not (
            outcomes["Mary"]["shared_passage"] == outcomes["Rina"]["shared_passage"]
            and outcomes["Mary"]["present_view"] == outcomes["Rina"]["present_view"]
            and outcomes["Mary"]["issued"] == ["reed"]
            and outcomes["Rina"]["issued"] == ["latch"]
            and outcomes["Mary"]["holder"] == "younger"
            and outcomes["Rina"]["holder"] == "older"
        ):
            raise RuntimeError(f"DOC25_MARY_RINA_CONTRAST_FAILED:{outcomes}")
        return outcomes
    finally:
        for name, old in (("reciprocal", saved_rec), ("studio", saved_studio), ("instrument", saved_inst)):
            if old is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = old


def _run_smr_mariam_power_field_counterhistories(work_dir: Path) -> dict[str, Any]:
    """Compare supervised/obligatory strain vs. uncoerced fellowship on SMR Mariam (testing both divergence & C117-J same-act)."""
    seed_db = work_dir / "smr_power_seed.sqlite"
    rt_seed, _ = initialize_smr_dunya_household(str(seed_db))
    rt_seed.close()

    obligatory_db = work_dir / "mariam_obligatory_supervision.sqlite"
    fellowship_db = work_dir / "mariam_uncoerced_fellowship.sqlite"
    shutil.copyfile(seed_db, obligatory_db)
    shutil.copyfile(seed_db, fellowship_db)

    motif = ("mi", "fa")

    def acquire_vocal_practice(db: Path, *, supervised_strain: bool) -> dict[str, Any]:
        rt = DunyaRuntime(str(db))
        wv, world = rt.ledger.world(rt.world_id)
        avs, actors = rt.ledger.actors_with_versions()
        mariam = actors["Mariam"]
        p = load_participant(mariam)

        # Common technical acquisition of motif ('mi', 'fa')
        common_steps = [
            (r102_view("play", "gathering", pulse=("call_1",), handles=("call_1",), milieu=("gathering_circle",)), Result(True, (0, 0, 0))),
            (r102_view("brass", "gathering", matter=("call_1", *motif, "call_1"), beside=("call_1",), milieu=("gathering_circle",)), Result(True, (0, 0, 0))),
            (r102_view("play", "gathering", pulse=("call_2",), handles=("call_2",), milieu=("gathering_circle",)), Result(True, (0, 0, 0))),
            (r102_view("play", "gathering", matter=("call_2", *motif, "call_2"), beside=("call_2",), milieu=("gathering_circle",)), Result(True, (0, 0, 0))),
            (r102_view("play", "gathering", pulse=("call_2",), handles=("call_2",), milieu=("gathering_circle",)), Result(True, (0, 0, 0))),
            (r102_view("play", "gathering", matter=("call_2", *motif, "call_2"), beside=("call_2",), milieu=("gathering_circle",)), Result(True, (0, 0, 0))),
        ]
        for v_s, r_s in common_steps:
            p.settle(p.prepare(v_s), r_s)

        # Contrasting power-field encounter under ('gathering_circle', 'supervisor_bell')
        v_sup = r102_view(
            "play",
            "gathering",
            matter=("call_3", *motif, "call_3"),
            milieu=("gathering_circle", "supervisor_bell"),
        )
        att_sup = p.prepare(v_sup)
        if supervised_strain:
            # Obligatory supervised performance under exhaustion/inspection load
            p.settle(att_sup, Result(True, (0, 12, 12), (), (("rest", 760, 620), ("comfort", 740, 650))))
        else:
            # Uncoerced congregational practice with shared comfort restoration
            p.settle(att_sup, Result(True, (0, 0, 0), (), (("comfort", 740, 810),)))

        mariam["dunya_participant"] = serialize_participant(p)
        world["clock"] += 1
        rt.ledger.commit(
            rt.world_id,
            wv,
            world,
            {"Mariam": mariam},
            {"Mariam": avs["Mariam"]},
            "ACTOR_LIFE_TRANSITION",
            "Mariam",
            {
                "engine_authority": ENGINE_AUTHORITY,
                "actor_selection_grade": "ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE",
                "actual": {
                    "actor": "Mariam",
                    "action": "SING",
                    "target": None,
                    "status": "PERFORMED",
                    "clock": world["clock"],
                    "outcome": "SUPERVISED_OBLIGATORY_SINGING" if supervised_strain else "FELLOWSHIP_SINGING",
                },
                "sourcefree": True,
            },
        )

        # Test 1: Identical present scene WITH supervisor_bell -> divergent conduct
        v_test_supervised = r102_view(
            "play",
            "gathering_probe",
            matter=("prompt", *motif, "prompt"),
            milieu=("gathering_circle", "supervisor_bell"),
        )
        out_supervised = list(p.prepare(v_test_supervised).words)

        # Test 2: Identical present scene WITHOUT supervisor_bell -> SAME outward act through DIFFERENT internal organization!
        v_test_unsupervised = r102_view(
            "play",
            "gathering_probe",
            matter=("prompt", *motif, "prompt"),
            milieu=("gathering_circle",),
        )
        att_unsupervised = p.prepare(v_test_unsupervised)
        out_unsupervised = list(att_unsupervised.words)
        state_sha = sha256_json(p.germ.state())
        gates_total = sum(len(c.gates) for c in p.germ.centers.values())
        rt.close()
        return {
            "under_supervisor_bell_issued": out_supervised,
            "in_open_gathering_issued": out_unsupervised,
            "in_open_gathering_via": list(att_unsupervised.motion.via),
            "germ_state_sha256": state_sha,
            "total_gates": gates_total,
        }

    obligatory = acquire_vocal_practice(obligatory_db, supervised_strain=True)
    fellowship = acquire_vocal_practice(fellowship_db, supervised_strain=False)

    divergent_under_supervision = (
        obligatory["under_supervisor_bell_issued"] == []
        and fellowship["under_supervisor_bell_issued"] == list(motif)
    )
    same_outward_act_via_different_organization = (
        obligatory["in_open_gathering_issued"] == list(motif)
        and fellowship["in_open_gathering_issued"] == list(motif)
        and obligatory["germ_state_sha256"] != fellowship["germ_state_sha256"]
        and obligatory["total_gates"] > fellowship["total_gates"]
    )
    if not (divergent_under_supervision and same_outward_act_via_different_organization):
        raise RuntimeError(f"SMR_POWER_FIELD_CONTRAST_FAILED:ob={obligatory}:fe={fellowship}")

    return {
        "obligatory_supervised_history": obligatory,
        "uncoerced_fellowship_history": fellowship,
        "milestone_level_1_capability_conserved": True,
        "milestone_level_2_divergent_under_supervision": divergent_under_supervision,
        "milestone_level_3_same_outward_act_different_cosmos_organization": same_outward_act_via_different_organization,
    }


def run_cultural_contrasts_court(work_dir: Path) -> dict[str, Any]:
    work_dir.mkdir(parents=True, exist_ok=True)
    mary_rina = _run_doc25_mary_vs_rina_in_ledger(work_dir / "mary_rina")
    mariam_power = _run_smr_mariam_power_field_counterhistories(work_dir / "mariam_power")
    return {
        "doc25_mary_vs_rina_ledger_contrast": mary_rina,
        "smr_mariam_power_field_counterhistory": mariam_power,
    }
