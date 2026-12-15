"""Actual aggregate bodily care can participate in later particular affect.
The parent's labor and the child's personal meaning remain different owners.
No fabricated daily encounters, attachment inference or guaranteed reply.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_material_provisioning_r16 import family
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_life import LIVED_COURSE_POLICY, require_regulation_admission_sources
from um_sorok_organism.plural_care_paths import choose_one_grounded_plural_acquisition
from um_sorok_organism.co_regulation_history import sourcefree_co_regulation_proposal
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.constitution import materialize,actor_access,compose

class AggregateParticularCareAffect(unittest.TestCase):
    def test_qualified_care_and_qualified_provision_into_distinct_optional_affect(self):
        for mode in ('care_accept','feed_accept','feed_decline','feed_forged','feed_unnamed_prior','care_unfinished','feed_unfinished','feed_unfinished_decline','feed_unfinished_forged','feed_unfinished_unnamed_prior','feed_elected','feed_elected_abstain','feed_elected_unfinished','feed_elected_join','feed_elected_nojoin','feed_elected_badjoin','feed_elected_unfinished_join','feed_elected_unfinished_nojoin','feed_elected_unfinished_badjoin','feed_elected_pair_join','feed_elected_pair_nojoin','feed_elected_pair_badjoin'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                elected='elected' in mode
                abstained=mode.endswith('abstain')
                paired='_pair_' in mode
                unfinished='unfinished' in mode or paired
                unnamed=mode.endswith('unnamed_prior')
                forged=mode.endswith('forged')
                declined=mode.endswith('decline')
                stage={'phase':'origin','offers':[]}
                def policy(task,p):
                    aid=p['actor']['id'] if task!='expression' else None
                    if task=='expression':return {'task':task,'surface':'Ordinary life.'}
                    if task=='prospective_course_election':
                        self.assertTrue(elected)
                        self.assertEqual(aid,'mother')
                        rows=[q for q in p['options'] if q['scope']=='ORDINARY_OWN' and q['option']['operation']=='FEED']
                        q,=rows;self.assertEqual(q['particular_care_recipient_ref'],'nadia')
                        stage['elected_option']=deepcopy(q['option'])
                        return {'task':task,'selected_option_ids':[] if abstained else [q['option']['option_id']]}
                    if task=='actor_attempt':
                        if aid=='nadia' and stage['phase']=='receiving':
                            return {'task':task,'action':'PRACTICE'}
                        if aid=='nadia' and stage['phase']=='later':
                            q=[x for x in p['options'] if x.get('action')=='PRACTICE' and 'supported_own_play' in x.get('basis',[])]
                            return {'task':task,'action':'PRACTICE' if q else 'WAIT'}
                        if elected and aid=='mother' and stage['phase'] in ('origin','training'):
                            q,=[q for q in p['practical_options'] if q['operation']=='FEED' and q.get('project_id')=='care:mother'
                                and q['world_request']['addressed_party_ref']=='nadia' and q.get('selected_feeding_source')=='GIVER_HELD_FOOD']
                            return {'task':task,'practical_option_id':q['option_id']}
                        if stage['phase']=='call' and aid=='mother' and p.get('requesting_actor')=='nadia':
                            return {'task':task,'action':'WAIT' if unfinished else 'CARE'}
                        if stage['phase']=='call' and aid=='nadia':
                            rows=[q for q in p.get('practical_options',[]) if q.get('grounds_status')=='HISTORICALLY_ACQUIRED_CO_REGULATION' and q['world_request']['addressed_party_ref']=='mother']
                            self.assertEqual(len(rows),1)
                            self.assertEqual(rows[0]['particular_care_affective_currents_analytic_only']['status'],'UNRESOLVED_PARTICULAR_CONTRADICTION' if stage.get('second_call') else 'WITHHOLD')
                            return {'task':task,'practical_option_id':rows[0]['option_id']}
                        return {'task':task,'action':'WAIT'}
                    if task!='development':raise AssertionError(task)
                    if elected and aid=='mother' and stage['phase'] in ('origin','training'):
                        rows=[q for q in p.get('historically_possible_recurrent_routines',[]) if q['basis']['operation']=='FEED']
                        return {'task':task,'candidates':[{'kind':'ACQUIRE_RECURRENT_ROUTINE','basis':q['basis'],'window_days':30,
                            'hours_per_active_day':1.,'provisional_exposure_fraction':1.,'food_units_per_active_day':1.} for q in rows]}
                    if aid!='nadia':return {'task':task,'candidates':[]}
                    if stage['phase']=='receiving':
                        from um_sorok_organism.inference_handoffs import expand_development_decisions
                        field='historically_exercised_coregulation_sources';rows=p.get(field,[])
                        if paired:
                            joins=[(i,q) for i,q in enumerate(rows) if q.get('contrasted_particular_call_sources')]
                            self.assertEqual(len(joins),1)
                            i,q=joins[0];stage['join']=deepcopy(q)
                            self.assertEqual([bool(x.get('particular_unfinished_call')) for x in q['contrasted_particular_call_sources']],[True,False])
                            self.assertEqual(len([x for x in rows if x.get('joined_particular_affect')]),2)
                        else:
                            joined=[(i,q) for i,q in enumerate(rows) if q.get('joined_particular_affect')]
                            self.assertEqual(len(joined),1)
                            self.assertEqual(any('joined_particular_affect' not in q for q in rows),not unfinished)
                            i,q=joined[0];stage['join']=deepcopy(q)
                            self.assertEqual('particular_unfinished_call' in q,unfinished)
                            if unfinished:self.assertTrue(q['not_a_completed_care_response_or_received_relief'])
                        if mode.endswith('_nojoin'):return {'task':task,'candidates':[]}
                        answer=expand_development_decisions(p,{'task':task,'decisions':[{'offer':field,'index':i,
                            'construct':'EXERCISED_COREGULATION_FORMATION','augment':{'form':{
                                'id':'supported_own_play','kind':'MEDIATOR','content':'This movement can matter in its own right.',
                                'cues':['performed_practice'],'enables':['PRACTICE'],'scope':{'locations':['home']},'access':'tacit'},
                                'receiving_signs':[{'kind':'performed_practice','source_actor':'nadia'}]}}]})
                        if mode.endswith('_badjoin'):answer['candidates'][0]['formation_basis']['source_form_refs']=[]
                        return answer
                    if stage['phase']=='acquire':
                        if unnamed:
                            return {'task':task,'candidates':sourcefree_co_regulation_proposal(p.get('historically_possible_co_regulation',[]))}
                        return {'task':task,'candidates':choose_one_grounded_plural_acquisition(p.get('historically_possible_plural_care',[]))}
                    kind='RECEIVED_PARTICULAR_CARE' if stage['phase']=='origin' else ('PARTICULAR_CALL_NONRESPONSE_AFFECT' if unfinished else 'PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT')
                    rows=[q for q in p.get('historically_possible_lived_affects',[]) if q['source_kind']==kind]
                    if stage['phase']=='call':
                        if stage.get('second_call'):rows=[q for q in rows if q.get('object_affect_ref')==stage['first_affect']]
                        stage['offers']=deepcopy(rows)
                    if not rows or stage['phase'] not in ('origin','call') or (stage['phase']=='call' and declined):
                        return {'task':task,'candidates':[]}
                    self.assertEqual(len(rows),1)
                    b=deepcopy(rows[0])
                    if stage['phase']=='call' and forged:
                        if unfinished:b['particular_call_nonresponse_source']['original_aggregate_care_basis'][0]['period_ref']='invented'
                        else:b['particular_call_relief_source']['exercised_coregulation_source']['aggregate_origin_care_refs']=['invented']
                    return {'task':task,'candidates':[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,'affect_name':'particular bodily significance',
                        'personal_sense':'This lived encounter can have a different significance.',
                        'course_orientation':'WITHHOLD' if stage['phase']=='origin' else 'APPROACH'}]}
                r=ConstitutiveRuntime(str(Path(d)/'life'),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
                try:
                    w,a=family();w['positions'].clear();w['sites']['home']['ordinary_lived_course']=LIVED_COURSE_POLICY
                    a['nadia']['body']['comfort']=.12;a['nadia']['body']['nutrition']=.15
                    if elected:
                        a['mother']['projects'][0]['addressed_party_ref']='nadia'
                        w['holdings']={'mother':{'food':8.}}
                    r.ledger.initialize(w,list(a.values()))
                    feeding=mode.startswith('feed')
                    first=r.step('mother') if elected else r.step('mother',requested_action='FEED' if feeding else 'CARE',target='nadia')
                    self.assertEqual(first['status'],'PERFORMED')
                    n=r.ledger.actor('nadia')[1];root,=[f for f in n['forms'].values() if f.get('lived_affect')]
                    if elected:
                        stage['phase']='training'
                        for _ in range(2):self.assertEqual(r.step('mother')['status'],'PERFORMED')
                        m=r.ledger.actor('mother')[1]
                        routine,=[q for p in m['projects'] for q in p.get('recurrent_routines',[]) if q['operation']=='FEED']
                        before=r.ledger.world()[1];n0=r.ledger.actor('nadia')[1]
                        stage['phase']='period'
                        result=r.background(4,[],electing_actor_ids=['mother'])
                        after=r.ledger.world()[1];n=r.ledger.actor('nadia')[1]
                        self.assertEqual(after['public_history'],before['public_history'])
                        self.assertEqual(n['experienced_care_events'],n0['experienced_care_events'])
                        self.assertFalse(n['co_regulation_orientations'])
                        self.assertEqual(stage['elected_option']['source_ref'],routine['id'])
                        settlement,=result['prospective_course_material_settlements']
                        row,=[q for q in settlement['outcomes'] if q['source_ref']==routine['id']]
                        self.assertEqual(row['status'],'NOT_ELECTED' if abstained else 'ELECTED_AND_ALLOCATED')
                        if abstained:
                            self.assertFalse(n['undergone_care_periods'])
                            self.assertFalse(after.get('material_provisioning_periods',[]))
                            self.assertEqual(after['holdings'],before['holdings'])
                            stage['phase']='acquire';self.assertEqual(r.step('nadia',requested_action='ORIENT')['status'],'PERFORMED')
                            o,=r.ledger.actor('nadia')[1]['co_regulation_orientations']
                            self.assertEqual(o['source_care_period_refs'],[])
                            self.assertTrue(o['source_lived_care_event_refs'])
                            self.assertTrue(r.verify()['valid']);continue
                        row,=after['material_provisioning_periods']
                        self.assertEqual((row['giver'],row['recipient'],row['source_ref']),('mother','nadia',routine['id']))
                        self.assertEqual(row['consumed_food_units'],4.)
                        self.assertEqual(after['holdings']['mother']['food'],1.)
                    else:
                        stage['phase']='period';start=r.ledger.world()[1]['clock'];kind='QUALIFIED_MATERIAL_FEEDING' if feeding else 'QUALIFIED_REPRODUCTIVE_CARE'
                        src=r.register_historical_routine_source({'kind':kind,'actor':'mother','location':'home','start_clock':start,'end_clock':start+4,
                            'max_hours_per_active_day':2,'description':'particular actual care fixture'})
                        process={'kind':kind,'actor':'mother','recipient':'nadia','location':'home','source_ref':src['source_ref'],
                            'hours_per_active_day':2.,'provisional_exposure_fraction':1.}
                        if feeding:process.update(supply_origin='SHARED_SITE_FOOD',food_units_per_active_day=.5)
                        before=r.ledger.world()[1]
                        r.background(4,[process])
                        after=r.ledger.world()[1];n=r.ledger.actor('nadia')[1]
                        self.assertEqual(after['public_history'],before['public_history'])
                        self.assertFalse(n['co_regulation_orientations']);self.assertEqual(len(n['experienced_care_events']),1)
                    exposure,=n['undergone_care_periods'];self.assertEqual(exposure['historical_exposure_kind'],'MODELED_BODILY_PROVISIONING' if feeding else 'MODELED_BODILY_CO_REGULATION')
                    stage['phase']='acquire';self.assertEqual(r.step('nadia',requested_action='ORIENT')['status'],'PERFORMED')
                    n=r.ledger.actor('nadia')[1];o,=n['co_regulation_orientations']
                    self.assertEqual(o['source_care_period_refs'],[exposure['id']])
                    if elected:
                        self.assertEqual(set(o['source_lived_care_event_refs']),{q['id'] for q in n['experienced_care_events']})
                    else:self.assertEqual(len(o['source_lived_care_event_refs']),int(not unnamed))
                    stage['phase']='call'
                    if forged:
                        snap=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                        with self.assertRaises(ValueError):r.step('nadia')
                        self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),snap)
                        self.assertEqual(len(stage['offers']),1);self.assertTrue(r.verify()['valid']);continue
                    x=r.step('nadia');self.assertEqual((x['attempt'],x['status']),('SIGNAL','PARTIAL' if unfinished else 'PERFORMED'))
                    self.assertEqual(len(stage['offers']),int(not unnamed))
                    n=r.ledger.actor('nadia')[1];w=r.ledger.world()[1]
                    kind='PARTICULAR_CALL_NONRESPONSE_AFFECT' if unfinished else 'PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT'
                    later=[f for f in n['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('source_kind')==kind]
                    self.assertEqual(len(later),int(not declined and not unnamed))
                    if later:
                        f=later[0];b=f['lived_affect']['basis']
                        if unfinished:
                            from um_sorok_organism.types import digest
                            self.assertEqual(b['particular_call_nonresponse_source']['original_aggregate_care_basis'],[{'period_ref':exposure['id'],'period_digest':digest(exposure)}])
                        else:self.assertEqual(b['particular_call_relief_source']['exercised_coregulation_source']['aggregate_origin_care_refs'],[exposure['id']])
                        self.assertEqual(n['forms'][root['id']],root)
                        self.assertEqual(f['lived_affect']['depth'],2)
                        self.assertTrue(lived_affect_standing(materialize(n,w),f))
                        view=r.situated('nadia')
                        rows=[q for o in view['candidate_actions'] for q in o.get('practical_alternatives',[]) if q.get('grounds_status')=='HISTORICALLY_ACQUIRED_CO_REGULATION']
                        self.assertEqual(rows[0]['particular_care_affective_currents_analytic_only']['status'],'UNRESOLVED_PARTICULAR_CONTRADICTION')
                        for key in ('historical_periods','historical_time_allocations','material_provisioning_periods' if feeding else 'reproductive_labor_periods'):
                            cut=deepcopy(w);cut[key]=[]
                            self.assertFalse(lived_affect_standing(materialize(n,cut),f),key)
                            self.assertTrue(lived_affect_standing(materialize(n,cut),root),key)
                            with self.assertRaisesRegex(ValueError,'LIVED_CARE_DESCENDANT_UNQUALIFIED_WORLD_SOURCE'):
                                require_regulation_admission_sources(cut,n,[{'kind':'ADD_FORM','formation_basis':{'source_form_refs':[f['id']]}}])
                        cut=deepcopy(n);cut['co_regulation_orientations'][0]['response_history']=[]
                        self.assertFalse(lived_affect_standing(materialize(cut,w),f))
                        expected_forms=[f['id']]
                        if paired:
                            stage.update(second_call=True,first_affect=f['id']);unfinished=False
                            x=r.step('nadia');self.assertEqual((x['attempt'],x['status']),('SIGNAL','PERFORMED'))
                            nn=r.ledger.actor('nadia')[1];ww=r.ledger.world()[1]
                            second,=[q for q in nn['forms'].values() if q.get('lived_affect',{}).get('basis',{}).get('source_kind')=='PARTICULAR_CALL_RECEIVED_RELIEF_AFFECT']
                            self.assertEqual(second['lived_affect']['basis']['object_affect_ref'],f['id'])
                            self.assertTrue(lived_affect_standing(materialize(nn,ww),second))
                            expected_forms.append(second['id'])
                        if mode.endswith(('_join','_nojoin','_badjoin')):
                            stage['phase']='receiving'
                            before=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                            if mode.endswith('_badjoin'):
                                with self.assertRaisesRegex(ValueError,'UNNAMED_CONTRASTED_PARTICULAR_CALL_SOURCE' if paired else 'UNNAMED_PARTICULAR_CARE_AFFECT_SOURCE'):r.step('nadia')
                                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),before)
                            else:
                                result=r.step('nadia');self.assertEqual((result['attempt'],result['status']),('PRACTICE','PERFORMED'))
                                nn=r.ledger.actor('nadia')[1];ww=r.ledger.world()[1]
                                self.assertEqual('supported_own_play' in nn['forms'],mode.endswith('_join'))
                                if mode.endswith('_join'):
                                    from um_sorok_organism.historical_formation import historical_form_standing
                                    form=nn['forms']['supported_own_play'];b=form['historical_formation']
                                    self.assertEqual(b['source_form_refs'],expected_forms)
                                    self.assertEqual(b['exercised_coregulation_use'],stage['join'])
                                    self.assertTrue(historical_form_standing(materialize(nn,ww),form))
                                    bad=deepcopy(nn);bad['forms'].pop(f['id'])
                                    self.assertFalse(historical_form_standing(materialize(bad,ww),form))
                                    bad=deepcopy(ww);bad['material_provisioning_periods']=[]
                                    self.assertFalse(historical_form_standing(materialize(nn,bad),form))
                                stage['phase']='later';x=r.step('nadia')
                                self.assertEqual(x['attempt'],'PRACTICE' if mode.endswith('_join') else 'WAIT')
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
