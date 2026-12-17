"""Actual structural/material comparison -> new C170 formations -> C173 history.
Generated exercise; no source or actor authority, no actual model provider.
"""
from dataclasses import replace
import json
from C115_BECOMING_FORMATIONS import canonical,episode_id
from C124_FORWARD_RECIPIENT import replay
from C168_MATERIAL_EVIDENCE_BINDING import Plan
from C170_MATERIAL_SEMANTIC_ORIGINATION import originate,receive
from C173_MATERIAL_HISTORY_CONTINUATION import Context,Frontier,prepare_frontier,extend
from C176_HETEROGENEOUS_FORMATION_CONTEXT import ScienceContext
from B156_OBSERVATION_CONTINUATION import start
from test_B155_OBSERVATION_SCIENCE import fixture as science_fixture
from C178_STRUCTURAL_MATERIAL_COMPARISON import compare
from C179_STRUCTURAL_FORMATION_CONTEXT import StructuralContext
from test_C178_ACTUAL_STRUCTURAL_MATERIAL_COMPARISON import joint_fixture


def test_actual_contextual_frontier_guides_new_practices_and_retains_history():
    planned,record,fabric,comparison,sa,ma=joint_fixture()
    report=compare(planned,record,fabric,comparison,scientific_admitted=sa,admitted=ma)
    bad=next(x for x in report['cases'] if x['cells'][0][2] is False)
    history=comparison.bindings[0].demand.history
    _,pairs=replay(history,admitted=ma)
    parent,field=next((e,f) for e,f in pairs if episode_id(e)==bad['episode'])
    material_plan=Plan(fabric.snapshot_digest,episode_id(parent),field.scope,())
    structural=StructuralContext(episode_id(parent),field.scope,record,planned,comparison,
                                 'independent generated comparison for reconstruction')
    _,_,_,theory,_=science_fixture()
    science_record=start(record.inquiry.inquiry,fabric,lambda _:canonical(theory),admitted=sa)
    science=ScienceContext(episode_id(parent),field.scope,(science_record,),
                           'independent generated scientific contextual correspondence')
    nominated=Context(episode_id(parent),'joint scientific and structural context',science,structural)
    frontier=Frontier(history,(material_plan,),'Propose material reconstruction after obstruction',contexts=(nominated,))
    admitted=(*ma,*sa,record,parent,material_plan,structural,science,nominated,frontier)
    opportunities=prepare_frontier(fabric,frontier,admitted=admitted)['opportunities']
    request=next(o.request for o in opportunities if o.parent_id==episode_id(parent))
    assert any(o.state=='UNSEARCHED_NO_MATERIAL_REQUEST' for o in opportunities)
    def callback(prompt):
        p=json.loads(prompt);c=p['structural_context']
        assert c['cells'][0]['modeled_value'] is False and c['rivals'][0]['status']=='JOINT_MODELED_CONTRADICTION'
        assert c['sibling_episodes'] and 'historical_challenges' in p
        assert p['scientific_context']['record']==science_record.identity
        assert p['scientific_context']['assessment']['rivals'][0][1]=='CONFLICTED'
        assert not p['independently_admitted_observations']
        def edit(reverse):
            def activity(k,offset,parties,uses,yields):
                return dict(key=k,offset=offset,parties=parties,veto=[],uses=uses,yields=yields,
                            requires={},burdens={'worker':1},excludes=[])
            uses={'voucher':1};credits={'voucher':1}
            work=activity('labor',1 if reverse else 0,['worker'],{},credits)
            care=activity('care',0 if reverse else 1,['worker','household:child'],uses,{})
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
