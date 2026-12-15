"""Native actual anonymous care, later visible identity and acquired affect."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from um_sorok_organism.types import adult,newborn,blank_world,digest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.inference_handoffs import expand_development_decisions
from um_sorok_organism.constitution import actor_access,materialize,compose
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.bodily_care_contact import POLICY
import json

def require(test,label):
    if not test:raise RuntimeError(label)

def arm(dark,acquire):
    offers={};receipts={}
    def policy(t,p):
        if t=='expression':return {'task':t,'surface':'Ordinary life.'}
        if t=='actor_attempt':return {'task':t,'action':'WAIT'}
        if t=='development':
            if p['actor']['id']=='child':
                clock=p['clock'];rows=p.get('historically_possible_lived_affects',[])
                offers[clock]=[(b['source_kind'],(b.get('received_care_affect_scope') or {}).get('giver_ref'),b['current_cue_ref']) for b in rows]
                receipts[clock]=[(q.get('kind'),q.get('source_actor')) for q in p['experience'].get('perceived_cues',[])]
                for i,b in enumerate(rows):
                    particular=b['source_kind']=='RECEIVED_PARTICULAR_CARE'
                    anonymous=b['source_kind']=='RECEIVED_SIGN' and 'care_bodily_contact' in b['cue_terms']
                    take=(clock==1 and particular) or (clock==2 and (anonymous if dark else particular)) or (clock==5 and dark and particular)
                    if acquire and take:
                        return expand_development_decisions(p,{'task':t,'decisions':[{'offer':'historically_possible_lived_affects','index':i,'construct':'LIVED_FORM_AFFECT','augment':{'affect_name':'warmth','personal_sense':'particular care significance' if particular else 'contact significance without known giver','course_orientation':'APPROACH'}}]})
            return {'task':t,'candidates':[]}
        raise ValueError(t)
    svc=ValidatingSemanticService(CallbackLLMProvider(policy))
    with TemporaryDirectory() as d:
        db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=svc);w=blank_world()
        w['sites']['home']['ordinary_environment']={'source_ref':'care visibility','origin_clock':0,'phases':[{'ticks':2 if dark else 3,'light':'lit','sound_path':'audible'},{'ticks':2 if dark else 1,'light':'dark','sound_path':'audible'}]}
        w['sites']['home']['direct_care_contact']={'policy':POLICY,'source_ref':'contact','quality':'warm','threshold':.05}
        child=newborn('child','Child');child['body']['comfort']=.10;r.ledger.initialize(w,[adult('giver','Giver'),adult('other','Other'),child])
        trace=[];snapshots={}
        def own():return r.ledger.actor('child')[1],r.ledger.world()[1]
        def step(who,op,target=None,obj=None):
            result=r.step(who,requested_action=op,target=target,object_ref=obj);require(result['status']=='PERFORMED',(who,op,result['status']))
            a,w=own();c=materialize(a,w);s=compose(c,actor_access(a,w));roots=[f for f in a['forms'].values() if f.get('lived_affect')]
            require(all(lived_affect_standing(c,f) for f in roots),'standing')
            def key(f):
                b=f['lived_affect']['basis'];return (b['clock'],b['source_kind'],f['scope'].get('counterpart'))
            active=[key(f) for f in s.recruited if f in roots];history=[key(f) for f in roots]
            trace.append({'clock':w['clock'],'roots':sorted(history),'active':sorted(active),'body':deepcopy(a['body']),'positions':deepcopy(w['positions']),'actual':(who,op)})
            snapshots[w['clock']]=deepcopy((a,w))
        step('giver','CARE','child');step('other','CARE','child');step('giver','WAIT');step('other','WAIT')
        require(any(q[0]=='care_bodily_contact' and q[1] is None for q in receipts[2]),'anonymous touch delivered')
        require(any(k=='RECEIVED_PARTICULAR_CARE' and ref=='other' for k,ref,_ in offers[2]) is (not dark),'particular receipt requires visibility')
        require((('performed_care','other') in receipts[2]) is (not dark),'actual particular sign')
        a,w=own();brows=[q for q in a['experienced_care_events'] if q.get('giver_ref')=='other']
        require(len(brows)==(0 if dark else 1),'later visibility not retroactive')
        require(('coactor_present','other') in [(q.get('kind'),q.get('source_actor')) for q in actor_access(a,w).cues],'later visible other')
        if dark and acquire:
            require(trace[-1]['roots']==[(1,'RECEIVED_PARTICULAR_CARE','giver'),(2,'RECEIVED_SIGN',None)],'anonymous remains anonymous at visibility return')
        step('other','CARE','child');step('other','MOVE',obj='workshop');step('giver','WAIT');step('giver','CARE','child')
        a,w=own();roots=[f for f in a['forms'].values() if f.get('lived_affect')]
        require(len(roots)==(3 if dark and acquire else 2 if acquire else 0),'root number')
        cuts=[]
        if dark and acquire:
            anon=next(f for f in roots if f['lived_affect']['basis']['clock']==2);bform=next(f for f in roots if f['scope'].get('counterpart')=='other')
            require(anon['scope']=={'locations':['home']},'anonymous scope')
            require((2,'RECEIVED_SIGN',None) in trace[-1]['active'],'anonymous cue recurs with independently different giver')
            require((5,'RECEIVED_PARTICULAR_CARE','other') not in trace[-1]['active'],'absent particular giver not recruited')
            cut=deepcopy(a);cut['experienced_care_events']=[q for q in cut['experienced_care_events'] if q['giver_ref']!='other'];c=materialize(cut,w)
            require(lived_affect_standing(c,anon) and not lived_affect_standing(c,bform),'particular receipt cut conserves anonymous')
            cuts.append('particular cut conserves anonymous')
            cut=deepcopy(a);ev=anon['lived_affect']['basis']['current_event_ref'];cut['evidence_paths']=[p for p in cut['evidence_paths'] if p['event']!=ev];c=materialize(cut,w)
            require(not lived_affect_standing(c,anon) and lived_affect_standing(c,bform),'anonymous receipt cut conserves particular')
            cuts.append('anonymous cut conserves particular')
        require(r.verify()['valid'],'ledger');end=deepcopy((a,w));r.close();r=ConstitutiveRuntime(db,semantic=svc);require(own()==end and r.verify()['valid'],'cold reopen');r.close()
        return {'dark_at_second_care':dark,'acquired':acquire,'trace':trace,'offers':offers,'received':receipts,'cuts':cuts,'labor':w['social_reproductive_labor']}

if __name__=='__main__':
    arms=[arm(d,a) for d in (True,False) for a in (True,False)]
    physical=lambda x:[(q['body'],q['positions'],q['actual']) for q in x['trace']]
    require(all(physical(q)==physical(arms[0]) and q['labor']==arms[0]['labor'] for q in arms),'matched material/body activity')
    print(json.dumps({'arms':arms,'native_arms':len(arms),'operations_per_arm':8},sort_keys=True,separators=(',',':')))
