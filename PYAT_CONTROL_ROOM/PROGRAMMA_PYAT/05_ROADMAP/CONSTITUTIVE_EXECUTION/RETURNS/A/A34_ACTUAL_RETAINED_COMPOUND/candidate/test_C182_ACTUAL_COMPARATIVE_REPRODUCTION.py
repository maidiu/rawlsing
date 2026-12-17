"""Actual C124/C181 comparative distribution; generated formations only."""
from C181_DISTRIBUTIVE_REPRODUCTION_FRONTIER import Inquiry,read
from C182_COMPARATIVE_REPRODUCTION import Side,Axis,Comparison,compare
from test_C124_FORWARD_RECIPIENT import material


def test_actual_distinct_material_formations_have_distinct_provision_profiles():
    h,a,_=material(resolved=True);q=Inquiry(h,'generated comparison')
    a=(*a,q);r=read(q,admitted=a)
    available=next(g for g in r['groups'] if any('work-care' in x['outcome'].attained for x in g['rows']))
    blocked=next(g for g in r['groups'] if all('work-care' not in x['outcome'].attained for x in g['rows']))
    def side(g):
        return Side(q,g['scope'],g['assumptions'],tuple(sorted(x['episode_id'] for x in g['rows'])),(),
                    'possible','generated exact formation witness census')
    l,r=side(available),side(blocked)
    axis=Axis('joint work-care provision','need',('work-care','worker'),('work-care','worker'),'attainment',
              warrant='explicit generated identity and meaning correspondence across the two modeled formations')
    c=Comparison(l,r,(axis,),'generated exact projection, not general welfare')
    x=compare(c,admitted=(*a,l,r,axis,c));assert x['state']=='COMPLETE_BOUNDED_PROJECTED_CONTRAST'
    assert x['only_left']==(((1,1),),) and not x['only_right']
    assert x['shared']==(((0,1),),)
    assert x['left_unaligned'] and x['right_unaligned']
    assert x['selected'] is x['actual_history'] is x['probability'] is None
