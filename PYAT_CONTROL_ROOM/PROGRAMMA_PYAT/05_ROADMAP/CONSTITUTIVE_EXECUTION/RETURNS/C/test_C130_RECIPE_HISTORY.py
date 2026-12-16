"""C130 cumulative source-recipe qualification follows exact traversed stage."""
from types import SimpleNamespace as N
from dataclasses import replace
import pytest
from C67_MATERIAL_DISCOVERY import DiscoveryHold
from C124_FORWARD_RECIPIENT import recipe_history,recipe_path_qualified,key

def test_earlier_contradiction_and_unsearched_not_erased_by_later_compatible(monkeypatch):
    import C124_FORWARD_RECIPIENT as m
    monkeypatch.setattr(m,'episode_id',lambda e:e.id)
    p,q,r,s=tuple(N(packet=k) for k in ('first','sibling','third','fourth'))
    stages=(N(parent_id='root',proposals=(p,q)),N(parent_id='used',proposals=(r,s)))
    good=N(state='MAPPED_RECIPE_COMPATIBLE')
    e=N(id='used',assumption_ids=('role-law',key(p.packet)))
    sibling=N(id='other',assumption_ids=(key(q.packet),))
    family=N(history=N(stages=stages),levels=((N(id='root'),),(e,sibling),()),
             recipe_readings=((good,N(state='MAPPED_RECIPE_CONTRADICTED')),(good,good)))
    path=recipe_history(family,key(r.packet))
    assert recipe_path_qualified(path) # contradicted sibling not traversed
    for bad in (None,N(state='MAPPED_RECIPE_CONTRADICTED'),N(state='UNSEARCHED_RECIPE_FAMILY')):
        family.recipe_readings=((bad,good),(good,good))
        path=recipe_history(family,key(r.packet))
        assert not recipe_path_qualified(path) and path[-1][3]=='MAPPED_RECIPE_COMPATIBLE'
    family.levels=((N(id='root'),),(sibling,),())
    with pytest.raises(DiscoveryHold):recipe_history(family,key(r.packet))
