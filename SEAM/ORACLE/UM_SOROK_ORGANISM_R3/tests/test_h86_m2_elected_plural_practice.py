"""A guardian's actual release enables a particular independently acquired ensemble."""
from pathlib import Path
from copy import deepcopy
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.routine_sources import acquired_routine_processes
from um_sorok_organism.dependent_care import SUPPLEMENTAL_POLICY,care_time_notice_ref
from um_sorok_organism.release_course_election import release_course_options,resolve_release_course_election,company_course_options,resolve_company_course_election
from um_sorok_organism.released_care_time import release_time_use_history
from test_h42_m2_dependent_care import fixture,do,offer

class ElectedPluralPractice(unittest.TestCase):
    def test_independent_ensemble_and_actual_release(self):
        semantic_choices={};affect_round={};interruption_offers=[]
        def model(task,p):
            if task=='prospective_course_election':
                aid=p['actor']['id']
                expected='RELEASE' if aid=='mother' else 'ORDINARY_COMPANY'
                candidates=[x for x in p['options'] if x['scope']==expected
                            and x['option']['operation']=='SING'
                            and x.get('own_particular_company_history')]
                self.assertEqual(len(candidates),1)
                q=candidates[0];hist=q['own_particular_company_history']
                self.assertEqual(hist['known_company_refs'],sorted({'mother','father','friend'}-{aid}))
                self.assertEqual(len(hist['own_particular_occasions']),3)
                self.assertNotIn('situated_course_alternatives',q)
                affects=q.get('particular_company_affective_organizations',[])
                if aid=='mother':
                    self.assertEqual({x['orientation'] for x in affects},{'APPROACH','WITHHOLD'})
                    self.assertEqual({x['depth'] for x in affects},{1,2})
                elif aid=='father':
                    self.assertEqual([x['orientation'] for x in affects],['NO_DIRECT_TENDENCY'])
                else:self.assertFalse(affects)
                semantic_choices[aid]=deepcopy(hist)
                take=not (mode in ('semantic_no_partner','semantic_interruption','semantic_interruption_decline') and aid=='friend')
                return {'task':task,'selected_option_ids':[q['option']['option_id']] if take else []}
            if task=='actor_attempt':
                if stage=='inspect' and p['actor']['id']=='mother':
                    for q in p['practical_options']:
                        if q['operation']=='INSPECT' and q.get('grounds_status')=='ACTOR_ACCESSIBLE_COURSE_STATEMENT_DESK':
                            return {'task':task,'practical_option_id':q['option_id']}
                    raise AssertionError('own course desk not offered')
                if p['actor']['id']=='mother' and not p.get('requesting_actor'):
                    for q in p.get('ensemble_options',[]):
                        if q['invited_actor_refs']==['father','friend']:return {'task':task,'practical_option_id':q['option_id']}
                if p.get('requesting_actor')=='mother':
                    for q in p['practical_options']:
                        if q['operation']=='SING' and q['project_id']=='song':return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                aid=p['actor']['id'];cs=[]
                if stage=='inspect':
                    offers=[b for b in p.get('historically_possible_lived_affects',[])
                            if b['source_kind']=='OWN_COLLECTIVE_INTERRUPTION']
                    if aid=='mother':
                        interruption_offers.extend(deepcopy(offers))
                        if offers and mode=='semantic_interruption':
                            cs.append({'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':offers[0],
                                'affect_name':'Unexpected relief','personal_sense':'The interruption made room for myself.',
                                'course_orientation':'WITHHOLD'})
                    else:self.assertFalse(offers)
                    return {'task':task,'candidates':cs}
                if semantic_mode and aid in ('mother','father'):
                    offers=[b for b in p.get('historically_possible_lived_affects',[])
                            if b['source_kind']=='OWN_PARTICULAR_ENSEMBLE']
                    if offers:
                        count=affect_round.get(aid,0)
                        affect_round[aid]=count+1
                        if count==0 or (aid=='mother' and count==1):
                            parent=count==1
                            b=next(b for b in offers if bool(b.get('object_affect_ref'))==parent)
                            name=('Ambivalence' if parent else 'Belonging' if aid=='mother' else 'Familiarity')
                            orientation=('WITHHOLD' if parent else 'APPROACH' if aid=='mother' else 'NO_DIRECT_TENDENCY')
                            cs.append({'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,'affect_name':name,
                                'personal_sense':('I want time apart as well.' if parent else
                                    'Making sound with these people matters to me.' if aid=='mother' else
                                    'This ordinary company has become familiar.'),'course_orientation':orientation})
                for q in p.get('historically_possible_recurrent_routines',[]):
                    if q['basis'].get('coactivity_group'):
                        cs.append({'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':90,'hours_per_active_day':4.,'provisional_exposure_fraction':1.});break
                return {'task':task,'candidates':cs}
            if task=='expression':return {'task':task,'surface':'Singing together.'}
            raise AssertionError(task)
        results={}
        with tempfile.TemporaryDirectory() as d:
            for mode in ('both','reverse','no_support','no_partner','partner_overbooked','no_guardian_choice',
                         'semantic_both','semantic_no_partner','semantic_interruption','semantic_interruption_decline'):
                semantic_choices.clear();affect_round.clear();interruption_offers.clear()
                stage='ordinary'
                semantic_mode=mode.startswith('semantic_')
                r=ConstitutiveRuntime(str(Path(d)/mode),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,p=fixture();w['dependent_care_programs']['nursery'].update(duration=20,supplemental_guardian_care={'policy':SUPPLEMENTAL_POLICY,'pairs':[{'guardian':'mother','child':'nadia'}]})
                    p.append(adult('friend','Friend','workshop'))
                    program=w['dependent_care_programs']['nursery'];ref=care_time_notice_ref(program);program['supplemental_guardian_care']['statement_notice_ref']=ref
                    w['public_notices']=[{'id':ref,'location':'workshop','public':True,'origin_rule_ref':program['id'],'public_text':'Own care time statements.','public_terms':['care_time_inquiry']}]
                    if mode.startswith('semantic_interruption'):
                        from um_sorok_organism.prospective_course_statement import notice_ref
                        desk=notice_ref('workshop')
                        w['sites']['workshop']['prospective_course_statement_notice_ref']=desk
                        w['public_notices'].append({'id':desk,'location':'workshop','public':True,
                            'origin_rule_ref':'workshop','public_text':'Own course statements.',
                            'public_terms':['own_course_inquiry']})
                    for a in p:
                        if a['id'] in ('father','friend','mother'):
                            a['location']='workshop';a['projects'].append({'id':'song','object':'sing together','means':['SING'],'status':'active'})
                        if a['id']=='neighbor':a['location']='home';a['projects'].append({'id':'nursery-care','object':'care','means':['CARE'],'status':'active'})
                    r.ledger.initialize(w,p)
                    for _ in range(3):self.assertEqual((r.step('mother')['attempt']),'SING')
                    if semantic_mode:
                        from um_sorok_organism.expectation_afterlife import lived_affect_standing
                        actors=r.ledger.actors()
                        for who,n in [('mother',2),('father',1),('friend',0)]:
                            a=actors[who]
                            fs=[f for f in a['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('ensemble_affect_scope')]
                            self.assertEqual(len(fs),n)
                            self.assertTrue(all(lived_affect_standing(a,f) for f in fs))
                    rows=[{**q,'routine_window_application':'SITUATED_CONDITIONAL_ROUTINE'} for q in acquired_routine_processes(r.ledger.world()[1])];self.assertEqual(len(rows),3)
                    self.assertEqual(do(r,'mother','MOVE',obj='home')['status'],'PERFORMED');self.assertEqual(do(r,'mother','CARRY_CHILD','nadia','workshop')['status'],'PERFORMED');self.assertEqual(do(r,'neighbor','MOVE',obj='workshop')['status'],'PERFORMED');_,o=offer(r);self.assertEqual(do(r,'neighbor','ACCEPT_DEPENDENT_CARE','mother',o)['status'],'PERFORMED')
                    rows=[]
                    start=r.ledger.world()[1]['clock']
                    for a,h in [('mother',16),('neighbor',4)]:
                        src=r.register_historical_routine_source({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':a,'location':'workshop','start_clock':start,'end_clock':start+10,'max_hours_per_active_day':h,'description':'qualified care'})
                        rows.append({'kind':'QUALIFIED_REPRODUCTIVE_CARE','actor':a,'recipient':'nadia','location':'workshop','source_ref':src['source_ref'],'hours_per_active_day':h,'provisional_exposure_fraction':1.})
                    r.background(2,rows);self.assertEqual(do(r,'mother','INSPECT',obj=ref)['status'],'PERFORMED')
                    w=r.ledger.world()[1];actors=r.ledger.actors();m=actors['mother'];options=release_course_options(w,m,2);self.assertEqual(len(options),1)
                    own=options[0];self.assertEqual(own['company_basis_status'],'OWN_ACQUIRED_COMPANY_NOT_COUNTERPART_ASSENT')
                    self.assertEqual(len(own['known_company_refs']),2);self.assertFalse(release_course_options(w,actors['father'],2))
                    # HA LXVIII: own particular ensemble history is available
                    # independently of any other participant's future election.
                    from um_sorok_organism.prospective_course_selection import prospective_course_packet
                    packet=prospective_course_packet(w,m,2)
                    issued=next(x for x in packet['options'] if x['option']['option_id']==own['option_id'])
                    history=issued['own_particular_company_history']
                    self.assertEqual(history['known_company_refs'],['father','friend'])
                    self.assertEqual(len(history['own_particular_occasions']),3)
                    self.assertTrue(all(x['received_member_refs']==['father','friend'] for x in history['own_particular_occasions']))
                    self.assertNotIn('situated_course_alternatives',issued)
                    if mode!='no_guardian_choice' and not semantic_mode:rows+=resolve_release_course_election(w,m,2,[own['option_id']])
                    for who in own['known_company_refs']:
                        opts=company_course_options(w,actors[who],2);self.assertEqual(len(opts),1)
                        self.assertNotIn('prior_own_statement',opts[0]);self.assertNotIn('statement_cue_ref',opts[0])
                        with self.assertRaisesRegex(ValueError,'UNAVAILABLE_OPTION'):resolve_company_course_election(w,m,2,[opts[0]['option_id']])
                        if semantic_mode or (mode=='no_partner' and who=='friend'):continue
                        rows+=resolve_company_course_election(w,actors[who],2,[opts[0]['option_id']])
                    if mode=='no_support':rows=[p for p in rows if p['actor']!='neighbor']
                    if mode=='no_guardian_choice':
                        # No guardian proposal: no complete independently matched group.
                        self.assertFalse(any(p['actor']=='mother' and p.get('release_course_option_ref') for p in rows))
                    start=w['clock']
                    if mode=='partner_overbooked':
                        src=r.register_historical_routine_source({'kind':'QUALIFIED_OTHER_OBLIGATION','actor':'father','location':'workshop','start_clock':start,'end_clock':start+10,'max_hours_per_active_day':16,'description':'independent other occupation'})
                        rows.append({'kind':'QUALIFIED_OTHER_OBLIGATION','actor':'father','location':'workshop','source_ref':src['source_ref'],'hours_per_active_day':16.,'provisional_exposure_fraction':1.})
                    before=r.ledger.world()[1]
                    if semantic_mode:
                        result=r.background(2,rows,electing_actor_ids=['mother','father','friend'])
                        self.assertEqual(set(semantic_choices),{'mother','father','friend'})
                        self.assertEqual(len({q['own_course_ref'] for q in semantic_choices.values()}),3)
                    else:r.background(2,list(reversed(rows)) if mode=='reverse' else rows)
                    w=r.ledger.world()[1];alloc=w['historical_time_allocations'][-1];uses=release_time_use_history(w)
                    self.assertEqual(w['public_history'],before['public_history']);self.assertEqual(alloc['actor_hour_claims_per_day']['mother'],16.)
                    if mode in ('both','reverse','semantic_both'):
                        q=next(iter(uses.values()));self.assertEqual(q['explicit_course_hours'],8.);self.assertEqual({x['actor'] for x in alloc['supported_practice_doses']},{'mother','father','friend'});self.assertTrue(all(x['supported_hours']==8. and len(x['required_reserve_claim_refs'])==3 for x in alloc['supported_practice_doses']));self.assertEqual(alloc['actor_hour_claims_per_day']['father'],4.)
                        self.assertEqual(q['release_course_option_ref'],own['option_id']);partners=[p for p in w['historical_periods'][-1]['processes'] if p.get('company_course_option_ref')];self.assertEqual(len(partners),2)
                        self.assertTrue(all(p['company_course_option_ref']==p['company_course_election_basis']['option_id'] for p in partners))
                        bad=deepcopy(w);next(p for p in bad['historical_periods'][-1]['processes'] if p.get('company_course_option_ref'))['company_course_election_basis']['known_company_refs']=[]
                        with self.assertRaisesRegex(ValueError,'COMPANY_ELECTION_HISTORICAL_BASIS_DIVERGENCE'):release_time_use_history(bad)
                        results[mode]=(q,{k:v['body'] for k,v in r.ledger.actors().items()})
                        bad=deepcopy(w);bad['historical_periods'][-1]['processes']=[x for x in bad['historical_periods'][-1]['processes'] if x['actor']!='friend']
                        with self.assertRaises(ValueError):release_time_use_history(bad)
                    else:self.assertFalse(uses);self.assertFalse(alloc['supported_practice_doses'])
                    if mode.startswith('semantic_interruption'):
                        from um_sorok_organism.collective_interruption import qualified_interruption_refs
                        from um_sorok_organism.expectation_afterlife import lived_affect_standing,prospective_ensemble_affects
                        from um_sorok_organism.constitution import materialize,actor_access,compose
                        self.assertFalse(qualified_interruption_refs(w,r.ledger.actors()['mother']))
                        stage='inspect';result=r.step('mother')
                        self.assertEqual(result['attempt'],'INSPECT');self.assertEqual(result['status'],'PERFORMED')
                        a=r.ledger.actors()['mother'];w=r.ledger.world()[1]
                        self.assertEqual(len(interruption_offers),1)
                        basis=interruption_offers[0];source=basis['own_collective_interruption_source']
                        self.assertEqual(source['interruption_kind'],'ELECTED_NOT_ALLOCATED')
                        self.assertEqual(source['scope']['company_refs'],['father','friend'])
                        self.assertEqual(basis['current_cue_ref'],source['statement']['statement_cue_ref'])
                        self.assertIn(source['id'],qualified_interruption_refs(w,a))
                        forms=[f for f in a['forms'].values() if f.get('lived_affect',{}).get('basis')==basis]
                        self.assertEqual(len(forms),int(mode=='semantic_interruption'))
                        if forms:
                            f=forms[0];const=materialize(a,w);access=actor_access(a,w)
                            self.assertTrue(lived_affect_standing(const,f))
                            self.assertIn(f['id'],[x['id'] for x in compose(const,access).recruited])
                            view={**a,'qualified_collective_interruption_refs':qualified_interruption_refs(w,a)}
                            self.assertIn(f['id'],[x['affect_ref'] for x in prospective_ensemble_affects(view,own)])
                            cut=deepcopy(w);cut['prospective_policy_period_records']=[]
                            self.assertFalse(lived_affect_standing(materialize(a,cut),f))
                            self.assertTrue(lived_affect_standing(materialize(a,w),f))
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
            self.assertEqual(results['both'],results['reverse'])
