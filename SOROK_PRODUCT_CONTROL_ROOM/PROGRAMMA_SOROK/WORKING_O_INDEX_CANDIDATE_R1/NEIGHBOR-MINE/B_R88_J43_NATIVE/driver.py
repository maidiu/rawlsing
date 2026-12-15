"""Actual care-authority motif acquisition from independent world/received events."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import json,sys
from um_sorok_organism.types import adult,digest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import compose,materialize,actor_access
from um_sorok_organism.relational_metabolism import qualified_motifs
from test_h39_m2_dependent_mobility import mobility_world

def require(test,label):
    if not test:raise RuntimeError(label)

def arm(decision):
    phase='first';offers=[];packets=[];notice=None
    def form(id,content,cues,enable,kind='MEDIATOR',scope=None):
        return {'kind':'ADD_FORM','form':{'id':id,'kind':kind,'content':content,'cues':cues,'enables':enable,**({'scope':scope} if scope else {})}}
    def policy(t,p):
        if t=='expression':return {'task':t,'surface':'Ordinary life.'}
        if t=='development':
            if p['actor']['id']=='mother':
                if phase=='one':return {'task':t,'candidates':[form('caring','This person’s call matters.',['performed_signal','performed_impose','public_notice_visible','performed_feed'],['CARE'])]}
                if phase=='second':
                    q,=p['historically_possible_care_practices'];return {'task':t,'candidates':[q]}
                if phase=='inspect':return {'task':t,'candidates':[form('petition','There is a procedure for shared food.',['public_notice_visible','public_petition'],['SIGN_FOOD_PETITION'],'PRACTICE')]}
                if phase=='blocked':return {'task':t,'candidates':[form('frustrated','I could not feed.',['attempt_not_completed'],[]),form('feeding','I want to feed this person.',['performed_feed','attempt_not_completed','public_notice_visible'],['FEED'],'PRACTICE',{'locations':['home'],'counterpart':'other'}),{'kind':'LINK_FORMS','source':'caring','target':'frustrated','relation':'SUPPORTS','contexts':[]}]}
                if phase=='refunction':
                    rows=[x for x in p.get('historically_possible_care_authority_lifecycle_reorganizations',[]) if x.get('care_authority_refunction_basis',{}).get('target_formation_basis',{}).get('form_ref')=='feeding'];require(len(rows)==1,('refunction offers',rows,p.get('historically_possible_care_authority_lifecycle_reorganizations')));q=deepcopy(rows[0]);q.pop('semantic_hypothesis_required_or_abstain');q['interpretive_hypothesis']='The feeding itself now matters differently.';return {'task':t,'candidates':[q]}
                if phase=='dormancy' or phase=='renewal' and decision!='reconstitute':
                    rows=[x for x in p.get('historically_possible_care_authority_lifecycle_reorganizations',[]) if x.get('care_authority_lifecycle_basis')];want='DORMANT' if phase=='dormancy' else 'ACTIVE';rs=[x for x in rows if x.get('status')==want];require(len(rs)==1,('lifecycle offer',phase,rows));q=deepcopy(rs[0]);q.pop('semantic_hypothesis_required_or_abstain');q['interpretive_hypothesis']='I may now experience this concern differently.';return {'task':t,'candidates':[q] if phase=='dormancy' and decision!='reconstitute' or phase=='renewal' and decision in ('renew','renew_scope') else []}
                if phase=='scope_change' and decision=='renew_scope':return {'task':t,'candidates':[{'kind':'CHANGE_RECRUITMENT_SCOPE','form_id':'local_feeding','new_scope':{'locations':['home'],'counterpart':'fourth'}}]}
                if phase=='local_feed1':return {'task':t,'candidates':[form('local_feeding','Feed a different person with food I hold.',['performed_feed','attempt_not_completed'],['FEED'],'PRACTICE',{'locations':['workshop'],'counterpart':'fourth'})]}
                if phase=='local_feed2':
                    rows=[x for x in p.get('historically_possible_care_authority_lifecycle_reorganizations',[]) if x.get('care_authority_refunction_basis',{}).get('target_formation_basis',{}).get('form_ref')=='local_feeding'];require(len(rows)==2,('local relocation offers',rows,p.get('historically_possible_care_authority_lifecycle_reorganizations')));q,=[deepcopy(x) for x in rows if ('cue_reconstitution' in x['care_authority_refunction_basis'])==(decision in ('reconstitute','forged','dormant','decline_renewal','renew','renew_scope'))];q.pop('semantic_hypothesis_required_or_abstain');q['interpretive_hypothesis']='The care now has this local particular meaning.';
                    if decision=='forged':q['care_authority_refunction_basis']['cue_reconstitution']['new_cue_terms']=['unreceived_invention']
                    return {'task':t,'candidates':[q] if decision!='decline_relocation' else []}
                if phase=='witness':
                    rows=deepcopy(p.get('historically_possible_care_authority_revaluations',[]));offers.extend(rows)
                    if rows:
                        q,=rows;b=deepcopy(q['lived_care_authority_basis'])
                        cs=[{'kind':'REVALUE_RELATION','relation_id':q['relation_id'],'lived_care_authority_basis':b,'new_relation':'INHIBITS','interpretive_hypothesis':'I now experience these two earlier concerns as opposed.'}]
                        if True:
                            cs.append({'kind':'ACQUIRE_RELATIONAL_MOTIF','care_authority_relation_ref':q['relation_id'],'motif':{'source_forms':['caring','petition'],'cue_terms':['public_notice_visible'],'locations':['home'],'witnessed_source_actor_ref':'other','effects':[{'kind':'RELATION_MEDIATION','source':'caring','target':'petition','relation':'INTERPRETS_THROUGH','mediated_action':'SIGN_FOOD_PETITION','polarity':'APPROACH'}]}})
                        return {'task':t,'candidates':cs}
            return {'task':t,'candidates':[]}
        require(t=='actor_attempt',t)
        if p['actor']['id']=='third' and phase in ('third_inspect','third_blocked','third_sign'):
            op={'third_inspect':'INSPECT','third_blocked':'FEED','third_sign':'SIGN_FOOD_PETITION'}[phase];rs=[q for q in p['practical_options'] if q['operation']==op and (q.get('grounds_status')=='ACTOR_ACCESSIBLE_UNREAD_PUBLIC_NOTICE' if phase=='third_inspect' else q.get('project_id')=='third_feed' if phase=='third_blocked' else True)];require(len(rs)==1,('third options',phase,rs,p['practical_options']));return {'task':t,'practical_option_id':rs[0]['option_id']}
        if p['actor']['id']!='mother':return {'task':t,'action':'WAIT'}
        rows=[q for q in p['practical_options'] if q['operation']=='CARE']
        if phase=='first':
            q,=[q for q in rows if q.get('project_id')=='care' and q['world_request']['addressed_party_ref']=='nadia'];return {'task':t,'practical_option_id':q['option_id']}
        if phase in ('one','second'):
            q,=[q for q in rows if q.get('project_id') is None and q.get('binding_status')=='UNATTRIBUTED_OPERATION'];return {'task':t,'practical_option_id':q['option_id']}
        if phase=='inspect':
            q,=[q for q in p['practical_options'] if q['operation']=='INSPECT' and q.get('grounds_status')=='ACTOR_ACCESSIBLE_UNREAD_PUBLIC_NOTICE'];return {'task':t,'practical_option_id':q['option_id']}
        if phase in ('blocked','refunction'):
            q,=[q for q in p['practical_options'] if q['operation']=='FEED' and q.get('project_id')=='feed_other'];return {'task':t,'practical_option_id':q['option_id']}
        if phase in ('local_buy1','local_buy2','local_buy3','local_buy4'):
            rs=[q for q in p['practical_options'] if q['operation']=='BUY_FOOD' and q.get('project_id')=='shopping'];require(len(rs)==1,('buy',rs));return {'task':t,'practical_option_id':rs[0]['option_id']}
        if phase in ('local_feed1','local_feed2','dormancy','renewal','post_renew_feed'):
            rs=[q for q in p['practical_options'] if q['operation']=='FEED' and q.get('project_id')=='feed_fourth'];require(len(rs)==1,('local feed',rs,p['practical_options'],p['situated'].get('currents'),p['accessible'].get('affordances')));return {'task':t,'practical_option_id':rs[0]['option_id']}
        if phase=='sign':
            rs=[q for q in p['practical_options'] if q['operation']=='SIGN_FOOD_PETITION'];require(len(rs)==1,('mother petition',rs));return {'task':t,'practical_option_id':rs[0]['option_id']}
        if phase=='later':
            packets.append(deepcopy(p));return {'task':t,'action':'WAIT'}
        return {'task':t,'action':'WAIT'}
    svc=ValidatingSemanticService(CallbackLLMProvider(policy))
    with TemporaryDirectory() as d:
        db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=svc);w,people=mobility_world();next(q for q in people if q['id']=='nadia')['body']['comfort']=.10
        mother=next(q for q in people if q['id']=='mother');mother['projects'].append({'id':'feed_other','object':'feed the particular person','means':['FEED'],'addressed_party_ref':'other','status':'active','priority':.6})
        mother['projects'].append({'id':'feed_fourth','object':'feed a different person','means':['FEED'],'addressed_party_ref':'fourth','status':'active','priority':.6})
        w['ordinary_route_network']['edges'][0]['last_clock']=1000;w['sites']['workshop']['food']=6.;w['accounts']['mother']=2.
        for ref in ('other','third','fourth'):
            o=adult(ref,ref,'home');o['body']['comfort']=.10;o['body']['nutrition']=.15
            if ref=='third':o['projects'].append({'id':'third_feed','object':'feed','means':['FEED'],'addressed_party_ref':'other','status':'active','priority':.6})
            people.append(o)
        w['holdings']['mother']['food']=0.;w['sites']['home']['food']=8.
        for loc in ('home','workshop'):w['sites'][loc]['ordinary_environment']={'source_ref':'care visibility '+loc,'origin_clock':0,'phases':[{'ticks':80,'light':'lit','sound_path':'audible'},{'ticks':24,'light':'dark','sound_path':'audible'}]}
        r.ledger.initialize(w,people)
        def own():return r.ledger.actor('mother')[1]
        def world():return r.ledger.world()[1]
        def snap():return deepcopy((world(),r.ledger.actors(),r.ledger.events()))
        def step(a,op=None,target=None,obj=None):
            q=r.step(a,requested_action=op,target=target,object_ref=obj);require(q['status']=='PERFORMED',('actual',a,op,q));return q
        try:
            step('nadia','SIGNAL','mother');phase='travel';step('father','MOVE',obj='home');step('father','CARRY_CHILD','nadia','workshop')
            phase='one';step('other','SIGNAL','mother');phase='second';step('other','SIGNAL','mother');require(len(own()['care_practical_commitments'])==1,'care formation')
            phase='setup';r.register_sourcefree_food_control({'grade':'EXPLICIT_SOURCEFREE_INSTITUTIONAL_SCENARIO','site':'home','initially_permitted_givers':['other'],'eligible_petitioners':['mother','third'],'controller_actor':'other','quorum':2,'source_ref':'authored food-control fixture'})
            phase='inspect';step('mother');require('petition' in own()['forms'] and len(own()['notice_exposures'])==1,'prior personal notice')
            phase='blocked';q=r.step('mother');require(q['status']=='BLOCKED' and q['attempt']=='FEED',('feed',q));require(len(own()['material_dependency_encounters'])==1,'blocked material source');require('feeding' in own()['forms'],'feeding form')
            phase='witness';before=snap();err=None
            try:step('other','IMPOSE','third')
            except ValueError as e:err=str(e)
            require(err is None and len(offers)==1,('witness',err,offers));require(len(qualified_motifs(own()))==1,'initial motif')
            phase='sign';step('mother')
            phase='third_inspect';step('third')
            phase='third_blocked';q=r.step('third');require(q['status']=='BLOCKED',('third blocked',q))
            phase='third_sign';step('third')
            phase='refunction';q=step('mother');a=own();m=qualified_motifs(a);require(len(m)==1 and m[0]['effects'][0]['mediated_action']=='FEED','home refunction')
            phase='move';step('mother','MOVE',obj='workshop');step('fourth','MOVE',obj='workshop')
            phase='local_buy1';step('mother');phase='local_feed1';step('mother');require('local_feeding' in own()['forms'],'local formed practice')
            phase='rest';step('mother','REST');step('mother','REST');phase='local_buy2';step('mother');phase='local_feed2';before=snap()
            try:step('mother')
            except ValueError as e:
                require(decision=='forged' and str(e)=='CARE_AUTHORITY_REFUNCTION_UNQUALIFIED_HISTORY' and snap()==before,('hostile',e));require(r.verify()['valid'],'ledger');return {'decision':decision,'atomic':True,'refused':str(e)}
            require(decision!='forged','forged unexpectedly admitted');a=own();m=qualified_motifs(a);require(len(m)==1,'local motif qualified');accepted=decision!='decline_relocation';require(m[0]['locations']==(['workshop'] if accepted else ['home']),'site');require(m[0]['effects'][0]['target']==('local_feeding' if accepted else 'feeding'),'target');require(m[0]['witnessed_source_actor_ref']==(None if accepted else 'other'),'witness')
            phase='rest';step('mother','REST');step('mother','REST');phase='local_buy3';step('mother');phase='dormancy';step('mother');m=qualified_motifs(own());require(len(m)==1 and m[0]['status']==('ACTIVE' if decision=='reconstitute' else 'DORMANT'),('dormancy',m))
            phase='rest';step('mother','REST');step('mother','REST');phase='renewal';q=r.step('mother');require(q['status']=='BLOCKED' and q['attempt']=='FEED',('unfinished',q));a=own();m=qualified_motifs(a);require(len(m)==1 and m[0]['status']==('DORMANT' if decision=='decline_renewal' else 'ACTIVE'),('renewal',m))
            phase='rest';step('mother','REST');step('mother','REST');phase='local_buy4';step('mother');phase='post_renew_feed';step('mother');a=own();m=qualified_motifs(a);require(len(m)==1,'qualified before scope change')
            phase='later';step('mother');q=packets[-1];actual=[x for x in q['situated']['currents'] if x.get('kind')=='ACQUIRED_PERSONAL_SENSE_MEDIATION'];require(bool(actual)==(decision!='decline_renewal'),('renewal mediation',actual))
            phase='scope_change';step('mother');a=own();m=qualified_motifs(a);require(len(m)==1,'historical lifecycle conserved');require(m[0]['locations']==['workshop'] and m[0]['witnessed_source_actor_ref'] is None,'old authority not restored')
            after=snap();require(r.verify()['valid'],'ledger');row={'decision':decision,'motif_count':len(m),'state':m[0]['status'],'scope':a['forms']['local_feeding']['scope'],'history_count':len(a['relational_motifs'][0]['motif_history']),'post_renew_current':actual,'after_world':digest(after[0]),'cold':True}
        finally:r.close()
        r=ConstitutiveRuntime(db,semantic=svc)
        try:require(snap()==after and r.verify()['valid'],'cold')
        finally:r.close()
        return row
if __name__=='__main__':
    rows=[arm(x) for x in ('reconstitute','decline_renewal','renew','renew_scope')];require(len({x['after_world'] for x in rows if 'after_world' in x})==1,'matched material world');print(json.dumps(rows,sort_keys=True,separators=(',',':')))
