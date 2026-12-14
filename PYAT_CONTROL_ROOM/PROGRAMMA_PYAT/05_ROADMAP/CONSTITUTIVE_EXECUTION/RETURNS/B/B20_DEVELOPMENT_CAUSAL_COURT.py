"""Detached A19 factorial: material access x semantic abstention.
No owner patch, forced later action, or claim about human causal laws.
"""
from copy import deepcopy
from pathlib import Path
import json
import B16_ADVISORY_COURT as b16
from A18_GENESIS_COURT import packet
from B19_LEDGER_PROCESS_COURT import no_acquisition
from authored_world_handoff import initialize_repertoire_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import HeuristicSemanticProvider, ValidatingSemanticService
from um_sorok_organism.types import blank_world, adult

class InstrumentedPolicy(HeuristicSemanticProvider):
    def __init__(self, policy):
        self.policy=policy; self.proposals=[]; self.takeups=[]
    def propose(self,task,packet):
        out=super().propose(task,packet)
        if task!='development':return out
        # In this specific genetic family the first offered means is the
        # earlier unfinished operation, from possible_contrast_end. A
        # different later operation grounds abstention, not impossibility.
        actual=packet['experience'].get('own_action')
        kept=[]
        for c in out['candidates']:
            if c.get('kind')=='ACQUIRE_GENETIC_POSSIBLE_END' and c.get('genesis_family')=='SENSED_INTERRUPTION_THEN_RELIEF':
                earlier=c['possible_means'][0]
                reject=self.policy=="same-operation" and earlier!=actual
                self.proposals.append(dict(clock=packet['experience']['clock'],earlier=earlier,later=actual,axis=c['relieved_bodily_axis'],witness=c['genesis_witness_ref'],disposition='ABSTAIN' if reject else 'PROPOSE',means=c['possible_means'],object=c['possible_object'],prior=c['prior_unfinished_episode_ref'],relief=c['later_relief_episode_ref']))
                if reject:continue
            if c.get("kind")=="TAKE_UP_POSSIBLE_END":
                end=next(e for e in packet["actor_possible_ends"] if e["id"]==c["possible_end_ref"])
                reject=self.policy=="defer-rest-takeup" and end.get("genesis_family")=="SENSED_INTERRUPTION_THEN_RELIEF" and end.get("relieved_bodily_axis")=="rest"
                self.takeups.append(dict(clock=packet["experience"]["clock"],axis=end.get("relieved_bodily_axis"),origin=end["origin_clock"],disposition="ABSTAIN" if reject else "PROPOSE",ref=end["id"]))
                if reject:continue
            kept.append(c)
        return {**out,'candidates':kept}

def run_case(root,p,dep,access,policy):
    name=f'{access}-{policy}'; provider=InstrumentedPolicy(policy)
    r=ConstitutiveRuntime(str(root/(name+'.sqlite')),semantic=ValidatingSemanticService(provider))
    try:
        initialize_repertoire_world(r.ledger,blank_world(),[adult('worker','Mara')],p,advisory_dependencies=dep)
        initial=deepcopy(r.ledger.world()[1]); rows=[]
        with no_acquisition():
            for i in range(27):
                step=r.step('worker','EAT') if i<3 else r.step('worker')
                a=r.ledger.actor('worker')[1];w=r.ledger.world()[1]
                ev=r.ledger.events()[-1]['envelope']['payload']
                sel=ev['attempt'].get('practical_selection',{}) or {}
                rows.append(dict(clock=w['clock'],action=step['attempt'],status=step['status'],grade=step['selection_grade'],food=w['sites']['home']['food'],selected_project_refs=sel.get('selected_project_refs',[]),ends=[dict(id=e['id'],origin_clock=e['origin_clock'],axis=e.get('relieved_bodily_axis'),object=e['possible_object'],means=e['possible_means'],status=e['status']) for e in a['possible_ends']],projects=[dict(id=x['id'],object=x['object'],means=x['means'],end=x.get('possible_end_ref'),takeup=x.get('takeup_evidence')) for x in a['projects']]))
        assert r.verify()['valid'] and r.verify()['events']==28
        assert all(x['grade']=='ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE' for x in rows[3:])
        return dict(access=access,policy=policy,initial=initial,rows=rows,proposals=provider.proposals,takeups=provider.takeups)
    finally:r.close()

def test_factorial(tmp_path):
    case=b16.setup(tmp_path);out,_,dep=b16.run(case); dep=tuple(dep)
    results={}
    for access in ('admitted','excluded'):
        p=packet(out,dep,access)
        for policy in ('incumbent','same-operation','defer-rest-takeup'):
            v=run_case(tmp_path,p,dep,access,policy)
            results[f'{access}-{policy}']=v
            print(access,policy,'proposals',[(x['clock'],x['earlier'],x['later'],x['axis'],x['disposition']) for x in v['proposals']], 'takeups',[(x['clock'],x['axis'],x['disposition']) for x in v['takeups']], 'later EAT',[x['clock'] for x in v['rows'][3:] if x['action']=='EAT'],'final',len(v['rows'][-1]['ends']),len(v['rows'][-1]['projects']),v['rows'][-1]['food'])
    for access in ('admitted','excluded'):
        a,b,c=(results[f'{access}-{policy}'] for policy in ('incumbent','same-operation','defer-rest-takeup'))
        assert a['initial']==b['initial']==c['initial']
        assert a['rows'][:3]==b['rows'][:3]==c['rows'][:3]
        if access=='admitted':assert a['rows']==b['rows']==c['rows'] and not a['proposals']
    for k,v in results.items():
        assert [x['status'] for x in v['rows'][:3]]==(['PERFORMED']*3 if v['access']=='admitted' else ['BLOCKED','BLOCKED','PERFORMED'])
    a,b,c=(results[f'excluded-{policy}'] for policy in ('incumbent','same-operation','defer-rest-takeup'))
    assert [(x['clock'],x['earlier'],x['later'],x['axis']) for x in a['proposals'][:3]]==[(3,'EAT','EAT','nutrition'),(14,'EAT','REST','rest'),(24,'EAT','REST','rest')]
    assert len({x['prior'] for x in a['proposals'][:3]})==1
    rest=next(x for x in a['rows'][23]['projects'] if 'rest' in x['object'])
    assert a['rows'][24]['action']=='EAT' and a['rows'][24]['selected_project_refs']==[rest['id']]
    nutrition=next(x for x in a['rows'][24]['projects'] if 'nutrition' in x['object'])
    assert all(x['selected_project_refs']==[nutrition['id']] and x['action']=='EAT' for x in a['rows'][25:])
    assert len(a['rows'][-1]['projects'])==3 and len(a['rows'][-1]['ends'])==4
    assert [x['clock'] for x in a['rows'][3:] if x['action']=='EAT']==[25,26,27]
    assert [(x['clock'],x['disposition']) for x in b['proposals']]==[(3,'PROPOSE'),(14,'ABSTAIN'),(24,'ABSTAIN')]
    assert [x['axis'] for x in b['rows'][-1]['ends']]==['nutrition'] and not b['rows'][-1]['projects']
    assert not any(x['action']=='EAT' for x in b['rows'][3:])
    assert c['rows'][:23]==a['rows'][:23]
    assert [x['axis'] for x in c['rows'][-1]['ends']]==['nutrition','rest','rest']
    assert not c['rows'][-1]['projects'] and not any(x['action']=='EAT' for x in c['rows'][3:])
    assert c['takeups']==[dict(clock=24,axis='rest',origin=14,disposition='ABSTAIN',ref=c['rows'][-1]['ends'][1]['id'])]
    assert [v['rows'][-1]['food'] for v in (a,b,c)]==[8,11,11]
    Path(__file__).with_name('B20_DEVELOPMENT_TRACE.json').write_text(json.dumps(results,indent=2)+'\n')
