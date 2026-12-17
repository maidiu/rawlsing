"""Actual owner integration proposal; NOT_RUN in the controlled environment."""
from dataclasses import replace
import json
from C115_BECOMING_FORMATIONS import canonical,episode_id
from C124_FORWARD_RECIPIENT import replay
from C168_MATERIAL_EVIDENCE_BINDING import Plan
from C170_MATERIAL_SEMANTIC_ORIGINATION import originate,receive
from C173_MATERIAL_HISTORY_CONTINUATION import Context,Frontier,prepare_frontier,extend
from UNIVERSAL_EVIDENCE_INTERFACE import EvidenceFabric
from UNIVERSAL_STRUCTURAL_EXPLANATION import StructuralAccount,Equation
from C188_MATERIAL_TRAJECTORY_COMPARISON import Cell,Mapping,Rival,Inquiry
from C193_TEMPORAL_FORMATION_CONTEXT import TemporalContext
from test_C124_FORWARD_RECIPIENT import material


def test_actual_temporal_contradiction_recruits_material_reconstruction():
    history,admitted,_=material(resolved=True)
    family,pairs=replay(history,admitted=admitted)
    root=next(e for e in family.levels[0] if episode_id(e)==history.stages[0].parent_id)
    parent,field=next((e,f) for e,f in pairs if 'work-care' not in e.attained)
    times=('prior','continuation')
    cells=tuple(Cell(t,t,'attained',None,'exact modeled provision correspondence') for t in times)
    def meanings(episodes):
        return tuple(sorted({(canonical(e.attained),canonical(int('work-care' in e.attained))) for e in episodes}))
    maps=(Mapping('prior','provision',meanings((root,)),'generated binding'),
          Mapping('continuation','provision',meanings(tuple(e for e,_ in pairs)),'generated binding'))
    domains=(('reserve',(0,1)),('switch',(0,1)),('provision',(0,1)))
    accounts=tuple(StructuralAccount(name,domains,(Equation('provision',(var,),(((0,),0),((1,),1))),))
                   for name,var in (('persistent','reserve'),('switch-dependent','switch')))
    rivals=tuple(Rival(a,('reserve',),(('prior','provision','1'),),(('continuation','switch','0'),),maps,'generated structural premise') for a in accounts)
    q=Inquiry(history,times,cells,rivals,'generated owner comparison')
    fabric=EvidenceFabric.empty()
    plan=Plan(fabric.snapshot_digest,episode_id(parent),field.scope,())
    context=TemporalContext(episode_id(parent),field.scope,q,'independent generated reconstruction premise')
    nominated=Context(episode_id(parent),'temporal reconstruction',structural=context)
    frontier=Frontier(history,(plan,),'Reconstruct after temporal contradiction',contexts=(nominated,))
    admitted=(*admitted,*cells,*maps,*accounts,*rivals,q,parent,plan,context,nominated,frontier)
    opportunities=prepare_frontier(fabric,frontier,admitted=admitted)['opportunities']
    request=next(o.request for o in opportunities if o.parent_id==episode_id(parent))
    def callback(prompt):
        c=json.loads(prompt)['structural_context']
        assert c['rivals'][0]['state']=='WHOLE_PATH_MODELED_CONTRADICTION'
        assert c['rivals'][1]['state']=='COMPATIBLE_WHOLE_PATH_WITNESS'
        assert c['sibling_episodes']
        def edit(reverse):
            def activity(k,offset,parties,uses,yields):
                return dict(key=k,offset=offset,parties=parties,veto=[],uses=uses,yields=yields,
                            requires={},burdens={'worker':1},excludes=[])
            work=activity('labor',1 if reverse else 0,['worker'],{},{'voucher':1})
            care=activity('care',0 if reverse else 1,['worker','household:child'],{'voucher':1},{})
            return dict(account='generated reconstructed material dependence',carry=[],retire=list(field.rules),
                        additions=[work,care],new_resources=[],
                        claims={k:dict(bearer=b,alternatives=[list(path) for path in paths]) for k,b,paths in parent.claims},
                        trigger=dict(occurred=[],missing=[],stock_min={},lifetime_burden_min={},repetitions={},needs_met=[],needs_unmet=[],relations_exercised=[]),
                        relations=[dict(key='work-care-link',kind='locally constructed reproductive dependency',bearers=['worker','household:child'],controllers=[],activities=['labor','care'],resources=['voucher'])],
                        lineage=[dict(before=[r[0] for r in parent.relations],after=['work-care-link'],account='explicit generated reorganization')])
        return canonical(dict(formations=[dict(name='work first',edit=edit(False)),dict(name='care first',edit=edit(True))]))
    admitted+=(request,)
    conjecture=originate(parent,field,fabric,request,callback,admitted=admitted)
    accepted=tuple(replace(p,warrant='independent generated material edit') for _,p in conjecture.alternatives)
    admitted+=(conjecture,*accepted)
    inquiry=receive(parent,field,fabric,conjecture,accepted,admitted=admitted)
    result=extend(fabric,frontier,conjecture,accepted,admitted=(*admitted,inquiry))
    assert result['candidate_history'].stages[:-1]==history.stages
    assert result['candidate_history'].stages[-1]==result['stage']
    assert result['selected'] is result['issued'] is result['actual_history'] is None
