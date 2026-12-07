"""R21: exact semantic-only carriers for actual lived affect and motif owners."""
import unittest,tempfile,os
from pathlib import Path
from unittest.mock import patch
from dataclasses import replace
from collections import Counter
from um_sorok_organism.inference_handoffs import expand_development_decisions,lived_relational_instructions
from um_sorok_organism.types import canonical,copy
from um_sorok_organism.live_psychological_llm import ExplicitJSONLLMProvider
from modern_generation_port_r28 import ConditionalPolicy,policy_check,RecursionRefusal
from test_inference_handoffs_r1 import SONNET,DEEP,opts,reply,body,system

class LivedRelationCourt(unittest.TestCase):
    def test_source_binding(self):
        a="historically_possible_lived_affects";m="historically_possible_affective_motifs"
        common={"actor":"a","clock":8,"location":"home"}
        b={**common,"formation_source":"LIVED_FORM_AFFECT","source_kind":"RECEIVED_SIGN",
           "current_event_ref":"event","current_experience_ref":"ex","current_cue_ref":"sign",
           "not_conscious_reason_or_world_fact":True}
        q={"kind":"ACQUIRE_RELATIONAL_MOTIF","basis_ref":"basis","basis":{**common,
            "event_ref":"event","experience_ref":"ex","received_sign_ref":"sign","source_forms":["felt","means"],
            "mediated_action":"CARE","not_conscious_reason_or_permission":True}}
        r={"kind":"REORGANIZE_RELATIONAL_MOTIF","basis_ref":"rev","basis":{**common,
            "event_ref":"event","experience_ref":"ex","motif_ref":"motif","comparison_ref":"comparison",
            "previous_effect":{"relation":"SUPPORTS","polarity":"APPROACH"},"not_self_known_motive_or_permission":True}}
        p={"actor":{"id":"a"},"experience":{**common,"ref":"ex","perceived_cues":[{"id":"sign","kind":"visitor_speech"}]},
           "evidence_path":{"event":"event"},a:[b],m:[q,r],
           "actual_private_rehearsal_analyst_only":{**common,"id":"comparison","event_ref":"event",
               "experience_ref":"ex","comparison_sources":[{},{}]}}
        items=[{"offer":a,"index":0,"construct":"LIVED_FORM_AFFECT","augment":{"affect_name":"welcome","personal_sense":"ordinary company","course_orientation":"NO_DIRECT_TENDENCY"}},
               {"offer":m,"index":0,"construct":"AFFECTIVE_MOTIF","augment":{"relation":"SUPPORTS","polarity":"APPROACH"}},
               {"offer":m,"index":1,"construct":"AFFECTIVE_MOTIF_REVISION","augment":{"new_relation":"INHIBITS","new_polarity":"WITHHOLD"}}]
        def lower(p,items):return expand_development_decisions(p,{"task":"development","decisions":items})["candidates"]
        out=lower(p,items);self.assertEqual(out[0]["basis"],b)
        self.assertEqual(out[1]["motif"]["source_forms"],["felt","means"])
        self.assertEqual(out[2]["motif_id"],"motif")
        for item,c in zip(items,out):
            pol={"formation":{"base":"NONE","rules":[{"offer":item["offer"],"construct":item["construct"],
                 "match":p[item["offer"]][item["index"]],"augment":item["augment"]}]}}
            policy_check(pol);self.assertEqual(ConditionalPolicy({"a":pol}).propose("development",p)["candidates"],[c])
        for field in ("actor","clock","location"):
            bad=copy(p);bad["experience"][field]="different"
            with self.assertRaises((ValueError,RecursionRefusal)):lower(bad,items)
        bad=copy(p);bad[m][0]["basis"]["event_ref"]="prior"
        with self.assertRaises((ValueError,RecursionRefusal)):lower(bad,[items[1]])
        with self.assertRaises((ValueError,RecursionRefusal)):lower(p,[{**items[2],"index":0}])
        self.assertEqual(lower(p,[]),[])
        self.assertEqual(lived_relational_instructions("developmental_checkpoint",{"mode":"TERMINAL"}),"")
        self.assertEqual(lived_relational_instructions("development",{}),"")
        self.assertIn("independently optional",lived_relational_instructions("development",p,indexed=True))

    def test_actual_H39_relational_afterlives(self):
        try:
            from test_h39_m1_relation_motif_affect import RelationMotifAsAffect
        except ModuleNotFoundError as e:
            if e.name!="test_h39_m1_relation_motif_affect" or os.getenv("R21_REQUIRE_H39"):raise
            self.skipTest("Fixed H40 owner overlay required")
        from um_sorok_organism.semantics import CallbackLLMProvider
        original=CallbackLLMProvider.propose
        with tempfile.TemporaryDirectory() as d:
            for child,profile in ((False,SONNET),(True,DEEP)):
                pending={};counts=Counter()
                profile=replace(profile,development_scaffold=True,development_offer_scoped_contracts=True)
                def transport(w):
                    self.assertIn("LIVED AFFECT AND RELATIONAL AFTERLIVES",system(w))
                    self.assertEqual(body(w)["actor_source_packet"],pending["p"])
                    return reply(profile,pending["response"])
                provider=ExplicitJSONLLMProvider(**opts(profile),transport=transport)
                def bridge(self_provider,task,p):
                    native=original(self_provider,task,p)
                    if task!="development":return native
                    items=[];local=[]
                    for c in native["candidates"]:
                        k=c["kind"];aug=None
                        if k=="ACQUIRE_ACTIVITY_AFFECT" and c.get("basis",{}).get("formation_source")=="LIVED_FORM_AFFECT":
                            field="historically_possible_lived_affects";kind="LIVED_FORM_AFFECT"
                            rows=[q for q in p.get(field,[]) if q==c["basis"]]
                            aug={x:c[x] for x in ("affect_name","personal_sense","course_orientation")}
                        elif k=="ACQUIRE_RELATIONAL_MOTIF" and "affective_motif_basis_ref" in c:
                            field="historically_possible_affective_motifs";kind="AFFECTIVE_MOTIF"
                            rows=[q for q in p.get(field,[]) if q.get("basis_ref")==c["affective_motif_basis_ref"]]
                            aug={x:c["motif"]["effects"][0][x] for x in ("relation","polarity")}
                        elif k=="REORGANIZE_RELATIONAL_MOTIF" and "affective_motif_revision_basis_ref" in c:
                            field="historically_possible_affective_motifs";kind="AFFECTIVE_MOTIF_REVISION"
                            rows=[q for q in p.get(field,[]) if q.get("basis_ref")==c["affective_motif_revision_basis_ref"]]
                            aug={x:c[x] for x in ("new_relation","new_polarity")}
                        if aug is None or len(rows)!=1:
                            # Preserve forged native candidates and owner rollback checks.
                            items.append({"candidate":c});continue
                        item={"offer":field,"index":p[field].index(rows[0]),"construct":kind,"augment":aug}
                        items.append(item);local.append(kind)
                    if not local:return native
                    pending.update(p=p,response={"task":task,"decisions":items})
                    out=provider.propose(task,p);self.assertEqual(out,native)
                    counts.update(local);return out
                with patch.object(CallbackLLMProvider,"propose",bridge):
                    for mode in ("change","twice","value_only","revision_only","abstain","generic","no_comparison"):
                        RelationMotifAsAffect().arm(Path(d)/f"{child}-{mode}.db",child,mode)
                self.assertGreater(counts["LIVED_FORM_AFFECT"],0)
                self.assertEqual(counts["AFFECTIVE_MOTIF"],7)
                self.assertGreaterEqual(counts["AFFECTIVE_MOTIF_REVISION"],4)
                print("R21_RELATIONAL_AFTERLIVES "+canonical({"child":child,"courses":7,"indexed":dict(counts)}),flush=True)
