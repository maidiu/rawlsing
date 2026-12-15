from copy import deepcopy as copy
from pathlib import Path
from types import SimpleNamespace
import hashlib,json
GRADE='fixture';ACTIONS={'WORK','CARE','REST','WAIT','ORIENT','SIGNAL'}
MODES=frozenset(('APPROACH','WITHHOLD','AMBIVALENT'))
INFANT_OPERATIONS=frozenset(('ORIENT','SIGNAL','WAIT','REST'))
def stable_id(prefix,x):return prefix+':'+hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def eligible(body,operation):return body.get('eligible',True),'fixture'
root=Path(__file__).parent
for file,h0 in [(root.parent/'B_R83_INCOMPLETE_WORK_COURT'/'reader.py','106ffa9f'),(root/'admit.py','c6dd1dec'),(root/'recruit.py','40bd183d')]:
    s=file.read_text().strip();h=2166136261
    for c in s.encode():h=((h^c)*16777619)&0xffffffff
    if f'{h:08x}'!=h0:raise RuntimeError((file.name,hex(h),h0))
    exec(compile(s,file.name,'exec'))

def check(label,actual,expected):
    if actual!=expected:raise RuntimeError((label,actual,expected))
    print(label,repr(actual))
def row(i,status):
    r={'actor':'A','operation':'WORK','felt_attempt':True,'encounter_location':'shop','event_ref':f'e{i}','event_clock':i,'attempt_status_analyst_receipt':status,'personally_received_sign_refs':[f's{i}']}
    r['id']=stable_id('power_exercise',{'actor':'A','world_event':r['event_ref'],'operation':'WORK'});return r

def base():return {'id':'A','location':'shop','body':{'language':.8,'eligible':True},'power_exercises':[row(1,'BLOCKED'),row(2,'PARTIAL')],'historical_orientations':[],'self_model':{'operative':[]}}
e={'actor':'A','ref':'now','clock':10,'location':'shop','own_action':'WORK','participated':True,'felt_enactment':{'attempted_operation':'WORK'},'status':'BLOCKED','perceived_cues':[{'kind':'performed_work','source_actor':'A','id':'now-sign','modality':'present','description':'ATTEMPT_NOT_COMPLETED'}]}
a=base();q=possible_recurrent_work_orientation(a,e,'now-event')[0]
proposal={'kind':'ACQUIRE_HISTORICAL_ORIENTATION','operation':'WORK','orientation_mode':'APPROACH','perceived_cue_ref':'now-sign','recurrent_work_practice':q}

def pressure(owner,site='shop',body=None,cues=()):
    c=SimpleNamespace(actor=owner['id'],body=owner['body'] if body is None else body,historical_orientations=owner['historical_orientations'],self_model=owner['self_model'],power_exercises=owner['power_exercises'])
    access=SimpleNamespace(actor='A',location=site,cues=cues)
    return pre_cue_pressures(c,access)
def poles(owner,**kwargs):return [v['polarity'] for v in pressure(owner,**kwargs)['currents']]
check('nonformation no pressure',poles(a),[])
for mode,expected in [('APPROACH',['APPROACH']),('WITHHOLD',['WITHHOLD']),('AMBIVALENT',['APPROACH','WITHHOLD'])]:
    x=base();acquire_orientation(x,e,'now-event',{**proposal,'orientation_mode':mode})
    check('same lived input optional '+mode,poles(x),expected)
    check('exact original livelihood ground retained',x['historical_orientations'][0]['recurrent_livelihood_ground']['previous_objective_attempt_refs'],['e1','e2'])
acquire_orientation(a,e,'now-event',proposal)
check('uncued same site pre-cue pressure',poles(a),['APPROACH'])
check('changed site removes current not record',poles(a,site='home'),[])
check('bodily incapacity removes current not record',poles(a,body={'eligible':False}),[])
cut=copy(a);cut['power_exercises']=[]
check('diagnostic source removal after acquisition leaves pressure',poles(cut),['APPROACH'])
check('diagnostic source removal before acquisition prevents qualification',possible_recurrent_work_orientation(cut,e,'now-event'),[])
check('record itself removed removes pressure',poles({**a,'historical_orientations':[]}),[])
# Controlled revision records, actual _polarities reader; revision writer not run.
rev=copy(a);rev['historical_orientations'][0]['revisions']=[{'mode':'INHIBIT'}]
check('inhibition removes current without deleting acquired record',poles(rev),[])
rev['historical_orientations'][0]['revisions'].append({'mode':'REINSTATE'});check('reinstatement returns original',poles(rev),['APPROACH'])
rev['historical_orientations'][0]['revisions'].append({'mode':'OPPOSE'});check('opposition retains both currents',poles(rev),['APPROACH','WITHHOLD'])
check('original history still retained',rev['historical_orientations'][0]['recurrent_livelihood_ground'],a['historical_orientations'][0]['recurrent_livelihood_ground'])
for label,change in [('forged previous claim',{'recurrent_work_practice':{**q,'prior_exercised_work_refs':['fake','fake2']}}),('unearned different operation',{'operation':'CARE'}),('wrong current cue',{'perceived_cue_ref':'fake'}),('invalid mode',{'orientation_mode':'CERTAIN'})]:
    x=base()
    try:acquire_orientation(x,e,'now-event',{**proposal,**change})
    except ValueError:check(label,len(x['historical_orientations']),0)
    else:raise RuntimeError(label)
