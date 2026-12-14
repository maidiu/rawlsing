"""Generated-source compatibility court; compare actual full and selected owners.
Requires the exact B08/B10 fixture helpers, incumbent R5/R16 and the A16
compatibility patches with B11 mathematical owner patch. No native grant.
"""
from unittest.mock import patch
import pytest
from B08_ECONOMY_FIXTURE import acquire
from B10_SELECTED_ROUTING_COURT import source
from rawlsing_next.pre553_s04_dynamic_research import S04DynamicResearchSession, SOURCEFREE_ONLY_ASSERTION
from rawlsing_next.tests.test_pre553_discovery_adaptive import _authority
from rawlsing_next import pre553_saved_durable_delivery as delivery
from rawlsing_next import pre553_empirical_query as kernel
from relational_context import develop_social_concept

FULL='RETAINED_SOURCEFREE_ONLY__NO_NEW_I03'
SELECTED='SELECTED_RETAINED_SOURCEFREE_ONLY__NO_NEW_I03'

@pytest.mark.parametrize('mode,expected_visits,resolved',[(False,3,16),('MISSING',2,15)])
def test_full_selected_observation_sensitive_continuation(tmp_path,mode,expected_visits,resolved):
    e=acquire(tmp_path,mode);e['path'].unlink();menu=e['menu'];src=source(e)
    plan=tuple((x['question'].query_ref,src) for x in menu.values())
    def full(): return S04DynamicResearchSession.from_retained_product(product=e['cold'],sourcefree_origin_assertion=SOURCEFREE_ONLY_ASSERTION)
    def selected(): return S04DynamicResearchSession.from_selected_products(query_sources=plan,sourcefree_origin_assertion=SOURCEFREE_ONLY_ASSERTION)
    def run(s, expected_mode):
        auth,reg,root,child=_authority('A16-mode-parity');seen=[]
        def interpret(v): return dict(concept=v['concept_context']['concept_before'],rival='local rival',question='Does the contrast travel?',preferred_axis=next(iter(v['eligible_extension_axes']),None))
        def revise(v,p,m):return dict(interpretation='local only',remaining_question='Next domain?',recipient_possibility='retain alternatives')
        def develop(v):
            assert v['inquiry_source_mode']==expected_mode
            k=v['inquiry'];d=v['evidence']['observation_diagnostics'];seen.append((k,d))
            assert d['source_frame_population_n'] is None and d['observed_route_and_nonresponse_cause'] is None
            supported=d['state']=='OBSERVED_FULL_CASE_COHORT__DESCRIPTIVE_ONLY'
            nxt='property' if k=='entitlement' else 'authority' if k=='property' and supported else None
            return dict(concept=k+' scoped',rival='domain-specific',disposition='REVISE' if supported else 'UNRESOLVED',reason='qualified observation, not source meaning',measurement_question='Does the next domain differ?',next_inquiry=nxt)
        with s:
            out=develop_social_concept(s,inquiries=menu,seed='entitlement',initial_concept='general',discovery_authority=auth,authority_registry=reg,root_rule=root,child_rule=child,query_budget=3,interpret=interpret,revise=revise,develop=develop,observation_diagnostics=True)
            stats=s.stats()
        assert out['inquiry_source_mode']==expected_mode
        assert stats['inquiry_source_mode']==expected_mode
        assert all(r['inquiry_source_mode']==expected_mode for r in out['records'])
        assert stats['retained_s04_reads']==expected_visits and stats['original_native_i03_queries_executed']==0
        assert not out['semantic_truth_effect'] and not out['actor_v3_effect'] and out['pooled_joint'] is None
        assert seen[1][1]['i03_resolved_joint_n']==resolved
        assert all(r['observation_diagnostics']==v for r,(_,v) in zip(out['records'],seen))
        return out,stats,seen
    with patch.object(kernel,'execute_empirical_query',side_effect=AssertionError('unexpected new I03')),patch.object(delivery,'execute_issued_workload',side_effect=AssertionError('unexpected issuance')):
        a,astats,av=run(full(),FULL);b,bstats,bv=run(selected(),SELECTED)
    assert av==bv and a['unexamined']==b['unexamined']
    assert [r['development'] for r in a['records']]==[r['development'] for r in b['records']]
    assert [r['local_discovery']['baseline']['material'] for r in a['records']]==[r['local_discovery']['baseline']['material'] for r in b['records']]
    assert a['determinant_ref']!=b['determinant_ref'] # provenance is not silently conflated
    assert len(bstats['selected_sources'])==1
    print(mode,'visits',expected_visits,'property resolved',resolved,'selected CAS',bstats['selected_sources'][0]['blobs_read'],'same observations and decisions, distinct sealed modes')
