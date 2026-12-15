"""Independent native plural particular care; controlled callback, no provider calls."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from um_sorok_organism.types import adult,newborn,blank_world,digest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.inference_handoffs import expand_development_decisions
import json

def require(test,label):
    if not test:raise RuntimeError(label)

def arm(selected):
    offered=[];decisions=[]
    def policy(task,p):
        if task=='expression':return {'task':task,'surface':'Ordinary life.'}
        if task=='actor_attempt':
            if p['actor']['id']=='child':
                opts=[q for q in p.get('practical_options',[]) if q.get('operation')=='ORIENT' and q.get('project_id') is None and q.get('world_request',{}).get('addressed_party_ref') is None]
                require(bool(opts),'child ORIENT not offered')
                decisions.append({'clock':opts[0]['as_of_clock'],'option':opts[0]['option_id'],'active':sorted(f['scope']['counterpart'] for f in p['situated']['recruited'] if (f.get('lived_affect') or {}).get('basis',{}).get('source_kind')=='RECEIVED_PARTICULAR_CARE')})
                return {'task':task,'action':'ORIENT','practical_option_id':opts[0]['option_id']}
            return {'task':task,'action':'WAIT'}
        if task=='development':
            if p['actor']['id']=='child':
                for i,b in enumerate(p.get('historically_possible_lived_affects',[])):
                    if b.get('source_kind')!='RECEIVED_PARTICULAR_CARE':continue
                    other=b['received_care_affect_scope']['giver_ref'];offered.append(other)
                    if other in selected:
                        return expand_development_decisions(p,{'task':task,'decisions':[{'offer':'historically_possible_lived_affects','index':i,'construct':'LIVED_FORM_AFFECT','augment':{'affect_name':'warmth','personal_sense':'particular bodily significance','course_orientation':'WITHHOLD' if other=='giver' else 'APPROACH'}}]})
            return {'task':task,'candidates':[]}
        raise ValueError(task)
    svc=ValidatingSemanticService(CallbackLLMProvider(policy))
    with TemporaryDirectory() as d:
        db=str(Path(d)/'life');r=ConstitutiveRuntime(db,semantic=svc)
        w=blank_world();w['sites']['home']['ordinary_environment']={'source_ref':'care visibility','origin_clock':0,'phases':[{'ticks':24,'light':'lit','sound_path':'audible'},{'ticks':24,'light':'dark','sound_path':'audible'}]}
        child=newborn('child','Child');child['body']['comfort']=.10
        r.ledger.initialize(w,[adult('giver','Giver'),adult('other','Other'),child]);actual=[]
        def own():return r.ledger.actor('child')[1],r.ledger.world()[1]
        def step(who,op=None,target=None,obj=None):
            x=r.step(who,requested_action=op,target=target,object_ref=obj)
            require(x['status']=='PERFORMED',(who,op,x['status']));actual.append([who,op or 'ORIENT',deepcopy(own()[0]['body']),deepcopy(own()[1]['positions'])])
        def read(expected):
            a,w=own();c=materialize(a,w);s=compose(c,actor_access(a,w));forms=[f for f in a['forms'].values() if (f.get('lived_affect') or {}).get('basis',{}).get('source_kind')=='RECEIVED_PARTICULAR_CARE']
            require({f['scope']['counterpart'] for f in forms}==set(selected),'historical roots')
            require(all(lived_affect_standing(c,f) for f in forms),'root standing')
            active=sorted(f['scope']['counterpart'] for f in s.recruited if f in forms)
            require(active==sorted(set(selected)&set(expected)),('availability',active,selected,expected))
            return active
        step('giver','CARE','child');step('other','CARE','child');require(offered==['giver','other'],'distinct offers')
        trace=[read(['giver','other'])];step('child');step('giver','MOVE',obj='workshop');trace.append(read(['other']));step('child')
        step('other','MOVE',obj='workshop');trace.append(read([]));step('child')
        step('giver','MOVE',obj='home');trace.append(read(['giver']));step('child')
        step('other','MOVE',obj='home');trace.append(read(['giver','other']));step('child')
        a,w=own();forms=[f for f in a['forms'].values() if (f.get('lived_affect') or {}).get('basis',{}).get('source_kind')=='RECEIVED_PARTICULAR_CARE'];cuts=[]
        for f in forms:
            ref=f['lived_affect']['basis']['received_care_affect_scope']['giver_ref'];cut=deepcopy(a);cut['experienced_care_events']=[q for q in cut['experienced_care_events'] if q['giver_ref']!=ref];cc=materialize(cut,w)
            result={q['scope']['counterpart']:lived_affect_standing(cc,q) for q in forms};require(result=={q:q!=ref for q in selected},('selective cut',result,ref));cuts.append([ref,result])
        require(len(decisions)==5,'five own selected orientations');require([q['active'] for q in decisions]==trace,'actual model packet availability')
        require(not a['projects'] and not a['memories'] and not a['self_model'],'no adult self/project/memory')
        require(r.verify()['valid'],'ledger verification');end=deepcopy((a,w));r.close();r=ConstitutiveRuntime(db,semantic=svc);require(own()==end and r.verify()['valid'],'cold reopen');r.close()
        return {'selected':selected,'trace':trace,'offered':offered,'decisions':decisions,'cuts':cuts,'actual':actual,'world_digest':digest(end[1]),'child_body':end[0]['body']}

if __name__=='__main__':
    arms=[arm(s) for s in ([],['giver'],['other'],['giver','other'])]
    require(all(x['actual']==arms[0]['actual'] and x['world_digest']==arms[0]['world_digest'] for x in arms),'matched world/material/body')
    print(json.dumps({'arms':arms,'native_arms':len(arms),'actual_operations_per_arm':len(arms[0]['actual']),'controlled_selection':True},sort_keys=True,separators=(',',':')))
