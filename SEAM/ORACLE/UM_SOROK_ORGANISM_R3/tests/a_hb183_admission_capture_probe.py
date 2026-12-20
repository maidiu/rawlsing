"""Actual HB183 relief capture/replay through existing admission owner.
Derived fixture: only instrument the already elected relief step, never inject a revision.
"""
import hashlib, pathlib
raw=pathlib.Path(__file__).with_name('hb183_related_native.py').read_bytes()
if hashlib.sha256(raw).hexdigest()!='7a4c26448205baeaa68b33c9edbb93b8796309e9a97ed4f74ddcc5f0f977bc3f':raise ValueError('FIXTURE_SOURCE_ID')
src=raw.decode()
if src.count("   res=relief_step();need(")!=1:raise ValueError('FIXTURE_ANCHOR')
src=src.replace("   res=relief_step();need(",'''   from um_sorok_organism.inference_lab import WorkloadCapture
   from um_sorok_organism.inference_lab_admission import AdmissionCapture, verify_admissions, _recorded_issued, evaluate_admissions
   cap=WorkloadCapture(source_head='89f3502bc8a83e6b966209571c969598b0885586',fixture='HB184_A_related_self_capture',sourcefree_fixture_attested=True)
   obs=AdmissionCapture(cap);orig_prop=CallbackLLMProvider.propose;orig_admit=runtime_module.admit;pending=[False]
   class Direct:
    def __init__(self,provider):self.provider=provider
    def propose(self,task,packet):return orig_prop(self.provider,task,packet)
   def bridge(provider,task,p):
    if task=='development' and p.get('actor',{}).get('id')=='mother' and p.get('historically_possible_related_self_reconstitutions'):
     ans=cap.invoke(Direct(provider),task,p);pending[0]=True;return ans
    return orig_prop(provider,task,p)
   def observe(*args,**kw):
    if pending[0]:pending[0]=False;return obs.invoke(orig_admit,*args,**kw)
    return orig_admit(*args,**kw)
   with patch.object(CallbackLLMProvider,'propose',bridge),patch.object(runtime_module,'admit',observe):
    res=relief_step()
   state={'world':w(),'actors':rt.ledger.actors(),'events':rt.ledger.events()}
   doc=cap.document(owner_state_sha256=digest(state));wit=obs.document(doc,state)
   need(len(verify_admissions(doc,wit))==1,'actual capture replay')
   packet=doc['payload']['rows'][0]['packet'];row=wit['payload']['rows'][0];key='issued_related_self'
   need(row['issued_psychological_evidence'][key]==packet['historically_possible_related_self_reconstitutions'] and len(row['issued_psychological_evidence'][key])==1,'exact issuer not captured')
   refused=[]
   for mutation in ('missing','empty','wrong_target','wrong_event'):
    bad=deepcopy(wit);e=bad['payload']['rows'][0]['issued_psychological_evidence']
    if mutation=='missing':del e[key]
    elif mutation=='empty':e[key]=[]
    elif mutation=='wrong_target':e[key][0]['self_organization_ref']=refs['restself']
    else:e[key][0]['related_self_relief_basis']['current_typed_relief_basis']['relief_event_ref']='invented'
    bad['sha256']=digest(bad['payload'])
    try:verify_admissions(doc,bad)
    except ValueError as exc:need(str(exc)=='LAB_ADMISSION_ISSUER_MISMATCH',str(exc));refused.append(mutation)
    else:raise RuntimeError('accepted altered issuer '+mutation)
   empty_packet=deepcopy(packet);empty_packet.pop('historically_possible_related_self_reconstitutions');legacy=deepcopy(row);legacy['issued_psychological_evidence'].pop(key)
   need(_recorded_issued(legacy,empty_packet)[key]==[],'empty legacy rejected')
   # Existing local scratch evaluation discriminates actual selection, decline,
   # and forged self target while preserving the actual committed life.
   actual=doc['payload']['rows'][0];bad=deepcopy(actual['proposal']);candidate=next(c for c in bad['candidates'] if c.get('related_self_relief_basis'));candidate['self_organization_ref']=refs['restself']
   proposals={'selected':actual['proposal'],'declined':{'task':'development','candidates':[]},'forged':bad}
   comparison={'workload_sha256':doc['sha256'],'source_head':doc['payload']['source_head'],'observations':[{'task':'development','seq':0,'arm':k,'packet_digest':actual['packet_digest'],'proposal':v,'proposal_digest':digest(v),'outcome':'PROPOSAL_RETURNED'} for k,v in proposals.items()]}
   observed={x['arm']:x for x in evaluate_admissions(doc,wit,comparison)['observations']}
   need(observed['selected']['matches_recorded_admission'],'selected replay differs')
   declined_actor=deepcopy(row['actor_before']);declined_actor.setdefault('history_refs',[]).append(row['event_ref'])
   need(observed['declined']['outcome']=='OWNER_ACCEPTED_SCRATCH' and observed['declined']['effects']==[] and observed['declined']['actor_after_digest']==digest(declined_actor),'decline changed beyond mandatory history reference')
   need(observed['forged']['outcome']=='OWNER_REFUSED_SCRATCH' and not observed['forged']['refusal_mutated_scratch'],'forged not atomic')
   need(state=={'world':w(),'actors':rt.ledger.actors(),'events':rt.ledger.events()},'scratch changed actual life')
   out['capture']={'issued_count':1,'replay':'PASS','refused':refused,'empty_legacy':'PASS','scratch':{k:{'outcome':v['outcome'],'actor_changed':v['actor_changed'],'matches_recorded':v['matches_recorded_admission']} for k,v in observed.items()}}
   need(''')
src=src.replace("('none','origin','hypothesis','both','both_reverse','selfonly','wrong_relation','missingissuer')", "('both',)")
exec(compile(src,str(pathlib.Path(__file__).with_name('hb183_related_native.py')),'exec'),{'__name__':'__main__'})
