"""Actual acquired care across places and actual local contradiction qualification."""
import json
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from um_sorok_organism.types import adult,digest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import compose,materialize,actor_access
from test_h39_m2_dependent_mobility import mobility_world

def require(test,label):
    if not test:raise RuntimeError(label)

def arm(mode):
    phase='first';revision_offers=[];practice_ref=None;after=[]
    def policy(t,p):
        if t=='expression':return {'task':t,'surface':'Ordinary life.'}
        if t=='development':
            if p['actor']['id']=='mother':
                if phase=='second':
                    q,=p['historically_possible_care_practices'];return {'task':t,'candidates':[q]}
                if phase.startswith('impose'):
                    rows=deepcopy(p.get('historically_possible_care_practice_revisions',[]));revision_offers.append([phase,rows])
                    if rows:
                        q,=rows;q['interpretive_hypothesis']='This actual encounter changes the significance of earlier care.';return {'task':t,'candidates':[q]}
            return {'task':t,'candidates':[]}
        require(t=='actor_attempt',t)
        if p['actor']['id']!='mother':return {'task':t,'action':'WAIT'}
        rows=[q for q in p['practical_options'] if q['operation']=='CARE']
        if phase=='first':
            q,=[q for q in rows if q.get('project_id')=='care' and q['world_request']['addressed_party_ref']=='nadia'];return {'task':t,'practical_option_id':q['option_id']}
        if phase in ('one','second'):
            q,=[q for q in rows if q.get('project_id') is None and q.get('binding_status')=='UNATTRIBUTED_OPERATION'];return {'task':t,'practical_option_id':q['option_id']}
        if phase=='later':
            rows=[q for q in rows if q.get('practice_ref')==practice_ref]
            if rows:return {'task':t,'practical_option_id':rows[0]['option_id']}
        return {'task':t,'action':'WAIT'}
    svc=ValidatingSemanticService(CallbackLLMProvider(policy))
    with TemporaryDirectory() as d:
        db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=svc);w,people=mobility_world();next(q for q in people if q['id']=='nadia')['body']['comfort']=.10
        o=adult('other','Other','home');o['body']['comfort']=.10;people.append(o)
        for site in ('home','workshop'):w['sites'][site]['ordinary_environment']={'source_ref':'care visibility '+site,'origin_clock':0,'phases':[{'ticks':24,'light':'lit','sound_path':'audible'},{'ticks':24,'light':'dark','sound_path':'audible'}]}
        r.ledger.initialize(w,people)
        def own():return r.ledger.actor('mother')[1]
        def world():return r.ledger.world()[1]
        def snap():return deepcopy((world(),r.ledger.actors(),r.ledger.events()))
        def step(a,op=None,target=None,obj=None):
            q=r.step(a,requested_action=op,target=target,object_ref=obj);require(q['status']=='PERFORMED',('actual',a,op,q));return q
        def move_both(site):
            nonlocal phase
            phase='travel';step('mother','MOVE',obj=site);step('other','MOVE',obj=site)
        def read(label):
            a=own();w=world();p=[q for o in compose(materialize(a,w),actor_access(a,w)).candidate_actions for q in o.get('practical_alternatives',[]) if q.get('practice_ref')==practice_ref]
            after.append([label,w['positions']['mother'],len(p)]);return p
        step('nadia','SIGNAL','mother');phase='travel';step('father','MOVE',obj='home');step('father','CARRY_CHILD','nadia','workshop')
        phase='one';step('other','SIGNAL','mother')
        if mode=='mixed_origins':move_both('workshop')
        phase='second';step('other','SIGNAL','mother');practice,=own()['care_practical_commitments'];practice_ref=practice['id'];origin=deepcopy(practice);sources=[q for q in own()['care_contribution_episodes'] if q['id'] in practice['source_contribution_refs']]
        require(len(read('acquired'))==1,'initial available')
        if mode in ('same_origin_moved','suspended_then_move'): 
            if mode=='suspended_then_move':
                phase='impose_home';step('other','IMPOSE','mother');require(not read('home suspension'),'same site suspension')
            move_both('workshop');require(len(read('new site'))==1,'transfer available')
        phase='impose_current';step('other','IMPOSE','mother');read('after adverse')
        if mode in ('mixed_origins','same_origin_moved','suspended_then_move'):
            move_both('home');read('return home')
            phase='impose_return';step('other','IMPOSE','mother');read('after home adverse')
        require(all(own()['care_practical_commitments'][0][k]==v for k,v in origin.items()),'original preserved')
        phase='later';last=step('mother');end=snap();require(r.verify()['valid'],'ledger');r.close();r=ConstitutiveRuntime(db,semantic=svc);require(snap()==end and r.verify()['valid'],'cold');r.close()
        return {'mode':mode,'source_sites':[q['location'] for q in sources],'read_trace':after,'revision_offers':revision_offers,'practice':end[1]['mother']['care_practical_commitments'][0],'later_action':last['attempt'],'last_body':end[1]['other']['body'],'world_digest':digest(end[0])}

if __name__=='__main__':
    arms=[arm(m) for m in ('same_site','same_origin_moved','mixed_origins','suspended_then_move')]
    expected=[(['home','home'],[1,0],[1],'WAIT'),(['home','home'],[1,1,1,1,0],[0,1],'WAIT'),(['home','workshop'],[1,1,1,1],[0,0],'CARE'),(['home','home'],[1,0,1,1,0,0],[1,0,0],'WAIT')]
    actual=[(a['source_sites'],[q[2] for q in a['read_trace']],[len(q) for _,q in a['revision_offers']],a['later_action']) for a in arms]
    require(actual==expected,('cross-site baseline distinction',actual))
    print(json.dumps({'arms':arms,'native_arms':len(arms)},sort_keys=True,separators=(',',':')))
