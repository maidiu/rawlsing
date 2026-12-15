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
                    rows=[x for x in p.get('historically_possible_care_authority_lifecycle_reorganizations',[]) if x.get('care_authority_refunction_basis',{}).get('target_formation_basis',{}).get('form_ref')=='feeding'];require(len(rows)==1,('refunction offers',rows,p.get('historically_possible_care_authority_lifecycle_reorganizations')));q=deepcopy(rows[0]);q.pop('semantic_hypothesis_required_or_abstain');q['interpretive_hypothesis']='The feeding itself now matters differently.';return {'task':t,'candidates':[q] if decision!='decline_refunction' else []}
                if phase=='scope_change' and decision=='scope_change':return {'task':t,'candidates':[{'kind':'CHANGE_RECRUITMENT_SCOPE','form_id':'feeding','new_scope':{'locations':['workshop'],'counterpart':'other'}}]}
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
        if phase=='sign':
            rs=[q for q in p['practical_options'] if q['operation']=='SIGN_FOOD_PETITION'];require(len(rs)==1,('mother petition',rs));return {'task':t,'practical_option_id':rs[0]['option_id']}
        if phase=='later':
            packets.append(deepcopy(p));return {'task':t,'action':'WAIT'}
        return {'task':t,'action':'WAIT'}
    svc=ValidatingSemanticService(CallbackLLMProvider(policy))
    with TemporaryDirectory() as d:
        db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=svc);w,people=mobility_world();next(q for q in people if q['id']=='nadia')['body']['comfort']=.10
        mother=next(q for q in people if q['id']=='mother');mother['projects'].append({'id':'feed_other','object':'feed the particular person','means':['FEED'],'addressed_party_ref':'other','status':'active','priority':.6})
        for ref in ('other','third','fourth'):
            o=adult(ref,ref,'home');o['body']['comfort']=.10;o['body']['nutrition']=.15
            if ref=='third':o['projects'].append({'id':'third_feed','object':'feed','means':['FEED'],'addressed_party_ref':'other','status':'active','priority':.6})
            people.append(o)
        w['holdings']['mother']['food']=0.;w['sites']['home']['food']=8.
        for loc in ('home','workshop'):w['sites'][loc]['ordinary_environment']={'source_ref':'care visibility '+loc,'origin_clock':0,'phases':[{'ticks':24,'light':'lit','sound_path':'audible'},{'ticks':24,'light':'dark','sound_path':'audible'}]}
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
            phase='refunction';q=step('mother');a=own();m=qualified_motifs(a);require(len(m)==1,'motif qualified after feeding');refunction=m[0]['effects'][0]['mediated_action'];require(refunction==('SIGN_FOOD_PETITION' if decision=='decline_refunction' else 'FEED'),('refunction',m))
            raw=deepcopy(a['relational_motifs']);phase='scope_change';step('mother');a=own();m=qualified_motifs(a);require(len(m)==1,('after scope change',m));require(m[0]['effects'][0]['mediated_action']==refunction,'refunction retained');f=deepcopy(a);ev=f['forms']['feeding']['origin'][0];f['evidence_paths']=[x for x in f['evidence_paths'] if x.get('event')!=ev];require(not qualified_motifs(f),'shared blocked-path cut');f=deepcopy(a);del f['forms']['feeding'];require(not qualified_motifs(f) if decision!='decline_refunction' else len(qualified_motifs(f))==1,'target form cut exact');require(a['forms']['feeding']['scope']['locations']==(['workshop'] if decision=='scope_change' else ['home']),'present scope preserved')
            phase='fresh_witness';step('other','IMPOSE','third');phase='later';step('mother');q=packets[-1];currents=q['situated']['currents'];actual=[x for x in currents if x.get('kind')=='ACQUIRED_PERSONAL_SENSE_MEDIATION'];cues=[(x.get('kind'),x.get('source_actor'),x.get('tags')) for x in q['accessible']['cues']]
            require(any(x.get('target_form_ref')=='feeding' and x.get('operative_mediation') is True for x in actual)==(decision=='accept'),('present scope',decision,actual));after=snap();require(r.verify()['valid'],'ledger');row={'decision':decision,'motif_count':len(m),'raw_preserved':raw==a['relational_motifs'],'refunction':refunction,'current':actual,'cues':cues,'after_world':digest(after[0]),'cold':True}
        finally:r.close()
        r=ConstitutiveRuntime(db,semantic=svc)
        try:require(snap()==after and r.verify()['valid'],'cold')
        finally:r.close()
        return row
if __name__=='__main__':
    rows=[arm(x) for x in ('accept','decline_refunction','scope_change')];require(len({x['after_world'] for x in rows})==1,'matched material world');print(json.dumps(rows,sort_keys=True,separators=(',',':')))
