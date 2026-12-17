"""Actual C124 + D63 temporal composition court, NOT_RUN in author environment."""
from C115_BECOMING_FORMATIONS import episode_id
from C124_FORWARD_RECIPIENT import replay
from UNIVERSAL_EVIDENCE_INTERFACE import canonical
from UNIVERSAL_STRUCTURAL_EXPLANATION import StructuralAccount,Equation,TemporalStage,TemporalCoordinate as C,TemporalTransition as T
from C188_MATERIAL_TRAJECTORY_COMPARISON import Cell,Mapping,TemporalRival,Inquiry,read
from test_C124_FORWARD_RECIPIENT import material


def test_actual_material_route_discriminates_endogenous_temporal_transitions():
    h,ad,_=material(resolved=True)
    family,pairs=replay(h,admitted=ad)
    root=next(e for e in family.levels[0] if episode_id(e)==h.stages[0].parent_id)
    assert 'work-care' in root.attained
    terminals=tuple(e for e,_ in pairs)
    assert {int('work-care' in e.attained) for e in terminals}=={0,1}
    times=('prior','continuation')
    cells=tuple(Cell(t,t,'attained',None,'exact modeled provision correspondence') for t in times)
    def meanings(es):
        return tuple(sorted({(canonical(e.attained),canonical(int('work-care' in e.attained))) for e in es}))
    maps=(Mapping('prior','provision',meanings((root,)),'generated binding'),
          Mapping('continuation','provision',meanings(terminals),'generated binding'))
    local=StructuralAccount('provision',(('reserve',(0,1)),('provision',(0,1))),
                            (Equation('provision',('reserve',),(((0,),0),((1,),1))),))
    stages=tuple(TemporalStage(t,local) for t in times)
    copy=T(C('continuation','reserve'),(C('prior','provision'),),(((0,),0),((1,),1)))
    inverse=T(C('continuation','reserve'),(C('prior','provision'),),(((0,),1),((1,),0)))
    rivals=tuple(TemporalRival(n,stages,(t,),(('prior','provision','1'),),(),maps,'generated structural premise')
                 for n,t in (('reproduce',copy),('invert',inverse)))
    q=Inquiry(h,times,cells,rivals,'actual owner temporal comparison')
    x=read(q,admitted=(*ad,*cells,*maps,local,*stages,copy,inverse,*rivals,q))
    assert x['state']=='COMPLETE_BOUNDED_MATERIAL_TRAJECTORY_COMPARISON'
    assert {e for e,_ in x['paths']}=={episode_id(e) for e in terminals}
    for i,r in enumerate(x['rivals']):
        for row in r['paths']:
            attained='work-care' in next(e for e in terminals if episode_id(e)==row['episode']).attained
            assert (row['state']=='COMPATIBLE_WHOLE_PATH_WITNESS')==(attained if i==0 else not attained)
    assert x['actual_history'] is x['selected'] is x['probability'] is None
