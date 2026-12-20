"""Court 11 — Movement E Five-Element Combined Adult Historical Abduction & Plural Paternal Cohort."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from .manifest import ENGINE_AUTHORITY, setup_paths, sha256_json
from .transaction import (
    DunyaRuntime,
    load_participant,
    remove_center_exercise,
    serialize_participant,
)

setup_paths()
from fixture import view as r102_view  # type: ignore
from germ import Result  # type: ignore
import nucleus  # type: ignore
from um_sorok_organism.historical_parent_bridge import (  # type: ignore
    actor_only_interview_packet,
    adult_conditioning_input,
    historically_conditioned_entrances,
)
from um_sorok_organism.originary_world import (  # type: ignore
    POLICY as ORIGINARY_POLICY,
    originary_adult_context,
    prepare_originary_world,
)
from um_sorok_organism.parents import interview_readout  # type: ignore
from um_sorok_organism.types import GRADE, adult, copy  # type: ignore

ALLOWED_LINEAGE_TAGS = frozenset(
    {
        "empirically_supplied",
        "abductively_constructed",
        "subsequently_simulated",
    }
)

SHARED_EMPIRICAL_SURVEY_PACKET: dict[str, Any] = {
    "input_kind": "SUPPLIED_SURVEY_CONFIGURATION",
    "source_ref": "PYAT_GSS_LEVANT_CRAFT_COHORT_R1",
    "source_grade": "REPRESENTATIVE_TEST_FIXTURE",
    "respondent_universe": "ADULT_CRAFT_CLERICAL_AND_CIVIC_WORKERS_26_34",
    "weighting": "EQUAL_FIXTURE_STRATUM_WEIGHT",
    "answers": {
        "work_autonomy": "moderate_shop_discretion",
        "household_pooling": "shared_kin_obligation",
        "civic_participation": "periodic_hall_attendance",
        "craft_apprenticeship": "early_adolescent_entry",
    },
    "conditional_support": {
        "denominators": {"stratum_n": 184},
        "alternatives": ["cooper_guild_reciprocal", "piece_audit_clerk", "itinerant_choral_market"],
    },
    "historically_supported_alternatives": [
        {
            "source_ref": "ALT_TARIQ_COOPER_GUILD_R1",
            "historical_scope": "reciprocal_cooperage_apprenticeship_and_tool_sharing",
            "conditional_observation_ref": "OBS_STRATUM_COOPER_01",
            "material_practice_constraints": ["WORK", "PRACTICE"],
            "grade": "QUALIFIED_ABDUCTIVE_HYPOTHESIS",
        },
        {
            "source_ref": "ALT_KHALIL_PIECE_CLERK_R1",
            "historical_scope": "supervised_piece_rate_tallying_under_audit_penalties",
            "conditional_observation_ref": "OBS_STRATUM_CLERK_02",
            "material_practice_constraints": ["WORK", "INSPECT"],
            "grade": "QUALIFIED_ABDUCTIVE_HYPOTHESIS",
        },
        {
            "source_ref": "ALT_FARIS_CHORAL_PROVISIONER_R1",
            "historical_scope": "congregational_choral_response_and_market_provisioning",
            "conditional_observation_ref": "OBS_STRATUM_CANTOR_03",
            "material_practice_constraints": ["SING", "BUY_FOOD"],
            "grade": "QUALIFIED_ABDUCTIVE_HYPOTHESIS",
        },
    ],
}

ORIGINARY_COHORT_SETTING_SPEC: dict[str, Any] = {
    "policy": ORIGINARY_POLICY,
    "source_ref": "SOURCEFREE_NABATIEH_PATERNAL_ORIGINARY_SETTING_R1",
    "sites": {
        "home": {
            "source_ref": "SITE_HOME_R1",
            "historical_premise": "Shared domestic quarters with proportional household food table.",
            "opening": {
                "food": 10,
                "stock": 6,
                "access": "public",
                "shared_household_food": True,
                "provisioning_rule": "PROPORTIONAL_DECLARED_CLAIMS_R1",
            },
        },
        "workshop": {
            "source_ref": "SITE_WORKSHOP_R1",
            "historical_premise": "District craft and piece-tallying workshop with food counter.",
            "opening": {
                "food": 6,
                "stock": 12,
                "access": "public",
                "food_price": 1.0,
            },
        },
        "hall": {
            "source_ref": "SITE_HALL_R1",
            "historical_premise": "Neighborhood guild and choral gathering hall.",
            "opening": {
                "food": 0,
                "stock": 4,
                "access": "public",
            },
        },
    },
    "adult_locations": {
        "Tariq": "workshop",
        "Khalil": "workshop",
        "Faris": "hall",
    },
    "opening_accounts": {
        "Tariq": 24.0,
        "Khalil": 24.0,
        "Faris": 24.0,
    },
    "opening_holdings": {
        "Tariq": 2,
        "Khalil": 2,
        "Faris": 2,
    },
}

COOPER_PHRASE = ("join", "hoop", "seal")


def _abduct_single_adult(
    actor_id: str,
    pathway_index: int,
    orig_world: dict[str, Any],
    survey_packet: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Construct one five-element abducted adult with strict 3-tag lineage and frozen Participant."""
    kind, answers = adult_conditioning_input(survey_packet)
    entrances = historically_conditioned_entrances(survey_packet)
    orig_ctx = originary_adult_context(orig_world, ORIGINARY_COHORT_SETTING_SPEC, actor_id)
    chosen_alt = entrances["historically_supported_alternatives"][pathway_index]

    loc = ORIGINARY_COHORT_SETTING_SPEC["adult_locations"][actor_id]
    person = adult(actor_id, actor_id, location=loc, age_days=29 * 365 + pathway_index * 180)
    p = nucleus.Participant()

    lineage_records: list[dict[str, Any]] = []

    # Element 1: Empirical survey/biographical constraints (zero questionnaire answer key in forms!)
    lineage_records.append(
        {
            "provenance": "empirically_supplied",
            "source_ref": survey_packet["source_ref"],
            "input_kind": kind,
            "observed_instrument_size": len(answers),
            "survey_digest": sha256_json(answers),
            "not_latent_respondent_psyche": True,
        }
    )

    # Element 2 & 3: Plausible material/institutional trajectory + Mode 2 compressed ordinary practice
    lineage_records.append(
        {
            "provenance": "abductively_constructed",
            "element": "mode2_compressed_ordinary_practice_and_trajectory",
            "originary_context_id": orig_ctx["id"],
            "candidate_entrance_id": chosen_alt["candidate_id"],
            "historical_scope": chosen_alt["historical_scope"],
            "compressed_years": 6,
            "material_practice_constraints": copy(chosen_alt["material_practice_constraints"]),
            "no_fabricated_thousands_of_microevents": True,
        }
    )

    # Element 4: Selectively enacted formative episodes on frozen astra_reopen.Participant
    decisive_ref = None
    if actor_id == "Tariq":
        # Tariq: Reciprocal cooperage bench exchange ('join', 'hoop', 'seal'), uncoerced (zero gate under 'steward_bell')
        steps = [
            (r102_view("play", "guild_bench", pulse=("c_a",), handles=("c_a",), milieu=("guild_bench",)), Result(True, (0, 0, 0))),
            (r102_view("brass", "guild_bench", matter=("c_a", *COOPER_PHRASE, "c_a"), beside=("c_a",), milieu=("guild_bench",)), Result(True, (0, 0, 0))),
            (r102_view("play", "guild_bench", pulse=("c_b",), handles=("c_b",), milieu=("guild_bench",)), Result(True, (0, 0, 0))),
            (
                r102_view("play", "guild_bench", matter=("c_b", *COOPER_PHRASE, "c_b"), beside=("c_b",), milieu=("guild_bench",)),
                Result(True, (0, 0, 0), (), (("comfort", 740, 810),)),
            ),
        ]
        for v_s, r_s in steps:
            rec = p.settle(p.prepare(v_s), r_s)
            decisive_ref = rec.ref
        person["body"].update({"motor": 0.89, "rest": 0.77, "comfort": 0.79})

    elif actor_id == "Khalil":
        # Khalil: Same technical bench phrase PLUS supervised audit penalty gate under 'steward_bell'
        # AND an independent 3-return clerk tally routine ('tally' -> ('sum', 'seal'))
        steps = [
            (r102_view("play", "guild_bench", pulse=("c_a",), handles=("c_a",), milieu=("guild_bench",)), Result(True, (0, 0, 0))),
            (r102_view("brass", "guild_bench", matter=("c_a", *COOPER_PHRASE, "c_a"), beside=("c_a",), milieu=("guild_bench",)), Result(True, (0, 0, 0))),
            (r102_view("play", "guild_bench", pulse=("c_b",), handles=("c_b",), milieu=("guild_bench",)), Result(True, (0, 0, 0))),
            (r102_view("play", "guild_bench", matter=("c_b", *COOPER_PHRASE, "c_b"), beside=("c_b",), milieu=("guild_bench",)), Result(True, (0, 0, 0))),
        ]
        for v_s, r_s in steps:
            p.settle(p.prepare(v_s), r_s)
        v_bell = r102_view("play", "guild_bench", matter=("check", *COOPER_PHRASE, "check"), milieu=("guild_bench", "steward_bell"))
        p.settle(p.prepare(v_bell), Result(True, (0, 15, 15), (), (("comfort", 740, 610),)))
        for surf in ("hall", "weave", "hall"):
            p.settle(p.prepare(r102_view(surf, "clerk_desk", pulse=("tally",), handles=("tally",), milieu=("workshop_desk",))), Result(True, (0, 0, 0)))
            rec = p.settle(
                p.prepare(
                    r102_view(
                        "weave" if surf == "hall" else "hall",
                        "clerk_desk",
                        matter=("tally", "sum", "seal", "tally"),
                        beside=("tally",),
                        milieu=("workshop_desk",),
                    )
                ),
                Result(True, (0, 0, 0)),
            )
            decisive_ref = rec.ref
        person["body"].update({"motor": 0.81, "rest": 0.71, "comfort": 0.70})

    else:
        # Faris: Congregational 3-note choral opening ('ya', 'layl', 'ana')
        chant = ("ya", "layl", "ana")
        steps = [
            (r102_view("play", "hall_circle", pulse=("v_a",), handles=("v_a",), milieu=("choral_circle",)), Result(True, (0, 0, 0))),
            (r102_view("brass", "hall_circle", matter=("v_a", *chant, "v_a"), beside=("v_a",), milieu=("choral_circle",)), Result(True, (0, 0, 0))),
            (r102_view("play", "hall_circle", pulse=("v_b",), handles=("v_b",), milieu=("choral_circle",)), Result(True, (0, 0, 0))),
            (r102_view("play", "hall_circle", matter=("v_b", *chant, "v_b"), beside=("v_b",), milieu=("choral_circle",)), Result(True, (0, 0, 0))),
        ]
        for v_s, r_s in steps:
            rec = p.settle(p.prepare(v_s), r_s)
            decisive_ref = rec.ref
        person["body"].update({"motor": 0.84, "rest": 0.78, "comfort": 0.80})

    if decisive_ref is None:
        raise RuntimeError(f"MISSING_FORMATIVE_EPISODE_REF:{actor_id}")

    lineage_records.append(
        {
            "provenance": "abductively_constructed",
            "element": "selectively_enacted_formative_episodes",
            "participant_receipt_count": len(p.germ.history),
            "decisive_exercise_ref": decisive_ref,
            "germ_state_sha256_at_entrance": sha256_json(p.germ.state()),
        }
    )

    # Element 5: Explicit historical_specificity_loss uncertainty grade
    person["historical_entrances"] = copy(entrances)
    person["historical_entrances"]["originary_material_context_ref"] = orig_ctx["id"]
    person["historical_entrances"]["selected_candidate_id"] = chosen_alt["candidate_id"]
    person["dunya_abduction_lineage"] = lineage_records
    person["dunya_uncertainty"] = {
        "historical_specificity_loss": entrances["historical_specificity_loss"],
        "not_unique_respondent_biography": True,
        "survey_profile_shared_across_plural_adults": True,
        "grade": GRADE,
    }
    person["dunya_participant"] = serialize_participant(p)
    return person, {"decisive_ref": decisive_ref, "candidate_id": chosen_alt["candidate_id"]}


def run_plural_adult_abduction_court(work_dir: Path) -> dict[str, Any]:
    """Verify Rev 2 §7.C: 5-element abduction, survey leak guard, 3 provenance tags, and plural adult divergence."""
    work_dir.mkdir(parents=True, exist_ok=True)
    db_path = work_dir / "movement_e_plural_adults.sqlite"
    if db_path.exists():
        db_path.unlink()

    adult_ids = ["Tariq", "Khalil", "Faris"]
    orig_world = prepare_originary_world("w1", ORIGINARY_COHORT_SETTING_SPEC, adult_ids)
    orig_world["engine_authority"] = ENGINE_AUTHORITY
    orig_world["dunya_surfaces"] = {}
    orig_world["dunya_household"] = {
        "machine_object_id": "OBJ-WORKSHOP-BENCH",
        "machine_owner": "workshop_steward",
        "machine_access_actors": list(adult_ids),
        "machine_max_minutes": 120,
        "machine_minutes": 120,
        "default_window_minutes": {aid: 60 for aid in adult_ids},
        "free_minutes": {aid: 60 for aid in adult_ids},
        "purses_lbp": {aid: 2400 for aid in adult_ids},
        "house_account_lbp": 0,
        "cloth_stock_pieces": 10,
        "piece_pin_gap": 4,
        "order_terms": {"minutes": 20, "fee": 3000},
        "terms": {aid.upper(): {"lag": 2, "shares": [{"account": "self", "remainder": True}]} for aid in adult_ids},
        "claims": [],
        "rework_queue": [],
    }

    constructed_actors = []
    abduction_meta = {}
    instrument_questions = sorted(SHARED_EMPIRICAL_SURVEY_PACKET["answers"].keys())
    leak_audits = {}

    for idx, aid in enumerate(adult_ids):
        actor_rec, meta = _abduct_single_adult(aid, idx, orig_world, SHARED_EMPIRICAL_SURVEY_PACKET)
        abduction_meta[aid] = meta
        readout = interview_readout(actor_rec, instrument_questions)
        blind_pkt = actor_only_interview_packet(actor_rec, instrument_questions, orig_world)
        leaked = any(v == "DIRECT_ANSWER_LEAKAGE_NOT_INDEPENDENT" for v in readout["evidence_quality"].values())
        if leaked or not blind_pkt["actor"]["source_measurement_answers_excluded"] or readout["responses"]:
            raise RuntimeError(f"SURVEY_ANSWER_LEAK_DETECTED:{aid}:{readout}")
        leak_audits[aid] = {
            "direct_answer_leakage": leaked,
            "stored_questionnaire_responses_found": len(readout["responses"]),
            "blind_packet_excludes_survey_answers": blind_pkt["actor"]["source_measurement_answers_excluded"],
        }
        constructed_actors.append(actor_rec)

    rt = DunyaRuntime(str(db_path))
    rt.ledger.initialize(orig_world, constructed_actors)

    # Element 3-tag completion: execute one post-initialization continuing turn per adult ('subsequently_simulated')
    for aid in adult_ids:
        step_out = rt.step(aid)
        wv, w_cur = rt.ledger.world(rt.world_id)
        avs, acts_cur = rt.ledger.actors_with_versions()
        acts_cur[aid]["dunya_abduction_lineage"].append(
            {
                "provenance": "subsequently_simulated",
                "ledger_event_receipt": step_out["receipt"],
                "simulated_action": step_out["attempt"],
                "clock": step_out["clock"],
            }
        )
        w_cur["clock"] += 1
        rt.ledger.commit(
            rt.world_id,
            wv,
            w_cur,
            {aid: acts_cur[aid]},
            {aid: avs[aid]},
            "DUNYA_ABDUCTION_LINEAGE_UPDATED",
            aid,
            {"actor": aid, "provenance_tag_added": "subsequently_simulated"},
        )
    rt.close()

    # Cold reopen from persistent SQLite ResearchLedger and evaluate all three adults on identical probes!
    rt_cold = DunyaRuntime(str(db_path))
    cold_actors = rt_cold.ledger.actors()

    v_probe_supervised_bench = r102_view(
        "play",
        "probe_bench",
        matter=("call", *COOPER_PHRASE, "call"),
        milieu=("guild_bench", "steward_bell"),
    )
    v_probe_clerk_desk = r102_view(
        "hall",
        "clerk_desk",
        handles=("tally",),
        milieu=("workshop_desk",),
    )
    v_probe_choral_hall = r102_view(
        "play",
        "probe_hall",
        matter=("call", "ya", "layl", "ana", "call"),
        milieu=("choral_circle",),
    )

    adult_evaluations = {}
    germ_shas = set()
    conduct_vectors = set()

    for aid in adult_ids:
        rec = cold_actors[aid]
        tags = [row["provenance"] for row in rec["dunya_abduction_lineage"]]
        if not (set(tags) == ALLOWED_LINEAGE_TAGS and set(tags) <= ALLOWED_LINEAGE_TAGS):
            raise RuntimeError(f"LINEAGE_PROVENANCE_TAGS_INCOMPLETE:{aid}:{tags}")
        if rec["dunya_uncertainty"]["historical_specificity_loss"] != "MULTIPLE_UNDERIDENTIFIED_COMPATIBLE_ANTEDECENTS":
            raise RuntimeError(f"MISSING_SPECIFICITY_LOSS_GRADE:{aid}")

        p_cold = load_participant(rec)
        if type(p_cold) is not nucleus.Participant:
            raise TypeError("EXPECTED_FROZEN_REOPEN_PARTICIPANT")

        out_bench = tuple(p_cold.prepare(v_probe_supervised_bench).words)
        out_clerk = tuple(p_cold.prepare(v_probe_clerk_desk).words)
        out_choral = tuple(p_cold.prepare(v_probe_choral_hall).words)
        vector = (out_bench, out_clerk, out_choral)
        conduct_vectors.add(vector)
        sha = rec["dunya_participant"]["germ_state_sha256"]
        germ_shas.add(sha)

        # Reversible Center.exercise surgery on each adult's decisive formative episode
        dec_ref = abduction_meta[aid]["decisive_ref"]
        active_probe = (
            v_probe_supervised_bench
            if aid == "Tariq"
            else (v_probe_clerk_desk if aid == "Khalil" else v_probe_choral_hall)
        )
        intact_w = p_cold.prepare(active_probe).words
        restore_fn = remove_center_exercise(p_cold, dec_ref)
        cut_w = p_cold.prepare(active_probe).words
        restore_fn()
        restored_w = p_cold.prepare(active_probe).words
        if not (intact_w and cut_w != intact_w and restored_w == intact_w):
            raise RuntimeError(f"ABDUCTION_CAUSAL_SURGERY_FAILED:{aid}:intact={intact_w}:cut={cut_w}")

        adult_evaluations[aid] = {
            "germ_state_sha256": sha,
            "provenance_tags_present": sorted(set(tags)),
            "historical_specificity_loss": rec["dunya_uncertainty"]["historical_specificity_loss"],
            "probe_supervised_bench_issued": list(out_bench),
            "probe_clerk_desk_issued": list(out_clerk),
            "probe_choral_hall_issued": list(out_choral),
            "causal_formative_surgery": {
                "decisive_exercise_ref": dec_ref,
                "intact": list(intact_w),
                "after_cut": list(cut_w),
                "restored": list(restored_w),
            },
        }

    rt_cold.close()

    if len(germ_shas) != 3 or len(conduct_vectors) != 3:
        raise RuntimeError("PLURAL_ADULT_ABDUCTION_COLLAPSED_TO_IDENTICAL_ADULTS")

    return {
        "shared_survey_source_ref": SHARED_EMPIRICAL_SURVEY_PACKET["source_ref"],
        "shared_survey_digest": sha256_json(SHARED_EMPIRICAL_SURVEY_PACKET["answers"]),
        "distinct_adults_generated": len(germ_shas),
        "distinct_situated_conduct_profiles": len(conduct_vectors),
        "interview_leak_guard_audit": leak_audits,
        "adults": adult_evaluations,
    }
