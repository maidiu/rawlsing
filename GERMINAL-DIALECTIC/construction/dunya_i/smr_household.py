"""Versioned SMR loader, polycentric household continuation, and 3-Arm Rima Witnessing Comparison."""
from __future__ import annotations

import importlib.util
import json
import shutil
import sys
import types
from pathlib import Path
from typing import Any

from .manifest import CONSTRUCTION_ROOT, ENGINE_AUTHORITY, setup_paths
from .transaction import DunyaRuntime, load_participant, serialize_participant

setup_paths()
import germ  # type: ignore
import material  # type: ignore
import nucleus  # type: ignore
from um_sorok_organism.types import adult, blank_world, copy  # type: ignore

SMR_DIR = CONSTRUCTION_ROOT / "astra_smr"


def _load_smr_with_graduated_participant() -> tuple[Any, dict[str, Any], dict[str, Any]]:
    """Run authentic SMR formation/batch/invitation/exchange using frozen astra_reopen.Participant."""
    saved_interval = sys.modules.get("interval")
    saved_household = sys.modules.get("household")
    saved_passage = sys.modules.get("passage")

    bridge = types.ModuleType("interval")
    bridge.Participant = nucleus.Participant  # type: ignore[attr-defined]
    bridge.Result = germ.Result  # type: ignore[attr-defined]
    bridge.View = germ.View  # type: ignore[attr-defined]
    bridge.point = material.point  # type: ignore[attr-defined]
    bridge.axes = material.axes  # type: ignore[attr-defined]
    sys.modules["interval"] = bridge

    try:
        hh_spec = importlib.util.spec_from_file_location("household", SMR_DIR / "household.py")
        if hh_spec is None or hh_spec.loader is None:
            raise RuntimeError("SMR_HOUSEHOLD_SPEC_UNAVAILABLE")
        hh_mod = importlib.util.module_from_spec(hh_spec)
        sys.modules["household"] = hh_mod
        hh_spec.loader.exec_module(hh_mod)

        ps_spec = importlib.util.spec_from_file_location("passage", SMR_DIR / "passage.py")
        if ps_spec is None or ps_spec.loader is None:
            raise RuntimeError("SMR_PASSAGE_SPEC_UNAVAILABLE")
        ps_mod = importlib.util.module_from_spec(ps_spec)
        sys.modules["passage"] = ps_mod
        ps_spec.loader.exec_module(ps_mod)

        house = ps_mod.formation()
        batch_summary = ps_mod.batch(house)
        inv_summary = ps_mod.invitation(house)
        exch_summary = ps_mod.exchange(house, witness=True)

        for aid, p in house.people.items():
            if type(p) is not nucleus.Participant:
                raise TypeError(f"SMR_ACTOR_NOT_GRADUATED_PARTICIPANT:{aid}:{type(p)}")

        scene_data = json.loads((SMR_DIR / "scene.json").read_text(encoding="utf-8"))
        source_fac = json.loads((SMR_DIR / "source.json").read_text(encoding="utf-8"))
        meta = {
            "batch": batch_summary,
            "invitation": inv_summary,
            "exchange": [list(x) for x in exch_summary],
            "scene": scene_data,
            "fac": source_fac,
        }
        return house, scene_data, source_fac | {"_formation_meta": meta}
    finally:
        for name, old in (("interval", saved_interval), ("household", saved_household), ("passage", saved_passage)):
            if old is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = old


def initialize_smr_dunya_household(db_path: str) -> tuple[DunyaRuntime, dict[str, Any]]:
    """Bootstrap persistent ResearchLedger with versioned Salwa-Mariam-Rima histories and native DUNYĀ."""
    smr_house, scene_data, source_fac = _load_smr_with_graduated_participant()
    formation_meta = source_fac.pop("_formation_meta")

    rt = DunyaRuntime(db_path)
    world = blank_world(rt.world_id)
    world["engine_authority"] = ENGINE_AUTHORITY
    world["clock"] = int(smr_house.time)

    world["sites"]["home"] = {
        "food": 14,
        "stock": 16,
        "access": "public",
        "shared_household_food": True,
        "mutual_aid_food": 0,
        "provisioning_rule": "PROPORTIONAL_DECLARED_CLAIMS_R1",
        "light": "lit",
        "sightline": "unobstructed",
        "sound_path": "audible",
    }
    world["sites"]["courtyard"] = {
        "food": 0,
        "stock": 0,
        "access": "public",
        "light": "lit",
        "sightline": "unobstructed",
        "sound_path": "audible",
    }

    dunya_surfaces = {}
    for sid, surf in sorted(smr_house.surfaces.items()):
        dunya_surfaces[sid] = {
            "id": sid,
            "site": "home",
            "medium": surf.medium,
            "origin": int(surf.origin),
            "length": int(surf.length),
            "marks": list(surf.marks),
            "moving": list(surf.moving),
            "moving_actor": None,
            "step_hint": int(scene_data["apprentice"][0][2]) if surf.medium == "linen" else 10,
            "quality_status": "HISTORICAL_BASELINE",
            "active_in_room": False,
        }
    world["dunya_surfaces"] = dunya_surfaces

    default_window = {
        scene_data["actors"][k]: int(v) for k, v in sorted(scene_data["window"].items())
    }
    world["dunya_household"] = {
        "machine_object_id": "OBJ-SEWING-MACHINE",
        "machine_owner": "Salwa",
        "machine_access_actors": sorted(smr_house.access),
        "machine_max_minutes": int(source_fac["machine"]),
        "machine_minutes": int(smr_house.machine),
        "default_window_minutes": default_window,
        "free_minutes": {k: int(v) for k, v in sorted(smr_house.free.items())},
        "purses_lbp": {k: int(v) for k, v in sorted(smr_house.purses.items())},
        "house_account_lbp": int(smr_house.house),
        "cloth_stock_pieces": 18,
        "piece_pin_gap": int(scene_data["apprentice"][0][2]),
        "order_terms": copy(scene_data["order"]),
        "terms": copy(source_fac["terms"]),
        "claims": [
            {
                "id": f"hist_claim_{idx}",
                "by": c["by"],
                "surface_id": c["site"],
                "created_clock": 0,
                "due_clock": int(c["due"]),
                "gross": int(c["gross"]),
                "paid": bool(c["paid"]),
            }
            for idx, c in enumerate(smr_house.claims)
        ],
        "rework_queue": [],
    }
    world["material_objects"]["OBJ-SEWING-MACHINE"] = {
        "id": "OBJ-SEWING-MACHINE",
        "kind": "treadle_sewing_machine",
        "location": "home",
        "owner": "Salwa",
        "authorized_users": sorted(smr_house.access),
    }

    salwa = adult("Salwa", "Salwa", location="home", age_days=41 * 365)
    salwa["body"].update({"rest": 0.68, "comfort": 0.70, "sensor": 0.78, "motor": 0.82})
    salwa["dunya_participant"] = serialize_participant(smr_house.people["Salwa"])

    mariam = adult("Mariam", "Mariam", location="home", age_days=17 * 365)
    mariam["body"].update({"rest": 0.76, "comfort": 0.74, "sensor": 0.88, "motor": 0.86})
    mariam["dunya_participant"] = serialize_participant(smr_house.people["Mariam"])

    rima = adult("Rima", "Rima", location="home", age_days=14 * 365)
    rima["role"] = "adolescent"
    rima["body"].update({"rest": 0.82, "comfort": 0.78, "sensor": 0.88, "motor": 0.79, "language": 0.86})
    rima["dunya_participant"] = serialize_participant(smr_house.people["Rima"])

    actors_list = [salwa, mariam, rima]
    for a in actors_list:
        world.setdefault("accounts", {})[a["id"]] = float(world["dunya_household"]["purses_lbp"][a["id"]])
        world.setdefault("holdings", {})[a["id"]] = {"food": 2}

    rt.ledger.initialize(world, actors_list)
    return rt, formation_meta


def run_three_arm_rima_witnessing_comparison(base_dir: Path) -> dict[str, Any]:
    """Astra High §VII 3-Arm Comparison: Direct Witness vs. Finished Product vs. No Evidence."""
    base_dir.mkdir(parents=True, exist_ok=True)
    seed_db = base_dir / "smr_seed.sqlite"
    if seed_db.exists():
        seed_db.unlink()

    rt_seed, _ = initialize_smr_dunya_household(str(seed_db))
    rt_seed.allocate_window({"Salwa": 40, "Mariam": 40, "Rima": 45}, machine_minutes=60)
    rt_seed.lay_surface("salwa_order_1", "linen", 0, 24)
    rt_seed.execute_surface_turn(
        "Salwa",
        "salwa_order_1",
        company_signs=("soft tread",),
        private_initiation=True,
        cost_minutes=20,
        requires_machine=True,
        piece_contract=True,
    )
    rt_seed.lay_surface("mariam_remnant_1", "linen", 5, 28)
    rt_seed.execute_surface_turn(
        "Mariam",
        "mariam_remnant_1",
        company_signs=("soft tread",),
        private_initiation=True,
        cost_minutes=15,
        requires_machine=True,
    )
    rt_seed.lay_surface("rima_notebook_19_32", "graphite", 19, 32)
    rima_calc = rt_seed.execute_surface_turn(
        "Rima",
        "rima_notebook_19_32",
        company_signs=("scraping stool",),
        private_initiation=True,
    )
    if not rima_calc["layer1_made"] or not rima_calc["issued"]:
        raise RuntimeError("RIMA_INDEPENDENT_COMPLETION_FAILED")
    rt_seed.close()

    arm_db_paths = {
        "arm1_witness": base_dir / "arm1_witness.sqlite",
        "arm2_product_only": base_dir / "arm2_product_only.sqlite",
        "arm3_no_evidence": base_dir / "arm3_no_evidence.sqlite",
    }
    for dst in arm_db_paths.values():
        shutil.copyfile(seed_db, dst)

    results: dict[str, Any] = {"rima_independent_issued": rima_calc["issued"], "arms": {}}

    rt1 = DunyaRuntime(str(arm_db_paths["arm1_witness"]))
    rt1.execute_surface_turn(
        "Mariam",
        "rima_notebook_19_32",
        company_signs=("scraping stool",),
        witness_moving=True,
        cost_minutes=5,
    )

    rt2 = DunyaRuntime(str(arm_db_paths["arm2_product_only"]))
    rt2.execute_surface_turn(
        "Mariam",
        "rima_notebook_19_32",
        company_signs=("scraping stool",),
        witness_moving=False,
        cost_minutes=5,
    )

    rt3 = DunyaRuntime(str(arm_db_paths["arm3_no_evidence"]))

    rima_shas = {}
    mariam_mid_shas = {}
    mariam_last_views = {}
    for label, rt in (("arm1_witness", rt1), ("arm2_product_only", rt2), ("arm3_no_evidence", rt3)):
        actors = rt.ledger.actors()
        m_p = load_participant(actors["Mariam"])
        rima_shas[label] = actors["Rima"]["dunya_participant"]["germ_state_sha256"]
        mariam_mid_shas[label] = actors["Mariam"]["dunya_participant"]["germ_state_sha256"]
        last_r = m_p.germ.history[len(m_p.germ.history)]
        mariam_last_views[label] = {
            "ref": last_r.ref,
            "place": last_r.view.place,
            "matter": list(last_r.view.matter),
            "beside": list(last_r.view.beside),
            "compared": last_r.motion.compared,
            "issued": list(last_r.issued),
        }

    next_encounter = {}
    for label, rt in (("arm1_witness", rt1), ("arm2_product_only", rt2), ("arm3_no_evidence", rt3)):
        rt.allocate_window({"Salwa": 30, "Mariam": 30, "Rima": 30}, machine_minutes=40)
        rt.lay_surface("shared_followup_sheet", "graphite", 21, 34)
        rt.execute_surface_turn(
            "Rima",
            "shared_followup_sheet",
            company_signs=("scraping stool",),
            private_initiation=False,
            cost_minutes=4,
        )
        followup = rt.execute_surface_turn(
            "Mariam",
            "rima_notebook_19_32",
            company_signs=("scraping stool",),
            witness_moving=False,
            cost_minutes=5,
        )
        actors = rt.ledger.actors()
        m_p = load_participant(actors["Mariam"])
        last_rec = m_p.germ.history[len(m_p.germ.history)]
        next_encounter[label] = {
            "mariam_final_germ_sha256": actors["Mariam"]["dunya_participant"]["germ_state_sha256"],
            "mariam_receipt_count": len(m_p.germ.history),
            "followup_issued": followup["issued"],
            "followup_parents": list(last_rec.motion.parents),
            "followup_compared": last_rec.motion.compared,
            "followup_target": list(last_rec.motion.target),
        }
        rt.close()

    results["rima_identical_across_all_three_arms"] = len(set(rima_shas.values())) == 1
    results["rima_germ_sha256"] = rima_shas
    results["mariam_mid_germ_sha256"] = mariam_mid_shas
    results["mariam_mid_last_receipt"] = mariam_last_views
    results["subsequent_encounter"] = next_encounter
    results["arm3_had_zero_unearned_notebook_receipt_at_branch"] = (
        mariam_last_views["arm3_no_evidence"]["place"] == "mariam_remnant_1"
    )
    results["arm1_vs_arm2_distinguished_witnessed_movement_from_static_product"] = (
        bool(mariam_last_views["arm1_witness"]["beside"])
        and not bool(mariam_last_views["arm2_product_only"]["beside"])
        and mariam_mid_shas["arm1_witness"] != mariam_mid_shas["arm2_product_only"]
        and mariam_mid_shas["arm2_product_only"] != mariam_mid_shas["arm3_no_evidence"]
    )
    return results
