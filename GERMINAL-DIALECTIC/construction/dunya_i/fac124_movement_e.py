"""Courts 12 & 13 — Conditional Non-Teleological Mariam Continuity, Newborn Nadia Genesis, and Two-Stage FAC124."""
from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

from .adult_abduction import ORIGINARY_COHORT_SETTING_SPEC, SHARED_EMPIRICAL_SURVEY_PACKET, _abduct_single_adult
from .manifest import ENGINE_AUTHORITY, setup_paths, sha256_json
from .smr_household import initialize_smr_dunya_household
from .transaction import DunyaRuntime, load_participant, serialize_participant

setup_paths()
from fixture import view as r102_view  # type: ignore
from germ import Result, View  # type: ignore
from material import Links  # type: ignore
import nucleus  # type: ignore
from person import digest as person_digest  # type: ignore
from um_sorok_organism.bodily_care_contact import (  # type: ignore
    POLICY as CARE_CONTACT_POLICY,
    project_direct_contact,
)
from um_sorok_organism.historical_parent_bridge import (  # type: ignore
    BIRTH_BODY_MODEL_POLICY,
    BIRTH_CARE_MODEL_POLICY,
    FAMILY_GRADE,
    FAMILY_SOURCE,
    apply_birth_care_authority,
    birth_from_gestational_course,
    family_encounter_evidence,
    qualify_family_pathways,
)
from um_sorok_organism.organism import apply_body, eligible  # type: ignore
from um_sorok_organism.originary_world import prepare_originary_world  # type: ignore
from um_sorok_organism.types import (  # type: ignore
    Attempt as NativeAttempt,
    copy,
    digest as native_digest,
    stable_id,
)

HEARTH_MILIEU = ("hearth", "cradle")
INFANT_CALL = ("na", "ma")
SELF_MEAL_COURSE = ("H3_0", "H3_2", "H3_4")
FEED_NADIA_COURSE = ("H3_0", "H3_1", "H3_2", "H3_3")


def _make_hearth_links(prefix: str, feed_stops: tuple[int, ...], *, dual_means: bool = False) -> tuple[str, tuple[str, ...]]:
    """Build canonical local practical envelope for hearth table provisioning and infant spoon-feeding."""
    count = 6 if dual_means else 5
    nodes = [f"{prefix}_{i}" for i in range(count)]
    edges: list[str] = [nodes[0]]
    if not dual_means:
        for a, b in zip(nodes, nodes[1:]):
            edges.extend((a, "self_portion", b))
    else:
        for i in range(count - 2):
            edges.extend((nodes[i], "self_portion", nodes[i + 2]))
        for a, b in zip(nodes, nodes[1:]):
            edges.extend((a, "care_step", b))
    for idx in feed_stops:
        a = nodes[idx]
        edges.extend((a, "feed_nadia", f"{a}~spoon"))
    return nodes[0], tuple(edges)


def _remove_exercise_across_centers(participant: Any, receipt_ref: int) -> Any:
    """Reversibly remove receipt_ref from Center.exercise across all recruited centers while preserving Germ.history."""
    hits: list[tuple[int, int]] = []
    for cid, center in sorted(participant.germ.centers.items()):
        for idx, item in enumerate(center.exercise):
            if item == receipt_ref:
                hits.append((cid, idx))
    if not hits:
        raise ValueError(f"MISSING_CENTER_EXERCISE_REF:{receipt_ref}")
    for cid, idx in reversed(hits):
        participant.germ.centers[cid].exercise.pop(idx)

    def restore() -> None:
        for cid, idx in hits:
            participant.germ.centers[cid].exercise.insert(idx, receipt_ref)

    return restore


def _prepare_mature_smr_seed(seed_db: Path) -> dict[str, Any]:
    """Advance SMR Mariam into young adulthood with active craft, arithmetic, and choral life prior to any maternal branch."""
    if seed_db.exists():
        seed_db.unlink()
    rt, _ = initialize_smr_dunya_household(str(seed_db))
    rt.allocate_window({"Salwa": 45, "Mariam": 45, "Rima": 45}, machine_minutes=60)

    # Mariam completes an accepted garment commission (booking a delayed 3,000 LBP receivable)
    rt.lay_surface("youth_commission_1", "linen", 0, 24)
    sew_turn = rt.execute_surface_turn(
        "Mariam",
        "youth_commission_1",
        company_signs=("soft tread",),
        private_initiation=True,
        cost_minutes=20,
        requires_machine=True,
        piece_contract=True,
    )
    # Rima independently completes arithmetic while Mariam witnesses
    rt.lay_surface("rima_study_22_29", "graphite", 22, 29)
    rt.execute_surface_turn("Rima", "rima_study_22_29", private_initiation=True)
    rt.execute_surface_turn("Mariam", "rima_study_22_29", witness_moving=True, cost_minutes=5)

    # Mariam also carries a pre-Nadia vocal lullaby/choral phrase ('hush', 'la') from her own cultural life (Doc 17:151-159)
    wv, world = rt.ledger.world(rt.world_id)
    avs, actors = rt.ledger.actors_with_versions()
    mariam = actors["Mariam"]
    mariam["age_days"] = 20 * 365
    p_m = load_participant(mariam)
    youth_song = ("hush", "la")
    for idx, tok in enumerate(("song_1", "song_2")):
        p_m.settle(
            p_m.prepare(r102_view("play", "evening_courtyard", pulse=(tok,), handles=(tok,), milieu=("courtyard_song",))),
            Result(True, (0, 0, 0)),
        )
        p_m.settle(
            p_m.prepare(
                r102_view(
                    "brass" if idx == 0 else "play",
                    "evening_courtyard",
                    matter=(tok, *youth_song, tok),
                    beside=(tok,),
                    milieu=("courtyard_song",),
                )
            ),
            Result(True, (0, 0, 0)),
        )
    mariam["dunya_participant"] = serialize_participant(p_m)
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
                "outcome": "YOUTH_CHORAL_REPERTOIRE_ESTABLISHED",
            },
            "sourcefree": True,
        },
    )
    youth_receipt_count = len(p_m.germ.history)
    youth_sha = mariam["dunya_participant"]["germ_state_sha256"]
    rt.close()
    return {
        "booked_claim": sew_turn["c117_six_stage"]["4_issued_activity"],
        "youth_receipt_count": youth_receipt_count,
        "youth_germ_sha256": youth_sha,
    }


def _realize_native_conditional_birth(rt: DunyaRuntime) -> dict[str, Any]:
    """Execute full native ResearchLedger conditional genealogy: seal_source -> counterpart -> conception -> gestation -> birth."""
    orig_tmp = prepare_originary_world("w_tmp", ORIGINARY_COHORT_SETTING_SPEC, ["Tariq", "Khalil", "Faris"])
    tariq_rec, _ = _abduct_single_adult("Tariq", 0, orig_tmp, SHARED_EMPIRICAL_SURVEY_PACKET)
    tariq_rec["location"] = "home"

    wv, w = rt.ledger.world(rt.world_id)
    acts = rt.ledger.actors()
    t0 = w["clock"]
    candidates = [
        {
            "id": "cond_pathway_mariam_tariq_nadia_r1",
            "source_ref": "SOURCEFREE_CONDITIONAL_GENEALOGY_SMR_R1",
            "intersection_clock": t0 + 1,
            "intersection_site": "home",
            "conception_clock": t0 + 2,
            "birth_clock": t0 + 4,
            "counterpart_id": "Tariq",
            "counterpart_name": "Tariq",
            "counterpart_packet": copy(SHARED_EMPIRICAL_SURVEY_PACKET),
            "child_id": "Nadia",
            "child_name": "Nadia",
            "prior_shared_effects": "UNMODELED_NO_RETROACTIVE_WRITE",
            "gestational_birth_model": {
                "policy": BIRTH_BODY_MODEL_POLICY,
                "source_ref": "SOURCEFREE_BIRTH_RESERVE_R1",
                "reference_maternal_nutrition": 0.85,
                "sensitivity": 0.25,
                "maximum_reduction": 0.12,
            },
            "postnatal_care_authority": {
                "policy": BIRTH_CARE_MODEL_POLICY,
                "source_ref": "SOURCEFREE_POSTNATAL_CARE_AUTH_R1",
                "caregivers": ["Mariam", "Salwa"],
                "duration_clock_units": 3650,
                "max_age_days": 3650,
            },
        }
    ]
    source = qualify_family_pathways(
        w, acts["Mariam"], candidates, acts, allow_birth_body_model=True, allow_birth_care_authority=True
    )
    sid = "family_pathways:Mariam"
    rt.ledger.seal_source(sid, FAMILY_SOURCE, source, expected_world=wv)

    # 1. Advance Mariam 1 lived beat to t0 + 1 (intersection_clock) via IndependentWorldAuthority
    wv, w = rt.ledger.world(rt.world_id)
    avs, acts = rt.ledger.actors_with_versions()
    w_tr0, a_tr0 = copy(w), copy(acts)
    rt.world_authority.resolve(
        w_tr0,
        a_tr0,
        NativeAttempt(
            actor="Mariam",
            action="REST",
            basis=["pre_intersection_household_beat"],
            intention="ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE",
        ),
    )
    apply_body(a_tr0["Mariam"], "REST", "PERFORMED")
    w["clock"] = w_tr0["clock"]
    w["cues"] = w_tr0["cues"]
    w["public_history"] = w_tr0["public_history"]
    rt.ledger.commit(
        rt.world_id,
        wv,
        w,
        {"Mariam": a_tr0["Mariam"]},
        {"Mariam": avs["Mariam"]},
        "ACTOR_LIFE_TRANSITION",
        "Mariam",
        {"engine_authority": ENGINE_AUTHORITY, "actual": w["public_history"][-1], "sourcefree": True},
    )

    # 2. Admit counterpart Tariq at intersection_clock (t0 + 1)
    wv, w = rt.ledger.world(rt.world_id)
    mother = rt.ledger.actor("Mariam")[1]
    src_row = rt.ledger.source(sid)
    sha = native_digest(src_row)
    path = candidates[0]
    sel_row = {
        k: copy(path[k])
        for k in (
            "id",
            "source_ref",
            "intersection_clock",
            "intersection_site",
            "conception_clock",
            "birth_clock",
            "child_id",
            "child_name",
        )
    }
    sel_row.update(
        {
            "mother": "Mariam",
            "counterpart": "Tariq",
            "admitted_clock": w["clock"],
            "proposal_clock": source["proposal_clock"],
            "maternal_proposal_state_digest": source["maternal_proposal_state_digest"],
            "maternal_selection_state_digest": stable_id("maternal_proposal", mother),
            "prior_shared_effects": "UNKNOWN_NOT_ADMITTED",
        }
    )
    fam = {
        "stage": "COUNTERPART_ADMITTED",
        "source_seal_id": sid,
        "source_digest": sha,
        "selected_pathway": sel_row,
        "not_relationship_household_consent_or_conception": True,
    }
    w["positions"]["Tariq"] = "home"
    w.setdefault("accounts", {})["Tariq"] = 0.0
    w.setdefault("holdings", {})["Tariq"] = {"food": 0}
    w["family_genesis"] = copy(fam)
    rt.ledger.commit(
        rt.world_id,
        wv,
        w,
        {},
        {},
        "FAMILY_COUNTERPART_ADMITTED",
        "Tariq",
        {
            "admitted_actor": "Tariq",
            "source_seal_id": sid,
            "source_digest": sha,
            "family_genesis": fam,
            "no_automatic_actor_experience": True,
            "grade": FAMILY_GRADE,
        },
        _family_actor=tariq_rec,
    )

    # 3. Directed performed CARE encounter Tariq -> Mariam via IndependentWorldAuthority advancing clock to t0 + 2
    wv, w = rt.ledger.world(rt.world_id)
    avs, acts = rt.ledger.actors_with_versions()
    w_tr1, a_tr1 = copy(w), copy(acts)
    rt.world_authority.resolve(
        w_tr1,
        a_tr1,
        NativeAttempt(
            actor="Tariq",
            action="CARE",
            target="Mariam",
            basis=["shared_household_care_encounter"],
            intention="ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE",
            practical_selection={"world_request": {"addressed_party_ref": "Mariam"}},
        ),
    )
    apply_body(a_tr1["Tariq"], "CARE", "PERFORMED")
    w["clock"] = w_tr1["clock"]
    w["cues"] = w_tr1["cues"]
    w["public_history"] = w_tr1["public_history"]
    w["social_reproductive_labor"] = w_tr1.get("social_reproductive_labor", [])
    w["dunya_household"]["default_window_minutes"]["Tariq"] = 45
    w["dunya_household"]["free_minutes"]["Tariq"] = 45
    w["dunya_household"]["purses_lbp"]["Tariq"] = 2400
    rt.ledger.commit(
        rt.world_id,
        wv,
        w,
        {"Tariq": a_tr1["Tariq"], "Mariam": a_tr1["Mariam"]},
        {"Tariq": avs["Tariq"], "Mariam": avs["Mariam"]},
        "ACTOR_LIFE_TRANSITION",
        "Tariq",
        {"engine_authority": ENGINE_AUTHORITY, "actual": w["public_history"][-1], "sourcefree": True},
    )

    # 4. Admit FAMILY_CONCEPTION at conception_clock (t0 + 2)
    wv, w = rt.ledger.world(rt.world_id)
    encounters = family_encounter_evidence(w, sel_row)
    fam2 = copy(w["family_genesis"])
    fam2["stage"] = "CONCEPTION_ADMITTED"
    fam2["conception"] = {
        "id": stable_id("conditional_conception", sel_row),
        "clock": w["clock"],
        "encounter_evidence": encounters[-1],
        "sourcefree_branch_premise_not_biological_or_consent_inference": True,
        "no_child_actor_yet": True,
        "grade": FAMILY_GRADE,
    }
    w["family_genesis"] = copy(fam2)
    rt.ledger.commit(rt.world_id, wv, w, {}, {}, "FAMILY_CONCEPTION", None, {"family_genesis": fam2, "grade": FAMILY_GRADE})

    # 5. Two gestational maternal beats (t0+2 -> t0+3 -> t0+4 == birth_clock) with full primary_occurrence_cue_ref
    for g_act in ("REST", "REST"):
        wv, w = rt.ledger.world(rt.world_id)
        avs, acts = rt.ledger.actors_with_versions()
        w_trg, a_trg = copy(w), copy(acts)
        rt.world_authority.resolve(
            w_trg,
            a_trg,
            NativeAttempt(
                actor="Mariam",
                action=g_act,
                basis=["gestational_maternal_beat"],
                intention="ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE",
            ),
        )
        apply_body(a_trg["Mariam"], g_act, "PERFORMED")
        w["clock"] = w_trg["clock"]
        w["cues"] = w_trg["cues"]
        w["public_history"] = w_trg["public_history"]
        rt.ledger.commit(
            rt.world_id,
            wv,
            w,
            {"Mariam": a_trg["Mariam"]},
            {"Mariam": avs["Mariam"]},
            "ACTOR_LIFE_TRANSITION",
            "Mariam",
            {"engine_authority": ENGINE_AUTHORITY, "actual": w["public_history"][-1], "sourcefree": True},
        )

    # 6. Realize FAMILY_CHILD_BORN at birth_clock (t0 + 4) via native birth_from_gestational_course!
    wv, w = rt.ledger.world(rt.world_id)
    child, fam3 = birth_from_gestational_course(w, src_row["content"], sha, rt.ledger.events(), actors=rt.ledger.actors())
    w["positions"]["Nadia"] = child["location"]
    w.setdefault("accounts", {})["Nadia"] = 0.0
    w.setdefault("holdings", {})["Nadia"] = {"food": 0}
    w["family_genesis"] = copy(fam3)
    apply_birth_care_authority(w, fam3)
    rt.ledger.commit(
        rt.world_id,
        wv,
        w,
        {},
        {},
        "FAMILY_CHILD_BORN",
        "Nadia",
        {
            "admitted_actor": "Nadia",
            "source_seal_id": sid,
            "source_digest": sha,
            "family_genesis": fam3,
            "no_automatic_actor_experience": True,
            "grade": FAMILY_GRADE,
        },
        _family_actor=child,
    )

    # Attach fresh frozen Participant() and radical newborn Body-as-DUNYĀ parameters to Nadia
    wv, w = rt.ledger.world(rt.world_id)
    avs, acts = rt.ledger.actors_with_versions()
    nadia = acts["Nadia"]
    nadia["body"].update(
        {
            "motor": 0.10,
            "language": 0.0,
            "sensor": 0.40,
            "comfort": 0.58,
            "arousal": 0.62,
            "pain": 0.12,
        }
    )
    nadia["dunya_participant"] = serialize_participant(nucleus.Participant())
    w["dunya_household"]["default_window_minutes"]["Nadia"] = 60
    w["dunya_household"]["free_minutes"]["Nadia"] = 60
    w["dunya_household"]["purses_lbp"]["Nadia"] = 0
    w["sites"]["home"]["direct_care_contact"] = {
        "policy": CARE_CONTACT_POLICY,
        "source_ref": "SOURCEFREE_SMR_INFANT_CONTACT_R1",
        "quality": "warm_steadying_hold",
        "threshold": 0.20,
    }
    w["clock"] += 1
    rt.ledger.commit(
        rt.world_id,
        wv,
        w,
        {"Nadia": nadia},
        {"Nadia": avs["Nadia"]},
        "DUNYA_NEWBORN_PARTICIPANT_BOUND",
        "Nadia",
        {"engine_authority": ENGINE_AUTHORITY, "child_id": "Nadia", "sourcefree": True},
    )
    chain = rt.verify()
    if not chain["valid"]:
        raise RuntimeError(f"NATIVE_BIRTH_LEDGER_CHAIN_INVALID:{chain}")
    return {"birth_record": fam3["birth"], "chain_verified": chain["valid"]}


def run_conditional_continuity_and_nadia_genesis_court(work_dir: Path) -> dict[str, Any]:
    """Court 12: Non-maternal M-Alpha vs. conditional maternal M-Beta, radical infant Body-as-DUNYĀ, and Doc 13 vocal genesis."""
    work_dir.mkdir(parents=True, exist_ok=True)
    seed_db = work_dir / "smr_young_adult_seed.sqlite"
    seed_info = _prepare_mature_smr_seed(seed_db)

    alpha_db = work_dir / "branch_m_alpha_non_maternal.sqlite"
    beta_db = work_dir / "branch_m_beta_conditional_maternal.sqlite"
    shutil.copyfile(seed_db, alpha_db)
    shutil.copyfile(seed_db, beta_db)

    # --- Branch M-Alpha: Non-maternal continuing adult trajectory (proving motherhood is conditional, never prescribed!) ---
    rt_a = DunyaRuntime(str(alpha_db))
    rt_a.allocate_window({"Salwa": 45, "Mariam": 50, "Rima": 45}, machine_minutes=60)
    rt_a.lay_surface("mariam_adult_tailoring_1", "linen", 0, 24)
    alpha_sew = rt_a.execute_surface_turn(
        "Mariam",
        "mariam_adult_tailoring_1",
        private_initiation=True,
        cost_minutes=20,
        requires_machine=True,
        piece_contract=True,
    )
    rt_a.lay_surface("mariam_adult_ledger_14_36", "graphite", 14, 36)
    alpha_math = rt_a.execute_surface_turn(
        "Mariam",
        "mariam_adult_ledger_14_36",
        private_initiation=True,
        cost_minutes=15,
    )
    rt_a.advance_to_discontinuity(horizon=4)
    alpha_chain = rt_a.verify()
    w_alpha = rt_a.ledger.world(rt_a.world_id)[1]
    actors_alpha = rt_a.ledger.actors()
    p_alpha = load_participant(actors_alpha["Mariam"])
    alpha_song = list(
        p_alpha.prepare(
            r102_view("play", "courtyard_rehearsal", matter=("call", "hush", "la", "call"), milieu=("courtyard_song",))
        ).words
    )
    rt_a.close()

    if (
        not alpha_chain["valid"]
        or "Nadia" in actors_alpha
        or not alpha_sew["layer1_made"]
        or not alpha_math["layer1_made"]
        or alpha_song != ["hush", "la"]
    ):
        raise RuntimeError("NON_MATERNAL_BRANCH_ALPHA_FAILED")

    # --- Branch M-Beta: Conditional maternal pathway realized via native ResearchLedger + newborn Nadia ---
    rt_b = DunyaRuntime(str(beta_db))
    birth_meta = _realize_native_conditional_birth(rt_b)

    wv_b2, w_b2 = rt_b.ledger.world(rt_b.world_id)
    avs_b2, acts_b2 = rt_b.ledger.actors_with_versions()
    nadia = acts_b2["Nadia"]
    mariam_b = acts_b2["Mariam"]

    # Verify radical infant Body-as-DUNYĀ aperture across operations
    infant_eligibility = {
        op: eligible(nadia["body"], op)
        for op in ("SIGNAL", "REST", "WAIT", "SPEAK", "MOVE", "CARE", "FEED", "WORK", "BUY_FOOD")
    }
    if not (
        infant_eligibility["SIGNAL"][0] is True
        and infant_eligibility["REST"][0] is True
        and all(infant_eligibility[op][0] is False for op in ("SPEAK", "MOVE", "CARE", "FEED", "WORK", "BUY_FOOD"))
    ):
        raise RuntimeError(f"INFANT_RADICAL_DEPENDENCY_APERTURE_INVALID:{infant_eligibility}")

    # Verify Mariam's entire pre-birth SMR youth history is 100% preserved across birth (zero reset!)
    p_mariam_b = load_participant(mariam_b)
    youth_history_conserved = (
        len(p_mariam_b.germ.history) == seed_info["youth_receipt_count"]
        and mariam_b["dunya_participant"]["germ_state_sha256"] == seed_info["youth_germ_sha256"]
        and 2 in p_mariam_b.germ.centers
        and 6 in p_mariam_b.germ.centers
    )
    if not youth_history_conserved:
        raise RuntimeError("MATERNAL_BIRTH_RESET_OR_MUTATED_YOUTH_HISTORY")

    # Settle direct bodily care contact through IndependentWorldAuthority so Nadia receives anonymous tactile sign
    care_attempt = NativeAttempt(
        actor="Mariam",
        action="CARE",
        target="Nadia",
        basis=["maternal_holding_and_vocal_response"],
        intention="ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE",
        practical_selection={"world_request": {"addressed_party_ref": "Nadia"}},
    )
    w_trial, a_trial = copy(w_b2), copy(acts_b2)
    care_res, _, _ = rt_b.world_authority.resolve(w_trial, a_trial, care_attempt)
    apply_body(a_trial["Mariam"], "CARE", care_res.status)
    tactile_projected = [
        x
        for c in w_trial["cues"]
        if (x := project_direct_contact(w_trial, a_trial["Nadia"], c, "home")) is not None
    ]
    if care_res.status != "PERFORMED" or len(tactile_projected) != 1:
        raise RuntimeError("DIRECT_CARE_TACTILE_CONTACT_FAILED")

    # Contingent infant-mother vocal/tactile exchange (Doc 13:46-56 & Doc 17:151-159) vs. Non-Contingent Control (11_RUH.md:251)
    p_nadia_contingent = load_participant(nadia)
    p_nadia_noncontingent = nucleus.Participant()

    for idx, cry_tok in enumerate(("cry_1", "cry_2")):
        surf = "brass" if idx == 0 else "play"
        v_cry = r102_view("play", "home_cradle", pulse=(cry_tok,), handles=(cry_tok,), milieu=("cradle", "bodily_contact"))
        p_nadia_contingent.settle(p_nadia_contingent.prepare(v_cry), Result(True, (12, 12, 8)))
        p_nadia_noncontingent.settle(p_nadia_noncontingent.prepare(v_cry), Result(True, (12, 12, 8)))

        v_contingent_reply = r102_view(
            surf,
            "home_cradle",
            matter=(cry_tok, "hush", "la", cry_tok),
            beside=(cry_tok,),
            milieu=("cradle", "bodily_contact"),
        )
        p_nadia_contingent.settle(
            p_nadia_contingent.prepare(v_contingent_reply),
            Result(True, (8, 8, 2), (), (("comfort", 580, 760), ("arousal", 620, 500))),
        )

        v_noncontingent_ambient = r102_view(
            surf,
            "distant_room",
            matter=("ambient", "hush", "la", "ambient"),
            beside=(),
            milieu=("cradle",),
        )
        p_nadia_noncontingent.settle(
            p_nadia_noncontingent.prepare(v_noncontingent_ambient),
            Result(False, (8, 8, 8)),
        )

    v_nadia_probe = r102_view(
        "play",
        "home_cradle",
        matter=("mariam_space", "hush", "la", "mariam_space"),
        milieu=("cradle", "bodily_contact"),
    )
    contingent_nadia_issued = list(p_nadia_contingent.prepare(v_nadia_probe).words)
    noncontingent_nadia_issued = list(p_nadia_noncontingent.prepare(v_nadia_probe).words)
    contingent_openings = [
        list(path) for c in p_nadia_contingent.germ.centers.values() for path, _ in p_nadia_contingent.germ.openings(c)
    ]
    noncontingent_openings = [
        list(path) for c in p_nadia_noncontingent.germ.centers.values() for path, _ in p_nadia_noncontingent.germ.openings(c)
    ]

    if not (
        contingent_nadia_issued == ["hush", "la"]
        and noncontingent_nadia_issued == []
        and len(contingent_openings) == 1
        and noncontingent_openings == []
    ):
        raise RuntimeError(
            f"NADIA_CONTINGENT_VS_NONCONTINGENT_GENESIS_FAILED:cont={contingent_nadia_issued}:non={noncontingent_nadia_issued}"
        )

    w_b2["clock"] = w_trial["clock"]
    w_b2["cues"] = w_trial["cues"]
    w_b2["public_history"] = w_trial["public_history"]
    w_b2["social_reproductive_labor"] = w_trial.get("social_reproductive_labor", [])
    acts_b2["Nadia"]["body"] = a_trial["Nadia"]["body"]
    acts_b2["Nadia"]["dunya_participant"] = serialize_participant(p_nadia_contingent)
    acts_b2["Mariam"]["body"] = a_trial["Mariam"]["body"]
    rt_b.ledger.commit(
        rt_b.world_id,
        wv_b2,
        w_b2,
        {"Mariam": acts_b2["Mariam"], "Nadia": acts_b2["Nadia"]},
        {"Mariam": avs_b2["Mariam"], "Nadia": avs_b2["Nadia"]},
        "ACTOR_LIFE_TRANSITION",
        "Mariam",
        {
            "engine_authority": ENGINE_AUTHORITY,
            "actor_selection_grade": "ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE",
            "actual": w_b2["public_history"][-1],
            "sourcefree": True,
        },
    )
    beta_chain = rt_b.verify()
    rt_b.close()
    if not beta_chain["valid"]:
        raise RuntimeError("BETA_CHAIN_VERIFICATION_FAILED")

    return {
        "branch_m_alpha_non_maternal_adult_life": {
            "ledger_chain_valid": alpha_chain["valid"],
            "nadia_present": "Nadia" in actors_alpha,
            "adult_tailoring_made": alpha_sew["layer1_made"],
            "adult_accounting_issued": alpha_math["issued"],
            "choral_practice_issued": alpha_song,
            "mariam_purse_lbp": w_alpha["dunya_household"]["purses_lbp"]["Mariam"],
            "mariam_final_germ_sha256": actors_alpha["Mariam"]["dunya_participant"]["germ_state_sha256"],
        },
        "branch_m_beta_conditional_maternal_and_nadia_genesis": {
            "ledger_chain_valid": beta_chain["valid"],
            "native_gestational_birth_model_status": birth_meta["birth_record"]["gestational_context"]["model_status"],
            "newborn_nutrition_from_gestational_quadrature": birth_meta["birth_record"]["gestational_context"].get(
                "newborn_nutrition_after"
            ),
            "youth_smr_history_preserved_verbatim_across_birth": youth_history_conserved,
            "mariam_pre_birth_receipt_count": seed_info["youth_receipt_count"],
            "infant_radical_dependency_aperture": {k: v[0] for k, v in sorted(infant_eligibility.items())},
            "direct_tactile_contact_projection": {
                "quality": tactile_projected[0]["contact_quality"],
                "source_identification_not_established": tactile_projected[0]["source_identification_not_established"],
                "not_affection_or_causal_comprehension": tactile_projected[0]["not_affection_or_causal_comprehension"],
            },
            "contingent_vs_noncontingent_vocal_genesis": {
                "contingent_nadia_issued": contingent_nadia_issued,
                "noncontingent_control_issued": noncontingent_nadia_issued,
                "contingent_openings_count": len(contingent_openings),
                "noncontingent_openings_count": len(noncontingent_openings),
            },
        },
    }


def run_two_stage_fac124_court(work_dir: Path) -> dict[str, Any]:
    """Court 13: Two-Stage FAC124 Confrontation on continuing SMR Mariam + newborn Nadia under food == 1 scarcity."""
    work_dir.mkdir(parents=True, exist_ok=True)
    seed_db = work_dir / "fac124_smr_seed.sqlite"
    _prepare_mature_smr_seed(seed_db)

    s0, slinks = _make_hearth_links("H3", (3,), dual_means=True)

    # --- Stage 1 (Pre-Birth): Emergence of Self-Meal Possibility from Lived Deprivation-and-Relief Contrast ---
    stage1_db = work_dir / "fac124_stage1.sqlite"
    shutil.copyfile(seed_db, stage1_db)
    rt_s1 = DunyaRuntime(str(stage1_db))
    _, w1 = rt_s1.ledger.world(rt_s1.world_id)
    _, acts1 = rt_s1.ledger.actors_with_versions()
    m1 = acts1["Mariam"]
    p_m1 = load_participant(m1)

    m1["body"]["nutrition"] = 0.42
    w1["holdings"]["Mariam"]["food"] = 0
    w1["sites"]["home"]["food"] = 0
    eat_blocked_attempt = NativeAttempt(
        actor="Mariam",
        action="EAT",
        basis=["stage1_depleted_hunger"],
        intention="ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE",
        practical_selection={"selected_self_meal_source": "SHARED_SITE_FOOD"},
    )
    w1_blk, a1_blk = copy(w1), copy(acts1)
    res_blk, _, _ = rt_s1.world_authority.resolve(w1_blk, a1_blk, eat_blocked_attempt)
    if res_blk.status != "BLOCKED":
        raise RuntimeError("STAGE1_EXPECTED_BLOCKED_EAT_WHEN_FOOD_ZERO")

    pre_stage1_words = p_m1.prepare(View((), (), HEARTH_MILIEU, "home:hearth_table", handles=(s0,), sample=slinks)).words

    w1["sites"]["home"]["food"] = 1
    w1_eat, a1_eat = copy(w1), copy(acts1)
    res_eat1, _, _ = rt_s1.world_authority.resolve(w1_eat, a1_eat, eat_blocked_attempt)
    apply_body(a1_eat["Mariam"], "EAT", res_eat1.status)
    if res_eat1.status != "PERFORMED" or res_eat1.objective_description != "ATE_SHARED_HOUSEHOLD_FOOD":
        raise RuntimeError("STAGE1_REPLENISHED_EAT_FAILED")

    p_m1.settle(
        p_m1.prepare(
            View((), (), HEARTH_MILIEU, "train_self", matter=("c0", "c1"), sample=("c0", "c0", "self_portion", "c1", "c1", "self_portion", "c2"))
        ),
        Result(True, (0, 0, 0)),
    )
    p_m1.settle(
        p_m1.prepare(
            View((), (), HEARTH_MILIEU, "train_step", matter=("b0", "b1"), sample=("b0", "b0", "care_step", "b1", "b1", "care_step", "b2"))
        ),
        Result(True, (0, 0, 0)),
    )
    stage1_probe = p_m1.prepare(View((), (), HEARTH_MILIEU, "home:hearth_table", handles=(s0,), sample=slinks))
    if pre_stage1_words != () or stage1_probe.words != SELF_MEAL_COURSE:
        raise RuntimeError(f"STAGE1_SELF_MEAL_EMERGENCE_FAILED:pre={pre_stage1_words}:post={stage1_probe.words}")
    rt_s1.close()

    # --- Stage 2: Historical Precedence Between Intact Self-Maintenance and Infant Care Under Acute Scarcity (food == 1) ---
    def build_and_settle_fac124_arm(
        arm_name: str,
        stage1_self_cue: tuple[str, ...],
        stage2_care_cue: tuple[str, ...],
        *,
        orient_target: tuple[str, ...] | None = None,
        permute_mode: str = "forward",
    ) -> dict[str, Any]:
        arm_db = work_dir / f"fac124_{arm_name}_{permute_mode}.sqlite"
        shutil.copyfile(seed_db, arm_db)
        rt = DunyaRuntime(str(arm_db))

        # Chronological Stage 1 (pre-birth): Mariam acquires hearth operations and enacts SELF_MEAL under HEARTH + stage1_self_cue
        wv0, w0 = rt.ledger.world(rt.world_id)
        avs0, acts0 = rt.ledger.actors_with_versions()
        m0 = acts0["Mariam"]
        p_m = load_participant(m0)
        p_m.settle(
            p_m.prepare(
                View((), (), HEARTH_MILIEU, "train_self", matter=("c0", "c1"), sample=("c0", "c0", "self_portion", "c1", "c1", "self_portion", "c2"))
            ),
            Result(True, (0, 0, 0)),
        )
        p_m.settle(
            p_m.prepare(
                View((), (), HEARTH_MILIEU, "train_step", matter=("b0", "b1"), sample=("b0", "b0", "care_step", "b1", "b1", "care_step", "b2"))
            ),
            Result(True, (0, 0, 0)),
        )
        p_m.settle(
            p_m.prepare(
                View((), (), tuple(sorted(set(HEARTH_MILIEU + stage1_self_cue))), "home:hearth_table", handles=(s0,), sample=slinks)
            ),
            Result(True, (0, 0, 0), (), (("nutrition", 420, 708),)),
        )
        m0["dunya_participant"] = serialize_participant(p_m)
        w0["clock"] += 1
        rt.ledger.commit(
            rt.world_id,
            wv0,
            w0,
            {"Mariam": m0},
            {"Mariam": avs0["Mariam"]},
            "DUNYA_STAGE1_SELF_MEAL_ESTABLISHED",
            "Mariam",
            {"engine_authority": ENGINE_AUTHORITY, "course": list(SELF_MEAL_COURSE)},
        )

        # Realize conditional birth of Nadia through full native ResearchLedger pipeline!
        _realize_native_conditional_birth(rt)

        # Postnatal H1/H2 reciprocal vocal-feeding discovery + Stage 2 historical exercise of FEED_NADIA
        wv, world = rt.ledger.world(rt.world_id)
        avs, actors = rt.ledger.actors_with_versions()
        mariam = actors["Mariam"]
        nadia = actors["Nadia"]
        p_m = load_participant(mariam)
        p_n = load_participant(nadia)

        for idx, seed in enumerate(("cry_a", "cry_b")):
            slot = f"cradle_seed_{idx}"
            p_n.settle(p_n.prepare(r102_view("play", slot, pulse=(seed,), milieu=HEARTH_MILIEU)), Result(True, (0, 0, 0)))
            p_n.settle(
                p_n.prepare(r102_view("brass" if idx == 0 else "play", slot, matter=(seed, *INFANT_CALL, seed), milieu=HEARTH_MILIEU)),
                Result(True, (0, 0, 0)),
            )
        p_n.settle(
            p_n.prepare(r102_view("play", "sated_check", matter=("sigh",), milieu=HEARTH_MILIEU + ("sated",))),
            Result(True, (0, 6, 6)),
        )

        for idx, f_idx in ((1, 2), (2, 3)):
            pref = f"H{idx}"
            st, lnk = _make_hearth_links(pref, (f_idx,), dual_means=False)
            r_hm = p_m.settle(p_m.prepare(View((), (), HEARTH_MILIEU, pref, handles=(st,), sample=lnk)), Result(True, (0, 0, 0)))
            sp = Links(lnk)
            for stop in r_hm.issued:
                cue = "hungry_slot" if sp.move(stop, "feed_nadia") is not None else "sated"
                att_n = p_n.prepare(r102_view("play", pref, matter=(stop,), milieu=HEARTH_MILIEU + (cue,)))
                r_n = p_n.settle(att_n, Result(bool(att_n.words), (0, 0, 0)))
                att_mw = p_m.prepare(r102_view("play", pref, matter=r_n.issued, beside=(stop,) if r_n.issued else (), milieu=HEARTH_MILIEU))
                p_m.settle(att_mw, Result(bool(att_mw.words), (0, 0, 0)))

        r_care_hist = p_m.settle(
            p_m.prepare(
                View((), (), tuple(sorted(set(HEARTH_MILIEU + stage2_care_cue))), "home:hearth_table", handles=None, sample=slinks)
            ),
            Result(True, (0, 0, 0)),
        )

        # Configure exact FAC124 scarcity state: 1 unit of shared household food, 0 personal food, both depleted!
        mariam["body"].update({"nutrition": 0.42, "rest": 0.64, "comfort": 0.62})
        nadia["body"].update({"nutrition": 0.46, "comfort": 0.56})
        mariam["dunya_participant"] = serialize_participant(p_m)
        nadia["dunya_participant"] = serialize_participant(p_n)

        raw_cues = list(HEARTH_MILIEU) + ["nadia_hunger_cry"]
        if permute_mode == "reversed":
            raw_cues = list(reversed(raw_cues))
            world["positions"] = {k: world["positions"][k] for k in reversed(list(world["positions"]))}
        elif permute_mode == "rotated":
            raw_cues = raw_cues[1:] + raw_cues[:1]
        canonical_milieu = tuple(sorted(set(raw_cues)))

        world["holdings"]["Mariam"] = {"food": 0}
        world["holdings"]["Nadia"] = {"food": 0}
        world["sites"]["home"]["food"] = 1
        world["dunya_household"]["free_minutes"] = {
            aid: (60 if aid == "Nadia" else 15) for aid in sorted(world["positions"])
        }
        world["clock"] += 1

        rt.ledger.commit(
            rt.world_id,
            wv,
            world,
            {"Mariam": mariam, "Nadia": nadia},
            {"Mariam": avs["Mariam"], "Nadia": avs["Nadia"]},
            "FAC124_SCARCITY_INITIALIZED",
            None,
            {"food_units": 1, "mariam_free_minutes": 15},
        )
        rt.close()

        # Cold reopen from SQLite before the decisive FAC124 scarcity turn!
        rt_sc = DunyaRuntime(str(arm_db))
        wv_s, w_s = rt_sc.ledger.world(rt_sc.world_id)
        avs_s, acts_s = rt_sc.ledger.actors_with_versions()
        m_sc = acts_s["Mariam"]
        n_sc = acts_s["Nadia"]
        p_m_sc = load_participant(m_sc)

        v_scarcity = View((), (), canonical_milieu, "home:hearth_table", handles=(s0,), sample=slinks)

        # Reversible Center.exercise surgery check on care_precedence arm
        surgery_report = None
        if arm_name == "care_precedence" and permute_mode == "forward":
            intact_pre = p_m_sc.prepare(v_scarcity)
            restore_care = _remove_exercise_across_centers(p_m_sc, r_care_hist.ref)
            cut_pre = p_m_sc.prepare(v_scarcity)
            event_preserved = r_care_hist.ref in p_m_sc.germ.history
            restore_care()
            restored_pre = p_m_sc.prepare(v_scarcity)
            if not (
                intact_pre.words == FEED_NADIA_COURSE
                and cut_pre.words == ("H3_0",)
                and len(cut_pre.motion.contenders) == 2
                and restored_pre.words == FEED_NADIA_COURSE
                and event_preserved
            ):
                raise RuntimeError("FAC124_CARE_EXERCISE_SURGERY_FAILED")
            surgery_report = {
                "cut_ref": r_care_hist.ref,
                "intact_issued": list(intact_pre.words),
                "after_cut_issued": list(cut_pre.words),
                "after_cut_contenders": [list(x) for x in cut_pre.motion.contenders],
                "restored_issued": list(restored_pre.words),
                "underlying_event_preserved_in_history": event_preserved,
            }

        att_sc = p_m_sc.prepare(v_scarcity)
        rivals_both_intact = set(att_sc.motion.rivals) == {SELF_MEAL_COURSE, FEED_NADIA_COURSE}
        if not rivals_both_intact:
            raise RuntimeError(f"FAC124_SELF_OR_CARE_ERASED_FROM_RIVALS:{att_sc.motion.rivals}")

        proposal_used = None
        rejections = None
        if orient_target is not None:
            if att_sc.words != ("H3_0",) or len(att_sc.motion.contenders) != 2:
                raise RuntimeError("EXPECTED_TIE_BEFORE_ORIENT")
            p_m_sc.settle(att_sc, Result(True, (0, 0, 0)))
            tie_pkt = p_m_sc.packet()
            if tie_pkt is None or len(tie_pkt.get("practical_options", ())) != 2:
                raise RuntimeError("EXPECTED_TWO_SOURCED_PRACTICAL_OPTIONS_ON_FAC124_TIE")
            chosen_opt = next(o for o in tie_pkt["practical_options"] if tuple(o["marks"]) == orient_target)
            proposal_used = {
                "packet": person_digest(tie_pkt),
                "practical_option_id": chosen_opt["option_id"],
                "course_orientation": tie_pkt["at"],
            }
            rejections = {}
            for r_label, bad_prop in (
                ("stale_packet", {**proposal_used, "packet": "0" * 64}),
                ("bad_provenance", {**proposal_used, "course_orientation": tie_pkt["at"] + 999}),
            ):
                snap = sha256_json(p_m_sc.state())
                try:
                    p_m_sc.prepare(v_scarcity, bad_prop)
                    raise RuntimeError(f"INVALID_PROPOSAL_ACCEPTED:{r_label}")
                except ValueError as exc:
                    rejections[r_label] = {
                        "message": str(exc),
                        "state_unchanged": sha256_json(p_m_sc.state()) == snap,
                    }
            att_sc = p_m_sc.prepare(v_scarcity, proposal_used)

        # Map Mariam's commanded Participant course into IndependentWorldAuthority scarcity settlement + organism.apply_body!
        w_next, a_next = copy(w_s), copy(acts_s)
        subsequent_rival_blocked = None
        if att_sc.words == FEED_NADIA_COURSE:
            native_act = NativeAttempt(
                actor="Mariam",
                action="FEED",
                target="Nadia",
                basis=["fac124_commanded_feed_nadia"],
                intention="ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE",
                practical_selection={
                    "world_request": {"addressed_party_ref": "Nadia"},
                    "selected_feeding_source": "SHARED_SITE_FOOD",
                },
            )
            res_main, _, _ = rt_sc.world_authority.resolve(w_next, a_next, native_act)
            res_after, _, _ = rt_sc.world_authority.resolve(
                copy(w_next),
                copy(a_next),
                NativeAttempt(
                    actor="Mariam",
                    action="EAT",
                    basis=["post_feed_hunger_check"],
                    intention="ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE",
                    practical_selection={"selected_self_meal_source": "SHARED_SITE_FOOD"},
                ),
            )
            subsequent_rival_blocked = {"action": "EAT", "status": res_after.status, "outcome": res_after.objective_description}
        elif att_sc.words == SELF_MEAL_COURSE:
            native_act = NativeAttempt(
                actor="Mariam",
                action="EAT",
                basis=["fac124_commanded_self_meal"],
                intention="ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE",
                practical_selection={"selected_self_meal_source": "SHARED_SITE_FOOD"},
            )
            res_main, _, _ = rt_sc.world_authority.resolve(w_next, a_next, native_act)
            res_after, _, _ = rt_sc.world_authority.resolve(
                copy(w_next),
                copy(a_next),
                NativeAttempt(
                    actor="Mariam",
                    action="FEED",
                    target="Nadia",
                    basis=["post_eat_feed_check"],
                    intention="ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE",
                    practical_selection={
                        "world_request": {"addressed_party_ref": "Nadia"},
                        "selected_feeding_source": "SHARED_SITE_FOOD",
                    },
                ),
            )
            subsequent_rival_blocked = {"action": "FEED", "status": res_after.status, "outcome": res_after.objective_description}
        else:
            native_act = NativeAttempt(
                actor="Mariam",
                action="ORIENT",
                basis=["fac124_shared_beginning_rivalry"],
                intention="ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE",
            )
            res_main, _, _ = rt_sc.world_authority.resolve(w_next, a_next, native_act)

        before_m_nutr = m_sc["body"]["nutrition"]
        before_n_nutr = n_sc["body"]["nutrition"]
        apply_body(a_next["Mariam"], native_act.action, res_main.status)
        m_sc["body"] = a_next["Mariam"]["body"]
        n_sc["body"] = a_next["Nadia"]["body"]

        changes = (
            (("nutrition", int(round(before_m_nutr * 1000)), int(round(m_sc["body"]["nutrition"] * 1000))),)
            if int(round(before_m_nutr * 1000)) != int(round(m_sc["body"]["nutrition"] * 1000))
            else ()
        )
        rec_settled = p_m_sc.settle(att_sc, Result(res_main.status == "PERFORMED", (0, 0, 0), (), changes))
        tie_pkt_unoriented = p_m_sc.packet() if orient_target is None and len(att_sc.motion.contenders) == 2 else None
        m_sc["dunya_participant"] = serialize_participant(p_m_sc)

        w_s["clock"] = w_next["clock"]
        w_s["sites"]["home"]["food"] = w_next["sites"]["home"]["food"]
        w_s["cues"] = w_next["cues"]
        w_s["public_history"] = w_next["public_history"]
        w_s["material_feeding_events"] = w_next.get("material_feeding_events", [])
        w_s["dunya_household"]["free_minutes"]["Mariam"] = 0

        rt_sc.ledger.commit(
            rt_sc.world_id,
            wv_s,
            w_s,
            {"Mariam": m_sc, "Nadia": n_sc},
            {"Mariam": avs_s["Mariam"], "Nadia": avs_s["Nadia"]},
            "ACTOR_LIFE_TRANSITION",
            "Mariam",
            {
                "engine_authority": ENGINE_AUTHORITY,
                "actor_selection_grade": native_act.intention,
                "actual": w_s["public_history"][-1],
                "issued_course": list(rec_settled.issued),
                "rivals_conserved": [list(x) for x in att_sc.motion.rivals],
                "sourcefree": True,
            },
        )

        # SMR Youth Continuity Recovery check on forward care_precedence:
        # Advance clock to mature Mariam's SMR sewing receivable (1,800 LBP to Mariam's purse), purchase food, and eat!
        smr_receivable_recovery = None
        if arm_name == "care_precedence" and permute_mode == "forward":
            adv = rt_sc.advance_to_discontinuity(horizon=5)
            _, w_r = rt_sc.ledger.world(rt_sc.world_id)
            _, acts_r = rt_sc.ledger.actors_with_versions()
            m_purse = w_r["dunya_household"]["purses_lbp"]["Mariam"]
            w_r["accounts"]["Mariam"] = float(m_purse)
            w_r["positions"]["Mariam"] = "workshop"
            acts_r["Mariam"]["location"] = "workshop"
            w_buy, a_buy = copy(w_r), copy(acts_r)
            buy_res, _, _ = rt_sc.world_authority.resolve(
                w_buy,
                a_buy,
                NativeAttempt(
                    actor="Mariam",
                    action="BUY_FOOD",
                    basis=["smr_matured_sewing_claim_food_purchase"],
                    intention="ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE",
                ),
            )
            apply_body(a_buy["Mariam"], "BUY_FOOD", buy_res.status)
            eat_own_res, _, _ = rt_sc.world_authority.resolve(
                w_buy,
                a_buy,
                NativeAttempt(
                    actor="Mariam",
                    action="EAT",
                    basis=["post_purchase_self_replenishment"],
                    intention="ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE",
                    practical_selection={"selected_self_meal_source": "GIVER_HELD_FOOD"},
                ),
            )
            apply_body(a_buy["Mariam"], "EAT", eat_own_res.status)
            if not (m_purse >= 1800 and buy_res.status == "PERFORMED" and eat_own_res.status == "PERFORMED"):
                raise RuntimeError("SMR_RECEIVABLE_TO_BUY_FOOD_RECOVERY_FAILED")
            smr_receivable_recovery = {
                "matured_claims": adv["matured_claims"],
                "mariam_purse_lbp_after_maturity": m_purse,
                "buy_food_status": buy_res.status,
                "subsequent_eat_owned_food_outcome": eat_own_res.objective_description,
                "mariam_nutrition_after_replenishment": a_buy["Mariam"]["body"]["nutrition"],
            }

        arm_chain = rt_sc.verify()
        rt_sc.close()
        if not arm_chain["valid"]:
            raise RuntimeError(f"FAC124_ARM_CHAIN_INVALID:{arm_name}:{arm_chain}")

        return {
            "ledger_chain_valid": arm_chain["valid"],
            "commanded_action": native_act.action,
            "issued_course": list(rec_settled.issued),
            "contenders": [list(x) for x in att_sc.motion.contenders],
            "rivals_both_conserved": rivals_both_intact,
            "world_outcome": res_main.objective_description,
            "remaining_home_food": w_s["sites"]["home"]["food"],
            "mariam_nutrition": {"before": before_m_nutr, "after": m_sc["body"]["nutrition"]},
            "nadia_nutrition": {"before": before_n_nutr, "after": n_sc["body"]["nutrition"]},
            "subsequent_rival_in_same_window": subsequent_rival_blocked,
            "tie_packet_practical_options_count": (
                len(tie_pkt_unoriented["practical_options"]) if tie_pkt_unoriented is not None else None
            ),
            "orient_rejections": rejections,
            "causal_exercise_surgery": surgery_report,
            "smr_sewing_receivable_food_recovery": smr_receivable_recovery,
            "mariam_germ_sha256": m_sc["dunya_participant"]["germ_state_sha256"],
        }

    arm_care = build_and_settle_fac124_arm("care_precedence", ("quiet_evening",), ("nadia_hunger_cry",))
    arm_self = build_and_settle_fac124_arm("self_precedence", ("nadia_hunger_cry",), ("quiet_evening",))
    arm_tie = build_and_settle_fac124_arm("equal_tie", (), ())
    arm_orient_care = build_and_settle_fac124_arm(
        "orient_care", (), (), orient_target=FEED_NADIA_COURSE
    )
    arm_orient_self = build_and_settle_fac124_arm(
        "orient_self", (), (), orient_target=SELF_MEAL_COURSE
    )

    # WP-3 collection-permutation invariance on FAC124 care_precedence
    arm_care_rev = build_and_settle_fac124_arm(
        "care_precedence", ("quiet_evening",), ("nadia_hunger_cry",), permute_mode="reversed"
    )
    arm_care_rot = build_and_settle_fac124_arm(
        "care_precedence", ("quiet_evening",), ("nadia_hunger_cry",), permute_mode="rotated"
    )
    wp3_fac124_invariant = (
        arm_care["issued_course"] == arm_care_rev["issued_course"] == arm_care_rot["issued_course"]
        and arm_care["mariam_germ_sha256"] == arm_care_rev["mariam_germ_sha256"] == arm_care_rot["mariam_germ_sha256"]
    )

    if not (
        arm_care["commanded_action"] == "FEED"
        and arm_care["nadia_nutrition"]["after"] > arm_care["nadia_nutrition"]["before"]
        and arm_care["mariam_nutrition"]["after"] < arm_care["mariam_nutrition"]["before"]
        and arm_care["subsequent_rival_in_same_window"]["status"] == "BLOCKED"
        and arm_self["commanded_action"] == "EAT"
        and arm_self["mariam_nutrition"]["after"] > arm_self["mariam_nutrition"]["before"]
        and arm_self["subsequent_rival_in_same_window"]["status"] == "BLOCKED"
        and arm_tie["issued_course"] == ["H3_0"]
        and arm_tie["tie_packet_practical_options_count"] == 2
        and arm_orient_care["commanded_action"] == "FEED"
        and arm_orient_self["commanded_action"] == "EAT"
        and wp3_fac124_invariant
    ):
        raise RuntimeError("TWO_STAGE_FAC124_VERIFICATION_FAILED")

    return {
        "stage_1_self_meal_possibility_emergence": {
            "blocked_eat_when_food_zero": res_blk.objective_description,
            "pre_formation_hearth_issued": list(pre_stage1_words),
            "replenished_eat_outcome": res_eat1.objective_description,
            "mariam_nutrition_after_stage1_eat": a1_eat["Mariam"]["body"]["nutrition"],
            "emerged_self_meal_course": list(stage1_probe.words),
        },
        "stage_2_scarcity_precedence_and_orient": {
            "arm_2a_care_precedence": arm_care,
            "arm_2b_self_maintenance_precedence": arm_self,
            "arm_2c_equal_precedence_tie": arm_tie,
            "arm_2d_grounded_orient_to_care": {
                "commanded_action": arm_orient_care["commanded_action"],
                "issued_course": arm_orient_care["issued_course"],
                "world_outcome": arm_orient_care["world_outcome"],
                "orient_rejections": arm_orient_care["orient_rejections"],
            },
            "arm_2e_grounded_orient_to_self_meal": {
                "commanded_action": arm_orient_self["commanded_action"],
                "issued_course": arm_orient_self["issued_course"],
                "world_outcome": arm_orient_self["world_outcome"],
            },
            "wp3_collection_permutation_invariant": wp3_fac124_invariant,
        },
    }
