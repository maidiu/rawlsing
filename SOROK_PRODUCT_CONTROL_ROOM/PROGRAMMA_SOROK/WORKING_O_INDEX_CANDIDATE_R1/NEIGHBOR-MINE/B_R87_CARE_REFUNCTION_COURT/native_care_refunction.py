"""Native acquired care, actual contradictory encounter, optional suspension and renewal."""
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
    phase='first';revision_offers=[];last_offer=[];care_elections=[];practice_ref=None
    def policy(t,p):
        if t=='expression':return {'task':t,'surface':'Ordinary life.'}
        if t=='development':
            if p['actor']['id']!='mother':return {'task':t,'candidates':[]}
            if phase=='second':
                q,=p['historically_possible_care_practices'];return {'task':t,'candidates':[q]}
            if phase in ('impose','interrupt','renew_one','renew_two'):
                rows=deepcopy(p.get('historically_possible_care_practice_revisions',[]));revision_offers.append([phase,rows])
                if phase=='impose' and mode!='foreign':
                    q,=[q for q in rows if q['revision_mode']=='SUSPEND_PARTICULAR_RECRUITMENT'];q['interpretive_hypothesis']='This encounter changes the significance of my earlier care.'
                    if mode=='forged':q['basis']['recipient_ref']='third'
                    if mode!='decline_revision':return {'task':t,'candidates':[q]}
                if phase=='renew_two' and mode in ('reopen','retain_suspended'):
                    q,=[q for q in rows if q['revision_mode']=='REOPEN_PARTICULAR_RECRUITMENT'];q['interpretive_hypothesis']='My renewed activity changes this relation without erasing the earlier contradiction.'
                    if mode=='reopen':return {'task':t,'candidates':[q]}
            return {'task':t,'candidates':[]}
        require(t=='actor_attempt',t)
        if p['actor']['id']!='mother':return {'task':t,'action':'WAIT'}
        rows=[q for q in p['practical_options'] if q['operation']=='CARE']
        if phase=='first':
            q,=[q for q in rows if q.get('project_id')=='care' and q['world_request']['addressed_party_ref']=='nadia'];return {'task':t,'practical_option_id':q['option_id']}
        if phase in ('one','second','renew_one','renew_two'):
            q,=[q for q in rows if q.get('project_id') is None and q.get('binding_status')=='UNATTRIBUTED_OPERATION'];care_elections.append([phase,q['option_id']]);return {'task':t,'practical_option_id':q['option_id']}
        if phase=='later':
            choices=[q for q in rows if q.get('practice_ref')==practice_ref];last_offer.extend(deepcopy(choices))
            require(len(choices)==int(mode in ('reopen','decline_revision','foreign')),('later offer',mode,choices))
            if choices:return {'task':t,'practical_option_id':choices[0]['option_id']}
        return {'task':t,'action':'WAIT'}
    svc=ValidatingSemanticService(CallbackLLMProvider(policy))
    with TemporaryDirectory() as d:
        db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=svc);w,people=mobility_world();next(q for q in people if q['id']=='nadia')['body']['comfort']=.10
        for ref in ('other','third'):
            o=adult(ref,ref,'home');o['body']['comfort']=.10;people.append(o)
        for site in ('home','workshop'):w['sites'][site]['ordinary_environment']={'source_ref':'care visibility '+site,'origin_clock':0,'phases':[{'ticks':24,'light':'lit','sound_path':'audible'},{'ticks':24,'light':'dark','sound_path':'audible'}]}
        r.ledger.initialize(w,people)
        def snap():return deepcopy((r.ledger.world()[1],r.ledger.actors(),r.ledger.events()))
        def own(a='mother'):return r.ledger.actor(a)[1]
        def step(a,op=None,target=None,obj=None):
            x=r.step(a,requested_action=op,target=target,object_ref=obj);require(x['status']=='PERFORMED',('actual operation',a,op,x));return x
        step('nadia','SIGNAL','mother');phase='travel';step('father','MOVE',obj='home');step('father','CARRY_CHILD','nadia','workshop')
        phase='one';step('other','SIGNAL','mother');phase='second';step('other','SIGNAL','mother');practice,=own()['care_practical_commitments'];practice_ref=practice['id'];origin=deepcopy(practice)
        phase='impose';before=snap();err=None
        try:step('third' if mode=='foreign' else 'other','IMPOSE','mother')
        except ValueError as e:err=str(e)
        if mode=='forged':
            require(err=='CARE_PRACTICE_REVISION_UNQUALIFIED' and snap()==before,('forged atomic',err));require(r.verify()['valid'],'ledger');r.close();return {'mode':mode,'error':err,'atomic':True,'revision_offers':revision_offers}
        require(err is None,('unexpected',err));after_impose=snap();cur=own()['care_practical_commitments'][0];suspended=mode not in ('decline_revision','foreign')
        require(bool(cur.get('revisions'))==suspended,'optional suspension');require(all(cur.get(k)==v for k,v in origin.items()),'original practice preserved')
        require(bool(revision_offers[-1][1])==(mode!='foreign'),'particular adverse source')
        def read():
            a=own();w=r.ledger.world()[1];return [q for o in compose(materialize(a,w),actor_access(a,w)).candidate_actions for q in o.get('practical_alternatives',[]) if q.get('practice_ref')==practice_ref]
        require(len(read())==int(not suspended),'suspension availability')
        phase='rest';step('mother','REST');phase='renew_one';step('other','SIGNAL','mother');require(not revision_offers[-1][1],'one renewal not sufficient')
        if mode=='interrupted':phase='interrupt';step('other','IMPOSE','mother')
        phase='rest';step('mother','REST');phase='renew_two';step('other','SIGNAL','mother');require(bool(revision_offers[-1][1])==(mode in ('reopen','retain_suspended')),'two renewed courses after most recent adverse')
        after_renew=snap();current=own()['care_practical_commitments'][0];require(all(current.get(k)==v for k,v in origin.items()),'origin retained after renewal')
        phase='later';x=step('mother');require(x['attempt']==('CARE' if mode in ('reopen','decline_revision','foreign') else 'WAIT'),'own later choice');end=snap();require(r.verify()['valid'],'ledger');r.close();r=ConstitutiveRuntime(db,semantic=svc);require(snap()==end and r.verify()['valid'],'cold');r.close()
        return {'mode':mode,'origin':origin,'revision_offers':revision_offers,'after_impose_world':digest(after_impose[0]),'after_renew_world':digest(after_renew[0]),'after_renew_bodies':{a:after_renew[1][a]['body'] for a in ('mother','other')},'current':current,'later_action':x['attempt'],'last_offer':last_offer,'last_public':end[0]['public_history'][-1],'last_body':end[1]['other']['body'],'elections':care_elections}

if __name__=='__main__':
    arms=[arm(m) for m in ('reopen','retain_suspended','decline_revision','foreign','interrupted','forged')]
    require(arms[0]['after_impose_world']==arms[1]['after_impose_world']==arms[2]['after_impose_world'],'matched material adverse')
    require(arms[0]['after_renew_world']==arms[1]['after_renew_world']==arms[2]['after_renew_world'],'matched material renewal')
    print(json.dumps({'arms':arms,'native_arms':len(arms)},sort_keys=True,separators=(',',':')))
