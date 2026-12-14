"""R82 independently test exact C30 public recurrence module (controlled qualified input)."""
import hashlib,importlib.util,json,sys
from pathlib import Path
root=Path(__file__).resolve().parent
path=root/'recurrence_context_c30.py'
raw=path.read_bytes()
def need(v,msg):
    if not v:raise ValueError(msg)
need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='80808e35d533584d03bad8ec264a2c39893bbede','SOURCE_BLOB')
spec=importlib.util.spec_from_file_location('c30',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def row(clock,meaning=None,extra=False):
    form={'form_ref':'f','origin':['e0'],'role':'DIRECT'}
    if meaning is not None:form['meaning_digest']=meaning
    sources=[{'family':'COACTIVATION','receipt_ref':'r'+str(clock),'receipt_digest':'d'+str(clock),'configuration':[form]}]
    if extra:sources.append({'family':'PRESSURE','receipt_ref':'p'+str(clock),'receipt_digest':'pd'+str(clock),'configuration':[{'form_ref':'p','role':'DIRECT'}]})
    return dict(actor='a',event_ref='ev'+str(clock),experience_ref='x'+str(clock),episode_ref='ep'+str(clock),episode_digest='ed'+str(clock),clock=clock,location='home',operation='REST',perceived_company=[],sources=sources)
def read(rows):return m.recurrent_context(rows,'a','ev30',30)
def one(current):return read([row(c,'x') for c in (1,11,21)]+[current])[0]
out={}
for label,c,want in [('equal',row(30,'x'),True),('different',row(30,'y'),False),('legacy',row(30),None),('family',row(30,'x',True),None)]:
    q=one(c);need(q['current_matches'] is want,label);out[label]={'matches':q['current_matches'],'status':q.get('current_comparison_status')}
need(out['legacy']['status']=='DIFFERENT_MEANING_WITNESS_COVERAGE_NOT_PSYCHIC_CONTRAST','coverage status')
need(out['family']['status']=='DIFFERENT_RECEIPT_FAMILY_COVERAGE_NOT_PSYCHIC_CONTRAST','family status')
def pattern(known):
    rows=[row(c,'x') for c in (1,11,21)]+[row(c,'x' if known else None) for c in (2,12,22)]+[row(c,'y') for c in (3,13,19)]+[row(30,'x')]
    q=read(rows);return [{'meaning':x['recurring_configuration'][0]['configuration'][0].get('meaning_digest'),'matches':x['current_matches'],'support':x['sampled_prior_support_count'],'contrasts':[v['clock'] for v in x['prior_qualified_contrasts']],'incomparable':[v['clock'] for v in x.get('prior_incomparable_observations',[])]} for x in q]
out['mixed_coverage']=pattern(False);out['equivalent_recorded']=pattern(True)
need([x['meaning'] for x in out['mixed_coverage']]==[None,'x'],'coverage occupies group')
need([x['meaning'] for x in out['equivalent_recorded']]==['x','y'],'known alternative group')
need(19 in out['mixed_coverage'][1]['contrasts'],'actual contrast remains')
print('R82_RECURRENCE_COURT',json.dumps({'source_blob':'80808e35d533584d03bad8ec264a2c39893bbede','scope':'exact entire C30 module, qualified synthetic rows only','results':out},sort_keys=True))
