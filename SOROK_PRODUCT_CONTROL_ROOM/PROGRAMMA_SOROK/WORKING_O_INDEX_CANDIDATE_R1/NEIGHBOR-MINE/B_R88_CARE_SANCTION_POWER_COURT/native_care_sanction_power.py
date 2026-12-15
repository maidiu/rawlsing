"""Actual paid institutional sanction received by a prior caregiver; paired sourcewise court."""
import json,sys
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

def arm(site,decision,source='other'):
    phase='first';offers=[];observed=[];practice_ref=None;later=[]
    def policy(t,p):
        if t=='expression':return {'task':t,'surface':'Ordinary life.'}
        if t=='development':
            if p['actor']['id']=='mother':
                if phase=='second':
                    q,=p['historically_possible_care_practices'];return {'task':t,'candidates':[q]}
                if phase=='witness':
                    rows=deepcopy(p.get('historically_possible_care_practice_revisions',[]));offers.extend(rows);observed.append(deepcopy(p['experience']))
                    if rows and decision!='decline':
                        q,=[q for q in rows if q['revision_mode']==decision];q['interpretive_hypothesis']='I encountered this person acting against another.';return {'task':t,'candidates':[q]}
            return {'task':t,'candidates':[]}
        require(t=='actor_attempt',t)
        if p['actor']['id']!='mother':return {'task':t,'action':'WAIT'}
        rows=[q for q in p['practical_options'] if q['operation']=='CARE']
        if phase=='first':
            q,=[q for q in rows if q.get('project_id')=='care' and q['world_request']['addressed_party_ref']=='nadia'];return {'task':t,'practical_option_id':q['option_id']}
        if phase in ('one','second'):
            q,=[q for q in rows if q.get('project_id') is None and q.get('binding_status')=='UNATTRIBUTED_OPERATION'];return {'task':t,'practical_option_id':q['option_id']}
        if phase=='later':
            rows=[q for q in rows if q.get('practice_ref')==practice_ref];later.extend(deepcopy(rows))
            if rows:return {'task':t,'practical_option_id':rows[0]['option_id']}
        return {'task':t,'action':'WAIT'}
    svc=ValidatingSemanticService(CallbackLLMProvider(policy))
    with TemporaryDirectory() as d:
        db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=svc);w,people=mobility_world();next(q for q in people if q['id']=='nadia')['body']['comfort']=.10
        for ref in ('other','third','fourth'):
            o=adult(ref,ref,'home');o['body']['comfort']=.10;people.append(o)
        for loc in ('home','workshop'):w['sites'][loc]['ordinary_environment']={'source_ref':'care visibility '+loc,'origin_clock':0,'phases':[{'ticks':24,'light':'lit','sound_path':'audible'},{'ticks':24,'light':'dark','sound_path':'audible'}]}
        w['sites']['workshop'].update(shared_household_food=True,provisioning_rule='PROPORTIONAL_DECLARED_CLAIMS_R1')
        for ref in ('other','fourth'):
            w['accounts'][ref]=5.;w['holdings'][ref]={'food':2.}
        r.ledger.initialize(w,people)
        def own():return r.ledger.actor('mother')[1]
        def world():return r.ledger.world()[1]
        def snap():return deepcopy((world(),r.ledger.actors(),r.ledger.events()))
        def step(a,op=None,target=None,obj=None):
            q=r.step(a,requested_action=op,target=target,object_ref=obj);require(q['status']=='PERFORMED',('actual',a,op,q));return q
        step('nadia','SIGNAL','mother');phase='travel';step('father','MOVE',obj='home');step('father','CARRY_CHILD','nadia','workshop')
        phase='one';step('other','SIGNAL','mother');phase='second';step('other','SIGNAL','mother');practice,=own()['care_practical_commitments'];practice_ref=practice['id'];origin=deepcopy(practice)
        if site=='workshop':
            phase='travel'
            for a in ('mother','other','third','fourth'):step(a,'MOVE',obj='workshop')
        if site=='absent':phase='travel';step('mother','MOVE',obj='workshop')
        sanction_site='home' if site=='absent' else site
        phase='institution';registered=r.register_sourcefree_pantry_concession({'grade':'EXPLICIT_SOURCEFREE_INSTITUTIONAL_SCENARIO','site':sanction_site,'possible_controller':source,'eligible_petitioners':['third','fourth' if source=='other' else 'other'],'source_ref':'explicit court concession'})
        step(source,'INSPECT',obj=registered['notice_ref']);step(source,'INSTALL_PANTRY_GATE')
        phase='witness';step(source,'SANCTION_PANTRY_ACCESS','third');after=snap();row=own()['care_practical_commitments'][0];require(all(row.get(k)==v for k,v in origin.items()),'origin preserved')
        if site!='absent':
            require(len(observed)==1,'actual observer development')
            e=observed[0];signs=[q for q in e['perceived_cues'] if q.get('kind')=='performed_sanction_pantry_access' and q.get('source_actor')==source]
            require(len(signs)==1 and signs[0].get('actor_accessible_target_ref') is None,'actual outward sanction, no identifiable subject')
            require(not e.get('participated'),'not personally targeted or participant')
            require(all('third'!=q.get('actor_accessible_target_ref') for q in signs),'no victim identity from sanction')
        else:require(not observed,'absent mother no encounter')
        payments=world()['enforcement_payments'];require([q['amount'] for q in payments]==[1.,2.] and world()['accounts'][source]==2.,'actual separate financed material transfers')
        board=world()['institutions'][world()['sites'][sanction_site]['food_access_authority']];require(board['r18_sanctions'][-1]['subject']=='third','objective particular sanction retained')
        phase='later';x=step('mother');end=snap();require(r.verify()['valid'],'ledger');r.close();r=ConstitutiveRuntime(db,semantic=svc);require(snap()==end and r.verify()['valid'],'cold');r.close()
        return {'site':site,'decision':decision,'source':source,'offers':offers,'observed':observed,'after_world':digest(after[0]),'practice':row,'later_action':x['attempt'],'later_offer':later,'last_public':end[0]['public_history'][-1],'payments':payments,'objective_sanction':board['r18_sanctions'][-1]}

if __name__=='__main__':
    arms=[arm(s,d) for s in ('home','workshop') for d in ('KEEP_CONTRADICTORY_RECRUITMENT','SUSPEND_PARTICULAR_RECRUITMENT','decline')]+[arm('workshop','decline','fourth'),arm('absent','decline')]
    variant='--variant' in sys.argv
    expected=['KEEP_CONTRADICTORY_RECRUITMENT','SUSPEND_PARTICULAR_RECRUITMENT']
    for a in arms:
        qualified=a['source']=='other' and (a['site']=='home' or (variant and a['site']=='workshop'))
        require([q['revision_mode'] for q in a['offers']]==(expected if qualified else []),'witness qualification')
        require(a['later_action']==('WAIT' if a['site']=='absent' or (qualified and a['decision']==expected[1]) else 'CARE'),'later own election')
        annotated=bool(a['later_offer'] and a['later_offer'][0].get('care_contradictions_analytic_only'))
        require(annotated==(qualified and a['decision']==expected[0]),'actual opposed history packet')
        for q in a['offers']:
            require(q['basis']['formation_source']=='WITNESSED_POWER_OF_CARE_RECIPIENT' and q['basis']['received_power_sign']['sanction_subject']=='NOT_ESTABLISHED_BY_RECEIVED_SIGN' and 'visible_target_ref' not in q['basis']['received_power_sign'],'actual witness source')
    require(arms[0]['after_world']==arms[1]['after_world']==arms[2]['after_world'],'home world matched')
    require(arms[3]['after_world']==arms[4]['after_world']==arms[5]['after_world'],'workshop world matched')
    print(json.dumps({'arms':arms,'native_arms':len(arms)},sort_keys=True,separators=(',',':')))
