from copy import deepcopy as copy
from pathlib import Path
import json,hashlib

def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def check(label,actual,expected):
    if actual!=expected:raise RuntimeError((label,actual,expected))
    print(label,repr(actual))

def _care_authority_mediation_basis(a,m,relation,event):
    return copy(a.get('origin_basis'))
def _refunction_offer_basis(a,m,e,ev,ex,last,prior,target):
    row=a.get('refunctions',{}).get(ev)
    return copy(row) if row and row['prior_event']==last and row['prior_digest']==prior and row['new_effect']['target']==target else None
def _care_lifecycle_source(a,m,ev,ex,previous):
    return copy(a.get('local_sources',{}).get(ev))
def _relocated_care_lifecycle_source(a,m,ev,ex,previous):
    return copy(a.get('relocated_sources',{}).get(ev))

s=Path(__file__).with_name('reader.py').read_text();idx=s.index('def _care_authority_lifecycle_projection(')
for q,n,h0 in [(s[:idx].strip(),726,0x4bd66032),(s[idx:].strip(),2823,0x2dc4c78c)]:
    h=2166136261
    for c in q.encode():h=((h^c)*16777619)&0xffffffff
    if (len(q),h)!=(n,h0):raise RuntimeError('source fingerprint mismatch')
exec(compile(s,'reader.py','exec'))
base={'id':'motif','origin':['e0'],'status':'ACTIVE','source_forms':['care','petition'],'effects':[{'kind':'RELATION_MEDIATION','source':'care','target':'petition','mediated_action':'SIGN_FOOD_PETITION','relation':'INTERPRETS_THROUGH','polarity':'APPROACH'}],'locations':['home'],'cue_terms':['petition'],'witnessed_source_actor_ref':'B','care_authority_mediation_basis':{'relation_ref':'R','revision_event_ref':'e0','revision_digest':'d'}}
legacy={'id':'unrelated','origin':['elsewhere'],'status':'ACTIVE'}
a={'origin_basis':base['care_authority_mediation_basis'],'evidence_paths':[{'event':f'e{i}'} for i in range(5)],'relational_motifs':[copy(base),copy(legacy)],'refunctions':{},'local_sources':{},'relocated_sources':{}}

def projection(actor):
    before=copy(actor);rows=qualified_relational_motifs(actor)
    if actor!=before:raise RuntimeError('mutated source')
    return rows

def change(actor,event,target,location=None):
    m=actor['relational_motifs'][0];effective=projection(actor)[0];history=m.get('motif_history',[]);last=history[-1]['event'] if history else m['origin'][0];prior=digest(history[-1] if history else m['care_authority_mediation_basis'])
    new={**effective['effects'][0],'target':target,'mediated_action':'FEED'}
    b={'prior_event':last,'prior_digest':prior,'new_effect':new,'new_source_forms':['care',target]}
    if location is not None:b.update(new_locations=[location],new_witnessed_source_actor_ref=None)
    actor['refunctions'][event]=copy(b)
    m.setdefault('motif_history',[]).append({'event':event,'experience_ref':'x'+event,'care_authority_refunction_basis':b,'interpretive_hypothesis_not_causal_truth':'optional new meaning'})

def lifecycle(actor,event,source_bucket):
    m=actor['relational_motifs'][0];eff=projection(actor)[0];history=m.get('motif_history',[]);last=history[-1]['event'] if history else m['origin'][0];prior=digest(history[-1] if history else m['care_authority_mediation_basis']);prev=eff['status'];target='DORMANT' if prev=='ACTIVE' else 'ACTIVE';source={'ref':'receipt'+event}
    actor[source_bucket][event]=source
    b={'source':source,'prior_event':last,'prior_digest':prior,'previous_status':prev,'new_status':target}
    m.setdefault('motif_history',[]).append({'event':event,'experience_ref':'x'+event,'care_authority_lifecycle_basis':b,'previous':{k:copy(eff.get(k)) for k in ('cue_terms','locations','effects','status','witnessed_source_actor_ref')},'new_status':target});m['status']=target

check('initial two projections',len(projection(a)),2)
q=copy(a);q['origin_basis']=None;check('cut origin retains independent motif',projection(q),[legacy])
q=copy(a);q['relational_motifs'][0]['affective_motif_origin']={};check('ambiguous typed origin rejected',projection(q),[legacy])
q=copy(a);change(q,'e1','feeding');r=projection(q)[0];check('refunction changes target',r['effects'][0]['target'],'feeding');check('raw acquired origin preserved',q['relational_motifs'][0]['effects'],base['effects'])
change(q,'e2','localfeeding','workshop');r=projection(q)[0];check('relocation changes actual site',r['locations'],['workshop']);check('relocation removes original Other gate',r['witnessed_source_actor_ref'],None);check('original cue_terms survives relocation',r['cue_terms'],['petition'])
lifecycle(q,'e3','relocated_sources');check('relocated dormancy',projection(q)[0]['status'],'DORMANT')
lifecycle(q,'e4','relocated_sources');check('relocated reopening',projection(q)[0]['status'],'ACTIVE')
for key,ev in [('refunctions','e1'),('refunctions','e2'),('relocated_sources','e3'),('relocated_sources','e4')]:
    v=copy(q);del v[key][ev];check('cut '+ev+' withholds entire dependent motif not rewind',projection(v),[legacy])
v=copy(q);v['evidence_paths'].append({'event':'e2'});check('duplicate event rank rejected',projection(v),[legacy])
v=copy(q);v['relational_motifs'][0]['status']='DORMANT';check('raw/effective disagreement refused',projection(v),[legacy])
v=copy(q);v['relational_motifs'][0]['motif_history'][2]['previous']['locations']=['home'];check('stale previous state refused',projection(v),[legacy])
check('owner source unchanged at original acquisition',a['relational_motifs'][0],base)
