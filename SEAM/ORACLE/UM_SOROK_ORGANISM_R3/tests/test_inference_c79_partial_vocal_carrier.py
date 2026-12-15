"""IE177: live CONVERGENCE C79-J success and partial addressed vocal carrier."""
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
from modern_generation_port_r28 import ConditionalPolicy, RecursionRefusal, policy_check
import tests.test_convergence_c79_partial_vocal_formation as c79_native

FIELD = "historically_exercised_formation_sources"
CONSTRUCT = "EXERCISED_FORM_CONTINUATION"


def _sign_selector(cue, cues):
    selector = {k: cue[k] for k in ("kind", "source_actor", "material_object_ref") if k in cue}
    if selector and sum(
            all(c.get(k) == v for k, v in selector.items())
            for c in cues if isinstance(c, dict)) == 1:
        return selector
    return {"id": cue["id"]}


def _match_selector(row, roster, keys):
    selector = {}
    for key in keys:
        if key in row:
            selector[key] = row[key]
            if sum(all(r.get(k) == v for k, v in selector.items())
                   for r in roster if isinstance(r, dict)) == 1:
                return selector
    return row


class LiveConvergenceCarrier(unittest.TestCase):
    def _refuse(self, packet, item, task):
        with self.assertRaises((ValueError, RecursionRefusal)):
            expand_development_decisions(packet, {"task": task, "decisions": [item]})

    def _conditional(self, packet, policy, task):
        return ConditionalPolicy({packet["actor"]["id"]: policy}).propose(task, packet).get("candidates")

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
        for key, value in (("id", "invented"), ("origin_event", "invented"),
                           ("origin_clock", -1), ("perceived_cue_ref", "invented"),
                           ("actor", "foreign"), ("operation", "PRACTICE")):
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
                    {"possible_object": "x", "cue_terms": "not-a-list"}):
            cut = deepcopy(item)
            cut["augment"] = bad
            self._refuse(p, cut, task)

    def _hostile_exercised(self, p, row, index, item, policy, task, roster, cue_refs):
        duplicate = deepcopy(p)
        duplicate[FIELD].append(deepcopy(row))
        self._refuse(duplicate, item, task)
        self.assertEqual(self._conditional(duplicate, policy, task), [])
        missing = deepcopy(p)
        missing[FIELD][index] = {}
        self._refuse(missing, item, task)
        self.assertEqual(self._conditional(missing, policy, task), [])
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
        if "intervening_other_activity_ref" in item["augment"]:
            ref = item["augment"]["intervening_other_activity_ref"]
            cut = deepcopy(item)
            cut["augment"]["intervening_other_activity_ref"] = "invented"
            self._refuse(p, cut, task)
            j, = [j for j, x in enumerate(row.get("available_intervening_other_activities", []))
                  if isinstance(x, dict) and x.get("id") == ref]
            for mode in ("remove_list", "remove_personal_receipt", "remove_receipt",
                         "remove_sign_ref", "remove_actor", "empty_clock",
                         "bad_sign_kind", "foreign_source"):
                cut = deepcopy(p)
                row_cut = cut[FIELD][index]
                if mode == "remove_list":
                    row_cut.pop("available_intervening_other_activities")
                else:
                    entry = row_cut["available_intervening_other_activities"][j]
                    personal = entry.get("personal_receipt")
                    if mode == "remove_personal_receipt":
                        entry.pop("personal_receipt")
                    elif mode == "remove_receipt":
                        personal.pop("receipt")
                    else:
                        receipt = personal["receipt"]
                        if mode == "remove_sign_ref":
                            receipt.pop("sign_ref")
                        elif mode == "remove_actor":
                            receipt.pop("actor")
                        elif mode == "empty_clock":
                            receipt["clock"] = "not-an-integer"
                        elif mode == "bad_sign_kind":
                            receipt["sign_kind"] = "not_performed"
                        else:
                            receipt["source_actor"] = ""
                self._refuse(cut, item, task)
                self.assertEqual(self._conditional(cut, policy, task), [], mode)
        if "intervening_partial_ref" in item["augment"]:
            ref = item["augment"]["intervening_partial_ref"]
            cut = deepcopy(item)
            cut["augment"]["intervening_partial_ref"] = "invented"
            self._refuse(p, cut, task)
            j, = [j for j, x in enumerate(row.get("available_intervening_partials", []))
                  if isinstance(x, dict) and x.get("id") == ref]
            for mode in ("remove_list", "remove_personal_receipt", "remove_episode_ref",
                         "empty_episode_ref", "duplicate_episode"):
                cut = deepcopy(p)
                row_cut = cut[FIELD][index]
                if mode == "remove_list":
                    row_cut.pop("available_intervening_partials")
                else:
                    entry = row_cut["available_intervening_partials"][j]
                    if mode == "remove_personal_receipt":
                        entry.pop("personal_receipt")
                    elif mode == "remove_episode_ref":
                        entry["personal_receipt"].pop("episode_ref")
                    elif mode == "empty_episode_ref":
                        entry["personal_receipt"]["episode_ref"] = ""
                    else:
                        entry["personal_receipt"]["episode_ref"] = row["prior_episode_ref"]
                self._refuse(cut, item, task)
                self.assertEqual(self._conditional(cut, policy, task), [], mode)
        for bad in ({"form": item["augment"]["form"], "receiving_signs": item["augment"]["receiving_signs"],
                     "foreign": True},
                    {"form": {**item["augment"]["form"], "kind": "INVENTED"},
                     "receiving_signs": item["augment"]["receiving_signs"]}):
            cut = deepcopy(item)
            cut["augment"] = bad
            self._refuse(p, cut, task)

    def test_actual_c79_carrier_and_byte_attribution(self):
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
                if not isinstance(candidate, dict):
                    decisions.append({"candidate": candidate})
                    continue
                kind = candidate.get("kind")
                if kind == "NOTICE_POSSIBLE_END" and candidate.get("ordinary_course_end_basis"):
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
                    stats.setdefault(construct, []).append((native_bytes, item_bytes))
                    print("IE_C77_C78_VOCAL_BYTES", construct, native_bytes, item_bytes)
                    decisions.append(item)
                    changed = True
                elif kind == "ADD_FORM":
                    basis = candidate.get("formation_basis") or {}
                    if ("exact_receiving_world_occurrence_ref" not in basis
                            or not isinstance(p.get(FIELD), list)):
                        decisions.append({"candidate": candidate})
                        continue
                    roster = p[FIELD]
                    refs = basis.get("source_form_refs") or []
                    uses = basis.get("exercised_formation_use_refs") or []
                    occurrences = basis.get("exact_exercised_world_occurrence_refs") or {}
                    if not refs:
                        decisions.append({"candidate": candidate})
                        continue
                    base = refs[0]

                    def row_ok(row):
                        return (row.get("source_form_ref") == base
                                and (not uses or row.get("actual_use_ref") == uses[0])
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
                            for sf, ur in zip(refs[1:], uses[1:])],
                    }
                    if "exercised_formation_use_refs" not in basis:
                        augment.pop("additional_ingredient_matches")
                    if "new_undertaking" in candidate:
                        augment["new_undertaking"] = deepcopy(candidate["new_undertaking"])
                    if "activity_refs" in candidate:
                        augment["activity_refs"] = deepcopy(candidate["activity_refs"])
                    offered = True
                    for basis_key, augment_key, offered_key in (
                            ("exact_intervening_other_activity_ref", "intervening_other_activity_ref",
                             "available_intervening_other_activities"),
                            ("exact_intervening_block_ref", "intervening_block_ref",
                             "available_intervening_blocks"),
                            ("exact_intervening_partial_ref", "intervening_partial_ref",
                             "available_intervening_partials")):
                        if basis_key in basis:
                            ref = basis[basis_key]
                            if sum(1 for x in row.get(offered_key, [])
                                   if isinstance(x, dict) and x.get("id") == ref) != 1:
                                offered = False
                            augment[augment_key] = ref
                    if not offered:
                        decisions.append({"candidate": candidate})
                        continue
                    if candidate.get("source_links"):
                        relations = [x.get("relation") for x in candidate["source_links"]
                                     if x.get("source_form_ref") == base]
                        if relations == ["DERIVED_FROM"]:
                            augment["source_relation"] = "DERIVED_FROM"
                    self.assertIn(CONSTRUCT, development_offer_contract(p).get(FIELD, []))
                    instructions = development_decision_instructions(p) + exercised_power_instructions("development", p, indexed=True)
                    self.assertIn(CONSTRUCT, instructions)
                    self.assertIn("activity_refs", instructions)
                    item = {"offer": FIELD, "index": index, "construct": CONSTRUCT, "augment": augment}
                    self.assertEqual(expand_development_decisions(p, {"task": task, "decisions": [item]}),
                                     {"task": task, "candidates": [candidate]})
                    selector = _match_selector(row, roster, (
                        "source_form_ref", "prior_episode_ref", "actual_use_ref"))
                    policy = {"formation": {"base": "NONE", "rules": [
                        {"offer": FIELD, "construct": CONSTRUCT, "match": selector, "augment": augment}]}}
                    policy_check(policy)
                    self.assertEqual(ConditionalPolicy({p["actor"]["id"]: policy}).propose(task, p),
                                     {"task": task, "candidates": [candidate]})
                    self._hostile_exercised(p, row, index, item, policy, task, roster, basis.get("cue_refs", []))
                    name = candidate["form"]["id"]
                    native_bytes = len(canonical(candidate).encode())
                    item_bytes = len(canonical(item).encode())
                    self.assertLess(item_bytes, native_bytes)
                    stats.setdefault(CONSTRUCT + ":" + name, []).append((native_bytes, item_bytes))
                    print("IE_C79_PARTIAL_VOCAL_BYTES", CONSTRUCT, name, native_bytes, item_bytes)
                    decisions.append(item)
                    changed = True
                else:
                    decisions.append({"candidate": candidate})
            if not changed:
                return out
            lowered = expand_development_decisions(p, {"task": task, "decisions": decisions})
            self.assertEqual(lowered, out)
            return lowered

        with patch.object(CallbackLLMProvider, "propose", bridge):
            c79_native.PartialVocalFormation().test_success_and_partial_are_distinct_ingredients()
        counts = {}
        for key, values in stats.items():
            head = key.split(":")[0]
            counts[head] = counts.get(head, 0) + len(values)
        self.assertEqual(counts, {CONSTRUCT: 2})
        self.assertEqual(len(stats[CONSTRUCT + ":after-call-attention"]), 1)
        self.assertEqual(len(stats[CONSTRUCT + ":after-call-rest"]), 1)


if __name__ == "__main__":
    unittest.main()
