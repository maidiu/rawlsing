"""IE172: existing IE carrier over M2 SHARED-MATERIAL-2/3/4 native life."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from um_sorok_organism.semantics import CallbackLLMProvider
from um_sorok_organism.inference_handoffs import (
    development_offer_contract, development_decision_instructions,
    expand_development_decisions)
from um_sorok_organism.types import canonical
from modern_generation_port_r28 import ConditionalPolicy, RecursionRefusal, policy_check
import tests.test_m2_shared_material_consequence as consequence
import tests.test_m2_shared_material_cultural_context as cultural


def _match_selector(row, roster, keys=("id",)):
    selector = {}
    for key in keys:
        if key in row:
            selector[key] = row[key]
            if sum(all(r.get(k) == v for k, v in selector.items())
                   for r in roster if isinstance(r, dict)) == 1:
                return selector
    return row


class SharedMaterialCarrier(unittest.TestCase):
    def _refuse(self, packet, item, task):
        with self.assertRaises((ValueError, RecursionRefusal)):
            expand_development_decisions(packet, {"task": task, "decisions": [item]})

    def _conditional(self, packet, policy, task):
        return ConditionalPolicy({packet["actor"]["id"]: policy}).propose(task, packet).get("candidates")

    def _hostile_investment(self, p, row, index, item, policy, task, roster):
        field = item["offer"]
        orientation = item["augment"]["orientation"]
        duplicate = deepcopy(p)
        duplicate[field].append(deepcopy(row))
        self._refuse(duplicate, item, task)
        self.assertEqual(self._conditional(duplicate, policy, task), [])
        missing = deepcopy(p)
        missing[field][index] = {}
        self._refuse(missing, item, task)
        self.assertEqual(self._conditional(missing, policy, task), [])
        absent = deepcopy(p)
        absent[field] = [r for j, r in enumerate(absent[field]) if j != index]
        self._refuse(absent, {**item, "index": len(absent[field])}, task)
        self.assertEqual(self._conditional(absent, policy, task), [])
        cut = deepcopy(p)
        cut[field][index]["material_object_ref"] = "invented"
        self._refuse(cut, item, task)
        self.assertEqual(self._conditional(cut, policy, task), [])
        for key in ("first_person_source_refs", "candidate_meanings"):
            cut = deepcopy(p)
            cut[field][index].pop(key)
            self._refuse(cut, item, task)
            self.assertEqual(self._conditional(cut, policy, task), [], key)
        foreign_orientation = "WITHHOLD" if orientation != "WITHHOLD" else "SUSTAIN"
        cut = deepcopy(p)
        cut[field][index]["candidate_meanings"] = [foreign_orientation]
        self._refuse(cut, item, task)
        self.assertEqual(self._conditional(cut, policy, task), [])
        cut = deepcopy(p)
        cut["experience"]["perceived_cues"] = [
            q for q in cut["experience"].get("perceived_cues", [])
            if not (isinstance(q, dict) and q.get("material_object_ref") == row["material_object_ref"])]
        self._refuse(cut, item, task)
        self.assertEqual(self._conditional(cut, policy, task), [])
        cut = deepcopy(p)
        cut["experience"]["actor"] = "foreign"
        self._refuse(cut, item, task)
        self.assertEqual(self._conditional(cut, policy, task), [])
        for bad in ({"orientation": "INVENTED"}, {"orientation": orientation, "received_variation": False},
                    {"orientation": orientation, "foreign": True}):
            cut = deepcopy(item)
            cut["augment"] = bad
            self._refuse(p, cut, task)

    def _hostile_course_end(self, p, row, index, item, policy, task, roster):
        field = item["offer"]
        duplicate = deepcopy(p)
        duplicate[field].append(deepcopy(row))
        self._refuse(duplicate, item, task)
        self.assertEqual(self._conditional(duplicate, policy, task), [])
        missing = deepcopy(p)
        missing[field][index] = {}
        self._refuse(missing, item, task)
        self.assertEqual(self._conditional(missing, policy, task), [])
        absent = deepcopy(p)
        absent[field] = [r for j, r in enumerate(absent[field]) if j != index]
        self._refuse(absent, {**item, "index": len(absent[field])}, task)
        self.assertEqual(self._conditional(absent, policy, task), [])
        for key, value in (("origin_event", "invented"), ("origin_clock", -1),
                           ("perceived_cue_ref", "invented"), ("actor", "foreign"),
                           ("operation", "PRACTICE"), ("id", "invented")):
            cut = deepcopy(p)
            cut[field][index][key] = value
            self._refuse(cut, item, task)
            self.assertEqual(self._conditional(cut, policy, task), [], key)
        cut = deepcopy(p)
        cut["experience"]["perceived_cues"] = []
        self._refuse(cut, item, task)
        self.assertEqual(self._conditional(cut, policy, task), [])
        cut = deepcopy(p)
        cut["experience"]["actor"] = "foreign"
        self._refuse(cut, item, task)
        self.assertEqual(self._conditional(cut, policy, task), [])
        for bad in ({}, {"possible_object": ""}, {"possible_object": "x", "possible_means": ["SING"]},
                    {"possible_object": "x", "cue_terms": "not-a-list"},
                    {"possible_object": "x", "cue_terms": ["", "duplicate"]}):
            cut = deepcopy(item)
            cut["augment"] = bad
            self._refuse(p, cut, task)

    def test_actual_m2_shared_material_carrier_and_byte_attribution(self):
        original = CallbackLLMProvider.propose
        stats = {}

        def bridge(provider, task, p):
            out = original(provider, task, p)
            if task != "development":
                return out
            candidates = out.get("candidates") or []
            if not candidates:
                return out
            decisions = []
            changed = False
            for candidate in candidates:
                kind = candidate.get("kind") if isinstance(candidate, dict) else None
                if kind == "INVEST_MATERIAL_OBJECT":
                    field = "historically_possible_material_meanings"
                    construct = "ORDINARY_OBJECT_INVESTMENT"
                    obj = candidate.get("material_object_ref")
                    orientation = candidate.get("orientation")
                    roster = p.get(field, [])
                    hits = [(i, q) for i, q in enumerate(roster)
                            if isinstance(q, dict) and q.get("material_object_ref") == obj
                            and q.get("first_person_source_refs")
                            and orientation in q.get("candidate_meanings", [])]
                    if len(hits) != 1:
                        decisions.append({"candidate": candidate})
                        continue
                    index, row = hits[0]
                    augment = {"orientation": orientation}
                    if candidate.get("material_variation_basis") is not None:
                        augment["received_variation"] = True
                    item = {"offer": field, "index": index, "construct": construct, "augment": augment}
                    self.assertIn(construct, development_offer_contract(p).get(field, []))
                    self.assertIn(construct, development_decision_instructions(p))
                    self.assertEqual(expand_development_decisions(p, {"task": task, "decisions": [item]}),
                                     {"task": task, "candidates": [candidate]})
                    selector = _match_selector(row, roster, ("material_object_ref", "first_person_source_refs"))
                    policy = {"formation": {"base": "NONE", "rules": [
                        {"offer": field, "construct": construct, "match": selector, "augment": augment}]}}
                    policy_check(policy)
                    self.assertEqual(ConditionalPolicy({p["actor"]["id"]: policy}).propose(task, p),
                                     {"task": task, "candidates": [candidate]})
                    self._hostile_investment(p, row, index, item, policy, task, roster)
                    native_bytes = len(canonical(candidate).encode())
                    item_bytes = len(canonical(item).encode())
                    policy_bytes = len(canonical(selector).encode())
                    stats.setdefault(construct, []).append((native_bytes, item_bytes, policy_bytes))
                    print("IE_M2_SHARED_BYTES", construct, native_bytes, item_bytes, policy_bytes)
                    decisions.append(item)
                    changed = True
                elif kind == "NOTICE_POSSIBLE_END" and candidate.get("ordinary_course_end_basis"):
                    field = "historically_possible_ordinary_course_ends"
                    construct = "ORDINARY_COURSE_END"
                    basis = candidate["ordinary_course_end_basis"]
                    roster = p.get(field, [])
                    hits = [(i, q) for i, q in enumerate(roster)
                            if isinstance(q, dict) and q == basis]
                    if len(hits) != 1:
                        decisions.append({"candidate": candidate})
                        continue
                    index, row = hits[0]
                    augment = {"possible_object": candidate["possible_object"]}
                    if candidate.get("cue_terms"):
                        augment["cue_terms"] = deepcopy(candidate["cue_terms"])
                    item = {"offer": field, "index": index, "construct": construct, "augment": augment}
                    self.assertIn(construct, development_offer_contract(p).get(field, []))
                    self.assertIn(construct, development_decision_instructions(p))
                    self.assertEqual(expand_development_decisions(p, {"task": task, "decisions": [item]}),
                                     {"task": task, "candidates": [candidate]})
                    selector = _match_selector(row, roster, ("id", "perceived_cue_ref", "origin_event"))
                    policy = {"formation": {"base": "NONE", "rules": [
                        {"offer": field, "construct": construct, "match": selector, "augment": augment}]}}
                    policy_check(policy)
                    self.assertEqual(ConditionalPolicy({p["actor"]["id"]: policy}).propose(task, p),
                                     {"task": task, "candidates": [candidate]})
                    self._hostile_course_end(p, row, index, item, policy, task, roster)
                    native_bytes = len(canonical(candidate).encode())
                    item_bytes = len(canonical(item).encode())
                    policy_bytes = len(canonical(selector).encode())
                    stats.setdefault(construct, []).append((native_bytes, item_bytes, policy_bytes))
                    print("IE_M2_SHARED_BYTES", construct, native_bytes, item_bytes, policy_bytes)
                    decisions.append(item)
                    changed = True
                else:
                    decisions.append({"candidate": candidate})
            if not changed:
                return out
            lowered = expand_development_decisions(p, {"task": task, "decisions": decisions})
            self.assertEqual(lowered, out)
            return lowered

        methods = (
            consequence.SharedMaterialConsequence().test_independent_turn_changes_other_possibilities_and_later_receipt,
            consequence.SharedMaterialConsequence().test_produced_shared_object_occupies_finite_surface_and_allows_open_use,
            consequence.SharedMaterialConsequence().test_open_shared_circulation_changes_possibilities_in_two_settings,
            consequence.SharedMaterialConsequence().test_marked_shared_state_gates_practice_and_erasure_returns_possibility,
            consequence.SharedMaterialConsequence().test_state_clause_validation_and_tamper_refusal,
            cultural.SharedMaterialCulturalContext().test_other_turn_changes_this_person_cultural_participation,
            cultural.SharedMaterialCulturalContext().test_changed_shared_state_participation_reaches_cross_setting_end,
            cultural.SharedMaterialCulturalContext().test_ordinary_state_context_validation_and_receipt_replay,
            cultural.SharedMaterialCulturalContext().test_shared_object_absence_opens_cultural_occasion_and_return_closes_it,
        )
        with patch.object(CallbackLLMProvider, "propose", bridge):
            for method in methods:
                with self.subTest(method=method.__name__):
                    method()
        self.assertEqual({k: len(v) for k, v in stats.items()},
                         {"ORDINARY_OBJECT_INVESTMENT": 7, "ORDINARY_COURSE_END": 1})
        self.assertTrue(all(item_bytes > native_bytes
                            for native_bytes, item_bytes, policy_bytes in stats["ORDINARY_OBJECT_INVESTMENT"]))
        native_end, item_end, policy_end = stats["ORDINARY_COURSE_END"][0]
        self.assertLess(item_end, native_end)


if __name__ == "__main__":
    unittest.main()
