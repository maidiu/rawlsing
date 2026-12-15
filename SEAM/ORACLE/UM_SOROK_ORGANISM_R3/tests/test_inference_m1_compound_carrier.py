"""IE173: M1 JOB22 exact compound and recursive exercised formations carrier."""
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
from modern_generation_port_r28 import (ConditionalPolicy, RecursionRefusal,
    exercised_power_candidate, exercised_power_meaning_check, policy_check)
import test_m1_germinal_compound_life as compound_native
import test_m1_recursive_germinal_composition as recursive_native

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


class CompoundCarrier(unittest.TestCase):
    def _refuse(self, packet, item, task):
        with self.assertRaises((ValueError, RecursionRefusal)):
            expand_development_decisions(packet, {"task": task, "decisions": [item]})

    def _conditional(self, packet, policy, task):
        return ConditionalPolicy({packet["actor"]["id"]: policy}).propose(task, packet).get("candidates")

    def _hostile(self, p, row, index, item, policy, task, roster, cue_refs):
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
        for key in ("actual_use_ref", "actual_use_occurrence_ref",
                    "actual_receiving_occurrence_ref", "prior_episode_ref"):
            cut = deepcopy(p)
            cut[FIELD][index].pop(key)
            self._refuse(cut, item, task)
            self.assertEqual(self._conditional(cut, policy, task), [], key)
        cut = deepcopy(p)
        cut[FIELD][index].pop("requires_exact_ingredient_binding", None)
        matches = item["augment"]["additional_ingredient_matches"]
        if matches:
            other = matches[0]
            j, = [j for j, r in enumerate(roster)
                  if r.get("source_form_ref") == other["source_form_ref"]
                  and r.get("actual_use_ref") == other["actual_use_ref"]]
            for bad in ({"source_form_ref": other["source_form_ref"], "actual_use_ref": "invented"},
                        {"source_form_ref": "invented", "actual_use_ref": other["actual_use_ref"]}):
                cut = deepcopy(item)
                cut["augment"]["additional_ingredient_matches"] = [bad]
                self._refuse(p, cut, task)
            cut = deepcopy(item)
            cut["augment"]["additional_ingredient_matches"] = matches + deepcopy(matches)
            self._refuse(p, cut, task)
            cut = deepcopy(p)
            cut[FIELD][j]["actual_use_occurrence_ref"] = ""
            self._refuse(cut, item, task)
            self.assertEqual(self._conditional(cut, policy, task), [])
            cut = deepcopy(p)
            cut[FIELD][j]["actual_receiving_occurrence_ref"] = "foreign"
            self._refuse(cut, item, task)
            self.assertEqual(self._conditional(cut, policy, task), [])
            cut = deepcopy(p)
            cut[FIELD][j]["available_received_other_occurrence_refs"] = {"invented": "value"}
            self._refuse(cut, item, task)
            self.assertEqual(self._conditional(cut, policy, task), [])
            cut = deepcopy(p)
            cut["actor_forms"][other["source_form_ref"]]["actor"] = "foreign"
            self._refuse(cut, item, task)
            self.assertEqual(self._conditional(cut, policy, task), [])
        if "new_undertaking" in item["augment"]:
            cut = deepcopy(p)
            cut["experience"]["own_practical_selection"]["selected_project_refs"] = []
            self._refuse(cut, item, task)
            self.assertEqual(self._conditional(cut, policy, task), [])
            cut = deepcopy(item)
            cut["augment"]["new_undertaking"]["means"] = ["SPEAK"]
            self._refuse(p, cut, task)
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

    def test_m1_compound_and_recursive_life_carrier(self):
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
                        or "exact_exercised_form_use_refs" not in basis
                        or "exact_receiving_world_occurrence_ref" not in basis):
                    decisions.append({"candidate": candidate})
                    continue
                refs = basis.get("source_form_refs") or []
                uses = basis.get("exact_exercised_form_use_refs") or {}
                occurrences = basis.get("exact_exercised_world_occurrence_refs") or {}
                if not refs:
                    decisions.append({"candidate": candidate})
                    continue
                base = refs[0]

                def row_ok(row):
                    return (row.get("source_form_ref") == base
                            and row.get("actual_use_ref") == uses.get(base)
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
                        {"source_form_ref": fid, "actual_use_ref": uses[fid]} for fid in refs[1:]],
                }
                if "new_undertaking" in candidate:
                    augment["new_undertaking"] = deepcopy(candidate["new_undertaking"])
                relations = [x for x in (candidate.get("source_links") or [])
                             if isinstance(x, dict) and x.get("direction") == "FROM_NEW_FORM"]
                if relations:
                    augment["ingredient_relations"] = [
                        {"source_form_ref": x["source_form_ref"], "relation": x["relation"]} for x in relations]
                self.assertIn(CONSTRUCT, development_offer_contract(p).get(FIELD, []))
                instructions = development_decision_instructions(p) + exercised_power_instructions("development", p, indexed=True)
                self.assertIn(CONSTRUCT, instructions)
                self.assertIn("additional_ingredient_matches", instructions)
                self.assertIn("ingredient_relations", instructions)
                item = {"offer": FIELD, "index": index, "construct": CONSTRUCT, "augment": augment}
                self.assertEqual(expand_development_decisions(p, {"task": task, "decisions": [item]}),
                                 {"task": task, "candidates": [candidate]})
                selector = _match_selector(row, roster)
                policy = {"formation": {"base": "NONE", "rules": [
                    {"offer": FIELD, "construct": CONSTRUCT, "match": selector, "augment": augment}]}}
                policy_check(policy)
                self.assertEqual(ConditionalPolicy({p["actor"]["id"]: policy}).propose(task, p),
                                 {"task": task, "candidates": [candidate]})
                self._hostile(p, row, index, item, policy, task, roster, basis.get("cue_refs", []))
                name = candidate["form"]["id"]
                native_bytes = len(canonical(candidate).encode())
                item_bytes = len(canonical(item).encode())
                self.assertLess(item_bytes, native_bytes)
                stats.setdefault(name, []).append((native_bytes, item_bytes))
                print("IE_M1_COMPOUND_BYTES", name, native_bytes, item_bytes)
                decisions.append(item)
                changed = True
            if not changed:
                return out
            lowered = expand_development_decisions(p, {"task": task, "decisions": decisions})
            self.assertEqual(lowered, out)
            return lowered

        modes = ("compound", "decline", "ordinary", "no_care_election", "no_work_election")
        with patch.object(CallbackLLMProvider, "propose", bridge):
            for mode in modes:
                with self.subTest(kind="compound", mode=mode), TemporaryDirectory() as d:
                    compound_native.CompoundGerminalLife().arm(Path(d) / "life.db", mode)
            for mode in ("admit", "decline", "omit_second"):
                with self.subTest(kind="recursive", mode=mode):
                    recursive_native.RecursiveGerminalComposition().arm(mode)
        self.assertEqual({k: len(v) for k, v in stats.items()},
                         {"compound": 1, "renewed-rest-after-making": 1,
                          "rest-as-investigative-interval": 1,
                          "renewed-orientation-after-rest": 1})

    def test_ingredient_relations_indexed_and_conditional_binding(self):
        packet = {
            "actor": {"id": "a"},
            "evidence_path": {"event": "ev-now"},
            "experience": {
                "actor": "a", "status": "PERFORMED", "participated": True,
                "ref": "ex-now", "clock": 9, "location": "home", "own_action": "REST",
                "own_practical_selection": {
                    "status": "ACTOR_POLICY_PRACTICAL_ATTEMPT", "selected_project_refs": []},
                "perceived_cues": [
                    {"id": "sign-rest", "kind": "performed_rest", "source_actor": "a"}],
            },
            "actor_forms": {
                "surface": {"id": "surface", "actor": "a"},
                "rhythm": {"id": "rhythm", "actor": "a"},
            },
            FIELD: [
                {"source_form_ref": "surface", "prior_episode_ref": "e1",
                 "actual_use_ref": "u1", "actual_use_occurrence_ref": "occ-u1",
                 "actual_receiving_occurrence_ref": "receiving",
                 "exercised_operation": "ORIENT",
                 "actual_use_kind": "EXPLICIT_PROJECT_FREE_FORM_EXERCISE",
                 "optional_historical_ingredient_not_current_permission_or_self_account": True,
                 "available_received_other_occurrence_refs": {}},
                {"source_form_ref": "rhythm", "prior_episode_ref": "e2",
                 "actual_use_ref": "u2", "actual_use_occurrence_ref": "occ-u2",
                 "actual_receiving_occurrence_ref": "receiving",
                 "exercised_operation": "SING",
                 "actual_use_kind": "EXPLICIT_PROJECT_FREE_FORM_EXERCISE",
                 "optional_historical_ingredient_not_current_permission_or_self_account": True,
                 "available_received_other_occurrence_refs": {}},
            ],
        }
        form = {"id": "quiet", "kind": "MEDIATOR", "content": "Rest holds two histories together.",
                "cues": ["performed_rest"], "enables": [], "scope": {"locations": ["home"]}}
        relations = [{"source_form_ref": "surface", "relation": "SUPPORTS"},
                     {"source_form_ref": "rhythm", "relation": "INHIBITS"}]
        v = {"form": form, "receiving_signs": [{"kind": "performed_rest"}],
             "additional_ingredient_matches": [{"source_form_ref": "rhythm", "actual_use_ref": "u2"}],
             "ingredient_relations": relations}
        exercised_power_meaning_check(CONSTRUCT, v)
        native = exercised_power_candidate(CONSTRUCT, packet[FIELD][0], v, packet)
        self.assertIsNotNone(native)
        self.assertEqual(native["source_links"], [
            {**r, "direction": "FROM_NEW_FORM"} for r in relations])
        item = {"offer": FIELD, "index": 0, "construct": CONSTRUCT,
                "augment": deepcopy(v)}
        self.assertEqual(expand_development_decisions(packet, {"task": "development", "decisions": [item]}),
                         {"task": "development", "candidates": [native]})
        selector = {"source_form_ref": "surface"}
        policy = {"formation": {"base": "NONE", "rules": [
            {"offer": FIELD, "construct": CONSTRUCT, "match": selector, "augment": deepcopy(v)}]}}
        policy_check(policy)
        self.assertEqual(ConditionalPolicy({"a": policy}).propose("development", packet),
                         {"task": "development", "candidates": [native]})
        for bad in (
                [{"source_form_ref": "surface", "relation": "SUPPORTS"}, {"source_form_ref": "surface", "relation": "SUPPORTS"}],
                [{"source_form_ref": "invented", "relation": "SUPPORTS"}],
                [{"source_form_ref": "surface", "relation": "INVENTED"}],
                []):
            cut = deepcopy(item)
            cut["augment"]["ingredient_relations"] = bad
            with self.assertRaises((ValueError, RecursionRefusal)):
                expand_development_decisions(packet, {"task": "development", "decisions": [cut]})
        conflict = deepcopy(item)
        conflict["augment"]["source_relation"] = "DERIVED_FROM"
        with self.assertRaises((ValueError, RecursionRefusal)):
            expand_development_decisions(packet, {"task": "development", "decisions": [conflict]})
        missing = deepcopy(packet)
        missing[FIELD][1]["actual_use_ref"] = "invented"
        with self.assertRaises((ValueError, RecursionRefusal)):
            expand_development_decisions(missing, {"task": "development", "decisions": [item]})
        self.assertEqual(ConditionalPolicy({"a": policy}).propose("development", missing).get("candidates"), [])
