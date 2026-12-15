from copy import deepcopy as copy
from pathlib import Path
import hashlib,json
GRADE='fixture'
def stable_id(prefix,x):return prefix+':'+hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
s=Path(__file__).with_name('reader.py').read_text().strip();h=2166136261
for c in s.encode():h=((h^c)*16777619)&0xffffffff
if h!=0x106ffa9f:raise RuntimeError(hex(h))
exec(compile(s,'reader.py','exec'))

def check(label,actual,expected):
    if actual!=expected:raise RuntimeError((label,actual,expected))
    print(label,repr(actual))
def row(i,status='PERFORMED',**changes):
    r={'actor':'A','operation':'WORK','felt_attempt':True,'encounter_location':'shop','event_ref':f'e{i}','event_clock':i,'attempt_status_analyst_receipt':status,'personally_received_sign_refs':[f's{i}']}
    r['id']=stable_id('power_exercise',{'actor':'A','world_event':r['event_ref'],'operation':'WORK'});r.update(changes);return r

def experience(status='PERFORMED',**changes):
    e={'actor':'A','ref':'now','clock':10,'location':'shop','own_action':'WORK','participated':True,'felt_enactment':{'attempted_operation':'WORK'},'status':status,'perceived_cues':[{'kind':'performed_work','source_actor':'A','id':'now-sign','description':'ATTEMPT_NOT_COMPLETED' if status in ('BLOCKED','PARTIAL') else 'DONE'}]};e.update(changes);return e

def actor(*rows):return {'id':'A','location':'shop','power_exercises':list(rows)}

def offer(a,e=None):
    before=copy(a);o=possible_recurrent_work_orientation(a,e or experience(),'now-event')
    if a!=before:raise RuntimeError('mutated actor')
    return o

a=actor(row(1),row(2));o=offer(a)[0]
check('two prior performed plus actual current qualifies',o['choice_of_approach_withhold_or_no_change'],'OPEN')
check('two prior incomplete attempts still qualify',offer(actor(row(1,'BLOCKED'),row(2,'PARTIAL')))==[o],True)
for status in ('PERFORMED','PARTIAL','BLOCKED'):
    e=experience(status);q=offer(a,e)
    check('current '+status+' qualifies',len(q),1)
    check('current '+status+' not imputed wage awareness',q[0]['no_employer_intention_or_wage_account_knowledge_imputed'],True)
check('duplicate attempt cannot count twice',offer(actor(row(1),row(1))),[])
check('future prior cannot count',offer(actor(row(1),row(11))),[])
check('prior without own receipt cannot count',offer(actor(row(1),row(2,personally_received_sign_refs=[]))),[])
check('different prior site cannot count',offer(actor(row(1),row(2,encounter_location='home'))),[])
check('forged prior identity cannot count',offer(actor(row(1),row(2,id='fake'))),[])
check('unrelated prior work receipt cannot count',offer(actor(row(1),row(2,actor='B'))),[])
check('own performed sign absent',offer(a,experience(perceived_cues=[])),[])
check('wrong current sign for blocked work',offer(a,experience('BLOCKED',perceived_cues=experience()['perceived_cues'])),[])
check('observer not participant',offer(a,experience(participated=False)),[])
check('no felt attempt',offer(a,experience(felt_enactment={})),[])
q=qualify_recurrent_work_orientation(a,experience(),'now-event',o)
check('qualified receipt retains exact prior events',q['previous_objective_attempt_refs'],['e1','e2'])
check('qualified receipt not imposed meaning',q['actor_acquired_interpretation'],'MODEL_PROPOSED_NOT_NECESSARY')
try:qualify_recurrent_work_orientation(a,experience(),'now-event',{**o,'current_received_work_sign_ref':'forged'})
except ValueError as e:check('forged claim refused',str(e),'R25_WORK_HISTORY_SOURCE_NOT_QUALIFIED')
else:raise RuntimeError('forged source accepted')
# Identical identity handles can represent distinct prior statuses. This is an
# offer-level projection property, not evidence other owner views lack status.
check('same handles selected when prior status changes',offer(actor(row(1,'BLOCKED'),row(2,'PARTIAL'))),[o])
