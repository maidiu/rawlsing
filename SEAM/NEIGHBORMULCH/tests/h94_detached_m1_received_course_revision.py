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

class DetachedReceivedCourseRevision(unittest.TestCase):
    def test_own_material_consequence_can_change_actual_acquired_course(self):
        from um_sorok_organism.prospective_course_selection import settle_policy_elections
        from um_sorok_organism.prospective_course_selection import prospective_course_packet
        from um_sorok_organism.prospective_course_statement import notice_ref,own_course_rows
        from um_sorok_organism.constitution import actor_access
        calls=[];phase="initial";seen=[];revisions=[]
        def model(task,p):
            if task=='prospective_course_election':
                calls.append(deepcopy(p));aid=p['actor']['id']
                if mode=='forged':return {'task':task,'selected_option_ids':['forged']}
                if mode=='no_partner' and aid=='father' or mode=='opposed_abstain' and aid=='mother':return {'task':task,'selected_option_ids':[]}
                scope='RELEASE' if aid=='mother' else 'ORDINARY_COMPANY'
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
                if phase=='inspect':
                    opts=[q for q in p.get('historically_possible_routine_revisions',[]) if q['basis'].get('own_course_statement_basis')];revisions.extend(deepcopy(opts))
                    if opts and mode in ('resize','pause','forged_basis'):
                        q=opts[0];basis=deepcopy(q['basis'])
                        if mode=='forged_basis':basis['own_course_statement_basis']['course']['status']='forged'
                        return {'task':task,'candidates':[{'kind':'REVISE_RECURRENT_ROUTINE','basis':basis,'mode':'PAUSE' if mode=='pause' else 'RESIZE','interpretive_hypothesis':'A smaller contribution may fit available conditions.',**({'dose':{'hours_per_active_day':2.,'provisional_exposure_fraction':1.}} if mode!='pause' else {})}]}
                for q in p.get('historically_possible_recurrent_routines',[]):
                    if q['basis'].get('coactivity_partner'):return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':90,'hours_per_active_day':4.,'provisional_exposure_fraction':1.}]}
                return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Singing together.'}
            raise AssertionError(task)
        results={}
        with tempfile.TemporaryDirectory() as d:
            for mode in ('resize','no_revision','pause','no_inspection','forged_basis'):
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
                    rows=[p for p in rows if p['actor']!='neighbor']
                    next(q for q in supported_rows if q['actor']=='neighbor')['hours_per_active_day']=2.
                    out=r.background(2,rows,electing_actor_ids=['mother','father']);w=r.ledger.world()[1]
                    self.assertFalse(out['period']['supported_practice_doses']);original=deepcopy(w['prospective_policy_period_records'][0]);source=own['source_ref']
                    phase='inspect';revisions.clear();before=r.ledger.world()
                    if mode=='forged_basis':
                        with self.assertRaisesRegex(ValueError,'UNQUALIFIED_BASIS'):r.step('mother')
                        self.assertEqual(before,r.ledger.world());continue
                    result=r.step('mother');self.assertEqual(result['attempt'],'WAIT' if mode=='no_inspection' else 'INSPECT')
                    w=r.ledger.world()[1];m=r.ledger.actor('mother')[1];src=w['routine_source_registry'][source]
                    if mode=='no_inspection':self.assertFalse(revisions)
                    else:
                        q,=revisions;self.assertEqual(q['basis']['routine_ref'],source);self.assertEqual(q['basis']['own_course_statement_basis']['course']['status'],'ELECTED_BUT_WITHHELD');self.assertNotIn('recent_modeled_own_course_analytic_only',q['basis'])
                    if mode in ('resize','pause'):
                        rev,=src['revisions'];self.assertEqual(rev['effective_dose']['state'],'PAUSED' if mode=='pause' else 'ACTIVE')
                        self.assertEqual(rev['effective_dose']['hours_per_active_day'],4. if mode=='pause' else 2.)
                        from um_sorok_organism.prospective_course_statement import statement_revision_standing
                        self.assertTrue(statement_revision_standing(w,m,rev))
                        bad=deepcopy(m);bad['evidence_paths']=[p for p in bad['evidence_paths'] if rev['basis']['own_course_statement_basis']['statement_cue_ref'] not in p.get('received_cue_refs',[])]
                        self.assertFalse(statement_revision_standing(w,bad,rev));self.assertFalse(release_course_options(w,bad,2))
                    else:self.assertFalse(src.get('revisions'))
                    phase='next';out=r.background(2,supported_rows,electing_actor_ids=['mother','father']);after=r.ledger.world()[1]
                    if mode=='resize':
                        self.assertEqual(sorted(q['supported_hours'] for q in out['period']['supported_practice_doses']),[4.,4.]);self.assertEqual(len(out['period']['supported_practice_doses']),2)
                        use=[q for q in release_time_use_history(after).values() if q['start_clock']==w['clock']];self.assertEqual(len(use),1);self.assertEqual(use[0]['explicit_course_hours'],4.)
                    else:self.assertFalse(out['period']['supported_practice_doses'])
                    self.assertEqual(after['prospective_policy_period_records'][0],original);self.assertTrue(r.verify()['valid'])
                finally:r.close()
