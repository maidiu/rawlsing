"""Independent MINE-B native R37 court. No model call, no native source edits."""
import json, tempfile, sys
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.types import adult,newborn,blank_world,copy
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.historical_work_care import qualified_recurrent_work_care_refs

def check(condition,message):
    if not condition:raise AssertionError(message)

def receipts(value,path=()):
    if isinstance(value,dict):
        if value.get('not_actor_accessible_account_or_current_work_permission') is True and isinstance(value.get('settlements'),list):yield path,value
        for k,v in value.items():yield from receipts(v,path+(k,))
    elif isinstance(value,list):
        for i,v in enumerate(value):yield from receipts(v,path+(i,))

def payment_cues(value):
    if isinstance(value,dict):
        if value.get('kind') in ('own_paid_wage','own_contribution_payment','earned_payment_statement') or 'paid_amount' in value and 'wage_claim_index' in value:
            yield {k:value[k] for k in ('id','kind','paid_amount','wage_claim_index','description') if k in value}
        for v in value.values():yield from payment_cues(v)
    elif isinstance(value,list):
        for v in value:yield from payment_cues(v)

def arm(balance,projection=None):
    state={'op':'REST','cycle':0,'later':False,'capture':[],'personal_payments':[],'offers':[]}
    def policy(task,p):
        if task=='expression':return {'task':task,'surface':'Ordinary activity.'}
        if p['actor']['id']!='mother':return {'task':task,'action':'WAIT'} if task=='actor_attempt' else {'task':task,'candidates':[]}
        if state['later']:
            state['capture'].append((task,copy(p)))
            return {'task':task,'action':'WAIT'} if task=='actor_attempt' else {'task':task,'candidates':[]}
        if task=='actor_attempt':
            op=state['op'];pid={'WORK':'work','CARE':'care'}.get(op)
            if not pid:return {'task':task,'action':'WAIT'}
            options=[q for q in p['practical_options'] if q['operation']==op and q.get('project_id')==pid and q['world_request'].get('addressed_party_ref')==(None if op=='WORK' else 'nadia')]
            check(bool(options),op)
            return {'task':task,'practical_option_id':options[0]['option_id']}
        check(task=='development',task)
        if state['op']=='WORK':state['personal_payments'].extend(payment_cues(p.get('experience',{})))
        offers=p.get('historically_possible_recurrent_work_care_concerns',[])
        if state['op']!='CARE':return {'task':task,'candidates':[]}
        state['offers'].append(copy(offers))
        if state['cycle']<2:return {'task':task,'candidates':[]}
        q,=offers
        check(not list(receipts(q)),'initial offer exposes objective receipts')
        return {'task':task,'candidates':[{'kind':'ADD_FORM','work_care_basis_ref':q['id'],
            'formation_basis':{'experience_ref':p['experience']['ref'],'cue_refs':[q['care_sign_ref'],q['recipient_presence_ref']], 'prior_episode_refs':q['prior_episode_refs'],'source_form_refs':[], 'retain_named_prior_episode_witnesses':True,'retain_current_receipt_witness':True},
            'activity_refs':q['project_refs'],
            'form':{'id':'recurrent-work-care','kind':'TENSION','content':'Making a living and being there for Nadia recur together, but neither settles the other.','cues':['nadia'],'enables':['WORK','CARE'],'scope':{'locations':['workshop'],'counterpart':'nadia'},'tendencies':[{'action':'WORK','polarity':'APPROACH'},{'action':'WORK','polarity':'WITHHOLD'},{'action':'CARE','polarity':'APPROACH'}]}}]}
    def provider(task,packet):return policy(task,projection(packet) if projection is not None else packet)
    with tempfile.TemporaryDirectory() as d:
        rt=ConstitutiveRuntime(str(Path(d)/'life.db'),semantic=ValidatingSemanticService(CallbackLLMProvider(provider)))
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
            f=a['forms']['recurrent-work-care'];b=f['historical_formation']['work_care_basis'];r=b['objective_settlements']
            check(b['id'] in qualified_recurrent_work_care_refs(w,a),'initial standing')
            check(f['id'] in {x['id'] for x in compose(materialize(a,w),actor_access(a,w)).recruited},'initial recruitment')
            state['later']=True;result=rt.step('mother');check((result['attempt'],result['status'])==('WAIT','PERFORMED'),result)
            final=rt.ledger.actor('mother')[1];world=rt.ledger.world()[1]
            check(final['forms'][f['id']]['historical_formation']['work_care_basis']['objective_settlements']==r,'receipt changed')
            check(b['id'] in qualified_recurrent_work_care_refs(world,final),'later standing')
            check(rt.verify()['valid'],'ledger invalid')
            out={task:{'receipt_paths':[list(p) for p,v in receipts(packet)],'settlement_kinds':[s['settlement_kind'] for p,v in receipts(packet) for s in v['settlements']], 'digest_disclosed':any('material_claim_digest' in s for p,v in receipts(packet) for s in v['settlements']),'currently_received_payment_cues':list(payment_cues(packet.get('experience',{})))} for task,packet in state['capture']}
            check(set(out)=={'actor_attempt','development'},out)
            return {'balance':balance,'settlement_kinds':[s['settlement_kind'] for s in r['settlements']], 'own_work_payment_cues':state['personal_payments'],'native_qualified_after_later':True,'initial_offer_has_receipt':bool(list(receipts(state['offers']))),'later_packets':out}
        finally:rt.close()

if __name__=='__main__':
    proj=None
    if '--project' in sys.argv:
        from proposal import project_work_care_analyst_receipts
        proj=project_work_care_analyst_receipts
    results=[arm(b,proj) for b in (100.,.375,0.)]
    for row in results:
        check(row['native_qualified_after_later'] and not row['initial_offer_has_receipt'],row)
        for task in ('actor_attempt','development'):
            check(bool(row['later_packets'][task]['receipt_paths'])==(proj is None),row)
    print(json.dumps(results,sort_keys=True,indent=2))
