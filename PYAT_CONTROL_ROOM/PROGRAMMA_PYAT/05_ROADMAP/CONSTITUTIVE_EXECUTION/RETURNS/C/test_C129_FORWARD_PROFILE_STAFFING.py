"""Controlled forward schedule/profile/history uncertainty court."""
from types import SimpleNamespace as N
from dataclasses import replace
from C129_FORWARD_PROFILE_STAFFING import _qualify

def test_history_qualification_not_erased_by_current_profile_support(monkeypatch):
    import C129_FORWARD_PROFILE_STAFFING as m
    monkeypatch.setattr(m,'episode_id',lambda e:e.id)
    e=N(id='history-a',schedule=('work','care'),controllers=('company',),unresolved=(),
        prior_unresolved=(('old','grant'),),access_contingent=False,lifetime_burdens=(('worker',3),))
    d=N(activities=('work','care'),withdrawn=())
    good=lambda t,s,p:t==('present',)
    lo,hi,q,w,n=_qualify((e,),(('present',),),good,('cell',),d,'MAPPED_RECIPE_COMPATIBLE',budget=8)
    assert (lo,hi,q)==(True,True,False) and w[0].earlier_unresolved==e.prior_unresolved
    assert w[0].lifetime_burdens==e.lifetime_burdens and n==1
    assert _qualify((e,),(('present',),('absent',)),good,('cell',),d,
                    'MAPPED_RECIPE_COMPATIBLE',budget=8)[:3]==(False,True,False)
    assert _qualify((e,),(('present',),),good,('cell',),N(activities=d.activities,withdrawn=('company',)),
                    'MAPPED_RECIPE_COMPATIBLE',budget=8)[:3]==(False,False,False)
    e.prior_unresolved=();e.access_contingent=True
    assert _qualify((e,),(('present',),),good,('cell',),d,'MAPPED_RECIPE_COMPATIBLE',budget=8)[:3]==(True,True,False)
    e.access_contingent=False
    assert _qualify((e,),(('present',),),good,('cell',),d,'MAPPED_RECIPE_COMPATIBLE',budget=8)[:3]==(True,True,True)
    assert _qualify((e,),(('present',),),good,('cell',),d,'MAPPED_RECIPE_CONTRADICTED',budget=8)[:3]==(True,True,False)
    e.unresolved=('care',)
    assert _qualify((e,),(('present',),),good,('cell',),d,'MAPPED_RECIPE_COMPATIBLE',budget=8)[:3]==(False,True,False)
