"""Actual C124 material/structural route: requires C187 and D64 owner tuple."""
from C115_BECOMING_FORMATIONS import episode_id
from C124_FORWARD_RECIPIENT import replay
from UNIVERSAL_EVIDENCE_INTERFACE import canonical
from UNIVERSAL_STRUCTURAL_EXPLANATION import StructuralAccount,Equation
from C188_MATERIAL_TRAJECTORY_COMPARISON import Cell,Mapping,Rival,Inquiry,read
from test_C124_FORWARD_RECIPIENT import material


def test_actual_material_route_separates_persistent_and_intervened_explanations():
    history,admitted,_=material(resolved=True)
    family,pairs=replay(history,admitted=admitted)
    root=next(e for e in family.levels[0] if episode_id(e)==history.stages[0].parent_id)
    assert 'work-care' in root.attained
    terminals=tuple(e for e,_ in pairs)
    assert {int('work-care' in e.attained) for e in terminals}=={0,1}
    times=('prior','continuation')
    cells=tuple(Cell(t,t,'attained',None,'exact modeled provision correspondence') for t in times)
    def meanings(episodes):
        return tuple(sorted({(canonical(e.attained),canonical(int('work-care' in e.attained))) for e in episodes}))
    maps=(Mapping('prior','provision',meanings((root,)),'generated binding'),
          Mapping('continuation','provision',meanings(terminals),'generated binding'))
    domains=(('reserve',(0,1)),('switch',(0,1)),('provision',(0,1)))
    accounts=tuple(StructuralAccount(name,domains,(Equation('provision',(var,),(((0,),0),((1,),1))),))
                   for name,var in (('persistent','reserve'),('switch-dependent','switch')))
    rivals=tuple(Rival(a,('reserve',),(('prior','provision','1'),),(('continuation','switch','0'),),maps,'generated structural premise') for a in accounts)
    q=Inquiry(history,times,cells,rivals,'actual owner model comparison')
    out=read(q,admitted=(*admitted,*cells,*maps,*accounts,*rivals,q))
    assert out['state']=='COMPLETE_BOUNDED_MATERIAL_TRAJECTORY_COMPARISON'
    assert {e for e,_ in out['paths']}=={episode_id(e) for e in terminals}
    assert all(route[0]==root for _,route in out['paths'])
    for i,r in enumerate(out['rivals']):
        for row in r['paths']:
            attained='work-care' in next(e for e in terminals if episode_id(e)==row['episode']).attained
            assert (row['state']=='COMPATIBLE_WHOLE_PATH_WITNESS')==(attained if i==0 else not attained)
    assert out['actual_history'] is out['selected'] is out['probability'] is None
