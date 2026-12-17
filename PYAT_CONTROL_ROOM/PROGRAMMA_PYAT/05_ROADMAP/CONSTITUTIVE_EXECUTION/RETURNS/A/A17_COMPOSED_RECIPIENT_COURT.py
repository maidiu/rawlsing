"""Exercise actual A16/B16/B07 composition; generated fixtures only."""
from copy import deepcopy
from fractions import Fraction as F
from unittest.mock import patch
import pytest
import B16_ADVISORY_COURT as b16
from rawlsing_next.pre553_s04_dynamic_research import S04DynamicResearchSession, SOURCEFREE_ONLY_ASSERTION
from authored_world_handoff import formation_repertoire_offers


def test_both_retained_entrances_with_advisory_and_observation(tmp_path):
    case=b16.setup(tmp_path)
    demand=(b16.CELLS[:3],b16.CELLS)
    def with_observations(*a,**kw):
        return original(*a,**kw,observation_diagnostics=True)
    original=b16.develop_social_concept
    with patch.object(b16,'develop_social_concept',side_effect=with_observations):
        selected,_,sa=b16.run(case,minimum=F(1,2),demand=demand)
        with patch.object(b16,'session',side_effect=lambda _:S04DynamicResearchSession.from_retained_product(product=case[0]['cold'],sourcefree_origin_assertion=SOURCEFREE_ONLY_ASSERTION)):
            full,_,fa=b16.run(case,minimum=F(1,2),demand=demand)
    assert len(full['records'])==len(selected['records'])==2
    assert full['determinant_ref']!=selected['determinant_ref']
    assert full['unexamined']==selected['unexamined']==[{'id':'cross-domain','state':'UNKNOWN_NOT_SELECTED'}]
    assert [x['observation_diagnostics'] for x in full['records']]==[x['observation_diagnostics'] for x in selected['records']]
    assert [x['development'] for x in full['records']]==[x['development'] for x in selected['records']]
    a=formation_repertoire_offers(full,advisory_dependencies=tuple(fa))
    b=formation_repertoire_offers(selected,advisory_dependencies=tuple(sa))
    assert a['advisory_dependencies']==b['advisory_dependencies']
    assert a['offers']==b['offers'] and a['slices']==b['slices']
    assert a['unexamined']==b['unexamined']


def test_b07_outer_frontier_and_b16_dependency_conjunction(tmp_path):
    case=b16.setup(tmp_path)
    out,_,advice=b16.run(case,minimum=F(1,2),demand=(b16.CELLS[:3],b16.CELLS))
    deps=tuple(advice)
    assert formation_repertoire_offers(out,advisory_dependencies=deps)['unexamined']==out['unexamined']
    for name,change in (
        ('drop-unexamined',lambda x:x.update(unexamined=[])),
        ('relabel-unexamined',lambda x:x['unexamined'][0].update(state='NO_SUPPORT')),
        ('drop-menu',lambda x:x.update(menu=x['menu'][:-1])),
        ('scheduler-state',lambda x:x.update(scheduler_state='FORGED_FRONTIER_STATE')),
        ('initial-concept',lambda x:x.update(initial_concept='other')),
        ('source-mode',lambda x:x.update(inquiry_source_mode='RETAINED_SOURCEFREE_ONLY__NO_NEW_I03')),
        ('checkpoint-redundant-unvisited',lambda x:x['checkpoint'].update(unvisited_unit_refs=['not-a-unit'])),
        ('search-ref',lambda x:x['search_ref'].update(content_hash='0'*64)),
    ):
        bad=deepcopy(out);change(bad);assert bad!=out, name
        with pytest.raises(ValueError):formation_repertoire_offers(bad,advisory_dependencies=deps)
