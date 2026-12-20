"""Court 7 — Seven-Case C118-J Historical & Material Grounding Taxonomy with Native Institutional Lifecycle."""
from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

from .manifest import ENGINE_AUTHORITY, canonical_json, setup_paths, sha256_json
from .situation import SituationBuilder
from .smr_household import initialize_smr_dunya_household
from .transaction import (
    DunyaRuntime,
    load_participant,
    remove_center_exercise,
    serialize_participant,
)

setup_paths()
from fixture import view as r102_view  # type: ignore
from germ import Result, View  # type: ignore
from um_sorok_organism.institutional_lifecycle import (  # type: ignore
    POLICY as LIFECYCLE_POLICY,
    entry_allowed,
    operation_evaluation,
    phase_at,
    settle_boundary,
)
from um_sorok_organism.types import copy  # type: ignore
from um_sorok_organism.world import add_cue  # type: ignore

CHORAL_PHRASE = ("la", "so", "mi")


def _install_hall_charter(rt: DunyaRuntime, closure_clock: int) -> dict[str, Any]:
    """Install a native SOURCEFREE_INSTITUTIONAL_LIFECYCLE_R1 charter on 'hall'."""
    wv, world = rt.ledger.world(rt.world_id)
    world["sites"]["hall"]["controller"] = "hall_board"
    world["sites"]["hall"]["access"] = "public"
    world["sites"]["hall"]["light"] = "lit"
    world["sites"]["hall"]["sightline"] = "unobstructed"
    world["sites"]["hall"]["sound_path"] = "audible"
    world.setdefault("accounts", {})["hall_board"] = 25.0
    world["institutions"]["hall_board"]["controls"] = "hall"

    charter = {
        "id": "charter_nabatieh_choral_hall_r1",
        "policy": LIFECYCLE_POLICY,
        "source_ref": "SOURCEFREE_CHORAL_HALL_SCHEDULE_R1",
        "controller": "hall_board",
        "operations": ["SING", "PRACTICE"],
        "restrict_entry": True,
        "restrict_supply": False,
        "transitions": [
            {
                "id": "hall_transition_ended_1",
                "clock": int(closure_clock),
                "state": "ENDED",
                "notice": {
                    "location": "hall",
                    "public_text": "Choral practice hall closed indefinitely.",
                    "visible_days": 30,
                    "public_terms": ["hall_closed", "institutional_cessation"],
                },
            }
        ],
    }
    world["institutional_lifecycle_charters"] = {"hall": charter}
    world["institutional_lifecycle_history"] = []
    world["clock"] += 1
    committed = rt.ledger.commit(
        rt.world_id,
        wv,
        world,
        {},
        {},
        "SOURCEFREE_INSTITUTIONAL_CHARTER_REGISTERED",
        None,
        {"charter": copy(charter), "world_only_not_actor_experience": True},
    )
    return {"receipt": committed["id"], "closure_clock": closure_clock, "charter_id": charter["id"]}


def _move_actor(rt: DunyaRuntime, actor_id: str, destination: str) -> dict[str, Any]:
    """Attempt physical movement to destination, respecting institutional entry_allowed."""
    wv, world = rt.ledger.world(rt.world_id)
    actor_versions, actors = rt.ledger.actors_with_versions()
    actor = actors[actor_id]
    world["clock"] += 1
    settle_boundary(world)
    permitted = entry_allowed(world, destination)
    if permitted:
        actor["location"] = destination
        world["positions"][actor_id] = destination
        status = "PERFORMED"
    else:
        status = "BLOCKED_BY_INSTITUTIONAL_CLOSURE"
    committed = rt.ledger.commit(
        rt.world_id,
        wv,
        world,
        {actor_id: actor},
        {actor_id: actor_versions[actor_id]},
        "ACTOR_LIFE_TRANSITION",
        actor_id,
        {
            "engine_authority": ENGINE_AUTHORITY,
            "actor_selection_grade": "ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE",
            "actual": {
                "actor": actor_id,
                "action": "MOVE",
                "target": None,
                "destination": destination,
                "status": "PERFORMED" if permitted else "BLOCKED",
                "clock": world["clock"],
                "outcome": status,
            },
            "sourcefree": True,
        },
    )
    return {"receipt": committed["id"], "permitted": permitted, "location": actor["location"], "clock": world["clock"]}


def _acquire_hall_choral_center_at_hall(rt: DunyaRuntime, actor_id: str = "Mariam") -> dict[str, Any]:
    """Acquire a genuine vocal phrase opening on frozen Participant while 'hall' is OPERATING."""
    wv, world = rt.ledger.world(rt.world_id)
    if phase_at(world, "hall")["phase"] != "OPERATING":
        raise RuntimeError("HALL_MUST_BE_OPERATING_FOR_FORMATION")
    actor_versions, actors = rt.ledger.actors_with_versions()
    actor = actors[actor_id]
    if actor["location"] != "hall":
        raise RuntimeError("ACTOR_MUST_BE_AT_HALL")
    p = load_participant(actor)
    before_centers = set(p.germ.centers.keys())

    # Two distinct vocal calls ('tune_a', 'tune_b') answered by the hall choir with 3-note CHORAL_PHRASE:
    # step 1 issues ('la',) (1 mark) and step 3 grows to ('la', 'so') (2 marks, qualifying Germ.openings so next reach is 3 marks).
    steps = [
        (r102_view("play", "hall_choir", pulse=("tune_a",), handles=("tune_a",), milieu=("choral_hall",)), Result(True, (0, 0, 0))),
        (r102_view("brass", "hall_choir", matter=("tune_a", *CHORAL_PHRASE, "tune_a"), beside=("tune_a",), milieu=("choral_hall",)), Result(True, (0, 0, 0))),
        (r102_view("play", "hall_choir", pulse=("tune_b",), handles=("tune_b",), milieu=("choral_hall",)), Result(True, (0, 0, 0))),
        (r102_view("play", "hall_choir", matter=("tune_b", *CHORAL_PHRASE, "tune_b"), beside=("tune_b",), milieu=("choral_hall",)), Result(True, (0, 0, 0))),
    ]
    last_receipt = None
    for v_step, res_step in steps:
        last_receipt = p.settle(p.prepare(v_step), res_step)

    new_centers = sorted(set(p.germ.centers.keys()) - before_centers)
    if len(new_centers) != 1 or last_receipt is None or last_receipt.issued != CHORAL_PHRASE[:2]:
        raise RuntimeError(f"CHORAL_CENTER_ACQUISITION_FAILED:centers={new_centers}:last={last_receipt}")

    actor["dunya_participant"] = serialize_participant(p)
    world["clock"] += 1
    settle_boundary(world)
    committed = rt.ledger.commit(
        rt.world_id,
        wv,
        world,
        {actor_id: actor},
        {actor_id: actor_versions[actor_id]},
        "ACTOR_LIFE_TRANSITION",
        actor_id,
        {
            "engine_authority": ENGINE_AUTHORITY,
            "actor_selection_grade": "ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE",
            "actual": {
                "actor": actor_id,
                "action": "SING",
                "target": None,
                "status": "PERFORMED",
                "clock": world["clock"],
                "outcome": "CHORAL_PHRASE_ACQUIRED",
            },
            "choral_center_id": new_centers[0],
            "last_receipt_ref": last_receipt.ref,
            "sourcefree": True,
        },
    )
    return {
        "commit_receipt": committed["id"],
        "choral_center_id": new_centers[0],
        "mastery_receipt_ref": last_receipt.ref,
        "mastered_phrase": list(last_receipt.issued),
    }


def run_c118_seven_case_court(work_dir: Path) -> dict[str, Any]:
    """Execute and verify all 7 C118-J historical & material grounding cases."""
    work_dir.mkdir(parents=True, exist_ok=True)
    base_db = work_dir / "c118_base.sqlite"
    rt, _ = initialize_smr_dunya_household(str(base_db))
    start_clock = rt.ledger.world(rt.world_id)[1]["clock"]
    closure_clock = start_clock + 10
    _install_hall_charter(rt, closure_clock=closure_clock)

    # Move Mariam to 'hall' while OPERATING, acquire choral Center, then return 'home'
    mv_to_hall = _move_actor(rt, "Mariam", "hall")
    if not mv_to_hall["permitted"]:
        raise RuntimeError("HALL_SHOULD_ALLOW_ENTRY_WHILE_OPERATING")
    choral_info = _acquire_hall_choral_center_at_hall(rt, "Mariam")
    choral_cid = choral_info["choral_center_id"]
    mastery_ref = choral_info["mastery_receipt_ref"]
    _move_actor(rt, "Mariam", "home")
    rt.close()

    # --- Case 1a: Causal connection surgery preserving underlying event ---
    rt_1a = DunyaRuntime(str(base_db))
    m_1a = load_participant(rt_1a.ledger.actors()["Mariam"])
    probe_v = r102_view("play", "probe_sing", milieu=("choral_hall",), matter=("call", *CHORAL_PHRASE, "call"))
    intact_out = m_1a.prepare(probe_v).words
    restore_fn = remove_center_exercise(m_1a, mastery_ref)
    event_still_in_history = mastery_ref in m_1a.germ.history
    cut_out = m_1a.prepare(probe_v).words
    restore_fn()
    restored_out = m_1a.prepare(probe_v).words
    rt_1a.close()
    if not (intact_out == CHORAL_PHRASE and cut_out != intact_out and restored_out == intact_out and event_still_in_history):
        raise RuntimeError(f"C118_1A_FAILED:intact={intact_out}:cut={cut_out}:restored={restored_out}")

    # --- Case 1b: Coherent counterhistory in which hall visits never occurred ---
    counter_db = work_dir / "c118_1b_counterhistory.sqlite"
    rt_1b, _ = initialize_smr_dunya_household(str(counter_db))
    _install_hall_charter(rt_1b, closure_clock=closure_clock)
    rt_1b.allocate_window({"Salwa": 40, "Mariam": 40, "Rima": 45}, machine_minutes=60)
    rt_1b.lay_surface("counter_home_hem", "linen", 0, 24)
    rt_1b.execute_surface_turn(
        "Mariam", "counter_home_hem", private_initiation=True, cost_minutes=20, requires_machine=True, piece_contract=True
    )
    m_1b = load_participant(rt_1b.ledger.actors()["Mariam"])
    counter_out = m_1b.prepare(probe_v).words
    counter_centers = sorted(m_1b.germ.centers.keys())
    rt_1b.close()
    if choral_cid in counter_centers or counter_out != ():
        raise RuntimeError("C118_1B_COUNTERHISTORY_LEAKED_HALL_CENTER")

    # --- Case 1c: Evidentiary loss / uncertainty ---
    rt_1c = DunyaRuntime(str(base_db))
    all_events = rt_1c.ledger.events()
    redacted_events = [
        {"id": e["id"], "clock": e["clock"], "redacted_interval": True}
        if e.get("actor_id") == "Mariam" and e["envelope"].get("payload", {}).get("actual", {}).get("action") == "SING"
        else e
        for e in all_events
    ]
    missing_witness_count = sum(1 for e in redacted_events if e.get("redacted_interval") is True)
    rt_1c.close()
    case_1c = {
        "missing_sealed_event_count": missing_witness_count,
        "evidentiary_status": "UNCERTAIN_EVIDENCE_UNAVAILABLE",
        "replay_alone_establishes_external_world_truth": False,
    }
    if missing_witness_count < 1:
        raise RuntimeError("C118_1C_REDACTION_TEST_INVALID")

    # --- Case 2: Temporary material obstruction (stock == 0) preserves Center intact ---
    obs_db = work_dir / "c118_2_obstruction.sqlite"
    shutil.copyfile(base_db, obs_db)
    rt_2 = DunyaRuntime(str(obs_db))
    rt_2.allocate_window({"Salwa": 40, "Mariam": 40, "Rima": 45}, machine_minutes=60)
    wv, w2 = rt_2.ledger.world(rt_2.world_id)
    w2["dunya_household"]["cloth_stock_pieces"] = 0
    rt_2.ledger.commit(rt_2.world_id, wv, w2, {}, {}, "DUNYA_STOCK_DEPLETED", None, {"cloth_stock_pieces": 0})
    rt_2.lay_surface("stock_zero_hem", "linen", 0, 24)
    blocked_turn = rt_2.execute_surface_turn(
        "Mariam", "stock_zero_hem", private_initiation=True, cost_minutes=20, requires_machine=True, piece_contract=True
    )
    m_2_mid = load_participant(rt_2.ledger.actors()["Mariam"])
    sewing_intact_while_blocked = 2 in m_2_mid.germ.centers and len(m_2_mid.germ.centers[2].exercise) >= 15
    # Replenish stock -> immediate execution without re-learning!
    wv, w2 = rt_2.ledger.world(rt_2.world_id)
    w2["dunya_household"]["cloth_stock_pieces"] = 4
    rt_2.ledger.commit(rt_2.world_id, wv, w2, {}, {}, "DUNYA_STOCK_REPLENISHED", None, {"cloth_stock_pieces": 4})
    resumed_turn = rt_2.execute_surface_turn(
        "Mariam", "stock_zero_hem", private_initiation=True, cost_minutes=20, requires_machine=True, piece_contract=True
    )
    rt_2.close()
    if not (blocked_turn["layer1_made"] is False and sewing_intact_while_blocked and resumed_turn["layer1_made"] is True):
        raise RuntimeError("C118_2_TEMPORARY_OBSTRUCTION_FAILED")

    # --- Case 3: Two-step institutional closure (OPERATING -> ENDED via settle_boundary) ---
    inst_db = work_dir / "c118_3_institution.sqlite"
    shutil.copyfile(base_db, inst_db)
    rt_3 = DunyaRuntime(str(inst_db))
    mariam_sha_before_closure = rt_3.ledger.actors()["Mariam"]["dunya_participant"]["germ_state_sha256"]

    # Step 3i: Advance world clock to exact closure_clock boundary while Mariam stays at 'home'
    wv, w3 = rt_3.ledger.world(rt_3.world_id)
    w3["clock"] = closure_clock
    lifecycle_receipts = settle_boundary(w3)
    hall_phase_now = phase_at(w3, "hall")["phase"]
    rt_3.ledger.commit(
        rt_3.world_id,
        wv,
        w3,
        {},
        {},
        "INSTITUTIONAL_LIFECYCLE_SETTLED",
        None,
        {"receipts": lifecycle_receipts, "world_only_not_actor_experience": True},
    )
    mariam_sha_after_unseen_closure = rt_3.ledger.actors()["Mariam"]["dunya_participant"]["germ_state_sha256"]
    if hall_phase_now != "ENDED" or mariam_sha_before_closure != mariam_sha_after_unseen_closure:
        raise RuntimeError("C118_3I_UNSEEN_CLOSURE_MUTATED_ACTOR_OR_DID_NOT_END")

    # Step 3ii: Mariam attempts to visit/sing at 'hall' -> encounters closed hall; choral Center persists intact!
    encounter_move = _move_actor(rt_3, "Mariam", "hall")
    _, w3_post = rt_3.ledger.world(rt_3.world_id)
    op_eval = operation_evaluation(w3_post, "hall", "SING")
    m_3_post = load_participant(rt_3.ledger.actors()["Mariam"])
    choral_persists_after_closure = (
        choral_cid in m_3_post.germ.centers
        and mastery_ref in m_3_post.germ.centers[choral_cid].exercise
        and m_3_post.prepare(probe_v).words == CHORAL_PHRASE
    )
    rt_3.close()
    if encounter_move["permitted"] or op_eval["decision"] != "BLOCKED" or not choral_persists_after_closure:
        raise RuntimeError("C118_3II_ENCOUNTER_WITH_CLOSURE_FAILED")

    # Open non-prescriptive post-closure trajectories (Branch 3A: return to domestic rest/work; Branch 3B: courtyard displacement)
    b3a_db = work_dir / "c118_3a_rest.sqlite"
    b3b_db = work_dir / "c118_3b_courtyard.sqlite"
    shutil.copyfile(inst_db, b3a_db)
    shutil.copyfile(inst_db, b3b_db)

    rt_3a = DunyaRuntime(str(b3a_db))
    rest_step = rt_3a.step("Mariam")
    rt_3a.close()

    rt_3b = DunyaRuntime(str(b3b_db))
    m_3b = load_participant(rt_3b.ledger.actors()["Mariam"])
    courtyard_sing = m_3b.prepare(r102_view("play", "courtyard_evening", milieu=("choral_hall", "evening"), matter=("call", *CHORAL_PHRASE, "call")))
    rt_3b.close()

    # --- Case 4: Lived disconfirming encounter reconstitutes forward while conserving ancestry ---
    disc_db = work_dir / "c118_4_disconfirm.sqlite"
    shutil.copyfile(base_db, disc_db)
    rt_4 = DunyaRuntime(str(disc_db))
    m_4 = load_participant(rt_4.ledger.actors()["Mariam"])
    ancestry_before = list(m_4.germ.centers[choral_cid].exercise)
    # Mariam sings under a harsh interruption cue ('harsh_rebuke') incurring acute aversive load (strain: 0 -> 14 -> 14)
    v_harsh = r102_view(
        "play",
        "hall_choir",
        milieu=("choral_hall", "harsh_rebuke"),
        matter=("call", *CHORAL_PHRASE, "call"),
    )
    att_harsh = m_4.prepare(v_harsh)
    m_4.settle(att_harsh, Result(True, (0, 14, 14)))
    gated_under_rebuke = m_4.prepare(v_harsh).words == ()
    still_open_without_rebuke = m_4.prepare(probe_v).words == CHORAL_PHRASE
    ancestry_preserved = ancestry_before == list(m_4.germ.centers[choral_cid].exercise[: len(ancestry_before)])
    rt_4.close()
    if not (gated_under_rebuke and still_open_without_rebuke and ancestry_preserved):
        raise RuntimeError("C118_4_FORWARD_RECONSTITUTION_FAILED")

    # --- Case 5: Unwitnessed third-party record edit at 'workshop' produces zero actor mutation ---
    ext_db = work_dir / "c118_5_external.sqlite"
    shutil.copyfile(base_db, ext_db)
    rt_5 = DunyaRuntime(str(ext_db))
    sha_5_before = canonical_json(rt_5.ledger.actors()["Mariam"]["dunya_participant"])
    wv, w5 = rt_5.ledger.world(rt_5.world_id)
    w5["accounts"]["workshop_steward"] = 999.0
    add_cue(
        w5,
        "remote_workshop_audit_edit",
        ["administrative_edit"],
        location="workshop",
        modality="visual",
        source_actor=None,
        description="Steward ledger amended in workshop.",
    )
    w5["clock"] += 1
    rt_5.ledger.commit(
        rt_5.world_id,
        wv,
        w5,
        {},
        {},
        "EXTERNAL_RECORD_AMENDED",
        None,
        {"world_only_not_actor_experience": True},
    )
    sha_5_after = canonical_json(rt_5.ledger.actors()["Mariam"]["dunya_participant"])
    rt_5.close()
    if sha_5_before != sha_5_after:
        raise RuntimeError("C118_5_EXTERNAL_EDIT_MUTATED_UNWITNESSING_ACTOR")

    return {
        "1a_causal_connection_surgery": {
            "intact_issued": list(intact_out),
            "cut_issued": list(cut_out),
            "restored_issued": list(restored_out),
            "underlying_event_preserved_in_history": event_still_in_history,
        },
        "1b_coherent_counterhistory": {
            "choral_center_present": choral_cid in counter_centers,
            "probe_issued": list(counter_out),
        },
        "1c_evidentiary_loss": case_1c,
        "2_temporary_material_obstruction": {
            "blocked_when_stock_zero": not blocked_turn["layer1_made"],
            "sewing_center_preserved": sewing_intact_while_blocked,
            "resumed_when_stock_restored": resumed_turn["layer1_made"],
        },
        "3_two_step_institutional_closure": {
            "step_3i_hall_phase": hall_phase_now,
            "step_3i_zero_psychic_change_before_encounter": mariam_sha_before_closure == mariam_sha_after_unseen_closure,
            "step_3ii_entry_blocked_on_encounter": not encounter_move["permitted"],
            "step_3ii_operation_evaluation": op_eval["decision"],
            "step_3ii_acquired_cosmos_persists_without_amnesia": choral_persists_after_closure,
            "open_non_prescriptive_trajectories": {
                "branch_3a_domestic_work_or_rest_action": rest_step["attempt"],
                "branch_3b_courtyard_carry_issued": list(courtyard_sing.words),
            },
        },
        "4_lived_disconfirming_encounter": {
            "gated_under_harsh_rebuke": gated_under_rebuke,
            "open_in_fellowship": still_open_without_rebuke,
            "prior_ancestry_conserved": ancestry_preserved,
        },
        "5_unwitnessed_external_record_edit": {
            "zero_participant_mutation": sha_5_before == sha_5_after,
        },
    }
