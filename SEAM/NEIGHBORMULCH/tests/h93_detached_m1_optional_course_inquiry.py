"""A guardian's actual release enables a particular independently acquired dyad."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.dependent_care import SUPPLEMENTAL_POLICY,care_time_notice_ref
from um_sorok_organism.release_course_election import release_course_options,resolve_release_course_election,company_course_options,resolve_company_course_election
from um_sorok_organism.released_care_time import release_time_use_history
from test_h42_m2_dependent_care import fixture,do,offer

class DetachedOptionalCourseInquiry(unittest.TestCase):
    def test_project_free_inquiry_under_existing_currents(self):
        from um_sorok_organism.prospective_course_selection import settle_policy_elections
        from um_sorok_organism.prospective_course_selection import prospective_course_packet
        from um_sorok_organism.prospective_course_statement import notice_ref,own_course_rows
        from um_sorok_organism.constitution import actor_access
        calls=[];phase="initial";seen=[]
        def model(task,p):
            if task=='prospective_course_election':
                calls.append(deepcopy(p));aid=p['actor']['id']
                if mode=='forged':return {'task':task,'selected_option_ids':['forged']}
                if mode=='no_partner' and aid=='father' or mode=='opposed_abstain' and aid=='mother':return {'task':task,'selected_option_ids':[]}
                scope='RELEASE' if aid=='mother' else 'ORDINARY_COMPANY'
                if phase=='next' and aid=='mother':
                    return {'task':task,'selected_option_ids':[q['option']['option_id'] for q in p['options'] if q['scope']==scope and any(h['course']['status']=='ELECTED_BUT_WITHHELD' for h in q.get('own_received_course_history',[]))]}
                return {'task':task,'selected_option_ids':[q['option']['option_id'] for q in p['options'] if q['scope']==scope]}
            if task=='actor_attempt':
                if phase=='inspect':
                    opts=[q for q in p['practical_options'] if q.get('grounds_status')=='ACTOR_ACCESSIBLE_COURSE_STATEMENT_DESK'];seen.append(deepcopy(opts))
                    if mode!='no_inspection' and opts:return {'task':task,'practical_option_id':opts[0]['option_id']}
                    return {'task':task,'action':'WAIT'}
                for q in p['practical_options']:
                    if q['operation']=='SING' and q['project_id']=='song':return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                for q in p.get('historically_possible_recurrent_routines',[]):
                    if q['basis'].get('coactivity_partner'):return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':90,'hours_per_active_day':4.,'provisional_exposure_fraction':1.}]}
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Singing together.'}
            raise AssertionError(task)
        results={}
        with tempfile.TemporaryDirectory() as d:
            for mode in ('both','no_support','no_inspection','inhibited'):
                phase="initial"
                r=ConstitutiveRuntime(str(Path(d)/mode),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,p=fixture();w['dependent_care_programs']['nursery'].update(duration=20,supplemental_guardian_care={'policy':SUPPLEMENTAL_POLICY,'pairs':[{'guardian':'mother','child':'nadia'}]})
                    program=w['dependent_care_programs']['nursery'];ref=care_time_notice_ref(program);program['supplemental_guardian_care']['statement_notice_ref']=ref
                    w['public_notices']=[{'id':ref,'location':'workshop','public':True,'origin_rule_ref':program['id'],'public_text':'Own care time statements.','public_terms':['care_time_inquiry']}]
                    desk=notice_ref('workshop');w['sites']['workshop']['prospective_course_statement_notice_ref']=desk
                    w['public_notices'].append({'id':desk,'location':'workshop','public':True,'origin_rule_ref':'workshop','public_text':'Own course statements.','public_terms':['own_course_inquiry']})
                    for a in p:
                        if a['id'] in ('father','mother'):
                            a['location']='workshop';a['projects'].append({'id':'song','object':'sing together','means':['SING'],'addressed_party_ref':'father' if a['id']=='mother' else 'mother','status':'active'})
                        if a['id']=='neighbor':a['location']='home';a['projects'].append({'id':'nursery-care','object':'care','means':['CARE'],'status':'active'})
                    if mode=='inhibited':
                        mother=next(a for a in p if a['id']=='mother')
                        mother['forms']['no-inquiry']={'id':'no-inquiry','kind':'TENSION','content':'Fictional reservation about inquiry.','cues':['public_notice'],'enables':[],'scope':{'locations':['workshop']},'tendencies':[{'action':'INSPECT','polarity':'WITHHOLD'}]}
                    if mode in ('withheld','opposed','opposed_abstain'):
                        mother=next(a for a in p if a['id']=='mother')
                        mother['forms']['reserve']={'id':'reserve','kind':'TENSION','content':'A fictional reservation.','cues':['care_time_inquiry'],'enables':[],'scope':{'locations':['workshop']},'tendencies':[{'action':'SING','polarity':'WITHHOLD'}]}
                        if mode.startswith('opposed'):
                            mother['forms']['approach']={'id':'approach','kind':'TENSION','content':'A fictional approach.','cues':['care_time_inquiry'],'enables':[],'scope':{'locations':['workshop']},'tendencies':[{'action':'SING','polarity':'APPROACH'}]}
                    r.ledger.initialize(w,p)
                    for _ in range(3):self.assertEqual((r.step('mother')['attempt']),'SING')
                    rows=[{**q,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'} for q in acquired_routine_processes(r.ledger.world()[1])];self.assertEqual(len(rows),2)
                    self.assertEqual(do(r,'mother','MOVE',obj='home')['status'],'PERFORMED');self.assertEqual(do(r,'mother','CARRY_CHILD','nadia','workshop')['status'],'PERFORMED');self.assertEqual(do(r,'neighbor','MOVE',obj='workshop')['status'],'PERFORMED');_,o=offer(r);self.assertEqual(do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)['status'],'PERFORMED')
                    rows=[]
                    start=r.ledger.world()[1]['clock']
                    for a,h in [('mother',16),('neighbor',4)]:
                        src=r.register_historical_routine_source({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':a,'location':'workshop','start_clock':start,'end_clock':start+10,'max_hours_per_active_day':h,'description':'qualified care'})
                        rows.append({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':a,'recipient':'nadia','location':'workshop','source_ref':src['source_ref'],'hours_per_active_day':h,'provisional_exposure_fraction':1.})
                    r.background(2,rows);self.assertEqual(do(r,'mother','INSPECT',obj=ref)['status'],'PERFORMED')
                    w=r.ledger.world()[1];actors=r.ledger.actors();m=actors['mother'];options=release_course_options(w,m,2);self.assertEqual(len(options),1)
                    own=options[0];self.assertEqual(own['company_basis_status'],'OWN_ACQUIRED_COMPANY_NOT_COUNTERPART_ASSENT')
                    self.assertEqual(len(own['known_company_refs']),1);self.assertFalse(release_course_options(w,actors['father'],2))
                    packet=prospective_course_packet(w,m,2)
                    if mode=='withheld':self.assertFalse(packet['options'])
                    elif mode.startswith('opposed'):
                        self.assertTrue(packet['options']);self.assertTrue(all(q['psychodynamic_status']=='UNRESOLVED_CONTRADICTION' for q in packet['options']))
                    supported_rows=deepcopy(rows)
                    if mode in ('no_support','no_inspection','inhibited'):rows=[p for p in rows if p['actor']!='neighbor']
                    before=r.ledger.world()[1];calls.clear()
                    if mode=='forged':
                        with self.assertRaisesRegex(ValueError,'PROSPECTIVE_UNISSUED_OPTION'):
                            r.background(2,rows,electing_actor_ids=['mother','father'])
                        self.assertEqual(r.ledger.world()[1],before);continue
                    out=r.background(2,list(reversed(rows)) if mode=='reverse' else rows,electing_actor_ids=['mother','father'] if mode=='reverse' else ['father','mother'])
                    w=r.ledger.world()[1];alloc=w['historical_time_allocations'][-1];uses=release_time_use_history(w)
                    receipts=out['prospective_course_policy_elections'];self.assertEqual(receipts,r.ledger.latest_event()['envelope']['payload']['prospective_course_policy_elections'])
                    self.assertEqual([q['actor'] for q in receipts],['father','mother'])
                    settled=out['prospective_course_material_settlements'];self.assertEqual(settled,r.ledger.latest_event()['envelope']['payload']['prospective_course_material_settlements'])
                    self.assertEqual(settled,settle_policy_elections(w,out['period'],receipts));sm={x['actor']:x for x in settled}
                    if mode=='withheld':self.assertTrue(sm['mother']['no_issued_courses'])
                    elif mode=='opposed_abstain':self.assertTrue(all(x['status']=='NOT_ELECTED' for x in sm['mother']['outcomes']))
                    elif mode in ('no_support','no_inspection','inhibited'):self.assertTrue(any(x['status']=='ELECTED_BUT_WITHHELD' for x in sm['mother']['outcomes']))
                    else:
                        chosen=[x for x in sm['mother']['outcomes'] if x['status']=='ELECTED_AND_ALLOCATED'];self.assertEqual(len(chosen),1);self.assertEqual(chosen[0]['supported_practice_hours'],8.);self.assertIn('release_time_use_ref',chosen[0])
                    bad=deepcopy(receipts);bad[0]['selected_option_ids']=['forged']
                    with self.assertRaisesRegex(ValueError,'PROSPECTIVE_SETTLEMENT_RECEIPT'):settle_policy_elections(w,out['period'],bad)
                    if mode in ('both','reverse','opposed'):
                        badperiod=deepcopy(out['period']);next(p for p in badperiod['processes'] if p.get('release_course_option_ref'))['release_course_option_ref']='wrong'
                        with self.assertRaisesRegex(ValueError,'PROSPECTIVE_SETTLEMENT_OPTION_MISMATCH'):settle_policy_elections(w,badperiod,receipts)

                    for q in calls:
                        self.assertTrue(all(o['option']['actor']==q['actor']['id'] for o in q['options']))
                        if q['actor']['id']=='father':self.assertTrue(all('prior_own_statement' not in o['option'] for o in q['options']))
                    self.assertEqual(w['public_history'],before['public_history'])
                    if mode in ('both','reverse','opposed'):
                        self.assertEqual(len(uses),1);self.assertEqual({x['actor'] for x in alloc['supported_practice_doses']},{'mother','father'})
                        if mode in ('both','reverse'):results[mode]=(receipts,uses)
                    else:self.assertFalse(uses);self.assertFalse(alloc['supported_practice_doses'])
                    self.assertFalse(any('own_course_statement' in c for c in actor_access(r.ledger.actor('mother')[1],w).cues))
                    self.assertFalse(any('own_received_course_history' in q for q in prospective_course_packet(w,r.ledger.actor('mother')[1],2)['options']))
                    phase='inspect';seen.clear();before=r.ledger.world()
                    if mode not in ('no_inspection','inhibited'):
                        with self.assertRaisesRegex(ValueError,'CANNOT_BE_EXTERNALLY_REBOUND'):r.step('mother',object_ref=ref)
                        self.assertEqual(before,r.ledger.world())
                    result=r.step('mother');self.assertEqual(result['attempt'],'WAIT' if mode in ('no_inspection','inhibited') else 'INSPECT')
                    self.assertTrue(seen)
                    if mode=='inhibited':self.assertFalse(seen[-1])
                    else:
                        self.assertEqual(len(seen[-1]),1);self.assertIsNone(seen[-1][0]['project_id']);self.assertNotIn('own_course_statement',seen[-1][0])
                    self.assertEqual(do(r,'mother','WAIT')['status'],'PERFORMED');w=r.ledger.world()[1];m=r.ledger.actor('mother')[1]
                    self.assertFalse(any('own_course_statement' in c for c in actor_access(m,w).cues))
                    packet=prospective_course_packet(w,m,2)
                    hist=[h for q in packet['options'] for h in q.get('own_received_course_history',[])]
                    if mode in ('no_inspection','inhibited'):self.assertFalse(hist)
                    else:
                        self.assertTrue(hist);self.assertTrue(all(h['course']['status']==('ELECTED_AND_ALLOCATED' if mode=='both' else 'ELECTED_BUT_WITHHELD') for h in hist))
                        severed=deepcopy(m);severed['evidence_paths']=[p for p in severed['evidence_paths'] if hist[0]['statement_cue_ref'] not in p.get('received_cue_refs',[])]
                        self.assertFalse(any('own_received_course_history' in q for q in prospective_course_packet(w,severed,2)['options']))
                        severed=deepcopy(w);severed['public_history']=[e for e in severed['public_history'] if e.get('primary_occurrence_cue_ref')!=hist[0]['statement_cue_ref']]
                        self.assertFalse(any('own_received_course_history' in q for q in prospective_course_packet(severed,m,2)['options']))
                    self.assertFalse(any('own_received_course_history' in q for q in prospective_course_packet(w,r.ledger.actor('father')[1],2)['options']))
                    phase='next';before=deepcopy(w['public_history'])
                    next_result=r.background(2,supported_rows,electing_actor_ids=['mother','father']);after=r.ledger.world()[1]
                    elected=next(q for q in next_result['prospective_course_policy_elections'] if q['actor']=='mother')
                    self.assertEqual(bool(elected['selected_option_ids']),mode=='no_support')
                    self.assertEqual(bool(next_result['period']['supported_practice_doses']),mode=='no_support')
                    self.assertEqual(before,after['public_history']);self.assertEqual(w['prospective_policy_period_records'][0],after['prospective_policy_period_records'][0])
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
