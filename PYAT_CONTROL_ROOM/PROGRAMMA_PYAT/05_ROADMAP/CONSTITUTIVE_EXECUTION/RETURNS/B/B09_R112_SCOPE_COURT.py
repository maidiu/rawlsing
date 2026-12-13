"""Direct actual R112/selected-world/M4/M5 reader court with supplied fixture prefixes.
No I03/R08 producer execution or empirical authority; the prefixes are explicit
synthetic inputs at the consumer boundary, not a replacement for upstream R08.
"""
from copy import deepcopy
from dataclasses import replace
from types import SimpleNamespace
import pytest
from rawlsing_next.pre553_empirical_objects import ExactRef,semantic_hash
from rawlsing_next.sourcefree_world.world import SelectedWorldCatalog
from rawlsing_next.pre553_world_conditioned_progressive_service import (
    WorldConditionedPrefix,WorldConditionedProgressiveError,consume_world_conditioned_prefixes)

def ref(k,v):return ExactRef(k,'urn:test:b09:'+k+':'+v,semantic_hash([k,v]))

def fixture():
    u=SimpleNamespace(ref=ref('UNIVERSE','u'),field_or_reference_time='2026',sampling_geography='TEST')
    r=ref('RELEASE','r'); risk=ref('RISK','r')
    e={'source':{'universe':u,'release_ref':r,'risk_refs':{'R':risk}},'rows_hash':semantic_hash('fixture'),'publication':'2026-03-01'}
    c=SelectedWorldCatalog(e,structural_revision=True)
    t0=c.select(mode='HISTORICAL',valid_at='2026-06-01',published_asof='2026-06-01')
    t1=c.select(mode='AS_OF',valid_at='2027-09-01',published_asof='2027-09-01')
    def make(prefix,conds,counts):
        step={'state':'EXACT_SUPPORTED','target':'Y','conditioners':[list(x) for x in conds],
              'denominator':sum(counts),'cells':[{'cell':str(i),'raw_numerator_support':n,
                 'cell_state':'OBSERVED_ZERO_IN_SUPPORTED_RISK_SET' if n==0 else 'POSITIVE_SUPPORT'} for i,n in enumerate(counts)],
              'release_ref':r.as_dict(),'risk_set_ref':risk.as_dict(),'evidence_ref':ref('EVIDENCE',prefix).as_dict(),
              'content_hash':semantic_hash(['supplied-fixture',prefix,conds,counts])}
        return WorldConditionedPrefix(prefix,'Y',conds,step)
    return c,t0,t1,(make('p1',(('X',1),),(1,3)),make('p2',(('X',1),('W',0)),(0,2)))

def serve(c,s,ps,budget=5):return consume_world_conditioned_prefixes(snapshot=s,catalog=c,prefixes=ps,budget_tokens=budget)

def test_independent_world_revision_reuses_same_empirical_prefixes():
    c,t0,t1,ps=fixture();before=deepcopy([p.step for p in ps]);a=serve(c,t0,ps);b=serve(c,t1,ps)
    assert [x.prefix_id for x in a]==[p.prefix_id for p in ps]
    for x,y,p in zip(a,b,ps):
        am,bm=x.native_material,y.native_material
        assert am['state']==bm['state']=='OPTIONS_AND_SOURCE_SUPPORT_PRODUCED'
        assert am['source_balance_reads']==bm['source_balance_reads']
        assert am['source_balance_reads'][0]['all_alternatives']==p.step['cells']
        assert am['structural_routes']['training']['state']=='ELIGIBLE'
        assert bm['structural_routes']['training']['state']=='BLOCKED_BY_MODELED_RULE'
        assert am['structural_routes']['exit_constraint']['state']=='WITHIN_MODELED_BUDGET'
        assert bm['structural_routes']['exit_constraint']['state']=='RESOURCE_CONSTRAINED'
        assert x.native_receipt_hash!=y.native_receipt_hash
        for m in (am,bm):
            assert m['route_probability'] is None and not m['operative_N9'] and not m['operative_N10W']
    assert [p.step for p in ps]==before
    assert [x.n10e_consumer_hash for x in a]==[x.n10e_consumer_hash for x in b]
    print('same supplied prefixes: training ELIGIBLE→BLOCKED; exit WITHIN→CONSTRAINED; exact cells unchanged')

def test_typed_negative_and_revoked_scope_do_not_become_positive():
    c,t0,t1,ps=fixture();negative=replace(ps[1],step={'state':'UNRESOLVED','content_hash':semantic_hash('unresolved')})
    a=serve(c,t0,(ps[0],negative));assert a[1].native_material['typed_unavailable_reason']=='PREFIX_NOT_EXACT_SUPPORTED'
    assert not a[1].native_material['structural_routes']
    c.revoke('training_access');x=serve(c,t1,ps)[0];assert x.native_material['state']=='PARTIAL_OPTIONS_OR_EMPIRICAL_SUPPORT'
    assert x.native_material['structural_routes']['training']['state']=='UNAVAILABLE_AUTHORITY_OR_CLOCK'
    c.revoke('empirical');x=serve(c,t1,ps)[0];assert x.native_material['state']=='EMPIRICAL_REVOKED_OR_UNAVAILABLE'
    assert not x.native_material['structural_routes']

def mutations(p):
    yield 'outer target',replace(p,target='wrong')
    yield 'outer conditioners',replace(p,conditioners=(('X',0),))
    for key,value in [('release_ref',ref('RELEASE','foreign').as_dict()),('risk_set_ref',ref('RISK','foreign').as_dict()),('target','other'),('conditioners',[['X',0]])]:
        yield key,replace(p,step=dict(p.step,**{key:value}))
    for key in ('release_ref','risk_set_ref'):
        step=dict(p.step);del step[key];yield 'missing '+key,replace(p,step=step)

def test_wrong_envelope_or_source_does_not_enter_positive_reader():
    c,t0,_,ps=fixture();accepted=[]
    for name,p in mutations(ps[0]):
        try:serve(c,t0,(p,))
        except WorldConditionedProgressiveError:continue
        accepted.append(name)
    print('accepted contradictory inputs:',accepted)
    assert not accepted


def test_batch_scope_preflight_before_first_structural_read():
    c,t0,_,ps=fixture();reads=[];original=c.read
    def observe(snapshot,key):
        reads.append(key)
        return original(snapshot,key)
    c.read=observe
    bad=replace(ps[1],target='unrelated')
    with pytest.raises(WorldConditionedProgressiveError,match='PREFIX_SCOPE_MISMATCH:target'):
        serve(c,t0,(ps[0],bad))
    assert reads==['empirical']

def test_exact_typed_condition_not_python_equality():
    c,t0,_,ps=fixture();bad=replace(ps[0],conditioners=(('X',True),))
    with pytest.raises(WorldConditionedProgressiveError,match='PREFIX_SCOPE_MISMATCH:conditioners'):
        serve(c,t0,(bad,))
