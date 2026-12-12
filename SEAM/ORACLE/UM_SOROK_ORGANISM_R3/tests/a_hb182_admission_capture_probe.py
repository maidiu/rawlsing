"""Actual independent labor sanction, differentiated paid/unpaid value histories, cold reentry."""
import hashlib,sys,json,tempfile
from pathlib import Path
p=Path(sys.argv[1]);b=p.read_bytes()
if hashlib.sha256(b).hexdigest()!='c2df9c0103db4ce7b4d680b7a0ca64286f6fcc32466306692c49159ca21b5dcb':raise ValueError('SOURCE_ID')
s=b.decode()
def rep(old,new):
 global s
 if s.count(old)!=1:raise ValueError('ANCHOR '+old[:90])
 s=s.replace(old,new)
rep('def arm(self,db,mode):','def arm(self,db,mode,pressure,reconstitution):')
rep('offered=[];seen=[]','offered=[];seen=[];observed={};probe_offers={};stage.update(sanction=False,probe=None,inspect_notice=None);reconstitution_offers=[];reconstitution_candidates=[]')
rep("                if p['actor']['id']!='a':return {'task':task,'action':'WAIT'}", """                if p['actor']['id']!='a':
                    if p['actor']['id']=='b' and stage['sanction'] and pressure!='abstain':
                        target='a' if pressure=='sanction' else 'c'
                        q,=[x for x in p['practical_options'] if x['operation']=='SUSPEND_WAGE_WORK' and x['world_request'].get('addressed_party_ref')==target]
                        return {'task':task,'practical_option_id':q['option_id']}
                    return {'task':task,'action':'WAIT'}
                if stage['inspect_notice']:
                    q,=[q for q in p['practical_options'] if q.get('operation')=='INSPECT' and q.get('world_request',{}).get('material_object_ref')==stage['inspect_notice']]
                    return {'task':task,'practical_option_id':q['option_id']}
                if stage['probe']:
                    rows=[q for q in p['practical_options'] if q.get('project_id') and q['operation']=='SING' and q.get('singing_course_context')]
                    rows=[q for q in rows if q['world_request'].get('addressed_party_ref') is None and q['world_request'].get('material_object_ref') is None]
                    observed[stage['probe']]=deepcopy(rows)
                    paid=[q for q in rows if q['singing_course_context']['kind']=='REMUNERATED_SINGING']
                    ordinary=[q for q in rows if q['singing_course_context']['kind']=='UNPAID_SINGING']
                    self.assertEqual(len(ordinary),1)
                    # A single controlled policy for every history: prefer the paid option unless actual projected withholding opposes it.
                    accepted=[q for q in paid if not any(x['course_orientation']=='WITHHOLD' for x in q.get('course_affective_organizations',[]))]
                    return {'task':task,'practical_option_id':(accepted or ordinary)[0]['option_id']}""")
rep("                if p['actor']['id']!='a':return {'task':task,'candidates':[]}","""                if p['actor']['id']!='a':return {'task':task,'candidates':[]}
                if stage['inspect_notice']:
                    qs=p.get('historically_possible_course_affect_revisions',[]);reconstitution_offers.extend(deepcopy(qs));reconstitution_candidates.append(deepcopy(p))
                    self.assertEqual(len(qs),2 if pressure=='sanction' and mode=='affect' else 0)
                    if qs and reconstitution in ('accept','forged','other','repeat','missingissuer'):
                        target='UNPAID_SINGING' if reconstitution=='other' else 'REMUNERATED_SINGING'
                        q,=[q for q in qs if q['target_singing_course_context']['kind']==target]
                        q=deepcopy(q)
                        if reconstitution=='forged':q['related_affect_ref']=q['target_affect_ref']
                        c={'kind':'REVISE_ACTIVITY_AFFECT','basis':q,'affect_name':'changed practical valuation','personal_sense':'A received institutional statement can make the earlier two meanings stand differently in relation to one another','course_orientation':'WITHHOLD' if reconstitution=='other' or stage.get('second_inspection') else 'APPROACH'}
                        if reconstitution=='forged':return {'task':task,'candidates':[c]}
                        from um_sorok_organism.inference_handoffs import expand_development_decisions
                        field='historically_possible_course_affect_revisions';idx=qs.index(q);v={k:c[k] for k in ('affect_name','personal_sense','course_orientation')}
                        def lower(packet,augment):return expand_development_decisions(packet,{'task':'development','decisions':[{'offer':field,'index':idx,'construct':'COURSE_AFFECT_REVISION','augment':augment}]})['candidates']
                        self.assertEqual(lower(p,v),[c])
                        with self.assertRaises(ValueError):lower(p,{**v,'target_affect_ref':'invented'})
                        with self.assertRaises(ValueError):lower(p,{**v,'course_orientation':'invented'})
                        with self.assertRaises(ValueError):lower(p,{**v,'course_orientation':q['previous_orientation']})
                        bad=deepcopy(p);bad[field][idx]['related_affect_ref']=q['target_affect_ref']
                        with self.assertRaises(ValueError):lower(bad,v)
                        return {'task':task,'candidates':lower(p,v)}
                    return {'task':task,'candidates':[]}
                if stage['probe']:
                    probe_offers[stage['probe']]={'activity':deepcopy(p.get('historically_possible_activity_affects',[])), 'relation':deepcopy(p.get('historically_possible_reconstitutive_relation_revisions',[])), 'signs':deepcopy(p['experience']['perceived_cues'])}
                    return {'task':task,'candidates':[]}""")
rep("w['accounts']['music_venue']=.1 if mode=='shortfall' else 2.","w['accounts']['music_venue']=4.")
start=s.index("            self.assertEqual(r.step('a',requested_action='WORK')['status'],'BLOCKED')");end=s.index('    def test_paid_unpaid_declined_untrained_and_shortfall',start)
s=s[:start]+'''            from um_sorok_organism.expectation_afterlife import _affect_history
            from um_sorok_organism.labor_dependency import work_permission
            def actor():return r.ledger.actor('a')[1]
            def world():return r.ledger.world()[1]
            def claim_count():return sum(q.get('worker')=='a' and q.get('contribution_operation')=='SING' for q in world()['material_claims'])
            def carriers(a):return {f['id']:(e,f) for e in a['expectations'] for f in e.get('affective_organizations',[]) if f.get('basis',{}).get('singing_course_context')}
            original=deepcopy(carriers(actor()));self.assertEqual(len(original),2 if mode=='affect' else 0)
            self.assertTrue(all(_affect_history(actor(),*row) for row in original.values()))
            start_money=world()['accounts']['a'];payer=world()['accounts']['music_venue'];start_claims=claim_count()
            stage.update(choice=None,affect_phase=None,sanction=True);sanc=r.step('b');stage['sanction']=False
            self.assertEqual((sanc['attempt'],sanc['status']),('WAIT','PERFORMED') if pressure=='abstain' else ('SUSPEND_WAGE_WORK','PERFORMED' if pressure=='sanction' else 'BLOCKED'))
            w=world();self.assertEqual(len(w['work_regimes']['home']['suspensions']),int(pressure=='sanction'))
            self.assertEqual(w['accounts']['music_venue'],payer-(1. if pressure=='sanction' else 0.))
            self.assertEqual(w['accounts']['a'],start_money)
            self.assertEqual(work_permission(w,'a','home',operation='SING'),'EMPLOYER_SANCTION_PREVENTS_PAID_WORK' if pressure=='sanction' else 'QUALIFIED_WORK_CONTRACT_ACTIVE')
            if reconstitution!='noinspect':
                from um_sorok_organism.development import InvalidDevelopment
                notice=next((n['id'] for n in world()['public_notices'] if n.get('public_terms')==['employment_suspension','income_access']),w['work_regimes']['home']['terms_notice_ref'])
                stage['inspect_notice']=notice
                prior=deepcopy((world(),actor()))
                if reconstitution=='forged':
                    with self.assertRaisesRegex(InvalidDevelopment,'COURSE_AFFECT_REVISION_UNQUALIFIED_HISTORY'):r.step('a')
                    self.assertEqual((world(),actor()),prior);self.assertTrue(r.verify()['valid'])
                    return {'history':mode,'pressure':pressure,'reconstitution':reconstitution,'atomic_refusal':True}
                if reconstitution=='missingissuer':
                    from unittest.mock import patch
                    import um_sorok_organism.runtime as native
                    orig=native.admit
                    def missing(*a,**kw):return orig(*a,**{**kw,'issued_course_affect_revisions':()})
                    with patch.object(native,'admit',missing):
                        with self.assertRaisesRegex(InvalidDevelopment,'COURSE_AFFECT_REVISION_UNQUALIFIED_HISTORY'):r.step('a')
                    self.assertEqual((world(),actor()),prior);self.assertTrue(r.verify()['valid'])
                    return {'history':mode,'pressure':pressure,'reconstitution':reconstitution,'atomic_refusal':True}
                from unittest.mock import patch
                from um_sorok_organism.inference_lab import WorkloadCapture
                from um_sorok_organism.inference_lab_admission import AdmissionCapture,verify_admissions,_recorded_issued
                from um_sorok_organism.types import digest
                import um_sorok_organism.runtime as native
                cap=WorkloadCapture(source_head='89f3502bc8a83e6b966209571c969598b0885586',fixture='HB182_A_C90_NATIVE_ISSUER',sourcefree_fixture_attested=True)
                obs=AdmissionCapture(cap);orig_propose=CallbackLLMProvider.propose;orig_admit=native.admit;pending=[False]
                class Direct:
                    def __init__(self,provider):self.provider=provider
                    def propose(self,task,packet):return orig_propose(self.provider,task,packet)
                def bridge(provider,task,p):
                    if task=='development' and p.get('actor',{}).get('id')=='a' and p.get('historically_possible_course_affect_revisions'):
                        ans=cap.invoke(Direct(provider),task,p);pending[0]=True;return ans
                    return orig_propose(provider,task,p)
                def observe(*args,**kw):
                    if pending[0]:pending[0]=False;return obs.invoke(orig_admit,*args,**kw)
                    return orig_admit(*args,**kw)
                with patch.object(CallbackLLMProvider,'propose',bridge),patch.object(native,'admit',observe):
                    inspected=r.step('a')
                stage['inspect_notice']=None
                state={'world':world(),'actors':r.ledger.actors(),'events':r.ledger.events()}
                doc=cap.document(owner_state_sha256=digest(state));wit=obs.document(doc,state)
                self.assertEqual(len(verify_admissions(doc,wit)),1)
                packet=doc['payload']['rows'][0]['packet'];row=wit['payload']['rows'][0];key='issued_course_affect_revisions'
                self.assertEqual(len(row['issued_psychological_evidence'][key]),2)
                self.assertEqual(row['issued_psychological_evidence'][key],packet['historically_possible_course_affect_revisions'])
                for mutation in ('missing','empty','tampered'):
                    bad=deepcopy(wit);e=bad['payload']['rows'][0]['issued_psychological_evidence']
                    if mutation=='missing':del e[key]
                    elif mutation=='empty':e[key]=[]
                    else:e[key][0]['related_affect_ref']='invented'
                    bad['sha256']=digest(bad['payload'])
                    with self.assertRaisesRegex(ValueError,'LAB_ADMISSION_ISSUER_MISMATCH'):verify_admissions(doc,bad)
                empty_packet=deepcopy(packet);empty_packet.pop('historically_possible_course_affect_revisions');legacy=deepcopy(row);legacy['issued_psychological_evidence'][key]=[];del legacy['issued_psychological_evidence'][key]
                self.assertEqual(_recorded_issued(legacy,empty_packet)[key],[])
                self.assertTrue(r.verify()['valid']);print('ACTUAL_ISSUER_CAPTURE_REPLAY PASS; TWO ISSUED; THREE ADVERSARIES REFUSED; EMPTY LEGACY PASS',flush=True)
                self.assertEqual((inspected['attempt'],inspected['status'],inspected['objective_outcome']),('INSPECT','PERFORMED','PUBLIC_NOTICE_INSPECTED'))
                self.assertEqual(len(reconstitution_offers),2 if pressure=='sanction' and mode=='affect' else 0)
            else:r.step('a',requested_action='WAIT')
            stage['probe']='during';result=r.step('a');stage['probe']=None
            self.assertEqual((result['attempt'],result['status']),('SING','PERFORMED'))
            during_paid=pressure!='sanction' and mode!='affect';self.assertEqual(claim_count()-start_claims,int(during_paid))
            self.assertEqual(world()['accounts']['a']-start_money,.25 if during_paid else 0.)
            self.assertEqual(bool([q for q in observed['during'] if q['singing_course_context']['kind']=='REMUNERATED_SINGING']),pressure!='sanction')
            # No rewriting the historical carriers when the current option disappears.
            after=carriers(actor());self.assertEqual({k:v[1] for k,v in after.items()},{k:v[1] for k,v in original.items()})
            self.assertTrue(all(_affect_history(actor(),*row) for row in after.values()))
            self.assertFalse(probe_offers['during']['relation'])
            if not during_paid:
                self.assertFalse([q for q in probe_offers['during']['activity'] if q.get('singing_course_context',{}).get('kind')=='REMUNERATED_SINGING'])
            # Equal elapsed interval and actual recovery for all arms. No new valuation proposed.
            r.background(5,[]);r.step('a',requested_action='REST');self.assertEqual(work_permission(world(),'a','home',operation='SING'),'QUALIFIED_WORK_CONTRACT_ACTIVE')
            snap=(r.ledger.world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=svc);self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
            before=world()['accounts']['a'];n=claim_count();stage['probe']='after';result=r.step('a');stage['probe']=None
            self.assertEqual((result['attempt'],result['status']),('SING','PERFORMED'))
            expected_paid=mode!='affect' or (pressure=='sanction' and reconstitution in ('accept','repeat'))
            self.assertEqual(claim_count()-n,int(expected_paid));self.assertEqual(world()['accounts']['a']-before,.25 if expected_paid else 0.)
            restored={q['singing_course_context']['kind']:[(f['id'],f['course_orientation']) for f in q.get('course_affective_organizations',[]) if f.get('basis',{}).get('singing_course_context')] for q in observed['after']}
            self.assertEqual(set(restored),{'UNPAID_SINGING','REMUNERATED_SINGING'})
            if mode=='affect':self.assertEqual({k:[x[1] for x in v] for k,v in restored.items()},{'UNPAID_SINGING':['WITHHOLD' if pressure=='sanction' and reconstitution=='other' else 'APPROACH'],'REMUNERATED_SINGING':['APPROACH' if expected_paid else 'WITHHOLD']})
            else:self.assertEqual(list(restored.values()),[[],[]])
            self.assertEqual({k:v[1] for k,v in carriers(actor()).items()},{k:v[1] for k,v in original.items()});self.assertTrue(r.verify()['valid'])
            revisions=[(e,q) for e in actor()['expectations'] for q in e.get('course_value_revisions',[])]
            changed=pressure=='sanction' and mode=='affect' and reconstitution in ('accept','other','repeat')
            self.assertEqual(len(revisions),int(changed))
            if changed:
                from um_sorok_organism.expectation_afterlife import project_course_affect,possible_course_affect_revisions
                from um_sorok_organism.development import admit,InvalidDevelopment
                exp,rev=revisions[0];basis=rev['basis'];target=next(f for f in exp['affective_organizations'] if f['id']==basis['target_affect_ref']);self.assertEqual(project_course_affect(actor(),exp,target)['course_orientation'],rev['course_orientation'])
                def withheld(cut):
                    ex=next(e for e in cut['expectations'] if e['id']==exp['id']);a=next(f for f in ex['affective_organizations'] if f['id']==target['id']);self.assertEqual(project_course_affect(cut,ex,a)['course_orientation'],target['course_orientation'])
                for cut in ('notice','path','episode','participation','other','target','forged'):
                    ca=deepcopy(actor());other=next(f for e in ca['expectations'] for f in e.get('affective_organizations',[]) if f['id']==basis['related_affect_ref'])
                    if cut=='notice':ca['notice_exposures']=[n for n in ca['notice_exposures'] if n['id']!=basis['notice_exposure_ref']]
                    elif cut=='path':ca['evidence_paths']=[p for p in ca['evidence_paths'] if p['event']!=basis['event_ref']]
                    elif cut=='episode':ca['lived_genesis_episodes']=[p for p in ca['lived_genesis_episodes'] if p['event_ref']!=basis['event_ref']]
                    elif cut=='participation':ca['participation_history']=[p for p in ca['participation_history'] if p['event_ref']!=basis['event_ref']]
                    elif cut=='other':other['personal_sense']='changed source without matching digest'
                    elif cut=='target':next(f for e in ca['expectations'] for f in e.get('affective_organizations',[]) if f['id']==basis['target_affect_ref'])['personal_sense']='changed source without matching digest'
                    else:next(q for e in ca['expectations'] for q in e.get('course_value_revisions',[]) if q['id']==rev['id'])['basis']['related_affect_ref']=basis['target_affect_ref']
                    withheld(ca)
            if reconstitution=='repeat':
                stage.update(sanction=True,second_inspection=True)
                known={n['id'] for n in world()['public_notices']}
                second=r.step('b');stage['sanction']=False
                self.assertEqual((second['attempt'],second['status']),('SUSPEND_WAGE_WORK','PERFORMED'))
                n,=[n['id'] for n in world()['public_notices'] if n['id'] not in known and n.get('public_terms')==['employment_suspension','income_access']]
                stage['inspect_notice']=n
                r.step('a');stage['inspect_notice']=None
                newexp=next(x for x in actor()['expectations'] if x['id']==exp['id']);first,last=newexp['course_value_revisions'];self.assertEqual(last['basis']['prior_revision_ref'],first['id'])
                self.assertEqual(project_course_affect(actor(),newexp,target)['course_orientation'],'WITHHOLD')
                for removed,expected in ((first,'WITHHOLD'),(last,'APPROACH')):
                    cut=deepcopy(actor());cut['notice_exposures']=[x for x in cut['notice_exposures'] if x['id']!=removed['basis']['notice_exposure_ref']]
                    cutexp=next(x for x in cut['expectations'] if x['id']==exp['id']);self.assertEqual(project_course_affect(cut,cutexp,target)['course_orientation'],expected)
                r.background(5,[]);r.step('a',requested_action='REST');self.assertEqual(work_permission(world(),'a','home',operation='SING'),'QUALIFIED_WORK_CONTRACT_ACTIVE')
                snap=(r.ledger.world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=svc);self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
                before=world()['accounts']['a'];stage['probe']='after_second';self.assertEqual(r.step('a')['attempt'],'SING');stage['probe']=None;self.assertEqual(world()['accounts']['a'],before)
                self.assertTrue(r.verify()['valid']);self.assertEqual({k:v[1] for k,v in carriers(actor()).items()},{k:v[1] for k,v in original.items()})
                return {'reconstitution':'repeat','actual_sanctions':2,'paid_selected_after_first':True,'paid_selected_after_second':False,'historical_pair_preserved':True,'prior_cut':'WITHHOLD','last_cut':'APPROACH'}
            return {'reconstitution':reconstitution,'revision_count':len(revisions),'revision_offer_count':len(reconstitution_offers),'historical_affect_pair_preserved':True,'history':mode,'pressure':pressure,'sanction_status' :sanc['status'],'sanction_actual':pressure=='sanction','during_paid_available':pressure!='sanction','during_paid_selected':during_paid,'during_action':'SING','later_paid_selected':expected_paid,'later_action':'SING','prior_carriers':len(original),'later_carrier_orientations':{k:[x[1] for x in v] for k,v in restored.items()},'during_paid_affect_offers':len([q for q in probe_offers['during']['activity'] if q.get('singing_course_context',{}).get('kind')=='REMUNERATED_SINGING']),'during_reconstitutive_relation_offers':len(probe_offers['during']['relation']),'source_forms_preserved':True}
        finally:r.close()
''' + s[end:]
ns={'__name__':'derived_pressure'};exec(compile(s,'<derived_pressure>','exec'),ns)
with tempfile.TemporaryDirectory() as d:
 rows=[ns['RemuneratedCulturalCourse']().arm(Path(d)/'actual','affect','sanction','accept')]
print(json.dumps(rows,sort_keys=True,indent=2))
