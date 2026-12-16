"""C120 detached modeled life course, using incumbent Field (not native history)."""
from dataclasses import replace
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C115_BECOMING_FORMATIONS import _episode,Proposal,canonical,episode_id,advance,compile_field,view
from mastra.field import Activity,Field

def fixture():
    f=Field('model','initial',0,{'hours':2},(
        Activity('organize',0,('worker','neighbor'),'controlled fixture',uses={'hours':1}),
        Activity('depart',0,('elder',),'controlled fixture')))
    e=_episode(f,('organize','depart'),(),(),(),{'elder-care':('elder',())})
    edit=dict(account='collective establishment and bounded departure',carry=[],retire=list(f.rules),
      additions=[dict(key='care',offset=0,parties=['worker','cooperative'],veto=[],uses={'hours':1},yields={},requires={},burdens={'worker':1},excludes=[])],
      new_resources=[],claims={'shared-care':dict(bearer='cooperative',alternatives=[['care']])},
      trigger=dict(occurred=[],missing=[],stock_min={},lifetime_burden_min={},repetitions={},needs_met=[],needs_unmet=[],relations_exercised=[]),
      relations=[dict(key='cooperation',kind='association',bearers=['worker','cooperative'],controllers=[],activities=['care'],resources=['hours'])],
      lineage=[dict(before=[],after=['cooperation'],account='modeled emergence')],
      lifecycle=[dict(kind='collective_formation',identity='cooperative',triggers=['organize'],account='prior joint practice'),
                 dict(kind='departure',identity='elder',triggers=['depart'],account='outside bounded site'),
                 dict(kind='need_retirement',identity='elder-care',triggers=['depart'],account='need outside site, not erased historically'),
                 dict(kind='need_emergence',identity='shared-care',triggers=['organize'],account='new collective reproduction')])
    return e,f,edit

def test_collective_emergence_and_departure_are_operative_and_conserved():
    e,f,edit=fixture()
    p=Proposal(episode_id(e),canonical(edit),'independently admitted controlled model')
    alt=dict(edit,account='competing no provision',claims={'shared-care':dict(bearer='cooperative',alternatives=[])})
    q=Proposal(episode_id(e),canonical(alt),'independently admitted controlled model')
    r=advance(e,f,(p,q),admitted=(e,p,q))
    assert r.state=='COMPLETE_BOUNDED_MODELED_SUCCESSORS'
    assert all('cooperative' in x.roster and 'elder' not in x.roster for x,_ in r.episodes)
    assert all(x.history[0][7][0][0]=='elder-care' for x,_ in r.episodes)
    assert any(x.attained==('shared-care',) and x.unresolved==('care',) for x,_ in r.episodes)
    assert all(view(x,g)['roster']==x.roster for x,g in r.episodes)
    assert r.selected is None

def test_lifecycle_refuses_unaccounted_need_and_new_controller():
    e,f,edit=fixture()
    edit['lifecycle'].pop()
    p=Proposal(episode_id(e),canonical(edit),'controlled')
    with pytest.raises(DiscoveryHold):compile_field(e,f,p,admitted=(e,p))
    e,f,edit=fixture();edit['additions'][0]['veto']=['cooperative']
    p=Proposal(episode_id(e),canonical(edit),'controlled')
    with pytest.raises(DiscoveryHold):compile_field(e,f,p,admitted=(e,p))

def test_formation_trigger_is_not_enacted_by_assertion():
    e,f,edit=fixture()
    missing=_episode(f,('depart',),(),(),(),{'elder-care':('elder',())})
    p=Proposal(episode_id(missing),canonical(edit),'controlled')
    assert compile_field(missing,f,p,admitted=(missing,p))[0] is None
