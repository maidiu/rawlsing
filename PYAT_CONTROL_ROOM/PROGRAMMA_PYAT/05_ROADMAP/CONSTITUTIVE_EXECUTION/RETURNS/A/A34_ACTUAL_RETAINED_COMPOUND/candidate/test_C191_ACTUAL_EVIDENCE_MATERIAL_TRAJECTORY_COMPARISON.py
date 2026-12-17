"""Actual C124/D37/D63/C190 retained source integration, NOT_RUN by C191 author."""
from C115_BECOMING_FORMATIONS import episode_id
from C124_FORWARD_RECIPIENT import replay
from UNIVERSAL_EVIDENCE_INTERFACE import Entity,Source,Bundle,EvidenceFabric,observe,canonical
from UNIVERSAL_STRUCTURAL_EXPLANATION import StructuralAccount,Equation,TemporalStage,TemporalCoordinate as C,TemporalTransition as T,StructuralEvidenceBinding
from C188_MATERIAL_TRAJECTORY_COMPARISON import Cell,Mapping,TemporalRival,Inquiry
from C191_EVIDENCE_MATERIAL_TRAJECTORY_COMPARISON import Correspondence,RivalBinding,Request,Approval,prepare,read
from test_C124_FORWARD_RECIPIENT import material


def test_actual_retained_evidence_conditions_material_rivals():
    h,ad,_=material(resolved=True)
    family,pairs=replay(h,admitted=ad)
    root=next(e for e in family.levels[0] if episode_id(e)==h.stages[0].parent_id)
    terminals=tuple(e for e,_ in pairs)
    assert 'work-care' in root.attained and {int('work-care' in e.attained) for e in terminals}=={0,1}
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
    rivals=tuple(TemporalRival(n,stages,(t,),(),(),maps,'generated structural premise')
                 for n,t in (('reproduce',copy),('invert',inverse)))
    q=Inquiry(h,times,cells,rivals,'actual owner temporal comparison')
    e=Entity('institution','generated');s=Source('archive','v1','generated:record','fixture-pin','generated-only')
    b=Bundle('generated',s,(observe('provision-state',e,'available',s,'row:1',at='earlier-period'),))
    fabric=EvidenceFabric.empty().admit(b)
    binding=StructuralEvidenceBinding('source-cell',e,'provision-state','earlier-period',modes=('OBSERVED',))
    c=Correspondence('source-cell','prior','provision',((canonical('available'),'1'),),'independent generated correspondence')
    plans=tuple(RivalBinding(r,(c,),'generated cross-rival qualification') for r in rivals)
    req=Request(q,fabric.snapshot_digest,(binding,),plans,'generated source qualification')
    ad=(*ad,*cells,*maps,local,*stages,copy,inverse,*rivals,q,fabric,binding,c,*plans,req)
    p=prepare(fabric,req,admitted=ad)
    assert p.state=='ASSERTED_EVIDENCE_BACKGROUND'
    assert p.projection.resolutions[0].retained_records[0][0]==b.id
    x=read(fabric,p,admitted=(*ad,p,p.inquiry,*p.inquiry.rivals,Approval(p,'generated exact preparation approval')))
    for i,r in enumerate(x['comparison']['rivals']):
        for row in r['paths']:
            attained='work-care' in next(e for e in terminals if episode_id(e)==row['episode']).attained
            assert (row['state']=='COMPATIBLE_WHOLE_PATH_WITNESS')==(attained if i==0 else not attained)
    assert x['actual_history'] is x['selected'] is x['probability'] is None
