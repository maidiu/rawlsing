"""B133 retained Study receives a bounded model transport, not a model warrant."""
import json
from B08_ECONOMY_FIXTURE import acquire
from mastra.test_cycle import study
from B133_SEMANTIC_MODEL_PROPOSER import ModelProposer,ProposalHeld
from B126_SEMANTIC_CONTINUATION import step
from test_B126_SEMANTIC_CONTINUATION import packet
import pytest


def test_actual_retained_study_model_receipt_and_denial(tmp_path):
    e=acquire(tmp_path,"ALIGNED",edition_suffix="-B133")
    s=study(e);s.learn("XWYZ")
    bank=[];calls=[]
    def transport(q):
        calls.append(q)
        x=json.loads(q["prompt"].split("\nPacket:\n",1)[1])
        g=next(v for v in x["configurations"] if v.get("panel"))
        axis=g["scope"][0]
        return dict(text=json.dumps(packet(g,axis,x["roles"][axis]["states"])),
                    model="controlled-transport",usage={"completion_tokens":20})
    def authorize(d):
        return "generated-source-only-controlled-decision"
    p=ModelProposer(transport,model="test",provider="test-provider",series="B133-owner-court",
        authorize=authorize,receipt_sink=bank.append,max_calls=1)
    q=step(s,p,scan_budget=8,bridge_budget=0,higher_budget=0)
    assert q["model_receipt"]==bank[-1]
    assert q["model_receipt"]["mode"]=="INJECTED_TRANSPORT"
    assert q["model_receipt"]["status"]=="CANDIDATE_TEXT_RETURNED_NOT_EMPIRICAL_WARRANT"
    assert not q["model_receipt"]["empirical_authority"]
    assert q["assessment"]["grade"]=="OBSERVED_FULL_CASE_DESCRIPTIVE_ONLY"
    assert len(bank)==2 and len(calls)==1 and s.calls==0
    with pytest.raises(ProposalHeld):
        step(s,p,history=(q,),scan_budget=8,bridge_budget=0,higher_budget=0)
    assert len(calls)==1 and s.calls==0
    e["path"].unlink()


def test_incumbent_endpoint_transport_without_network(monkeypatch):
    # Detached wheel does not own SOROK historical transport. Native union does.
    provider=pytest.importorskip("rawlsing_next.sorok_history.provider")
    seen=[];bank=[]
    async def controlled(self,request):
        seen.append((self.endpoint,self.model,request))
        return dict(text='{"rivals":[],"reason":"controlled"}',model=self.model,usage=None)
    monkeypatch.setattr(provider.EndpointModelTransport,"__call__",controlled)
    config=provider.ProviderConfig(endpoint="https://example.invalid/v1/chat/completions",
        model="controlled-model",api_key="test-only-secret")
    p=ModelProposer.from_endpoint(config,provider="incumbent",series="B133-endpoint-court",
        authorize=lambda d:"controlled-decision",receipt_sink=bank.append,max_calls=1)
    assert p('{"task":"controlled"}')=='{"rivals":[],"reason":"controlled"}'
    assert seen[0][0]==config.endpoint and len(seen)==1
    assert "test-only-secret" not in str(bank)
    assert bank[-1]["mode"]=="EXPLICIT_ENDPOINT"
    assert bank[-1]["external_usage"]=="UNKNOWN"
