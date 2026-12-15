"""Existing adult generic affect, actual unrelated child signal, own later care.
No claim latest H520 child depth-3 candidate executed: exact older C base.
"""
import json
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from um_sorok_organism.types import newborn,digest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.inference_handoffs import expand_development_decisions
from test_h39_m2_dependent_mobility import mobility_world

def require(test,label):
    if not test:raise RuntimeError(label)

def arm(maternal,second_project,child):
    phase='first';offers=[];chosen=[];development=[]
    def policy(t,p):
        if t=='expression':return {'task':t,'surface':'Ordinary life.'}
        if t=='actor_attempt':
            if p['actor']['id']!='mother':return {'task':t,'action':'WAIT'}
            if phase=='first' and p.get('requesting_actor')=='nadia':
                rows=[q for q in p['practical_options'] if q['operation']=='CARE' and q.get('project_id')=='care' and q['world_request'].get('addressed_party_ref')=='nadia']
                require(len(rows)==1,('initial particular care',rows));chosen.append(['first',rows[0]['option_id']]);return {'task':t,'practical_option_id':rows[0]['option_id']}
            if phase=='othercall' and p.get('requesting_actor')=='other':return {'task':t,'action':'WAIT'}
            if phase=='later':
                rows=[q for q in p['practical_options'] if q['operation']=='CARE' and q.get('project_id')=='care-other' and q['world_request'].get('addressed_party_ref')=='other']
                roots=[f for f in p['situated']['recruited'] if (f.get('lived_affect') or {}).get('basis',{}).get('source_kind')=='RECEIVED_SIGN']
                offers.append({'other_project_options':len(rows),'care_options':[(q.get('project_id'),q.get('world_request',{}).get('addressed_party_ref')) for q in p['practical_options'] if q['operation']=='CARE'],'root_refs':[f['id'] for f in roots]})
                require(len(rows)==int(second_project),('particular undertaking',rows))
                if rows:
                    chosen.append(['later',rows[0]['option_id']]);return {'task':t,'practical_option_id':rows[0]['option_id']}
                return {'task':t,'action':'WAIT'}
            return {'task':t,'action':'WAIT'}
        if t=='development':
            aid=p['actor']['id'];rows=p.get('historically_possible_lived_affects',[])
            if aid=='mother' and phase=='first':
                candidates=[(i,b) for i,b in enumerate(rows) if b['source_kind']=='RECEIVED_SIGN' and 'performed_signal' in b['cue_terms']]
                require(len(candidates)==1,('actual mother receipt',candidates));i,b=candidates[0]
                development.append(['mother',deepcopy(b),[(q.get('kind'),q.get('source_actor')) for q in p['experience']['perceived_cues']]])
                if maternal:return expand_development_decisions(p,{'task':t,'decisions':[{'offer':'historically_possible_lived_affects','index':i,'construct':'LIVED_FORM_AFFECT','augment':{'affect_name':'concern','personal_sense':'A call matters here.','course_orientation':'APPROACH'}}]})
            if aid=='other' and phase=='later':
                candidates=[(i,b) for i,b in enumerate(rows) if b['source_kind']=='RECEIVED_PARTICULAR_CARE']
                if candidates:
                    require(len(candidates)==1,'new particular care');i,b=candidates[0];development.append(['other',deepcopy(b),[(q.get('kind'),q.get('source_actor')) for q in p['experience']['perceived_cues']]])
                    if child:return expand_development_decisions(p,{'task':t,'decisions':[{'offer':'historically_possible_lived_affects','index':i,'construct':'LIVED_FORM_AFFECT','augment':{'affect_name':'warmth','personal_sense':'Particular relief.','course_orientation':'APPROACH'}}]})
            return {'task':t,'candidates':[]}
        raise ValueError(t)
    svc=ValidatingSemanticService(CallbackLLMProvider(policy))
    with TemporaryDirectory() as d:
        db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=svc);w,people=mobility_world()
        n=next(q for q in people if q['id']=='nadia');n['body']['comfort']=.10
        o=newborn('other','Other','home');o['body']['comfort']=.10;people.append(o)
        m=next(q for q in people if q['id']=='mother')
        if second_project:m['projects'].append({'id':'care-other','object':'care for another child','means':['CARE'],'addressed_party_ref':'other','status':'active'})
        for site in ('home','workshop'):w['sites'][site]['ordinary_environment']={'source_ref':'care visibility '+site,'origin_clock':0,'phases':[{'ticks':24,'light':'lit','sound_path':'audible'},{'ticks':24,'light':'dark','sound_path':'audible'}]}
        r.ledger.initialize(w,people);actual=[]
        def own(a):return r.ledger.actor(a)[1]
        def world():return r.ledger.world()[1]
        def record(x):
            w=world();actual.append({'action':x['attempt'],'status':x['status'],'body':{a:deepcopy(own(a)['body']) for a in ('mother','nadia','other')},'positions':deepcopy(w['positions']),'event':deepcopy(w['public_history'][-1])})
        x=r.step('nadia',requested_action='SIGNAL',target='mother');require(x['status']=='PERFORMED','initial actual independent response');record(x)
        require(len(development)==1 and ('performed_signal','nadia') in development[0][2] and ('performed_care','mother') in development[0][2],'own received both signs')
        a=own('mother');roots=[f for f in a['forms'].values() if f.get('lived_affect')];require(len(roots)==int(maternal),'maternal optionality');root=roots[0] if roots else None
        if root:require(root['scope']=={'locations':['home']} and lived_affect_standing(materialize(a,world()),root),'generic site scope')
        phase='travel';x=r.step('father',requested_action='MOVE',object_ref='home');require(x['status']=='PERFORMED','father arrives');record(x)
        x=r.step('father',requested_action='CARRY_CHILD',target='nadia',object_ref='workshop');require(x['status']=='PERFORMED','actual independent relocation');record(x)
        phase='othercall';x=r.step('other',requested_action='SIGNAL',target='mother');require(x['status']=='PARTIAL','other call independently unanswered');record(x)
        a=own('mother');w=world();access=actor_access(a,w);require(('performed_signal','other') in [(q.get('kind'),q.get('source_actor')) for q in access.cues],'actual new Other sign');require(not any(q.get('kind')=='coactor_present' and q.get('source_actor')=='nadia' for q in access.cues),'original child absent')
        recruited=[f['id'] for f in compose(materialize(a,w),access).recruited if f.get('lived_affect')];require(bool(recruited)==maternal,'generic root recruits through different child')
        cut_ok=None
        if root:
            cut=deepcopy(a);origin=root['lived_affect']['basis']['current_event_ref'];cut['evidence_paths']=[p for p in cut['evidence_paths'] if p['event']!=origin]
            cc=materialize(cut,w);cut_ok=not lived_affect_standing(cc,root) and root['id'] not in {f['id'] for f in compose(cc,actor_access(cut,w)).recruited};require(cut_ok,'original receipt still necessary')
        phase='later';x=r.step('mother');require(x['status']=='PERFORMED' and x['attempt']==('CARE' if second_project else 'WAIT'),'actual later own election');record(x)
        require(len(offers)==1 and bool(offers[0]['root_refs'])==maternal,'actual later packet')
        b=own('other');forms=[f for f in b['forms'].values() if f.get('lived_affect')];require(len(forms)==int(second_project and child),'new child optional formation')
        if forms:require(forms[0]['scope']=={'locations':['home'],'counterpart':'mother'} and lived_affect_standing(materialize(b,world()),forms[0]),'new child own root')
        require(len(development)==1+int(second_project),'actual independent care receipt')
        require(r.verify()['valid'],'ledger');end=deepcopy((world(),r.ledger.actors()));r.close();r=ConstitutiveRuntime(db,semantic=svc);require((world(),r.ledger.actors())==end and r.verify()['valid'],'cold reopen');r.close()
        return {'maternal':maternal,'second_project':second_project,'child':child,'actual':actual,'world_digest':digest(end[0]),'later_offer':offers[0],'chosen':chosen,'origin_cut':cut_ok,'child_roots':len(forms),'development_count':len(development)}

if __name__=='__main__':
    arms=[arm(m,True,c) for m in (False,True) for c in (False,True)]+[arm(m,False,False) for m in (False,True)]
    for group in (arms[:4],arms[4:]):require(all(q['world_digest']==group[0]['world_digest'] and q['actual']==group[0]['actual'] for q in group),'matched actual outcomes per undertaking')
    print(json.dumps({'arms':arms,'native_arms':len(arms)},sort_keys=True,separators=(',',':')))
