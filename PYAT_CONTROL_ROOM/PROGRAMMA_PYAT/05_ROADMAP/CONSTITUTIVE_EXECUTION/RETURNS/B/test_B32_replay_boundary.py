"""B32 boundary court: actual C6 owner bodies, controlled retained C4/C5.

In a repository checkout, extract the exact pinned C6 bodies using git show.
In a detached court, supply the same extracted bytes beside this file.
"""
import hashlib
import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType, SimpleNamespace as N
from typing import Any, Mapping
from json import loads
import pytest

from c6_provision_replay import PinnedEntrance, replay_provisions


def canonical_json(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'))


def semantic_hash(value):
    return hashlib.sha256(canonical_json(value).encode()).hexdigest()


@dataclass(frozen=True)
class ExactRef:
    kind: str
    object_id: str
    content_hash: str
    def as_dict(self):
        return dict(kind=self.kind,object_id=self.object_id,content_hash=self.content_hash)


def exact_ref(x):
    return x if type(x) is ExactRef else ExactRef(**x)


def ref(kind,value):
    return ExactRef(kind,kind+':'+semantic_hash(value),semantic_hash(value))


class Held(ValueError):
    pass


class Packet:
    def __init__(self,m,kind):
        self.m=m
        self.ref=ref(kind,m)
    def material(self):
        return loads(canonical_json(self.m))


class V3SeamEnvelope(Packet): pass
class V3ContextPath(Packet): pass
class V3SeamExternalPin: pass


def _owner_excerpt():
    p=Path(__file__).with_name('c6_owner_excerpt.py')
    if p.exists():
        b=p.read_bytes()
    else:
        s=subprocess.check_output(['git','show','6fa7bfa24012f7a991f3407c9104c99f61b32bdd:rawlsing_next/pre553_c6_seam_contextual_entrances.py'],text=True)
        e=(s[s.index('CONTRACT ='):s.index('@dataclass(frozen=True)\nclass C6IndependentParents:')]
           +s[s.index('def assemble_c6_contextual_entrance('):s.index('def assemble_two_sourcefree_parent_entrances(')]
           +s[s.index('def as_nonissuing_world_conditioned_prefix('):s.index('\n\n__all__')].rstrip()+'\n')
        b=e.encode()
    assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()=='d68d49e50adc38f9374c0c6fcd4012aec57f1b38'
    return b


@pytest.fixture
def court(monkeypatch):
    s=N(calls=0,positions=('X','W'))
    targets=tuple(ref('target',v) for v in 'XWYP')
    cells=[dict(output_states=['0','0',v,v],raw_count=2) for v in '01']
    finding=N(receipt=Packet({'complete_output_cells':cells},'joint'))
    envelope=V3SeamEnvelope({'min_branch_n':2,'source':'retained A'},'C4')
    pin=V3SeamExternalPin()
    calls=dict(build=0,path=0,resolve=0)
    owner=N(read_s04=lambda *a,**k:N(first_consumer=N(execution='retained',knowledge=N(ref='knowledge'))),_question_root=lambda:'retained root')
    q=N(ref=ref('query','four'),target_refs=targets)
    def resolve(*a):
        calls['resolve']+=1
        return owner,q
    def build(**kw):
        calls['build']+=1
        assert kw['execution']=='retained'
        return N(first_consumer=N(knowledge=N(ref='knowledge')),envelope=envelope,external_pin=pin)
    def path(**kw):
        calls['path']+=1
        assert kw['envelope'] is envelope and kw['external_pin'] is pin and kw['steps']==()
        ctx=[dict(axis=i,target_ref=targets[i].as_dict(),exact_state=v) for i,v in sorted(kw['starting_conditions'].items())]
        n=next(c['raw_count'] for c in cells if c['output_states']==[x['exact_state'] for x in ctx])
        offer=dict(source_handoff_ref=envelope.ref.as_dict(),selected_cell_support_raw=n,
            selected_complete_joint_cell=[dict(source_dimension=i,candidate_state=x['exact_state']) for i,x in enumerate(ctx)])
        return V3ContextPath(dict(final_context=ctx,status='SOURCE_COHERENT_EXPLORATORY_CASE_OFFER',min_context_n=kw['min_context_n'],
                final_case_offer_payload=offer,final_raw_complete_case_n=n,final_case_offer_ref=ref('offer',offer).as_dict(),
                source_ff01_ref=ref('FF01','retained').as_dict(),source_dhikr_ref=ref('DHIKR','retained').as_dict(),seed=kw['seed']),'C5')
    def plan(**kw):
        assert kw['envelope'] is envelope and kw['external_pin'] is pin
        return Packet(dict(source_handoff_ref=envelope.ref.as_dict(),state='CONTEXT_ELIGIBLE_FOR_SOURCEFREE_CASE_OFFER',source_observed_axes=[]),'plan')
    def replay_path(**kw):
        assert kw['envelope'] is envelope and kw['external_pin'] is pin
        p=kw['path'].material()
        rebuilt=path(envelope=envelope,external_pin=pin,starting_conditions={x['axis']:x['exact_state'] for x in p['final_context']},steps=(),seed=p['seed'],min_context_n=p['min_context_n'])
        assert rebuilt.ref==kw['path'].ref
    c6=ModuleType('rawlsing_next.pre553_c6_seam_contextual_entrances')
    c6.__dict__.update(dataclass=dataclass,loads=loads,Any=Any,Mapping=Mapping,canonical_json=canonical_json,
        semantic_hash=semantic_hash,canonicalize=lambda x:x,ExactRef=ExactRef,V3SeamEnvelope=V3SeamEnvelope,
        V3SeamExternalPin=V3SeamExternalPin,V3ContextPath=V3ContextPath,WorldConditionedPrefix=N,
        replay_v3_sourcefree_context_path=replay_path,plan_v3_sourcefree_context_branches=plan)
    exec(compile(_owner_excerpt(),'pinned C6 excerpt','exec'),c6.__dict__)
    empirical=ModuleType('rawlsing_next.pre553_empirical_objects');empirical.ExactRef=ExactRef;empirical.exact_ref=exact_ref
    raw=ModuleType('rawlsing_next');raw.__path__=[]
    rec=ModuleType('mastra.recipient');rec._resolve=resolve;rec.canonical_json=canonical_json
    rec.build_empirical_field_forge_v3_handoff=build;rec.DHIKRComparisonRequest=lambda **kw:kw
    rec.SOURCEFREE_ASSERTION='generated only';rec.run_v3_sourcefree_context_path=path
    fam=ModuleType('mastra.families');fam.Held=Held
    mastra=ModuleType('mastra');mastra.__path__=[];mastra.recipient=rec
    for mod in (raw,c6,empirical,rec,fam,mastra):monkeypatch.setitem(sys.modules,mod.__name__,mod)
    def issue(v,entrance):
        p=path(envelope=envelope,external_pin=pin,starting_conditions=dict(enumerate(['0','0',v,v])),steps=(),seed=17,min_context_n=2)
        return c6.assemble_c6_contextual_entrance(envelope=envelope,external_pin=pin,path=p,entrance=entrance,slot='receiver',min_disclosure_cell_n=2)
    packets=(issue('0',c6.ENTRY_PARENT),issue('1',c6.ENTRY_NADIA))
    pinned=tuple(PinnedEntrance(p,exact_ref(loads(canonical_json(p.ref.as_dict()))),17) for p in packets)
    calls.update(build=0,path=0,resolve=0)
    return N(s=s,finding=finding,entries=pinned,packets=packets,c6=c6,calls=calls,rec=rec,cells=cells,owner=owner,q=q)


def test_plural_replay_real_c6_body(court):
    c=court
    result=replay_provisions(c.s,c.finding,c.entries)
    assert tuple(p.ref for p,w in result)==tuple(x.expected_ref for x in c.entries)
    assert all(w.step['state']==c.c6.HELD_WORLD_STATE and w.step['cells']==[] and w.step['denominator'] is None for p,w in result)
    assert c.calls==dict(build=1,path=4,resolve=2) and c.s.calls==0


def test_changed_seed_and_external_pin(court):
    c=court;a,b=c.entries
    m=a.receipt.material();m['scenario_slot_not_actor_id']='substituted'
    fake=c.c6.C6ContextualEntrance(canonical_json(m),semantic_hash(m))
    with pytest.raises(Held,match='independent C6'):
        replay_provisions(c.s,c.finding,(PinnedEntrance(fake,a.expected_ref,17),))
    assert c.calls==dict(build=0,path=0,resolve=0)
    with pytest.raises(Held,match='path or seed'):
        replay_provisions(c.s,c.finding,(PinnedEntrance(a.receipt,a.expected_ref,18),))


def test_scope_drift_and_budget(court):
    c=court;a,b=c.entries
    with pytest.raises(Held,match='budget'):
        replay_provisions(c.s,c.finding,c.entries,packet_budget=1)
    with pytest.raises(Held,match='deduplicate'):
        replay_provisions(c.s,c.finding,(a,a))
    assert c.calls==dict(build=0,path=0,resolve=0)
    c.cells[0]['raw_count']=1
    with pytest.raises(Held,match='full-cell support'):
        replay_provisions(c.s,c.finding,(a,))
    assert c.calls['build']==0


def test_end_source_change_refused(court):
    c=court;old=c.rec._resolve
    def changed(*a):
        owner,q=old(*a)
        if c.calls['resolve']==2:
            return N(_question_root=lambda:'different product'),q
        return owner,q
    c.rec._resolve=changed
    with pytest.raises(Held,match='changed retained source'):
        replay_provisions(c.s,c.finding,c.entries)
