"""Native two formed dispositions, actual witnessed power and contextual link consumer."""
import json,sys
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from um_sorok_organism.types import adult,digest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import compose,materialize,actor_access
from um_sorok_organism.relational_metabolism import qualified_relation_links,situated_relation_links,care_authority_revision_standing
from test_h39_m2_dependent_mobility import mobility_world

def require(test,label):
    if not test:raise RuntimeError(label)

def arm(site,decision,source='other'):
    phase='first';offers=[];practice_ref=None;origin=None;cuts=[]
    def form(id,content,cues,enable):return {'kind':'ADD_FORM','form':{'id':id,'kind':'MEDIATOR','content':content,'cues':cues,'enables':enable}}
    def policy(t,p):
        if t=='expression':return {'task':t,'surface':'Ordinary life.'}
        if t=='development':
            if p['actor']['id']=='mother':
                if phase=='one':return {'task':t,'candidates':[form('caring','This person’s call matters.',['performed_signal'],['CARE'])]}
                if phase=='second':
                    q,=p['historically_possible_care_practices'];return {'task':t,'candidates':[q]}
                if phase=='blocked':return {'task':t,'candidates':[form('frustrated','I could not feed.',['attempt_not_completed'],[]),{'kind':'LINK_FORMS','source':'caring','target':'frustrated','relation':'SUPPORTS','contexts':[]}]}
                if phase=='witness':
                    rows=deepcopy(p.get('historically_possible_care_authority_revaluations',[]));offers.extend(rows)
                    if rows and decision!='decline':
                        q,=rows;b=deepcopy(q['lived_care_authority_basis'])
                        if decision=='forged':b['earlier_blocked_feeding_ref']='invented'
                        return {'task':t,'candidates':[{'kind':'REVALUE_RELATION','relation_id':q['relation_id'],'lived_care_authority_basis':b,'new_relation':'INHIBITS','interpretive_hypothesis':'I now experience these two earlier concerns as opposed.'}]}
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
        for ref in ('other','third','fourth'):
            o=adult(ref,ref,'home');o['body']['comfort']=.10;people.append(o)
        w['holdings']['mother']['food']=0.;w['sites']['workshop']['food']=0.
        for loc in ('home','workshop'):w['sites'][loc]['ordinary_environment']={'source_ref':'care visibility '+loc,'origin_clock':0,'phases':[{'ticks':24,'light':'lit','sound_path':'audible'},{'ticks':24,'light':'dark','sound_path':'audible'}]}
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
        phase='blocked';q=r.step('mother',requested_action='FEED',target='other');require(q['status']=='BLOCKED',('feed',q));a=own();require(len(a['material_dependency_encounters'])==1,'own blocked feed receipt');require(set(a['forms'])>= {'caring','frustrated'},'both formed');link,=[q for q in a['links'] if q['source']=='caring' and q['target']=='frustrated'];require(link['relation']=='SUPPORTS','actual formed link')
        phase='witness';before=snap();error=None
        try:step(source,'IMPOSE','third')
        except ValueError as e:error=str(e)
        if decision=='forged' and offers:
            require(error=='CARE_AUTHORITY_RELATION_UNQUALIFIED_HISTORY' and snap()==before,('forged atomic',error));require(r.verify()['valid'],'valid');r.close();return {'site':site,'decision':decision,'source':source,'offers':offers,'error':error,'atomic':True}
        require(error is None,('unexpected',error));a=own();link,=[q for q in a['links'] if q['source']=='caring' and q['target']=='frustrated'];rev=link.get('contextual_revaluations',[]);require(bool(rev)==bool(offers and decision=='accept'),'admission');
        def projection(a,loc):return situated_relation_links([q for q in qualified_relation_links(a) if q['id']==link['id']],loc)[0]['relation']
        local=projection(a,site);remote=projection(a,'home' if site=='workshop' else 'workshop');require(local==('INHIBITS' if rev else 'SUPPORTS') and remote=='SUPPORTS',('projected',local,remote))
        if rev:
            require(care_authority_revision_standing(a,link,rev[0]),'standing')
            for kind in ('care_source','care_path','blocked_receipt','witness_path','form_origin'):
                cut=deepcopy(a)
                if kind=='care_source':cut['care_contribution_episodes']=[q for q in cut['care_contribution_episodes'] if q['id']!=origin['source_contribution_refs'][0]]
                if kind=='care_path':cut['evidence_paths']=[q for q in cut['evidence_paths'] if q['event']!=origin['source_event_refs'][0]]
                if kind=='blocked_receipt':cut['material_dependency_encounters']=[]
                if kind=='witness_path':cut['evidence_paths']=[q for q in cut['evidence_paths'] if q['event']!=rev[0]['event_ref']]
                if kind=='form_origin':cut['forms']['caring']['origin']=[]
                require(projection(cut,site)=='SUPPORTS',('cut',kind));cuts.append(kind)
        after=snap();phase='later';last=step('mother');end=snap();require(r.verify()['valid'],'ledger');r.close();r=ConstitutiveRuntime(db,semantic=svc);require(snap()==end and r.verify()['valid'],'cold');r.close()
        return {'site':site,'decision':decision,'source':source,'offers':offers,'raw_revision':rev,'local':local,'remote':remote,'cuts':cuts,'after_world':digest(after[0]),'later_action':last['attempt'],'world_digest':digest(end[0])}

if __name__=='__main__':
    variant='--variant' in sys.argv
    arms=[arm(s,d) for s in ('home','workshop') for d in ('accept','decline','forged')]+[arm('workshop','decline','fourth')]
    for a in arms:
        qual=a['source']=='other' and (a['site']=='home' or variant)
        require(bool(a['offers'])==qual,'offer distinction')
        if qual and a['decision']=='forged':require(a['atomic'],'atomic')
        else:require(a['local']==('INHIBITS' if qual and a['decision']=='accept' else 'SUPPORTS'),'local projection')
    print(json.dumps({'arms':arms,'native_arms':len(arms)},sort_keys=True,separators=(',',':')))
