"""Actual relation formation context feeds the existing C117 prompt."""
import json
from dataclasses import replace
from mastra.field import Field,Activity
from C115_BECOMING_FORMATIONS import _episode,relation_prompt_context
from C117_COMPOUND_FORMATION_INQUIRY import _prompt
from test_C166_ACTUAL_JOINT_RELATIONS import fixture

def test_new_context_changes_with_material_resources_not_scientific_cut():
    e,f=fixture();cut=dict(cut='unchanged-scientific-cut',domains={'X':('a','b')},meanings={'X':'meaning-pin'})
    def prompt(e,f,*,open_relations=True,joint_relations=True):
        raw,_=_prompt(cut,e,f,{},[],None,None,None,open_relations=open_relations,joint_relations=joint_relations)
        return json.loads(raw)
    old=prompt(e,f,open_relations=False,joint_relations=False)
    intermediate=prompt(e,f,joint_relations=False)
    p=prompt(e,f)
    assert 'relation_inquiry' not in old['material'] and 'relation_inquiry' not in intermediate['material']
    q=p['material']['relation_inquiry']
    assert q['inquiry_digest']==relation_prompt_context(e,f)['inquiry_digest']
    assert any(x['individually_possible_jointly_blocked'] for x in q['rows'])
    # Identical local relation terms, activities, and empirical cut, but two
    # hours rather than one make the joint material course feasible.
    # Reconstruct Activity from ordinary dicts rather than MappingProxyType.
    activities=tuple(replace(a,**{k:dict(getattr(a,k)) for k in ('uses','yields','requires','burdens')}) for a in f.rules.values())
    g=Field('modeled institution','larger stock',0,{'hours':2},activities)
    ee=_episode(g,('care',),(),(),(),{'care':('child',(('care',),))},relations=e.relations)
    z=prompt(ee,g)
    assert p['empirical']==z['empirical']
    assert q['inquiry_digest']!=z['material']['relation_inquiry']['inquiry_digest']
    assert not any(x['individually_possible_jointly_blocked'] for x in z['material']['relation_inquiry']['rows'])
