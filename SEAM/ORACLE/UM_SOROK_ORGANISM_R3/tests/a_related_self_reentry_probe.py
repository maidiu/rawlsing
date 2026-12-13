"""Bounded successive reconstitution: actual first relief inhibition, later own WORK.
Uses exact HB183 fixture, optional typed REINSTATE through existing issuer/owner.
"""
import hashlib, pathlib, sys
p=pathlib.Path(__file__).with_name('hb183_related_native.py');raw=p.read_bytes()
if hashlib.sha256(raw).hexdigest()!='7a4c26448205baeaa68b33c9edbb93b8796309e9a97ed4f74ddcc5f0f977bc3f':raise ValueError('FIXTURE_SOURCE_ID')
s=raw.decode();contrast=sys.argv[1] if len(sys.argv)>1 else 'baseline'
def rep(a,b):
 global s
 if s.count(a)!=1:raise RuntimeError('FIXTURE_ANCHOR '+a[:80])
 s=s.replace(a,b)
rep("   if stage['name']=='later':", "   if stage['name']=='resume_work':return {'task':task,'action':'WORK'}\n   if stage['name']=='later':")
rep("   if name=='relief':",'''   if name=='resume_work':
    rows=p.get('historically_possible_related_self_reconstitutions',[])
    out['reentry_offers']=len(rows)
    out['reentry_offer_modes']=[q['revision_mode'] for q in rows]
    if contrast in ('typed','decline','forged','missingissuer','capture'):
     need(len(rows)==1,'missing exact reentry offer')
     c=deepcopy(rows[0]);need(c['revision_mode']=='REINSTATE' and c['self_organization_ref']==refs['self'],'wrong reentry offer')
     from um_sorok_organism.inference_handoffs import expand_development_decisions
     wire=expand_development_decisions(p,{'task':'development','decisions':[{'offer':'historically_possible_related_self_reconstitutions','index':0,'construct':'EXACT','augment':{}}]})['candidates'][0]
     need(c==wire,'reentry wire mismatch')
     if contrast in ('typed','missingissuer','capture'):cs=[wire]
     if contrast=='forged':wire['self_organization_ref']=refs['restself'];cs=[wire]
    elif contrast=='generic':
     sign=next(c for c in e['perceived_cues'] if c['kind']=='performed_work' and c.get('source_actor')=='mother')
     cs=[{'kind':'REVISE_OPERATIVE_SELF_ORGANIZATION','self_organization_ref':refs['self'],'revision_mode':'REINSTATE','perceived_cue_ref':sign['id']}]
    elif contrast in ('baseline','requested'):need(not rows,'unexpected elected offer')
   if name=='relief':''')
rep("need(rt.verify()['valid'],'invalid cold ledger')",'''need(rt.verify()['valid'],'invalid cold ledger')
   # All arms independently restore eligibility and then the same paid WORK
   # is chosen once, despite the currently inhibited derived self.
   rest(3);stage['name']='resume_work';snap=(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']);cash=w()['accounts']['mother']
   if contrast in ('forged','missingissuer'):
    def do_reentry():
     if contrast=='missingissuer':
      orig=runtime_module.admit
      def no_issuer(*args,**kw):return orig(*args,**{**kw,'issued_related_self':()})
      with patch.object(runtime_module,'admit',no_issuer):return rt.step('mother')
     return rt.step('mother')
    try:do_reentry()
    except InvalidDevelopment as ex:need('RELATED_SELF_REENTRY_UNQUALIFIED' in str(ex),str(ex));out['reentry_atomic_refusal']=True
    else:raise RuntimeError('forged reentry admitted')
    need(snap==(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']),'forged reentry changed actual world');return out
   if contrast=='capture':
    from um_sorok_organism.inference_lab import WorkloadCapture
    from um_sorok_organism.inference_lab_admission import AdmissionCapture,verify_admissions
    cap=WorkloadCapture(source_head='89f3502bc8a83e6b966209571c969598b0885586',fixture='A_related_self_reentry',sourcefree_fixture_attested=True);obs=AdmissionCapture(cap);orig_prop=CallbackLLMProvider.propose;orig_admit=runtime_module.admit;pending=[False]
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
    with patch.object(CallbackLLMProvider,'propose',bridge),patch.object(runtime_module,'admit',observe):q=rt.step('mother')
    state={'world':w(),'actors':rt.ledger.actors(),'events':rt.ledger.events()};doc=cap.document(owner_state_sha256=digest(state));wit=obs.document(doc,state);need(len(verify_admissions(doc,wit))==1,'exact reentry replay');bad=deepcopy(wit);bad['payload']['rows'][0]['issued_psychological_evidence']['issued_related_self'][0]['related_self_reentry_basis']['prior_revision_digest']='invented';bad['sha256']=digest(bad['payload'])
    try:verify_admissions(doc,bad)
    except ValueError as ex:need(str(ex)=='LAB_ADMISSION_ISSUER_MISMATCH',str(ex));out['reentry_capture']='PASS_PRIOR_DIGEST_FORGERY_REFUSED'
    else:raise RuntimeError('forged capture accepted')
   else:q=rt.step('mother',requested_action='WORK') if contrast=='requested' else rt.step('mother')
   need(q['attempt']=='WORK' and q['status']=='PERFORMED','actual reentry work '+str(q))
   out['reentry_actual_wage']=round(w()['accounts']['mother']-cash,5);need(out['reentry_actual_wage']==.25,'same actual wage required')
   aa=a();row=next(x for x in aa['self_model']['operative'] if x['id']==refs['self']);out['reentry_revisions']=[x['mode'] for x in row['revisions']]
   expected=['INHIBIT','REINSTATE'] if contrast in ('typed','generic','capture') else ['INHIBIT'];need(out['reentry_revisions']==expected,'wrong revisions')
   from um_sorok_organism.historical_self_organization import project_qualified_self_model
   if contrast in ('typed','capture'):
    prior,last=row['revisions'];basis=last['related_self_reentry_basis'];need(project_qualified_self_model(aa)==aa['self_model'],'intact projection')
    for label,event in [('prior_relief',prior['event']),('later_work',last['event'])]:
     cut=deepcopy(aa);cut['participation_history']=[x for x in cut['participation_history'] if x['event_ref']!=event]
     projected=project_qualified_self_model(cut);rr=next(x for x in projected['operative'] if x['id']==refs['self']);want=[] if label=='prior_relief' else ['INHIBIT'];need([x['mode'] for x in rr['revisions']]==want,'prefix cut '+label);out['reentry_cut_'+label]=want
    need(aa==a(),'copied cut changed ledger')
   if contrast=='generic':
    cut=deepcopy(aa);cut['participation_history']=[x for x in cut['participation_history'] if x['event_ref']!=row['revisions'][0]['event']];projected=project_qualified_self_model(cut);rr=next(x for x in projected['operative'] if x['id']==refs['self']);need([x['mode'] for x in rr['revisions']]==['REINSTATE'],'independent generic revision changed by prior cut');out['generic_cut_prior']=['REINSTATE']
   rest(3);rt.close();rt=ConstitutiveRuntime(str(db),semantic=svc);stage['name']='later';view=rt.situated('mother');work_currents=[c['ref'] for c in view['currents'] if c.get('kind')=='HISTORICALLY_RECRUITED_PRE_CUE_PRESSURE' and c.get('action')=='WORK'];need(work_currents==([refs['self']] if contrast in ('typed','generic','capture') else []),'wrong later work current');need(all(any(c.get('ref')==refs[r] for c in view['currents']) for r in ('restgood','restself')),'unrelated rest missing');cash=w()['accounts']['mother'];q=step('mother');out['reentry_cold_choice']=q['attempt'];out['reentry_later_wage']=round(w()['accounts']['mother']-cash,5);need(q['attempt']==('WORK' if contrast in ('typed','generic','capture') else 'WAIT'),'wrong cold action');need(rt.verify()['valid'],'invalid reentry ledger')''')
s=s.replace("('none','origin','hypothesis','both','both_reverse','selfonly','wrong_relation','missingissuer')","('both',)")
exec(compile(s,str(p),'exec'),{'__name__':'__main__','contrast':contrast})
