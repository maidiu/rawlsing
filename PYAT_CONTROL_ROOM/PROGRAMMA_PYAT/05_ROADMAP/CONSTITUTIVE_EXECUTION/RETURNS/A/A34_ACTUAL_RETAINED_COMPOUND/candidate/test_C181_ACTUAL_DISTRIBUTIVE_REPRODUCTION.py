"""Actual C124/Field census and C101R Outcome; generated material fixture."""
from C115_BECOMING_FORMATIONS import episode_id
from C124_FORWARD_RECIPIENT import replay,formation_contexts
from C181_DISTRIBUTIVE_REPRODUCTION_FRONTIER import Inquiry,read
from test_C124_FORWARD_RECIPIENT import material


def test_actual_distribution_preserves_all_schedule_witnesses_and_burdens():
    h,a,_=material(resolved=True)
    family,pairs=replay(h,admitted=a);expected={episode_id(e):e for e,_ in pairs}
    contexts=dict(formation_contexts(family))
    q=Inquiry(h,'generated distribution across named bearers',reserves=('voucher',))
    report=read(q,admitted=(*a,q));assert report['state']=='COMPLETE_BOUNDED_DISTRIBUTIVE_COMPARISON'
    rows=tuple(r for g in report['groups'] for r in g['rows'])
    assert {r['episode_id']:r['episode'] for r in rows}==expected
    assert len(rows)==len(expected)
    assert any('work-care' in r['outcome'].attained for r in rows)
    assert any('work-care' not in r['outcome'].attained for r in rows)
    for g in report['groups']:
        def dominates(x,y):
            ax,ay=set(x['outcome'].attained),set(y['outcome'].attained)
            bx,by=dict(x['outcome'].burdens),dict(y['outcome'].burdens)
            sx,sy=dict(x['stock']),dict(y['stock'])
            b=tuple((bx.get(k,0),by.get(k,0)) for k in g['bearers'])
            s=tuple((sx[k],sy[k]) for k in q.reserves)
            return ax>=ay and all(i<=j for i,j in b) and all(i>=j for i,j in s) and (ax>ay or any(i<j for i,j in b) or any(i>j for i,j in s))
        base=g['cuts'][0];pool=g['rows']
        assert set(base['possible_frontier'])=={y['episode_id'] for y in pool if not any(dominates(x,y) for x in pool)}
        for r in pool:
            e=expected[r['episode_id']];assert r['outcome'].burdens==e.burdens and r['outcome'].schedules==(e.schedule,)
            assert r['material_history']==contexts[r['episode_id']]['material_history']
            assert r['recipe_history']==contexts[r['episode_id']]['recipe_history']
    assert report['selected'] is report['probability'] is report['actual_history'] is None
