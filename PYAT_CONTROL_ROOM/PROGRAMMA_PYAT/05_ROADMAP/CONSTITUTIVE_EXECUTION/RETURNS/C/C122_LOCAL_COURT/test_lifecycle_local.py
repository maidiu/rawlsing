from types import SimpleNamespace as N
from dataclasses import replace
import pytest
from C120_FORMATION_LIFECYCLE import lifecycle,verify_needs
from C115_BECOMING_FORMATIONS import DiscoveryHold

def step(roster,claims): return (None,)*7+(claims,None,roster)
def make():
    roster=('worker','neighbor','elder'); claims=(('elder-care','elder',()),)
    p=N(roster=roster,history=(step(roster,claims),),claims=claims,schedule=('organize','depart'))
    f=N(rules={'organize':N(parties=('worker','neighbor')),'depart':N(parties=('elder',))})
    return p,f

def change(kind,identity,*triggers):
    return dict(kind=kind,identity=identity,triggers=list(triggers),account='controlled model')

def test_collective():
    p,f=make()
    changes,roster,entries,departures,emerged,retired,applies=lifecycle(p,f,{'lifecycle':[change('collective_formation','coop','organize'),change('departure','elder','depart'),change('need_retirement','elder-care','depart'),change('need_emergence','shared-care','organize')]})
    assert applies and roster=={'worker','neighbor','coop'}
    verify_needs(p,{'shared-care':('coop',(('care',),))},emerged,retired,departures)

def test_no_trigger():
    p,f=make();p.schedule=('depart',)
    assert not lifecycle(p,f,{'lifecycle':[change('collective_formation','coop','organize')]})[-1]

@pytest.mark.parametrize('row',[change('collective_formation','coop','depart'),change('entry','worker','organize'),change('departure','stranger','depart'),change('need_emergence','elder-care','organize'),change('need_retirement','unknown','depart'),change('entry','new','unknown')])
def test_bad_changes(row):
    p,f=make()
    with pytest.raises(DiscoveryHold): lifecycle(p,f,{'lifecycle':[row]})

def test_reject_recycled():
    p,f=make();p.history=(step(('former',),(('old-need','former',()),)),*p.history)
    for row in (change('entry','former','organize'),change('need_emergence','old-need','organize')):
        with pytest.raises(DiscoveryHold): lifecycle(p,f,{'lifecycle':[row]})

@pytest.mark.parametrize('claims,emerged,retired,departures',[({},set(),set(),set()),({'elder-care':('worker',())},set(),set(),set()),({'elder-care':('elder',())},set(),set(),{'elder'})])
def test_need_loss_bearer_switch_departure(claims,emerged,retired,departures):
    p,f=make()
    with pytest.raises(DiscoveryHold): verify_needs(p,claims,emerged,retired,departures)

def test_legacy_empty():
    p,f=make();res=lifecycle(p,f,{})
    assert res[1]==set(p.roster) and res[-1]
