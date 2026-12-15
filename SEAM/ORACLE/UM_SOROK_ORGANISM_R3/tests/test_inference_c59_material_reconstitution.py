"""IE170: C59 compound, intervening material receipt and further care lowering."""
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
import test_convergence_c54_compound_production as c59_native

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


class MaterialReconstitutionHandoff(unittest.TestCase):
    def _refuse(self, packet, item, task):
        with self.assertRaises((ValueError, RecursionRefusal)):
            expand_development_decisions(packet, {"task": task, "decisions": [item]})

    def _conditional(self, packet, policy, task):
        return ConditionalPolicy({packet["actor"]["id"]: policy}).propose(task, packet).get("candidates")

    def _hostile(self, p, row, index, item, policy, task, roster):
        def lower(packet, value=item):
            return expand_development_decisions(packet, {"task": task, "decisions": [value]})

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
        foreign = deepcopy(p)
        foreign[FIELD][index]["source_form_ref"] = ""
        self._refuse(foreign, item, task)
        self.assertEqual(self._conditional(foreign, policy, task), [])
        for key in ("actual_use_occurrence_ref", "actual_receiving_occurrence_ref",
                    "actual_use_ref", "prior_episode_ref"):
            cut = deepcopy(p)
            cut[FIELD][index].pop(key)
            self._refuse(cut, item, task)
            self.assertEqual(self._conditional(cut, policy, task), [], key)
        matches = item["augment"]["additional_ingredient_matches"]
        if matches:
            for bad in ({"source_form_ref": "invented", "actual_use_ref": matches[0]["actual_use_ref"]},
                        {"source_form_ref": matches[0]["source_form_ref"], "actual_use_ref": "invented"}):
                cut = deepcopy(item)
                cut["augment"]["additional_ingredient_matches"] = [bad]
                self._refuse(p, cut, task)
            cut = deepcopy(item)
            cut["augment"]["additional_ingredient_matches"] = matches + deepcopy(matches)
            self._refuse(p, cut, task)
            other = matches[0]
            cut = deepcopy(p)
            j, = [j for j, r in enumerate(cut[FIELD])
                  if r.get("source_form_ref") == other["source_form_ref"]
                  and r.get("actual_use_ref") == other["actual_use_ref"]]
            cut[FIELD][j].pop("actual_use_occurrence_ref")
            self._refuse(cut, item, task)
            self.assertEqual(self._conditional(cut, policy, task), [])
            cut = deepcopy(p)
            cut[FIELD][j]["actual_receiving_occurrence_ref"] = "invented"
            self._refuse(cut, item, task)
            self.assertEqual(self._conditional(cut, policy, task), [])
        if "activity_refs" in item["augment"]:
            for bad in (["invented"], ["care", "care"], [], "care"):
                cut = deepcopy(item)
                cut["augment"]["activity_refs"] = bad
                self._refuse(p, cut, task)
            cut = deepcopy(p)
            selection = cut["experience"]["own_practical_selection"]["selected_project_refs"]
            cut["experience"]["own_practical_selection"]["selected_project_refs"] = [
                x for x in selection if x not in item["augment"]["activity_refs"]]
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
        if "intervening_other_activity_ref" in item["augment"]:
            ref = item["augment"]["intervening_other_activity_ref"]
            cut = deepcopy(item)
            cut["augment"]["intervening_other_activity_ref"] = "invented"
            self._refuse(p, cut, task)
            j, = [j for j, x in enumerate(row.get("available_intervening_other_activities", []))
                  if isinstance(x, dict) and x.get("id") == ref]
            for mode in ("remove_list", "remove_personal_receipt", "remove_receipt",
                         "remove_material_receipt", "empty_surface", "remove_object_ref"):
                cut = deepcopy(p)
                row_cut = cut[FIELD][index]
                if mode == "remove_list":
                    row_cut.pop("available_intervening_other_activities")
                else:
                    entry = row_cut["available_intervening_other_activities"][j]
                    personal = entry.get("personal_receipt") if isinstance(entry, dict) else None
                    if mode == "remove_personal_receipt":
                        entry.pop("personal_receipt")
                    elif mode == "remove_receipt":
                        personal.pop("receipt")
                    elif mode == "remove_material_receipt":
                        if not isinstance(personal, dict) or "received_ordinary_act" not in personal:
                            continue
                        personal.pop("received_ordinary_act")
                    elif mode == "empty_surface":
                        if not isinstance(personal, dict) or "received_ordinary_act" not in personal:
                            continue
                        personal["received_ordinary_act"] = {**personal["received_ordinary_act"], "surface": {}}
                    else:
                        if personal.get("receipt", {}).get("sign_kind") != "performed_make_object":
                            continue
                        personal.pop("received_object_ref")
                self._refuse(cut, item, task)
                self.assertEqual(self._conditional(cut, policy, task), [], mode)
        if "intervening_block_ref" in item["augment"]:
            ref = item["augment"]["intervening_block_ref"]
            cut = deepcopy(item)
            cut["augment"]["intervening_block_ref"] = "invented"
            self._refuse(p, cut, task)
            j, = [j for j, x in enumerate(row.get("available_intervening_blocks", []))
                  if isinstance(x, dict) and x.get("id") == ref]
            for mode in ("remove_list", "remove_personal_receipt", "performed",
                         "duplicate_episode"):
                cut = deepcopy(p)
                row_cut = cut[FIELD][index]
                if mode == "remove_list":
                    row_cut.pop("available_intervening_blocks")
                elif mode == "remove_personal_receipt":
                    row_cut["available_intervening_blocks"][j].pop("personal_receipt")
                elif mode == "performed":
                    row_cut["available_intervening_blocks"][j]["personal_receipt"]["own_status"] = "PERFORMED"
                else:
                    row_cut["available_intervening_blocks"][j]["personal_receipt"]["episode_ref"] = row["prior_episode_ref"]
                self._refuse(cut, item, task)
                self.assertEqual(self._conditional(cut, policy, task), [], mode)

    def test_actual_c59_compound_intervening_material_receipt_and_further_care(self):
        original = CallbackLLMProvider.propose
        stats = {}

        def bridge(provider, task, p):
            out = original(provider, task, p)
            if task != "development":
                return out
            candidates = out.get("candidates") or []
            if (not candidates or p.get("actor", {}).get("id") != "worker"
                    or not isinstance(p.get(FIELD), list)):
                return out
            roster = p[FIELD]
            decisions = []
            changed = False
            for c in candidates:
                basis = c.get("formation_basis") if isinstance(c, dict) else None
                if (not isinstance(basis, dict) or c.get("kind") != "ADD_FORM"
                        or "exercised_form_source_refs" not in basis
                        or "exact_receiving_world_occurrence_ref" not in basis):
                    decisions.append({"candidate": c})
                    continue
                refs = basis.get("source_form_refs") or []
                uses = basis.get("exercised_formation_use_refs") or []
                occurrences = basis.get("exact_exercised_world_occurrence_refs") or {}
                if not refs or not uses:
                    decisions.append({"candidate": c})
                    continue
                base_ref = refs[0]

                def row_ok(row):
                    return (row.get("source_form_ref") == base_ref
                            and row.get("actual_use_ref") == uses[0]
                            and row.get("actual_use_occurrence_ref") == occurrences.get(base_ref)
                            and row.get("actual_receiving_occurrence_ref") == basis.get("exact_receiving_world_occurrence_ref")
                            and row.get("prior_episode_ref") == (basis.get("prior_episode_refs") or [None])[0])

                hits = [(i, r) for i, r in enumerate(roster) if isinstance(r, dict) and row_ok(r)]
                if len(hits) != 1:
                    decisions.append({"candidate": c})
                    continue
                index, row = hits[0]
                cues = p.get("experience", {}).get("perceived_cues", [])
                by_id = {q.get("id"): q for q in cues if isinstance(q, dict)}
                if any(x not in by_id for x in basis.get("cue_refs", [])):
                    decisions.append({"candidate": c})
                    continue
                augment = {
                    "form": deepcopy(c["form"]),
                    "receiving_signs": [_sign_selector(by_id[x], cues) for x in basis.get("cue_refs", [])],
                    "additional_ingredient_matches": [
                        {"source_form_ref": sf, "actual_use_ref": ur}
                        for sf, ur in zip(refs[1:], uses[1:])],
                }
                if "new_undertaking" in c:
                    augment["new_undertaking"] = deepcopy(c["new_undertaking"])
                if "activity_refs" in c:
                    augment["activity_refs"] = deepcopy(c["activity_refs"])
                offered = True
                other_entries = {x.get("id"): x for x in row.get("available_intervening_other_activities", [])
                                 if isinstance(x, dict)}
                block_entries = {x.get("id"): x for x in row.get("available_intervening_blocks", [])
                                 if isinstance(x, dict)}
                if "exact_intervening_other_activity_ref" in basis:
                    ref = basis["exact_intervening_other_activity_ref"]
                    if ref not in other_entries:
                        offered = False
                    augment["intervening_other_activity_ref"] = ref
                if "exact_intervening_block_ref" in basis:
                    ref = basis["exact_intervening_block_ref"]
                    if ref not in block_entries:
                        offered = False
                    augment["intervening_block_ref"] = ref
                if not offered:
                    decisions.append({"candidate": c})
                    continue
                if c.get("source_links"):
                    relations = [x.get("relation") for x in c["source_links"]
                                 if x.get("source_form_ref") == base_ref]
                    if relations == ["DERIVED_FROM"]:
                        augment["source_relation"] = "DERIVED_FROM"
                vocabulary = development_offer_contract(p)
                self.assertIn(CONSTRUCT, vocabulary.get(FIELD, []))
                self.assertIn(CONSTRUCT, development_decision_instructions(p))
                item = {"offer": FIELD, "index": index, "construct": CONSTRUCT, "augment": augment}
                self.assertEqual(expand_development_decisions(p, {"task": task, "decisions": [item]}),
                                 {"task": task, "candidates": [c]})
                selector = _match_selector(row, roster)
                policy = {"formation": {"base": "NONE", "rules": [
                    {"offer": FIELD, "construct": CONSTRUCT, "match": selector, "augment": augment}]}}
                policy_check(policy)
                self.assertEqual(ConditionalPolicy({p["actor"]["id"]: policy}).propose(task, p),
                                 {"task": task, "candidates": [c]})
                self._hostile(p, row, index, item, policy, task, roster)
                name = c["form"]["id"]
                native_bytes = len(canonical(c).encode())
                item_bytes = len(canonical(item).encode())
                self.assertLess(item_bytes, native_bytes)
                stats.setdefault(name, []).append((native_bytes, item_bytes))
                print("IE_C59_MATERIAL_BYTES", name, native_bytes, item_bytes)
                decisions.append(item)
                changed = True
            if not changed:
                return out
            lowered = expand_development_decisions(p, {"task": task, "decisions": decisions})
            self.assertEqual(lowered, out)
            return lowered

        modes = (
            "accept", "decline", "no_care", "no_work", "forge",
            "reciprocal_accept", "reciprocal_decline", "reciprocal_no_other", "reciprocal_forge",
            "reciprocal_block", "reciprocal_block_only", "reciprocal_block_forge",
            "reciprocal_reorient", "reciprocal_reorient_omit",
            "reciprocal_reorient_material",
            "reciprocal_reorient_material_further",
            "reciprocal_reorient_material_further_decline",
        )
        with patch.object(CallbackLLMProvider, "propose", bridge):
            for mode in modes:
                with self.subTest(mode=mode), TemporaryDirectory() as directory:
                    c59_native.CompoundProduction().arm(Path(directory) / "life", mode)
        expected = {
            "compound": 13,
            "return-after-making": 8,
            "care-after-obstruction": 4,
            "care-in-altered-world": 1,
        }
        self.assertEqual({k: len(v) for k, v in stats.items()}, expected)
        self.assertTrue(all(item_bytes < native_bytes
                            for rows in stats.values() for native_bytes, item_bytes in rows))


if __name__ == "__main__":
    unittest.main()
