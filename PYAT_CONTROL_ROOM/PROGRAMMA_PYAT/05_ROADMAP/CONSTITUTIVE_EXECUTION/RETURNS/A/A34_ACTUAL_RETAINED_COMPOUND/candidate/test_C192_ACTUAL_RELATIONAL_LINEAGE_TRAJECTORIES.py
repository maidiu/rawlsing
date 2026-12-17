"""Actual C124/C115/D63 lineage projection court, NOT_RUN by C192 author."""
from dataclasses import replace
from C115_BECOMING_FORMATIONS import episode_id,compile_lineage
from C124_FORWARD_RECIPIENT import replay
from UNIVERSAL_EVIDENCE_INTERFACE import canonical
from UNIVERSAL_STRUCTURAL_EXPLANATION import StructuralAccount,Equation
from C188_MATERIAL_TRAJECTORY_COMPARISON import Cell,LineageCell,Mapping,Rival,Inquiry,read,_lineage_profile
from test_C124_FORWARD_RECIPIENT import material


def test_actual_material_replay_projects_local_multi_bearer_relations():
    h,ad,_=material(resolved=True)
    family,pairs=replay(h,admitted=ad)
    root=next(e for e in family.levels[0] if episode_id(e)==h.stages[0].parent_id)
    terminals=tuple(e for e,_ in pairs)
    assert all(any(r[0]=='work-care-link' for r in e.relations) for e in terminals)
    cells=(Cell('prior','prior','attained',None,'generated modeled provision'),
           LineageCell('relation','continuation','continuation','work-care-link','count','explicit relation anchor'))
    maps=(Mapping('prior','provision',((canonical(root.attained),'1'),),'generated meaning'),
          Mapping('relation','provision',(('1','1'),),'generated meaning'))
    domains=(('reserve',(0,1)),('provision',(0,1)))
    accounts=tuple(StructuralAccount(n,domains,(Equation('provision',('reserve',),table),))
        for n,table in (('copy',(((0,),0),((1,),1))),('invert',(((0,),1),((1,),0)))))
    rivals=tuple(Rival(a,('reserve',),(('prior','provision','1'),),(('continuation','reserve','0'),),maps,'generated rival') for a in accounts)
    q=Inquiry(h,('prior','continuation'),cells,rivals,'actual relation census')
    x=read(q,admitted=(*ad,*cells,*maps,*accounts,*rivals,q))
    assert all(v==('1','1') or v==(canonical(root.attained),'1') for _,v in x['profiles'])
    assert all(a['descendants'][0][2]==('worker','household:child') for _,_,a in x['lineage_audit'])
    assert x['actual_history'] is x['selected'] is x['probability'] is None


def test_actual_lineage_owner_rejects_identity_rebirth_as_continuity():
    h,ad,_=material(resolved=True);_,pairs=replay(h,admitted=ad)
    anchor=pairs[0][0];row=next(r for r in anchor.relations if r[0]=='work-care-link')
    split=(('part-a',*row[1:]),('part-b',*row[1:]))
    lineage=compile_lineage(anchor.relations,split,[dict(before=[row[0]],after=['part-a','part-b'],account='generated split')])
    mid=replace(anchor,relations=split,lineage=lineage)
    after=(row,)
    lineage2=compile_lineage(split,after,[dict(before=['part-a','part-b'],after=[],account='generated dissolution'),
                                        dict(before=[],after=[row[0]],account='unrelated generated emergence')])
    end=replace(mid,relations=after,lineage=lineage2)
    c=LineageCell('lineage','end','anchor',row[0],'count','explicit generated anchor')
    token,audit=_lineage_profile((anchor,mid,end),c,{'anchor':0,'mid':1,'end':2})
    assert token=='0' and audit['state']=='DISSOLVED_IN_MODELED_HISTORY'
