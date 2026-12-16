from dataclasses import replace
from types import SimpleNamespace as N
import pytest
from mastra.field import Activity
from C108_RECONSTRUCTION import AccessHold,_delta,_audit


def field(scope,activities):
    return N(scope=scope,initial={'cash':1},obligations=(),rules={a.key:a for a in activities},
             unknown=frozenset(a.key for a in activities if a.admitted is None))


def test_only_direct_access_and_source_can_change():
    a=Activity('work',6,('worker',),'old',yields={'cash':2},admitted=None)
    b=Activity('care',7,('worker',),'old',uses={'cash':1},admitted=None)
    c=Activity('rest',8,('worker',),'old',admitted=True)
    scope=('site','edition',4,'old');other=(*scope[:3],'new')
    f=field(scope,(a,b,c));g=field(other,(replace(a,admitted=True,source='new'),replace(b,admitted=False),c))
    assert _delta(f,g)=={'work':True,'care':False}
    for changed in (field(other,(replace(a,yields={'cash':3}),b,c)),field(other,(a,b,replace(c,admitted=None))),
                    field(other,(a,b,replace(c,admitted=False))),field(other,(a,c))):
        with pytest.raises(AccessHold):_delta(f,changed)


def outcome(s,unknown,attained=(),gross=(),burdens=()):
    return N(schedules=s,unresolved=unknown,attained=attained,gross=gross,burdens=burdens,controllers=())


def reading(scope,outs,law_rows):
    laws=tuple(N(focus_counts=((('0',),j),(('1',),2-j)),offer_counts=(),schedules=rows) for j,rows in law_rows)
    return N(material=N(cases=(N(scope=scope,withdrawn=(),outcomes=outs),)),laws=laws)


def fixture():
    a,b=('work',),('care',);c=('rest',);old=('old',);new=('new',)
    outs=(outcome((a,),('work',),('income',),(('cash',0,2),),(('worker',1),)),outcome((b,),('care',),('care',)),outcome((c,),()))
    rows=((0,((a,),(),(c,))),(1,((),(b,),(c,))))
    before=reading(old,outs,rows)
    after=reading(new,(replace_out(outs[0],unresolved=()),outs[2]),((1,((),(c,))),(0,((a,),(c,)))))
    return before,after,{old:(new,{'work':True,'care':False})}


def replace_out(o,**values):return N(**{**vars(o),**values})


def test_exact_material_and_scientific_contraction_independent_of_law_order():
    before,after,mapping=fixture();assert _audit(before,after,mapping)==(3,2,2,4,3)
    c=after.material.cases[0];o=c.outcomes[0]
    for bad in (replace_out(o,burdens=(('worker',2),)),replace_out(o,attained=()),replace_out(o,unresolved=('work',))):
        changed=N(material=N(cases=(replace_out(c,outcomes=(bad,c.outcomes[1])),)),laws=after.laws)
        with pytest.raises(AccessHold):_audit(before,changed,mapping)
    laws=(replace_out(after.laws[0],schedules=((('work',),),(('rest',),))),after.laws[1])
    with pytest.raises(AccessHold):_audit(before,N(material=after.material,laws=laws),mapping)
    with pytest.raises(AccessHold):_audit(before,N(material=after.material,laws=after.laws[:1]),mapping)


def test_resolved_grant_merges_outcome_groups_without_losing_schedule_identity():
    old,new=('old',),('new',);a,b=('a',),('b',)
    before=reading(old,(outcome((a,),('a',)),outcome((b,),())),((0,((a,),(b,))),))
    after=reading(new,(outcome((b,a),()),),((0,((b,a),)),))
    assert _audit(before,after,{old:(new,{'a':True})})==(2,2,1,2,2)
    bad=reading(new,(outcome((b,a),()),),((0,((b,),)),))
    with pytest.raises(AccessHold):_audit(before,bad,{old:(new,{'a':True})})
