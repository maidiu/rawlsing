"""Synthetic local source contract, not independent world execution."""
from copy import deepcopy
from um_sorok_organism.types import stable_id,digest
from um_sorok_organism.household_reproduction import _purchase_recurrence_option,_selected_purchase_attempt_receipt
OP='BUY_HOUSEHOLD_FOOD'

def fixture(status='BLOCKED',received=False):
    aid='a';hid='h';site='market'
    def episode(ev,ex,clock,status,signs):
        e={'actor':aid,'event_ref':ev,'experience_ref':ex,'clock':clock,'location':site,
           'actor_felt_attempt':OP,'unfinished_own_activity':status=='BLOCKED',
           'received_sign_refs':signs,'personally_perceived_sign_sources':[
               {'cue_ref':x,'kind':'performed_buy_household_food' if status=='PERFORMED' else 'attempt_not_completed','source_actor':aid} for x in signs],
           'selected_project_refs':[],'selected_possible_end_trial_ref':None,'selected_addressed_party_ref':None,
           'selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE'}
        e['id']=stable_id('personally_lived_genesis_episode',{'actor':aid,'event':ev,'experience':ex})
        p={'actor':aid,'event_ref':ev,'experience_ref':ex,'own_attempted_operation':OP,
           'own_status':status,'experienced_clock':clock,'received_cue_refs':signs}
        p['id']=stable_id('participation',{'actor':aid,'event':ev,'experience':ex,'operation':OP})
        path={'event':ev,'experience_ref':ex,'own_action':OP,'received_cue_refs':signs,
              'purpose_status':'ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE','selected_project_refs':[]}
        return e,p,path
    e1,p1,q1=episode('first','x1',2,'PERFORMED',['s1'])
    prior={'actor':aid,'household_ref':hid,'operation':OP,'clock':2,'site':site,'event_ref':'first','experience_ref':'x1',
           'perceived_cue_ref':'s1','episode_ref':e1['id'],'participation_ref':p1['id'],
           'episode_digest':digest(e1),'participation_digest':digest(p1)}
    prior['id']=stable_id('personally_lived_household_activity',prior)
    e2,p2,q2=episode('later','x2',5,status,['s2'] if received or status=='PERFORMED' else [])
    selected=_purchase_recurrence_option(aid,4,hid,site,[prior['id']]);q2.update(practical_option_ref=selected['option_id'],selected_own_purchase_recurrence_analytic_only=selected)
    e2['selected_practical_option_ref']=selected['option_id']
    return {'id':aid,'evidence_paths':[q1,q2],'lived_genesis_episodes':[e1,e2],'participation_history':[p1,p2]},[prior]

def run():
    count=0
    for status,sign in [('BLOCKED',False),('BLOCKED',True),('PERFORMED',True)]:
        a,r=fixture(status,sign);p=a['evidence_paths'][-1]
        z=_selected_purchase_attempt_receipt(a,p,r,'h')
        if not z or z['own_status']!=status:raise AssertionError((status,sign,z))
        count+=1;print(status,sign,'PASS')
    a,r=fixture();p=a['evidence_paths'][-1];z=_selected_purchase_attempt_receipt(a,p,r,'h')
    import json
    ac,rc=json.loads(json.dumps([a,r]))
    if _selected_purchase_attempt_receipt(ac,ac['evidence_paths'][-1],rc,'h')!=z:raise AssertionError('cold')
    count+=1;print('cold','PASS')
    for key,idx in [('evidence_paths',0),('lived_genesis_episodes',0),('participation_history',0),('lived_genesis_episodes',1),('participation_history',1)]:
        x=deepcopy(a);del x[key][idx]
        if _selected_purchase_attempt_receipt(x,x['evidence_paths'][-1],r,'h') is not None:raise AssertionError((key,idx))
        count+=1;print('cut',key,idx,'PASS')
    for key in ('evidence_paths','lived_genesis_episodes','participation_history'):
        x=deepcopy(a);x[key].append(deepcopy(x[key][-1]))
        if _selected_purchase_attempt_receipt(x,x['evidence_paths'][-1],r,'h') is not None:raise AssertionError(key)
        count+=1;print('duplicate',key,'PASS')
    for k,v in [('selection_source','INJECTED'),('selected_project_refs',['project']),('selected_addressed_party_ref','b'),('selected_possible_end_trial_ref','trial'),('unfinished_own_activity',False),('actor','b'),('clock',True),('location','other'),('selected_practical_option_ref','fake')]:
        x=deepcopy(a);x['lived_genesis_episodes'][-1][k]=v
        if _selected_purchase_attempt_receipt(x,x['evidence_paths'][-1],r,'h') is not None:raise AssertionError(k)
        count+=1;print('episode',k,'PASS')
    for k,v in [('own_status','PERFORMED'),('received_cue_refs',['invented']),('experienced_clock',6),('actor','b')]:
        x=deepcopy(a);x['participation_history'][-1][k]=v
        if _selected_purchase_attempt_receipt(x,x['evidence_paths'][-1],r,'h') is not None:raise AssertionError(k)
        count+=1;print('participation',k,'PASS')
    for k,v in [('own_purchase_refs',['fake']),('own_past_market','other'),('project_id','p')]:
        x=deepcopy(a);x['evidence_paths'][-1]['selected_own_purchase_recurrence_analytic_only'][k]=v
        if _selected_purchase_attempt_receipt(x,x['evidence_paths'][-1],r,'h') is not None:raise AssertionError(k)
        count+=1;print('option',k,'PASS')
    for q,h in [([], 'h'),(r+r,'h'),(r,'other')]:
        if _selected_purchase_attempt_receipt(a,p,q,h) is not None:raise AssertionError('prior')
        count+=1;print('prior',len(q),h,'PASS')
    print('PASS',count)
import unittest
class SelectedPurchaseAttemptReceipt(unittest.TestCase):
    def test_exact_earlier_and_current_receipts(self):
        run()
if __name__=='__main__':unittest.main()
