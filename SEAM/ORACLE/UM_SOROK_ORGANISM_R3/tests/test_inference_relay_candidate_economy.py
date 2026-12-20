"""Preserve the exact former local source ABI while eliminating duplicate candidates."""
import unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism import live_psychological_llm as live
from um_sorok_organism.types import canonical,copy,digest
from um_sorok_organism.live_psychological_llm import (_compile_exact_aliases,_compile_structured_fields,
    _packet_field,expand_actor_wire_request,expand_actor_source_envelope)

# Exact immediate predecessor, import path alone relocated to this test.
def predecessor(packet,*,diagnostic_max_source_bytes,task="actor_attempt"):
    """Local source-ABI candidate using the existing exact wire grammar.

    This is NOT a new dispatch route. The current raw source ceiling is
    still evaluated against the original expanded native packet. No
    provider accepts this envelope as an alternative authorized source.
    """
    from um_sorok_organism.types import digest
    from um_sorok_organism.inference_handoffs import compile_issued_option_projection,compile_development_current_rosters
    if task not in ("actor_attempt","development"):raise ValueError("ACTOR_SOURCE_ENVELOPE_TASK")
    if (type(diagnostic_max_source_bytes) is not int or not 1<=diagnostic_max_source_bytes<=512*1024
            or type(packet) is not dict or type(packet.get("actor")) is not dict
            or type(packet["actor"].get("id")) is not str or not packet["actor"]["id"]):
        raise ValueError("ACTOR_SOURCE_ENVELOPE_INPUT")
    if len(canonical(packet).encode("utf-8"))>diagnostic_max_source_bytes:
        raise ValueError("ACTOR_SOURCE_ENVELOPE_SOURCE_LIMIT")
    aid=packet["actor"]["id"];sha=digest(packet)
    def envelope(body):
        return {"abi":"ACTOR_SOURCE_EXACT_CANDIDATE_V1","actor":aid,
                "expanded_source_sha256":sha,"source":body}
    candidates=[{"task":task,"actor_source_packet":copy(packet)}]
    projected,aliases=_compile_exact_aliases(task,packet)
    _,fields=_compile_structured_fields(task,packet)
    for projection,alias_map in ((copy(packet),{}),(projected,aliases)):
        body={"task":task,"actor_source_packet":copy(projection)}
        if alias_map:body["same_call_exact_aliases"]=alias_map
        candidates.append(body)
        if fields:
            body=copy(body)
            for field in fields:
                path=tuple(field.split("."))
                del _packet_field(body["actor_source_packet"],path[:-1])[path[-1]]
            body["reconstructed_fields"]=copy(fields)
            candidates.append(body)
        if task=="actor_attempt":
            projection,descriptor,count=compile_issued_option_projection(body["actor_source_packet"])
            if count:
                candidates.append({**copy(body),"actor_source_packet":projection,
                                   "same_call_issued_options":descriptor})
    if task=="development":
        for body in tuple(candidates):
            projection,bindings,count=compile_development_current_rosters(body["actor_source_packet"])
            if count:
                candidates.append({**copy(body),"actor_source_packet":projection,
                                   "development_current_rosters":bindings})
    for candidate in candidates:
        if canonical(live.expand_actor_wire_request(candidate))!=canonical({"task":task,"actor_source_packet":packet}):
            raise ValueError("ACTOR_SOURCE_ENVELOPE_NOT_REVERSIBLE")
    result=min((envelope(c) for c in candidates),key=lambda c:len(canonical(c).encode("utf-8")))
    if canonical(expand_actor_source_envelope(result,diagnostic_max_source_bytes=diagnostic_max_source_bytes,task=task))!=canonical(packet):
        raise ValueError("ACTOR_SOURCE_ENVELOPE_NOT_REVERSIBLE")
    return result



def specimens():
    yield "actor_attempt",{"actor":{"id":"a"},"options":[{"action":"WAIT"}]}
    wide=[{"action":op,"basis":[op*350],"practical_alternatives":[{"option_id":op+str(i),
           "source":"معنى"*400} for i in range(3)]} for op in ("WAIT","REST","SIGNAL")]
    for equal in (True,False):
        issued=deepcopy(wide if equal else wide[:2])
        if not equal:issued[1]["literal_delta"]="غير"
        yield "actor_attempt",{"actor":{"id":"a"},"options":issued,"situated":{"candidate_actions":deepcopy(wide)},
            "practical_options":[q for row in issued for q in row["practical_alternatives"]],"possible_end_trials":[]}
    form={"id":"f","content":"meaning-"*5000}
    rows=[{"kind":"MEDIATOR","object":"material-"*1600,"actor_access":"local","ref":str(i)}
          for i in range(4)]
    before=[{"kind":"MEDIATOR","object":"earlier-"*1400,"actor_access":"local","ref":str(i)}
            for i in range(3)]
    for equal in (True,False):
        after=deepcopy(rows) if equal else [{"kind":"MEDIATOR","object":"different","ref":"other"}]
        yield "development",{"actor":{"id":"a"},"actor_forms":{"f":form},
            "selected_constitution":{"currents":deepcopy(rows),"recruited":[deepcopy(form)]},
            "historical_psychodynamic_context":{"before_objective_transition":{"currents":deepcopy(before)},
                "after_world_before_formation":{"currents":after}},
            "experience":{"actor":"a","ref":"experienced","status":"PERFORMED"}}

class RelayCandidateEconomy(unittest.TestCase):
    def test_exact_predecessor_abi_and_actual_candidate_inverse_counts(self):
        total_old=total_new=0
        original=live.expand_actor_wire_request
        for task,p in specimens():
            before=deepcopy(p);kw={"task":task,"diagnostic_max_source_bytes":512*1024}
            with patch.object(live,"expand_actor_wire_request",wraps=original) as measured:
                old=predecessor(p,**kw);n0=measured.call_count
            with patch.object(live,"expand_actor_wire_request",wraps=original) as measured:
                new=live.compile_actor_source_envelope(p,**kw);n1=measured.call_count
            self.assertEqual(canonical(new),canonical(old));self.assertEqual(p,before)
            self.assertEqual(live.expand_actor_source_envelope(new,**kw),p)
            self.assertLessEqual(n1,n0);total_old+=n0;total_new+=n1
            lock={"actor":"a","expanded_source_sha256":digest(p),"native_request_sha256":"a"*64,
                  "checkpoint_sha256":"b"*64,"owner_head":"c"*40,"task":task}
            # Compare actual complete relay, including canonical reissue digest,
            # whenever the existing complete carrier boundary permits it.
            with patch.object(live,"compile_actor_source_envelope",side_effect=predecessor):
                try:prior=live.prepare_actor_source_relay(p,**lock)
                except ValueError as exc:
                    self.assertIn("CARRIER_LIMIT",str(exc));prior=None
            if prior is not None:
                now=live.prepare_actor_source_relay(p,**lock)
                self.assertEqual(now,prior)
                self.assertEqual(live.verify_actor_source_relay(prior["relay"],relay_sha256=prior["relay_sha256"],**lock),p)
            else:
                with self.assertRaisesRegex(ValueError,"CARRIER_LIMIT"):live.prepare_actor_source_relay(p,**lock)
            print("IE_RELAY_CANDIDATES",task,len(canonical(p).encode()),n0,n1,flush=True)
        self.assertLess(total_new,total_old)
        print("IE_RELAY_CANDIDATE_TOTAL",total_old,total_new,flush=True)
