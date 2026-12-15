"""Actual R37 formation through mocked registered development wire.
Independent provider-boundary proposal; no owner edit or paid inference.
"""
import json,tempfile
from pathlib import Path
from native_boundary import receipts,payment_cues,check
from proposal import project_work_care_analyst_receipts
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.types import adult,newborn,blank_world,copy,digest
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.historical_work_care import qualified_recurrent_work_care_refs
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.live_psychological_llm import ExplicitJSONLLMProvider,expand_actor_wire_request
from um_sorok_organism.inference_handoffs import InferenceProfile
from um_sorok_organism.development import InvalidDevelopment

PROFILE=InferenceProfile('DEEPSEEK','deepseek-flash','https://api.deepseek.com/chat/completions','DEEPSEEK_CHAT',effort='max',thinking='enabled',actor_attempt_scaffold=True,development_scaffold=True,live_situated_reuse=True)

def arm(balance,projected,hostile=False):
    state={'op':'REST','cycle':0,'later':False,'dispatches':[],'payments':[]}
    def wire(task,packet,candidate):
        supplied=project_work_care_analyst_receipts(packet) if projected else copy(packet)
        before=copy(packet)
        def respond(w):
            decoded=expand_actor_wire_request(json.loads(w['messages'][-1]['content']))['actor_source_packet']
            check(decoded==supplied,'wire mismatch')
            state['dispatches'].append({'later':state['later'],'typed_receipts':len(list(receipts(decoded))),'candidate':copy(candidate)})
            return {'choices':[{'finish_reason':'stop','message':{'content':json.dumps({'task':task,'decisions':[{'candidate':candidate}]})}}]}
        provider=ExplicitJSONLLMProvider(inference_profile=PROFILE,model=PROFILE.model,endpoint=PROFILE.endpoint,api_key='not-a-key',allow_private_actor_data=True,transport=respond,compact_task_prompt=True,compact_exact_packet=True,compact_structured_packet=True,completion_token_limit=1024,completion_limit_field='max_tokens')
        result=provider.propose(task,supplied)
        check(result['candidates']==[candidate],'candidate changed')
        check(before==packet,'original packet mutated')
        return result
    def policy(task,p):
        if task=='expression':return {'task':task,'surface':'Ordinary activity.'}
        if p['actor']['id']!='mother':return {'task':task,'action':'WAIT'} if task=='actor_attempt' else {'task':task,'candidates':[]}
        if task=='actor_attempt':
            if state['later']:return {'task':task,'action':'REST'}
            op=state['op'];pid={'WORK':'work','CARE':'care'}.get(op)
            if not pid:return {'task':task,'action':'WAIT'}
            rows=[q for q in p['practical_options'] if q['operation']==op and q.get('project_id')==pid and q['world_request'].get('addressed_party_ref')==(None if op=='WORK' else 'nadia')]
            check(bool(rows),op)
            return {'task':task,'practical_option_id':rows[0]['option_id']}
        check(task=='development',task)
        e=p['experience']
        if state['op']=='WORK':state['payments'].extend(payment_cues(e))
        if state['later']:
            sign,=[q for q in e['perceived_cues'] if q['kind']=='performed_rest' and q.get('source_actor')=='mother']
            c={'kind':'ADD_FORM','form':{'id':'rest-after-work-care','kind':'TENSION','content':'There can be a pause amid these recurring demands.','cues':['performed_rest'],'scope':{'locations':['workshop']},'enables':['REST'],'tendencies':[{'action':'REST','polarity':'APPROACH'}]},'formation_basis':{'experience_ref':e['ref'],'cue_refs':['fabricated-sign' if hostile else sign['id']],'prior_episode_refs':[],'source_form_refs':[]}}
            return wire(task,p,c)
        offers=p.get('historically_possible_recurrent_work_care_concerns',[])
        if state['op']!='CARE' or state['cycle']<2:return {'task':task,'candidates':[]}
        q,=offers
        c={'kind':'ADD_FORM','work_care_basis_ref':q['id'],'formation_basis':{'experience_ref':e['ref'],'cue_refs':[q['care_sign_ref'],q['recipient_presence_ref']],'prior_episode_refs':q['prior_episode_refs'],'source_form_refs':[],'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True},'activity_refs':q['project_refs'],'form':{'id':'recurrent-work-care','kind':'TENSION','content':'Work and care recur together.','cues':['nadia'],'enables':['WORK','CARE'],'scope':{'locations':['workshop'],'counterpart':'nadia'},'tendencies':[{'action':'WORK','polarity':'APPROACH'},{'action':'WORK','polarity':'WITHHOLD'},{'action':'CARE','polarity':'APPROACH'}]}}
        return wire(task,p,c)
    with tempfile.TemporaryDirectory() as d:
        rt=ConstitutiveRuntime(str(Path(d)/'life.db'),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
        try:
            w=blank_world();w['accounts']['workshop_steward']=balance
            a=adult('mother','Mother','workshop');a['body']['rest']=.99
            a['projects']=[{'id':'work','object':'livelihood','means':['WORK'],'status':'active'},{'id':'care','object':'Nadia care','means':['CARE'],'addressed_party_ref':'nadia','status':'active'}]
            n=newborn('nadia','Nadia','workshop');n['body']['comfort']=.1
            rt.ledger.initialize(w,[a,n])
            for j in range(3):
                state.update(cycle=j,op='REST')
                for _ in range(3):rt.step('mother',requested_action='REST')
                for op in ('WORK','CARE'):
                    state['op']=op;r=rt.step('mother');check((r['attempt'],r['status'])==(op,'PERFORMED'),r)
            a=rt.ledger.actor('mother')[1];w=rt.ledger.world()[1]
            f=a['forms']['recurrent-work-care'];b=f['historical_formation']['work_care_basis']
            check(b['id'] in qualified_recurrent_work_care_refs(w,a),'initial standing')
            state.update(later=True,op='REST')
            snapshot=lambda:(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events'])
            before=snapshot()
            rejected=False
            try:r=rt.step('mother')
            except InvalidDevelopment as exc:
                check(hostile,str(exc));check(snapshot()==before,'atomicity failed');rejected=True
            else:check(not hostile and (r['attempt'],r['status'])==('REST','PERFORMED'),r)
            a=rt.ledger.actor('mother')[1];w=rt.ledger.world()[1]
            check(a['forms']['recurrent-work-care']==f,'prior form changed')
            check(b['id'] in qualified_recurrent_work_care_refs(w,a),'later standing')
            check(('rest-after-work-care' in a['forms'])==(not hostile),'later formation result')
            if not hostile:check(historical_form_standing(a,a['forms']['rest-after-work-care']),'later form standing')
            check(rt.verify()['valid'],'invalid ledger')
            check(len(state['dispatches'])==2,state['dispatches'])
            check(state['dispatches'][0]['typed_receipts']==0,'initial receipt disclosure')
            check(state['dispatches'][1]['typed_receipts']==(0 if projected else 2),'later receipt count')
            return {'balance':balance,'projected':projected,'hostile':hostile,'rejected':rejected,'dispatches':state['dispatches'],'world_digest':digest(w),'forms_digest':digest(a['forms']),'payment_cues':state['payments'],'valid':True}
        finally:rt.close()

if __name__=='__main__':
    out=[]
    for balance in (100.,.375,0.):
        for hostile in (False,True):
            a=arm(balance,False,hostile);b=arm(balance,True,hostile)
            for k in ('world_digest','forms_digest','payment_cues','rejected'):check(a[k]==b[k],(k,a[k],b[k]))
            check([x['candidate'] for x in a['dispatches']]==[x['candidate'] for x in b['dispatches']],'different native candidate')
            out.extend((a,b))
    print(json.dumps(out,indent=2,sort_keys=True))
