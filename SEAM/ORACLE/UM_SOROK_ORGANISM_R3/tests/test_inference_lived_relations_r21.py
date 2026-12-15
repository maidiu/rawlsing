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
               "experience_ref":"ex","comparison_sources":[{"option":{"memory_ref":"one"}},{"option":{"memory_ref":"two"}}]}}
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
        with self.assertRaises((ValueError,RecursionRefusal)):
            lower({**p,"actual_private_rehearsal_analyst_only":None},[items[2]])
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
                    if task=="actor_attempt" and "private_rehearsal_companion_id" in native:
                        from modern_generation_port_r28 import private_comparison_selection
                        pool=p["private_comparison_options"]
                        def selector(ident):
                            q,=[q for q in pool if q["rehearsal_id"]==ident]
                            out={"object_kind":"ORDINARY_MEMORY","memory_ref":q["memory_ref"],"memory_event_ref":q["memory_event_ref"]}
                            for kind,field,key in (("RELATION","relation_object","source_form_ref"),
                                                   ("LIVED_AFFECT","lived_affect_object","form_ref"),
                                                   ("AFFECTIVE_MOTIF","affective_motif_object","motif_ref")):
                                if q.get(field):out.update(object_kind=kind,object_match={key:q[field][key]})
                            if q.get("affect_ref") is not None:out.update(object_kind="ACTIVITY_AFFECT",object_match=q["affect_ref"])
                            return out
                        r={"primary":selector(native["private_rehearsal_id"]),
                           "companion":selector(native["private_rehearsal_companion_id"]),
                           "meaning":native["private_rehearsal_content"]}
                        pol={"private_comparison":r};policy_check(pol)
                        selected=ConditionalPolicy({p["actor"]["id"]:pol}).propose(task,p)
                        self.assertEqual(selected,native)
                        counts["PAIRED_PRIVATE_SELECTION"]+=1
                        return selected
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
                self.assertGreater(counts["PAIRED_PRIVATE_SELECTION"],14)
                print("R21_RELATIONAL_AFTERLIVES "+canonical({"child":child,"courses":7,"indexed":dict(counts)}),flush=True)

    def test_private_comparison_exact_source_and_fallback(self):
        from modern_generation_port_r28 import private_comparison_selection
        from um_sorok_organism.inference_handoffs import private_comparison_instructions
        a={"rehearsal_id":"first","memory_ref":"m1","memory_event_ref":"e1","affective_motif_object":{"motif_ref":"motif"}}
        b={"rehearsal_id":"second","memory_ref":"m2","memory_event_ref":"e2"}
        p={"actor":{"id":"a"},"options":[{"action":"WAIT"}],"private_comparison_options":[a,b],"requesting_actor":None}
        r={"primary":{"object_kind":"AFFECTIVE_MOTIF","object_match":{"motif_ref":"motif"}},
           "companion":{"object_kind":"ORDINARY_MEMORY","memory_ref":"m2"},"meaning":"a new comparison"}
        pol={"private_comparison":r,"actions":[{"action":"WAIT"}]}
        policy_check(pol)
        c=ConditionalPolicy({"a":pol}).propose("actor_attempt",p)
        self.assertEqual(c["private_rehearsal_companion_id"],"second")
        self.assertEqual(c["private_rehearsal_id"],"first")
        for bad in ([a],[a,b,{**a,"rehearsal_id":"another"}],[a,{**b,"memory_event_ref":"e1"}]):
            self.assertIsNone(private_comparison_selection(r,{**p,"private_comparison_options":bad}))
        self.assertIsNone(private_comparison_selection(r,{**p,"requesting_actor":"other"}))
        self.assertIsNone(private_comparison_selection(r,{**p,"options":[]}))
        for bad in ({**r,"primary":{"object_kind":"ORDINARY_MEMORY","object_match":{"forged":"x"}}},
                    {**r,"meaning":"x"*513},{**r,"primary":{"object_kind":"AFFECTIVE_MOTIF","object_match":{"motif_ref":False}}}):
            with self.assertRaises(RecursionRefusal):policy_check({"private_comparison":bad})
        self.assertIn("policy.private_comparison",private_comparison_instructions("live_conditional_turn",{}))
        self.assertIn("private_rehearsal_companion_id",private_comparison_instructions("actor_attempt",p))
        self.assertEqual(private_comparison_instructions("actor_attempt",{}),"")
        self.assertEqual(private_comparison_instructions("developmental_checkpoint",{"mode":"TERMINAL"}),"")

    def test_actual_one_call_comparison_and_formation(self):
        """Existing R38 custody/owner transaction, fresh private offers.

        The H39 fixture's controlled plan selects which comparison occasion to
        exercise. The one response is constructed from CURRENT actor options
        and a declared hypothesis, never by inspecting the future development
        packet. Keep the H39 deliberately forged attempts on their original
        native route to exercise the inherited exact refusal and rollback.
        """
        try:
            from test_h39_m1_relation_motif_affect import RelationMotifAsAffect
        except ModuleNotFoundError as e:
            if e.name!="test_h39_m1_relation_motif_affect" or os.getenv("R21_REQUIRE_H39"):raise
            self.skipTest("Fixed H40 owner overlay required")
        from um_sorok_organism.runtime import ConstitutiveRuntime
        from um_sorok_organism.semantics import CallbackLLMProvider
        from um_sorok_organism.live_psychological_llm import ExplicitLiveTurnProvider
        from live_turn_port_r38 import LiveTurnSession
        from modern_generation_port_r28 import policy_check
        native_step=ConstitutiveRuntime.step
        observations=[]
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            for child,profile in ((False,SONNET),(True,DEEP)):
                for mode in ("change","twice","value_only","revision_only","abstain","generic","no_comparison"):
                    calls=[]
                    profile=replace(profile,development_scaffold=True,development_offer_scoped_contracts=True)
                    def wrapped(rt,aid,*args,**kw):
                        local=rt.semantic.provider
                        if not isinstance(local,CallbackLLMProvider):
                            return native_step(rt,aid,*args,**kw)
                        fn=local.fn
                        # Test instrumentation only: fixture phase is not
                        # inserted into any inference packet or owner state.
                        env=dict(zip(fn.__code__.co_freevars,(c.cell_contents for c in (fn.__closure__ or ()))))
                        ctl=env.get("ctl",{})
                        phase=ctl.get("phase")
                        if (aid!=env.get("aid") or phase not in ("compare-affect","compare-relation","compare-motif","compare-again")
                                or ctl.get("forge") or ctl.get("forge_affect")
                                or phase in ("compare-motif","compare-again") and mode=="no_comparison"):
                            return native_step(rt,aid,*args,**kw)
                        reservations=[]
                        def transport(w):
                            self.assertIn("ACTUAL PRIVATE COMPARISON",system(w))
                            self.assertIn("LIVED AFFECT AND RELATIONAL AFTERLIVES",system(w))
                            from um_sorok_organism.live_psychological_llm import expand_live_wire_request,_LIVE_TURN_INSTRUCTIONS
                            from um_sorok_organism.inference_handoffs import compile_wire
                            wire=body(w);req=expand_live_wire_request(wire);p=req["principal_packet"];self.assertEqual(req["principal"],aid)
                            reference,_=compile_wire(profile,"live_conditional_turn",req,_LIVE_TURN_INSTRUCTIONS,req,8192,"max_tokens")
                            saved=len(canonical(reference).encode())-len(canonical(w).encode())
                            self.assertGreaterEqual(saved,0)
                            shared="private_comparison_options" in wire.get("principal_reconstructed_fields",{})
                            if shared:self.assertIn("ordered_comparison_rows",system(w))
                            # Fixture-controlled selection reads only the
                            # present actor's native selection packet.
                            current=local.propose("actor_attempt",p)
                            self.assertIn("private_rehearsal_companion_id",current)
                            def source(ident):
                                q,=[q for q in p["private_comparison_options"] if q["rehearsal_id"]==ident]
                                s={"object_kind":"ORDINARY_MEMORY","memory_ref":q["memory_ref"],"memory_event_ref":q["memory_event_ref"]}
                                for kind,f,k in (("RELATION","relation_object","source_form_ref"),
                                                  ("LIVED_AFFECT","lived_affect_object","form_ref"),
                                                  ("AFFECTIVE_MOTIF","affective_motif_object","motif_ref")):
                                    if q.get(f):s.update(object_kind=kind,object_match={k:q[f][k]})
                                if q.get("affect_ref") is not None:s.update(object_kind="ACTIVITY_AFFECT",object_match=q["affect_ref"])
                                return q,s
                            primary,s=source(current["private_rehearsal_id"])
                            _,comp=source(current["private_rehearsal_companion_id"])
                            rules=[]
                            def affect(match,name,meaning,orientation):
                                rules.append({"offer":"historically_possible_lived_affects","construct":"LIVED_FORM_AFFECT",
                                    "match":{"source_kind":"PRIVATE_COMPARISON",**match},
                                    "augment":{"affect_name":name,"personal_sense":meaning,"course_orientation":orientation}})
                            if s["object_kind"]=="LIVED_AFFECT":
                                affect({"object_affect_ref":primary["lived_affect_object"]["form_ref"]},
                                    "concern about welcome","Ambivalence about earlier welcome","NO_DIRECT_TENDENCY")
                            elif s["object_kind"]=="RELATION":
                                affect({"relation_object":{"source_form_ref":primary["relation_object"]["source_form_ref"]}},
                                    "uneasy welcome","Unease about how company changes activity","NO_DIRECT_TENDENCY")
                            elif s["object_kind"]=="AFFECTIVE_MOTIF":
                                mid=primary["affective_motif_object"]["motif_ref"]
                                if mode in ("change","twice","revision_only"):
                                    rules.append({"offer":"historically_possible_affective_motifs","construct":"AFFECTIVE_MOTIF_REVISION",
                                        "match":{"kind":"REORGANIZE_RELATIONAL_MOTIF","basis":{"motif_ref":mid}},
                                        "augment":{"new_relation":"INHIBITS" if phase=="compare-motif" else "SUPPORTS",
                                                   "new_polarity":"WITHHOLD" if phase=="compare-motif" else "APPROACH"}})
                                if mode in ("change","twice","value_only"):
                                    affect({"affective_motif_object":{"motif_ref":mid}},
                                        "Concern about this relational pattern","I feel differently about my earlier relation to company","WITHHOLD")
                            pol={"private_comparison":{"primary":s,"companion":comp,"meaning":current["private_rehearsal_content"]},
                                 "formation":{"base":"NONE","rules":rules},"expression":{"surface":"An ordinary moment."}}
                            policy_check(pol);reservations.append((len(rules),len(canonical(w).encode()),saved,shared))
                            return reply(profile,{"policies":{aid:pol}})
                        provider=ExplicitLiveTurnProvider(**opts(profile),sourcefree_live_attested=True,transport=transport,
                            compact_structured_packet=True)
                        session=LiveTurnSession(rt,provider,folder/f"{child}-{mode}-{len(calls)}-live.sqlite",sourcefree_attested=True)
                        try:
                            out=session._run(lambda:native_step(rt,aid,*args,**kw))
                            self.assertEqual(len(reservations),1)
                            row,=session.custody.receipts()
                            self.assertEqual(row["outcome"],"ACTUAL_TURN_COMMITTED")
                            self.assertTrue(row["provider_called"])
                            self.assertEqual(row["transport_receipt"]["attempts"],1)
                            self.assertEqual(row["conditional_routes"]["private_comparison_selected"],1)
                            # Native owner develops separately for each affected
                            # person. The principal's one development task is
                            # not the total across all actual receiving Others.
                            from collections import Counter
                            self.assertEqual(row["principal_local_semantic_tasks"]["development"],1)
                            other=row["other_local_semantic_tasks"]
                            self.assertNotIn(aid,other)
                            self.assertTrue(set(other)<=set(rt.ledger.actors())-{aid})
                            tasks=Counter(row["principal_local_semantic_tasks"])
                            tasks.update(row["unattributed_local_semantic_tasks"])
                            for counts in other.values():tasks.update(counts)
                            self.assertEqual(dict(tasks),row["local_semantic_tasks"])
                            self.assertEqual(sum(v for k,v in row["conditional_routes"].items() if k.startswith("typed_")),reservations[0][0])
                            calls.append({"phase":phase,"nominations":reservations[0][0],"wire_bytes":reservations[0][1],
                                "saved_bytes":reservations[0][2],"comparison_shared":reservations[0][3]})
                            return out
                        finally:session.close()
                    with patch.object(ConstitutiveRuntime,"step",wrapped):
                        RelationMotifAsAffect().arm(folder/f"live-{child}-{mode}.db",child,mode)
                    self.assertEqual(len(calls),2 if mode=="no_comparison" else 4 if mode=="twice" else 3)
                    observations.append({"child":child,"mode":mode,"combined_calls":len(calls),
                                         "local_nominations":sum(x["nominations"] for x in calls),
                                         "wire_bytes":sum(x["wire_bytes"] for x in calls),
                                         "saved_bytes":sum(x["saved_bytes"] for x in calls),
                                         "comparison_shared_calls":sum(x["comparison_shared"] for x in calls)})
        print("R23_ACTUAL_COMBINED_PRIVATE "+canonical(observations),flush=True)

    def test_reconstitutive_relation_revision_exact_binding(self):
        f="historically_possible_reconstitutive_relation_revisions"
        b={"actor":"a","relation_ref":"relation","previous_relation":"RECRUITS","contexts":["home"],
           "current_receipt":{"event":"event","experience_ref":"ex","private_comparison_ref":"compare"},
           "situated_relation_witness":{"kind":"PRIVATE_RELATION_OBJECT","comparison_ref":"compare",
                 "relation_ref":"relation","relation":"RECRUITS"},
           "not_conscious_reason_or_objective_world_fact":True}
        q={"basis_ref":"offer","basis":b,"allowed_relations":["ACTIVATES","INHIBITS"]}
        p={"actor":{"id":"a"},"experience":{"actor":"a","ref":"ex","location":"home"},
           "evidence_path":{"event":"event"},"actual_private_rehearsal_analyst_only":{
               "id":"compare","actor":"a","event_ref":"event","experience_ref":"ex"},f:[q]}
        item={"offer":f,"index":0,"construct":"RECONSTITUTIVE_RELATION_REVISION","augment":{"new_relation":"ACTIVATES"}}
        def lower(p,i=item):return expand_development_decisions(p,{"task":"development","decisions":[i]})["candidates"]
        self.assertEqual(lower(p),[{"kind":"REVALUE_RELATION","relation_id":"relation",
                                  "reconstitution_basis_ref":"offer","new_relation":"ACTIVATES"}])
        for bad in ({**p,"actual_private_rehearsal_analyst_only":None},{**p,"evidence_path":{"event":"previous"}},
                    {**p,f:[q,q]},{**p,"experience":{**p["experience"],"location":"elsewhere"}}):
            with self.assertRaises((ValueError,RecursionRefusal)):lower(bad)
        for bad in ({"new_relation":"RECRUITS"},{"new_relation":"SUPPORTS"},{"new_relation":"ACTIVATES","contexts":["elsewhere"]}):
            with self.assertRaises((ValueError,RecursionRefusal)):lower(p,{**item,"augment":bad})

    def test_actual_native_relation_revision_and_separate_affect(self):
        try:
            from test_h39_m1_relation_motif_affect import RelationMotifAsAffect
        except ModuleNotFoundError as e:
            if e.name!="test_h39_m1_relation_motif_affect" or os.getenv("R21_REQUIRE_H39"):raise
            self.skipTest("Fixed H40 owner overlay required")
        from um_sorok_organism.semantics import CallbackLLMProvider
        from um_sorok_organism.runtime import ConstitutiveRuntime
        from um_sorok_organism.historical_formation import project_reconstitutive_relation_revisions
        original=CallbackLLMProvider.propose;step=ConstitutiveRuntime.step
        field="historically_possible_reconstitutive_relation_revisions"
        for child,profile in ((False,SONNET),(True,DEEP)):
            active=replace(profile,development_scaffold=True);pending={};nominations=[];actual=[];recruited=[];comparisons=[]
            def transport(w):
                self.assertIn("RECONSTITUTIVE_RELATION_REVISION",system(w))
                self.assertEqual(body(w)["actor_source_packet"],pending["p"])
                return reply(active,pending["response"])
            provider=ExplicitJSONLLMProvider(**opts(active),transport=transport)
            def bridge(self_provider,task,p):
                native=original(self_provider,task,p)
                if task=="actor_attempt":
                    if native.get("private_rehearsal_id") is not None:
                        rows=p.get("private_comparison_options",[])
                        prim=next((q for q in rows if q["rehearsal_id"]==native["private_rehearsal_id"]),None)
                        comp=next((q for q in rows if q["rehearsal_id"]==native.get("private_rehearsal_companion_id")),None)
                        if prim and comp and prim.get("relation_object",{}).get("source_form_ref")=="meaning":
                            obj=prim["relation_object"]
                            pol={"private_comparison":{"primary":{"object_kind":"RELATION",
                                "object_match":{k:obj[k] for k in ("relation_ref","source_form_ref","target_form_ref")}},
                                "companion":{"object_kind":"ORDINARY_MEMORY","memory_ref":comp["memory_ref"]},
                                "meaning":native["private_rehearsal_content"]}}
                            policy_check(pol)
                            qualified=ConditionalPolicy({p["actor"]["id"]:pol}).propose(task,p)
                            self.assertEqual(qualified,native);comparisons.append(obj["relation_ref"])
                            return qualified
                    if actual and native.get("practical_option_id") is not None:
                        rows=[q for q in p.get("practical_options",[]) if q.get("option_id")==native["practical_option_id"]]
                        cs=[c for c in p["situated"]["currents"] if c.get("relation_ref")==actual[-1]
                            and c.get("kind") in ("OPERATIVE_RELATION","INDIRECT_INHIBITED_RELATION")]
                        if len(rows)==1 and cs:
                            self.assertEqual(len(cs),1);self.assertEqual(cs[0]["relation"],"ACTIVATES")
                            q=rows[0];guard={k:cs[0][k] for k in ("kind","relation_ref","relation","source_form_ref","target_form_ref")}
                            def policy(g):
                                return {"actions":[{"action":q["operation"],"option_match":{
                                    k:q[k] for k in ("project_id","world_request","grounds_status") if k in q},
                                    "current_match":g},{"action":"WAIT"}]}
                            pol=policy(guard);policy_check(pol)
                            self.assertEqual(ConditionalPolicy({p["actor"]["id"]:pol}).propose(task,p),native)
                            old=policy({**guard,"relation":"RECRUITS"})
                            self.assertEqual(ConditionalPolicy({p["actor"]["id"]:old}).propose(task,p),{"task":task,"action":"WAIT"})
                            recruited.append(guard["relation_ref"])
                    return native
                if task!="development":return native
                # Only the actual relation-object comparison, not its
                # ordinary affect or motif counterpart.
                rows=[q for q in p.get(field,[]) if q["basis"]["situated_relation_witness"].get("kind")=="PRIVATE_RELATION_OBJECT"
                      and q["basis"]["source_form_ref"]=="meaning"]
                if not rows:return native
                q,=rows
                self.assertIn("ACTIVATES",q["allowed_relations"])
                item={"offer":field,"index":p[field].index(q),"construct":"RECONSTITUTIVE_RELATION_REVISION","augment":{"new_relation":"ACTIVATES"}}
                pending.update(p=p,response={"task":"development","decisions":[*({"candidate":c} for c in native["candidates"]),item]})
                out=provider.propose(task,p)
                self.assertEqual(out["candidates"][:-1],native["candidates"])
                b=q["basis"]
                rule={"offer":field,"construct":"RECONSTITUTIVE_RELATION_REVISION",
                      "match":{"basis":{k:b[k] for k in ("relation_ref","source_form_ref","target_form_ref","previous_relation")}},
                      "augment":{"new_relation":"ACTIVATES"}}
                pol={"formation":{"base":"NONE","rules":[rule]}};policy_check(pol)
                compiled=ConditionalPolicy({p["actor"]["id"]:pol}).propose(task,p)
                self.assertEqual(compiled["candidates"],out["candidates"][-1:])
                bad=copy(p);bad[field]=[q,q]
                self.assertEqual(ConditionalPolicy({p["actor"]["id"]:pol}).propose(task,bad)["candidates"],[])
                nominations.append((p["actor"]["id"],b["relation_ref"]))
                return {"task":task,"candidates":native["candidates"]+compiled["candidates"]}
            def observe(rt,aid,*a,**kw):
                before=len(nominations);out=step(rt,aid,*a,**kw)
                if len(nominations)>before:
                    who,ident=nominations[-1]
                    # project_reconstitutive_relation_revisions takes the
                    # raw actor ledger (id, evidence paths, memories), not an
                    # already materialized Constitution with actor key.
                    owner=rt.ledger.actor(who)[1]
                    links=[l for l in owner["links"] if l.get("id")==ident]
                    self.assertEqual(len(links),1)
                    self.assertEqual(project_reconstitutive_relation_revisions(owner,links[0])["relation"],"ACTIVATES")
                    self.assertEqual(links[0]["relational_history"][-1]["relation"],"RECRUITS")
                    materialized=[l for l in rt.snapshot(who)["links"] if l.get("id")==ident]
                    self.assertEqual(len(materialized),1)
                    self.assertEqual(materialized[0]["relation"],"ACTIVATES")
                    actual.append(ident)
                return out
            with tempfile.TemporaryDirectory() as d,patch.object(CallbackLLMProvider,"propose",bridge),patch.object(ConstitutiveRuntime,"step",observe):
                RelationMotifAsAffect().arm(Path(d)/"revision",child,"abstain")
            self.assertEqual(len(actual),1);self.assertEqual(comparisons,actual);self.assertEqual(recruited,actual)
            print("R24_RELATION_REVISION "+canonical({"child":child,"native_revisions":len(actual)}),flush=True)

    def test_private_reconstitution_semantic_only_source_binding(self):
        from um_sorok_organism.types import stable_id
        from modern_generation_port_r28 import private_reconstitution_candidate
        def opt(k):return {"actor":"a","location":"home","as_of_clock":7,"memory_ref":"memory"+k,
                            "memory_event_ref":"event"+k,"memory_experience_ref":"ex"+k,"rehearsal_id":"reh"+k}
        rec={"id":"actual","actor":"a","event_ref":"current","experience_ref":"ex","clock":8,"location":"home",
             "private_activity_not_new_world_event":True,"no_new_perception_skill_or_permission":True,
             "comparison_sources":[{"option":opt(k),"memory_digest":"m","path_digest":"p","episode_digest":"e"} for k in ("1","2")]}
        p={"actor":{"id":"a"},"experience":{"actor":"a","ref":"ex","clock":8,"location":"home","own_action":"WAIT",
                "status":"PERFORMED","participated":True,"own_practical_selection":{"status":"ACTOR_POLICY_PRACTICAL_ATTEMPT","selected_project_refs":[]}},
           "evidence_path":{"event":"current"},"actual_private_rehearsal_analyst_only":rec,
           "actor_forms":{"old":{"id":"old","actor":"a"}}}
        v={"form":{"id":"new","kind":"MEDIATOR","content":"meaning changes","cues":["speech"],"access":"tacit"},
           "source_relations":[{"source_form_ref":"old","relation":"INHIBITS"}]}
        i={"private_construct":"RECONSTITUTE_RELATION","augment":v}
        def lower(x,i=i):return expand_development_decisions(x,{"task":"development","decisions":[i]})["candidates"]
        c,=lower(p)
        self.assertEqual(c["formation_basis"]["prior_episode_refs"],[
            stable_id("personally_lived_genesis_episode",{"actor":"a","event":"event"+k,"experience":"ex"+k}) for k in ("1","2")])
        self.assertEqual(c["form"]["enables"],[])
        self.assertEqual(c["form"]["scope"],{"locations":["home"]})
        self.assertEqual(c["source_links"],[{"source_form_ref":"old","relation":"INHIBITS","direction":"FROM_NEW_FORM"}])
        for packet in ({**p,"actor_forms":{"old":{"id":"old","actor":"other"}}},
                       {**p,"actual_private_rehearsal_analyst_only":{**rec,"event_ref":"previous"}},
                       {**p,"actual_private_rehearsal_analyst_only":{**rec,"comparison_sources":[rec["comparison_sources"][0]]*2}}):
            with self.assertRaises((ValueError,RecursionRefusal)):lower(packet)
        with self.assertRaises((ValueError,RecursionRefusal)):
            lower(p,{**i,"augment":{**v,"form":{**v["form"],"enables":["SPEAK"]}}})
        rule={**i,"match":{"primary":{"object_kind":"ORDINARY_MEMORY","memory_ref":"memory1"},
                           "companion":{"object_kind":"ORDINARY_MEMORY","memory_ref":"memory2"}}}
        policy={"formation":{"base":"NONE","rules":[rule]}}
        policy_check(policy);self.assertEqual(ConditionalPolicy({"a":policy}).propose("development",p)["candidates"],[c])
        self.assertIsNone(private_reconstitution_candidate(p,v,{"primary":{"object_kind":"LIVED_AFFECT"}}))

    def test_actual_private_reconstitution_both_historical_entrances(self):
        try:
            from test_h36_m1_private_psychic_reconstitution import PrivatePsychicReconstitution
            from test_h37_m1_adult_private_reconstitution import AdultPrivateReconstitution
        except ModuleNotFoundError as e:
            if e.name not in ("test_h36_m1_private_psychic_reconstitution","test_h37_m1_adult_private_reconstitution") or os.getenv("R21_REQUIRE_H39"):raise
            self.skipTest("Fixed H40 owner overlay required")
        from um_sorok_organism.semantics import CallbackLLMProvider
        original=CallbackLLMProvider.propose
        with tempfile.TemporaryDirectory() as d:
            for label,profile,owner,modes in (
                ("lived",SONNET,PrivatePsychicReconstitution(),("approach","withhold","abstain","no_private","forge","forged_wait")),
                ("adult",DEEP,AdultPrivateReconstitution(),("approach","withhold","abstain","unselected","unrelated"))):
                active=replace(profile,development_scaffold=True);pending={};counts=[]
                def transport(w):
                    self.assertIn("PRIVATE PSYCHIC RECONSTITUTION",system(w))
                    self.assertEqual(body(w)["actor_source_packet"],pending["packet"])
                    return reply(active,pending["response"])
                provider=ExplicitJSONLLMProvider(**opts(active),transport=transport)
                def bridge(self_provider,task,p):
                    native=original(self_provider,task,p)
                    if task!="development":return native
                    rec=p.get("actual_private_rehearsal_analyst_only") or {}
                    items=[];local=0
                    for c in native["candidates"]:
                        b=c.get("formation_basis",{})
                        if (c.get("kind")!="ADD_FORM" or not b.get("private_comparison_ref")
                                or b["private_comparison_ref"]!=rec.get("id")):
                            items.append({"candidate":c});continue
                        f={k:v for k,v in c["form"].items() if k not in ("scope","enables")}
                        v={"form":f,"source_relations":[{k:q[k] for k in ("source_form_ref","relation")} for q in c["source_links"]]}
                        item={"private_construct":"RECONSTITUTE_RELATION","augment":v}
                        # Unrelated comparison intentionally chooses a prior
                        # occurrence outside the actual pair. Preserve this
                        # explicit native hostile candidate and its refusal.
                        from modern_generation_port_r28 import private_reconstitution_candidate
                        compiled=private_reconstitution_candidate(p,v,{})
                        if compiled is None or compiled!=c:
                            items.append({"candidate":c});continue
                        items.append(item);local+=1
                    if not local:return native
                    pending.update(packet=p,response={"task":"development","decisions":items})
                    out=provider.propose(task,p);self.assertEqual(out,native);counts.append(local);return out
                with patch.object(CallbackLLMProvider,"propose",bridge):
                    for mode in modes:owner.course(Path(d)/f"{label}-{mode}.db",mode)
                self.assertGreaterEqual(sum(counts),2)
                print("R25_PRIVATE_RECONSTITUTION "+canonical({"entrance":label,"courses":len(modes),"bound_candidates":sum(counts)}),flush=True)

    def test_exact_comparison_roster_structured_inverse(self):
        from um_sorok_organism.live_psychological_llm import (_compile_structured_fields,_expand_structured_fields,
            _comparison_roster_descriptor)
        base={"actor":"a","rehearsal_id":"one","memory_ref":"memory","memory_event_ref":"event",
              "affect_ref":None,"remembered_content_hypothesis":"historically particular meaning "*20,
              "historical_received_cue_refs":["sign-"+str(i) for i in range(12)]}
        variant={**copy(base),"rehearsal_id":"two","relation_object":{"source_form_ref":"form"}}
        different={**copy(base),"rehearsal_id":"three","memory_ref":"different","lived_affect_object":{"form_ref":"felt"}}
        other={**copy(base),"rehearsal_id":"four","affective_motif_object":{"motif_ref":"motif"}}
        packet={"actor":{"id":"a"},"private_comparison_options":[base,variant,different,other]}
        projected,descs=_compile_structured_fields("actor_attempt",packet)
        d=descs["private_comparison_options"];rows=d["ordered_comparison_rows"]
        self.assertEqual(rows[1]["base_index"],0);self.assertIn("literal",rows[2]);self.assertEqual(rows[3]["base_index"],0)
        self.assertEqual(_expand_structured_fields("actor_attempt",projected,descs),packet)
        self.assertLess(len(canonical({"packet":projected,"descs":descs})),len(canonical({"packet":packet})))
        for update in ({"base_index":True},{"base_index":1},{"base_index":3},{"object_field":"memory_ref"},{"rehearsal_id":"one"}):
            bad=copy(descs);bad["private_comparison_options"]["ordered_comparison_rows"][1].update(update)
            with self.assertRaises(ValueError):_expand_structured_fields("actor_attempt",projected,bad)
        foreign=copy(packet);foreign["private_comparison_options"][0]["actor"]="other"
        self.assertIsNone(_comparison_roster_descriptor(foreign))
        ambiguous=copy(packet);ambiguous["private_comparison_options"].insert(1,{**base,"rehearsal_id":"duplicate-base"})
        self.assertIsNone(_comparison_roster_descriptor(ambiguous))
