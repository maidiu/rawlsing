"""IE175: C76-J heterogeneous compound powers and material concern carrier."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from um_sorok_organism.semantics import CallbackLLMProvider
from um_sorok_organism.inference_handoffs import (
    development_offer_contract, development_decision_instructions,
    exercised_power_instructions, expand_development_decisions)
from um_sorok_organism.types import canonical
from modern_generation_port_r28 import (
    COMPOUND_EXERCISED_POWER_KINDS, EXERCISED_POWER_SOURCE_FIELDS,
    ConditionalPolicy, RecursionRefusal, exercised_power_candidate,
    exercised_power_meaning_check, policy_check)
import tests.test_convergence_c66_heterogeneous_formation as c66_native
import tests.test_convergence_c69_compound_care as c69_native
import tests.test_convergence_c70_cultural_compound as c70_native

FIELD = "historically_exercised_formation_sources"
CONSTRUCT = "EXERCISED_FORM_CONTINUATION"


def _sign_selector(cue, cues):
    selector = {k: cue[k] for k in ("kind", "source_actor", "material_object_ref") if k in cue}
    if selector and sum(
            all(c.get(k) == v for k, v in selector.items())
            for c in cues if isinstance(c, dict)) == 1:
        return selector
    return {"id": cue["id"]}


def _match_selector(row, roster):
    selector = {}
    for key in ("source_form_ref", "prior_episode_ref", "actual_use_ref",
                "receiving_location", "source_location"):
        if key in row:
            selector[key] = row[key]
            if sum(all(r.get(k) == v for k, v in selector.items())
                   for r in roster if isinstance(r, dict)) == 1:
                return selector
    return row


class CompoundPowersCarrier(unittest.TestCase):
    def _refuse(self, packet, item, task):
        with self.assertRaises((ValueError, RecursionRefusal)):
            expand_development_decisions(packet, {"task": task, "decisions": [item]})

    def _conditional(self, packet, policy, task):
        return ConditionalPolicy({packet["actor"]["id"]: policy}).propose(task, packet).get("candidates")

    def _hostile(self, p, row, index, item, policy, task, roster, basis, cue_refs):
        duplicate = deepcopy(p)
        duplicate[FIELD].append(deepcopy(row))
        self._refuse(duplicate, item, task)
        self.assertEqual(self._conditional(duplicate, policy, task), [])
        absent = deepcopy(p)
        absent[FIELD] = [r for j, r in enumerate(absent[FIELD]) if j != index]
        self._refuse(absent, {**item, "index": len(absent[FIELD])}, task)
        self.assertEqual(self._conditional(absent, policy, task), [])
        for key, value in (("source_form_ref", ""), ("actual_use_ref", ""),
                           ("actual_use_occurrence_ref", ""),
                           ("actual_receiving_occurrence_ref", ""),
                           ("prior_episode_ref", "")):
            cut = deepcopy(p)
            cut[FIELD][index][key] = value
            self._refuse(cut, item, task)
            self.assertEqual(self._conditional(cut, policy, task), [], key)
        cut = deepcopy(p)
        cut["experience"]["perceived_cues"] = [
            q for q in cut["experience"].get("perceived_cues", [])
            if q.get("id") not in cue_refs]
        self._refuse(cut, item, task)
        self.assertEqual(self._conditional(cut, policy, task), [])
        cut = deepcopy(p)
        cut["experience"]["actor"] = "foreign"
        self._refuse(cut, item, task)
        self.assertEqual(self._conditional(cut, policy, task), [])
        powers = item["augment"].get("additional_power_matches", [])
        if powers:
            cut = deepcopy(item)
            cut["augment"]["additional_power_matches"] = powers + [deepcopy(powers[0])]
            self._refuse(p, cut, task)
            cut = deepcopy(item)
            cut["augment"]["additional_power_matches"] = [
                {**powers[0], "kind": "INVENTED"}]
            self._refuse(p, cut, task)
            cut = deepcopy(item)
            cut["augment"]["additional_power_matches"] = [
                {**powers[0], "source_ref": "invented"}]
            self._refuse(p, cut, task)
            cut = deepcopy(item)
            cut["augment"]["additional_power_matches"] = [
                {**powers[0], "prior_episode_ref": "invented"}]
            self._refuse(p, cut, task)
            for kind, (packet_field, basis_field) in EXERCISED_POWER_SOURCE_FIELDS.items():
                if kind not in COMPOUND_EXERCISED_POWER_KINDS or basis_field not in basis:
                    continue
                power_id = basis[basis_field]
                for field_name in ("actor", "as_of_clock", "location", "event_ref", "episode_ref"):
                    cut = deepcopy(p)
                    value = {"actor": "foreign", "as_of_clock": -1,
                             "location": "elsewhere", "episode_ref": "invented"}.get(
                                 field_name, cut.get("evidence_path", {}).get("event"))
                    source_index, = [j for j, q in enumerate(cut.get(packet_field, []))
                                     if isinstance(q, dict) and q.get("id") == power_id]
                    cut[packet_field][source_index][field_name] = value
                    with self.subTest(kind=kind, field=field_name):
                        self._refuse(cut, item, task)
                        self.assertEqual(self._conditional(cut, policy, task), [], (kind, field_name))
        if "additional_material_concern_match" in item["augment"]:
            match = item["augment"]["additional_material_concern_match"]
            for bad in ({**match, "source_ref": "invented"},
                        {**match, "prior_episode_ref": "invented"}):
                cut = deepcopy(item)
                cut["augment"]["additional_material_concern_match"] = bad
                self._refuse(p, cut, task)
            cut = deepcopy(item)
            cut["augment"]["new_undertaking"] = {
                "id": "x", "object": "x", "motive": "x", "means": ["REST"]}
            self._refuse(p, cut, task)
            for field_name, value in (("current_sign_refs", ["foreign"]),
                                      ("receiving_operation", "WAIT"),
                                      ("receiving_location", "elsewhere"),
                                      ("source_operation", "REST")):
                cut = deepcopy(p)
                source_index, = [j for j, q in enumerate(
                    cut.get("historically_exercised_material_concern_sources", []))
                    if isinstance(q, dict) and q.get("id") == match["source_ref"]]
                cut["historically_exercised_material_concern_sources"][source_index][field_name] = value
                self._refuse(cut, item, task)
                self.assertEqual(self._conditional(cut, policy, task), [], field_name)

    def test_actual_c66_c69_c70_compound_powers_carrier(self):
        original = CallbackLLMProvider.propose
        stats = {}

        def bridge(provider, task, p):
            out = original(provider, task, p)
            if task != "development":
                return out
            candidates = out.get("candidates") or []
            if not candidates or not isinstance(p.get(FIELD), list):
                return out
            roster = p[FIELD]
            decisions = []
            changed = False
            for candidate in candidates:
                basis = candidate.get("formation_basis") if isinstance(candidate, dict) else None
                if (not isinstance(basis, dict) or candidate.get("kind") != "ADD_FORM"
                        or "exact_receiving_world_occurrence_ref" not in basis):
                    decisions.append({"candidate": candidate})
                    continue
                source_refs = basis.get("exercised_form_source_refs") or basis.get("source_form_refs") or []
                uses = basis.get("exercised_formation_use_refs") or []
                occurrences = basis.get("exact_exercised_world_occurrence_refs") or {}
                if not source_refs or not uses:
                    decisions.append({"candidate": candidate})
                    continue
                base = source_refs[0]

                def row_ok(row):
                    return (row.get("source_form_ref") == base
                            and row.get("actual_use_ref") == uses[0]
                            and row.get("actual_use_occurrence_ref") == occurrences.get(base)
                            and row.get("actual_receiving_occurrence_ref") == basis.get("exact_receiving_world_occurrence_ref")
                            and row.get("prior_episode_ref") == (basis.get("prior_episode_refs") or [None])[0])

                hits = [(i, r) for i, r in enumerate(roster) if isinstance(r, dict) and row_ok(r)]
                if len(hits) != 1:
                    decisions.append({"candidate": candidate})
                    continue
                index, row = hits[0]
                cues = p.get("experience", {}).get("perceived_cues", [])
                by_id = {q.get("id"): q for q in cues if isinstance(q, dict)}
                if any(x not in by_id for x in basis.get("cue_refs", [])):
                    decisions.append({"candidate": candidate})
                    continue
                augment = {
                    "form": deepcopy(candidate["form"]),
                    "receiving_signs": [_sign_selector(by_id[x], cues) for x in basis.get("cue_refs", [])],
                    "additional_ingredient_matches": [
                        {"source_form_ref": sf, "actual_use_ref": ur}
                        for sf, ur in zip(source_refs[1:], uses[1:])],
                }
                if "new_undertaking" in candidate:
                    augment["new_undertaking"] = deepcopy(candidate["new_undertaking"])
                if "activity_refs" in candidate:
                    augment["activity_refs"] = deepcopy(candidate["activity_refs"])
                powers = []
                missing = False
                for kind, (packet_field, basis_field) in EXERCISED_POWER_SOURCE_FIELDS.items():
                    if kind not in COMPOUND_EXERCISED_POWER_KINDS or basis_field not in basis:
                        continue
                    power_id = basis[basis_field]
                    rows = [q for q in p.get(packet_field, [])
                            if isinstance(q, dict) and q.get("id") == power_id]
                    if len(rows) != 1 or not isinstance(rows[0].get("episode_ref"), str):
                        missing = True
                        break
                    powers.append({"kind": kind, "source_ref": power_id,
                                   "prior_episode_ref": rows[0]["episode_ref"]})
                if missing:
                    decisions.append({"candidate": candidate})
                    continue
                if powers:
                    augment["additional_power_matches"] = powers
                if "exercised_material_concern_ref" in basis:
                    material_id = basis["exercised_material_concern_ref"]
                    rows = [q for q in p.get("historically_exercised_material_concern_sources", [])
                            if isinstance(q, dict) and q.get("id") == material_id]
                    if len(rows) != 1:
                        decisions.append({"candidate": candidate})
                        continue
                    augment["additional_material_concern_match"] = {
                        "source_ref": material_id,
                        "prior_episode_ref": rows[0].get("prior_episode_ref")}
                if candidate.get("source_links"):
                    relations = [x.get("relation") for x in candidate["source_links"]
                                 if x.get("source_form_ref") == base]
                    if relations == ["DERIVED_FROM"]:
                        augment["source_relation"] = "DERIVED_FROM"
                item = {"offer": FIELD, "index": index, "construct": CONSTRUCT, "augment": augment}
                self.assertIn(CONSTRUCT, development_offer_contract(p).get(FIELD, []))
                instructions = development_decision_instructions(p) + exercised_power_instructions("development", p, indexed=True)
                self.assertIn(CONSTRUCT, instructions)
                self.assertIn("additional_power_matches", instructions)
                self.assertIn("additional_material_concern_match", instructions)
                lowered = expand_development_decisions(p, {"task": task, "decisions": [item]})
                if lowered != {"task": task, "candidates": [candidate]}:
                    decisions.append({"candidate": candidate})
                    continue
                selector = _match_selector(row, roster)
                policy = {"formation": {"base": "NONE", "rules": [
                    {"offer": FIELD, "construct": CONSTRUCT, "match": selector, "augment": augment}]}}
                policy_check(policy)
                self.assertEqual(ConditionalPolicy({p["actor"]["id"]: policy}).propose(task, p),
                                 {"task": task, "candidates": [candidate]})
                self._hostile(p, row, index, item, policy, task, roster, basis, basis.get("cue_refs", []))
                name = candidate["form"]["id"]
                native_bytes = len(canonical(candidate).encode())
                item_bytes = len(canonical(item).encode())
                self.assertLess(item_bytes, native_bytes)
                stats.setdefault(name, []).append((native_bytes, item_bytes))
                print("IE_C76_POWERS_BYTES", name, native_bytes, item_bytes)
                decisions.append(item)
                changed = True
            if not changed:
                return out
            lowered = expand_development_decisions(p, {"task": task, "decisions": decisions})
            self.assertEqual(lowered, out)
            return lowered

        with patch.object(CallbackLLMProvider, "propose", bridge):
            c66_native.HeterogeneousLife().test_native_affect_and_form()
            c69_native.CompoundContrastedCall().test_contrasted_calls_and_own_form_enter_further_attention()
            c70_native.CulturalCompound().test_cultural_exercise_and_own_practice()
        self.assertEqual({k: len(v) for k, v in stats.items()},
                         {"care-rest-compound": 1, "supported_own_play": 2,
                          "care-informed-rest": 2, "care-and-culture": 1,
                          "cultural-attention": 1, "cultural-pause": 1})

    def test_material_concern_match_indexed_and_conditional_binding(self):
        q = {"source_form_ref": "form", "prior_episode_ref": "ep-form",
             "exercised_operation": "CARE",
             "optional_historical_ingredient_not_current_permission_or_self_account": True,
             "actual_use_ref": "use", "actual_use_occurrence_ref": "occ",
             "actual_receiving_occurrence_ref": "receiving"}
        packet = {
            "actor": {"id": "a"},
            "evidence_path": {"event": "now"},
            "experience": {
                "actor": "a", "status": "PERFORMED", "participated": True,
                "ref": "ex", "clock": 9, "location": "home", "own_action": "REST",
                "own_practical_selection": {
                    "status": "ACTOR_POLICY_PRACTICAL_ATTEMPT", "selected_project_refs": []},
                "perceived_cues": [
                    {"id": "sign", "kind": "performed_rest", "source_actor": "a"}],
            },
            FIELD: [q],
        }
        matches = []
        for key, name in (("affect", "EXERCISED_AFFECT_FORMATION"),
                          ("coregulation", "EXERCISED_COREGULATION_FORMATION"),
                          ("cultural_inquiry", "EXERCISED_CULTURAL_INQUIRY_FORMATION")):
            packet["historically_exercised_" + key + "_sources"] = [
                {"id": key, "episode_ref": "ep-" + key, "actor": "a",
                 "as_of_clock": 9, "location": "home", "event_ref": "event-" + key}]
            matches.append({"kind": name, "source_ref": key,
                            "prior_episode_ref": "ep-" + key})
        packet["historically_exercised_material_concern_sources"] = [
            {"id": "material", "source_investment_ref": "investment",
             "source_material_object_ref": "tile", "orientation": "SUSTAIN",
             "prior_episode_ref": "ep-material", "source_operation": "TURN_OBJECT",
             "source_location": "home", "receiving_operation": "REST",
             "receiving_location": "home", "current_sign_refs": ["sign"],
             "not_transferred_skill_or_inferred_motive": True}]
        v = {"form": {"id": "care-rest-compound", "kind": "TENSION",
                      "content": "The care that came before gives rest its weight.",
                      "cues": ["performed_rest"], "enables": ["REST"],
                      "scope": {"locations": ["home"]},
                      "tendencies": [{"action": "REST", "polarity": "APPROACH"},
                                     {"action": "REST", "polarity": "WITHHOLD"}]},
             "receiving_signs": [{"id": "sign"}],
             "additional_power_matches": matches,
             "additional_material_concern_match": {
                 "source_ref": "material", "prior_episode_ref": "ep-material"}}
        exercised_power_meaning_check(CONSTRUCT, v)
        native = exercised_power_candidate(CONSTRUCT, q, v, packet)
        self.assertIsNotNone(native)
        self.assertEqual(native["formation_basis"]["exercised_material_concern_ref"], "material")
        item = {"offer": FIELD, "index": 0, "construct": CONSTRUCT, "augment": deepcopy(v)}
        self.assertEqual(expand_development_decisions(packet, {"task": "development", "decisions": [item]}),
                         {"task": "development", "candidates": [native]})
        selector = {"source_form_ref": "form"}
        policy = {"formation": {"base": "NONE", "rules": [
            {"offer": FIELD, "construct": CONSTRUCT, "match": selector, "augment": deepcopy(v)}]}}
        policy_check(policy)
        self.assertEqual(ConditionalPolicy({"a": policy}).propose("development", packet),
                         {"task": "development", "candidates": [native]})
        for bad in ({**v["additional_material_concern_match"], "source_ref": "invented"},
                    {**v["additional_material_concern_match"], "prior_episode_ref": "invented"}):
            cut = deepcopy(item)
            cut["augment"]["additional_material_concern_match"] = bad
            with self.assertRaises((ValueError, RecursionRefusal)):
                expand_development_decisions(packet, {"task": "development", "decisions": [cut]})
        cut = deepcopy(item)
        cut["augment"]["new_undertaking"] = {
            "id": "x", "object": "x", "motive": "x", "means": ["REST"]}
        with self.assertRaises((ValueError, RecursionRefusal)):
            expand_development_decisions(packet, {"task": "development", "decisions": [cut]})
        for field_name, value in (("current_sign_refs", ["foreign"]),
                                  ("receiving_operation", "WAIT"),
                                  ("receiving_location", "elsewhere"),
                                  ("source_operation", "REST")):
            missing = deepcopy(packet)
            missing["historically_exercised_material_concern_sources"][0][field_name] = value
            with self.assertRaises((ValueError, RecursionRefusal)):
                expand_development_decisions(missing, {"task": "development", "decisions": [item]})
            self.assertEqual(ConditionalPolicy({"a": policy}).propose("development", missing).get("candidates"), [])


if __name__ == "__main__":
    unittest.main()
