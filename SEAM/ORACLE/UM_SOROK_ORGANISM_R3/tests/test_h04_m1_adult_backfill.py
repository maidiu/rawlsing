"""Whole supplied fictional instrument and distinct bounded histories, same runtime."""
import tempfile
import unittest
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.types import copy, canonical
from um_sorok_organism.constitution import materialize, actor_access, compose
from um_sorok_organism.bounded_adult_history import MODE

ANSWERS={'q001':'rarely','q002':'more often','q003':'unsure'}
QUESTIONS=[{'id':q,'wording':'Question '+q,'values':['rarely','more often','unsure']} for q in ANSWERS]


def source(op='WORK',kind='SUPPLIED_SURVEY_CONFIGURATION'):
    packet={'source_ref':'fixture:whole-instrument','input_kind':kind,
            'answers':copy(ANSWERS), 'historical_organization_mode':MODE,
            'historically_supported_alternatives':[{'source_ref':'fixture:explicit-historical-alternative',
              'historical_scope':'adolescent and early adult labor practice',
              'grade':'SOURCEFREE_FICTIONAL_ALTERNATIVE', 'material_practice_constraints':[
                  {'id':'period-constraint','operation':op,'location':'workshop',
                   'earliest_age_day':5000,'latest_age_day':10000,'max_participation_days':800,
                   'cue_terms':['morning_arrangement','piece_rate'] }]}]}
    if kind in ('THIN_BIOGRAPHY','AUTHORED_WORLD_HISTORY'):
        packet.update(answers={},source_grade='EXPLICIT_FICTIONAL_HISTORICAL_INPUT',
                      biographical_context={'ordinary_activity':'workshop participation'})
    return packet


class AdultBackfill(unittest.TestCase):
    def provider(self,mode,seen):
        def propose(task,p):
            if task=='adult_constructor':
                seen.append(copy(p)); op=p['issued_practice_constraints']['period-constraint']['operation']
                period={'id':'practice','constraint_ref':'period-constraint', 'start_age_day':7000,
                        'end_age_day':8000,'participation_fraction':.5,
                        'support_configuration':'ARRANGEMENT_UNRESOLVED'}
                f={'id':'formed','kind':'PRACTICE','content':'The morning task is a way to contribute something lasting.',
                   'object':'continuing useful contribution','cues':['morning_arrangement'],
                   'enables':[op],'scope':{'locations':['workshop']},'access':'tacit'}
                project={'id':'undertaking','object':'a useful contribution','motive':'something lasting',
                         'means':[op],'priority':.8}
                plan={'periods':[period],'formations':[{'period_refs':['practice'],'form':f,'project':project}], 'relations':[]}
                if mode=='conflict':
                    other=copy(f);other.update(id='reservation',content='The pace presses against my own purposes.',enables=[],
                           tendencies=[{'action':op,'polarity':'WITHHOLD'}])
                    f['tendencies']=[{'action':op,'polarity':'APPROACH'}]
                    plan['formations'].append({'period_refs':['practice'],'form':other,'project':None})
                elif mode=='inhibit':
                    other=copy(f);other.update(id='reservation',content='The pace presses against my own purposes.',enables=[],
                            tendencies=[{'action':op,'polarity':'WITHHOLD'}])
                    plan['formations'].append({'period_refs':['practice'],'form':other,'project':None})
                elif mode=='forged':period['constraint_ref']='invented'
                elif mode=='too_much':period['participation_fraction']=1
                elif mode=='overlap':
                    period['participation_fraction']=.8
                    other=copy(period);other['id']='other';other['participation_fraction']=.2
                    # Both overlap and exceed the available authored dose; use distinct period checks below.
                    plan['periods'].append(other)
                elif mode in ('mixed_alternatives','overlap_time'):
                    other=copy(period);other['id']='other';other['constraint_ref']='second';other['participation_fraction']=.8
                    period['participation_fraction']=.5
                    if mode=='mixed_alternatives':other.update(start_age_day=8000,end_age_day=9000)
                    plan['periods'].append(other)
                elif mode=='leak':f['object']='q001'
                elif mode=='untyped_kind':f['kind']='WORLD_PERMISSION'
                elif mode=='unissued_operation':f['enables']=['TELEPORT']
                elif mode=='wrong_cue':f['cues']=['invented']
                elif mode=='inert':plan['formations']=[]
                elif mode=='absent_period':plan['formations'][0]['period_refs']=['not_here']
                elif mode=='world_right':project['world_permission']='guaranteed'
                elif mode=='unissued_place':f['scope']={'locations':['hall']}
                reply={'task':task,'historical_organization':plan}
                if mode=='parallel':reply['forms']=[{'id':'foreign'}]
                return reply
            if task=='actor_attempt':
                rows=[x for x in p['practical_options'] if x.get('project_id')=='undertaking']
                return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
            if task=='development':
                ex=p['experience']
                if (mode=='afterlife' and p['actor']['id']=='parent' and ex.get('own_action')=='WORK'
                        and ex.get('status')=='PERFORMED' and 'afterlife' not in p.get('actor_forms',{})):
                    signs=[c for c in ex['perceived_cues'] if c.get('kind')=='performed_work' or 'morning_arrangement' in c.get('tags',[])]
                    # Qualification is against the receipt actually supplied to this actor.
                    if signs:
                        work=next(c for c in signs if c.get('kind')=='performed_work')
                        term=work['kind']
                        return {'task':task,'candidates':[{'kind':'ADD_FORM',
                             'form':{'id':'afterlife','kind':'MEDIATOR','content':'A paid morning now matters as a concrete contribution.',
                                     'cues':[term],'enables':['WORK'],'scope':{'locations':['workshop']}},
                             'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[c['id'] for c in signs],
                                                'prior_episode_refs':[],'source_form_refs':['formed']},
                             'activity_refs':['undertaking']}]}
                return {'task':task,'candidates':[]} 
            if task=='expression':return {'task':task,'surface':'An ordinary morning.'}
            if task=='blind_adult_interview':
                seen.append(copy(p))
                self.assertNotIn('pseudo_respondent',p)
                self.assertNotIn('source_ref',p['actor'])
                self.assertNotIn('asserted_answer',canonical(p['actor']))
                self.assertEqual(len(p['instrument']),3)
                forms=p['actor']['acquired_non_questionnaire_forms']
                if forms and 'WORK' in forms['formed']['enables']:
                    return {'task':task,'responses':{'q001':{'value':'more often','source_refs':['form:formed'],
                                  'status':'HYPOTHETICAL_ACTOR_FUNCTION_READOUT'}}}
                return {'task':task,'responses':{}}
            raise AssertionError(task)
        return ValidatingSemanticService(CallbackLLMProvider(propose))

    def run_arm(self,path,op,mode='formed',kind='SUPPLIED_SURVEY_CONFIGURATION',deny=False):
        seen=[];svc=self.provider(mode,seen);rt=ConstitutiveRuntime(str(path),semantic=svc)
        try:
            packet=source(op,kind)
            # No backfill permission. A separate world authority can block the very same means.
            structural=None
            if deny:
                structural={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':'fixture:independent-gate',
                    'positions':[],'rules':[{'id':'gate','operation':op,'location':'workshop','source_ref':'fixture:independent-gate',
                        'effective_from':0,'effective_until':None,'all_of':[{'kind':'CURRENT_SITE','equals':'hall'}]}]}
            rt.initialize([('parent','Parent',packet)],authored_structural_history=structural)
            self.assertEqual(seen[0]['pseudo_respondent']['answers'],packet['answers'])
            a=rt.ledger.actor('parent')[1];w=rt.ledger.world()[1]
            self.assertEqual(w['material_claims'],[])
            self.assertEqual(a['lived_genesis_episodes'],[])
            self.assertEqual(a['practice_exposures'][0]['actual_individual_events'],'NOT_RECONSTRUCTED')
            self.assertNotIn('formed',rt.snapshot('nadia')['forms'])
            self.assertEqual(rt.interview('parent',list(ANSWERS))['responses'],{})
            probe=rt.blind_interview_evidenced('parent',QUESTIONS)
            self.assertTrue(probe['source_answer_keys_not_supplied'])
            self.assertEqual(probe['respondent_fidelity'],'NOT_MEASURED')
            self.assertEqual(rt.step('parent',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
            rt.cue(kind='morning',tags=['morning_arrangement'],location='workshop',lasting_ticks=0)
            # Simulate a severed actor-local compressed ancestry only in a detached composition.
            a=rt.ledger.actor('parent')[1];w=rt.ledger.world()[1]
            a['practice_exposures']=[]
            from um_sorok_organism.historical_parent_bridge import actor_only_interview_packet
            blinded=actor_only_interview_packet(a,list(ANSWERS),w)
            self.assertEqual(blinded['actor']['acquired_non_questionnaire_forms'],{})
            self.assertEqual(blinded['actor']['activities'],[])
            self.assertNotIn('formed',{f['id'] for f in compose(materialize(a,w),actor_access(a,w)).recruited})
            rt.close();rt=ConstitutiveRuntime(str(path),semantic=svc)
            before=rt.ledger.world()[1]
            result=rt.step('parent');after=rt.ledger.world()[1]
            self.assertTrue(rt.verify()['valid'])
            if mode=='afterlife':
                rt.close();rt=ConstitutiveRuntime(str(path),semantic=svc)
                recruited={f['id'] for f in rt.situated('parent')['recruited']}
                self.assertNotIn('formed',recruited)
                self.assertIn('afterlife',recruited)
                later=rt.step('parent')
                self.assertEqual((later['attempt'],later['status']),('WORK','PERFORMED'))
                self.assertEqual(rt.ledger.world()[1]['accounts']['parent'],.5)
            return result,before,after,probe,rt.ledger.actor('parent')[1]
        finally:rt.close()

    def test_same_whole_instrument_different_history_and_world(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            a=self.run_arm(root/'a.db','WORK'); b=self.run_arm(root/'b.db','PRACTICE')
            self.assertEqual((a[0]['attempt'],b[0]['attempt']),('WORK','PRACTICE'))
            self.assertEqual(a[0]['status'],'PERFORMED');self.assertEqual(b[0]['status'],'PERFORMED')
            self.assertEqual(a[2]['accounts']['parent']-a[1]['accounts']['parent'],.25)
            self.assertEqual(b[2]['accounts']['parent'],b[1]['accounts']['parent'])
            self.assertEqual(a[3]['responses'],{'q001':'more often'});self.assertEqual(b[3]['responses'],{})
            blocked=self.run_arm(root/'blocked.db','WORK',deny=True)
            self.assertEqual(blocked[0]['status'],'BLOCKED')
            self.assertEqual(blocked[1]['accounts'],blocked[2]['accounts'])

    def test_thin_and_authored_entrance_and_contradiction(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for kind in ('THIN_BIOGRAPHY','AUTHORED_WORLD_HISTORY'):
                result=self.run_arm(root/(kind+'.db'),'WORK',kind=kind)
                self.assertEqual(result[0]['attempt'],'WORK')
                self.assertEqual(result[4]['initialization']['observed_question_count'],0)
            conflict=self.run_arm(root/'conflict.db','WORK',mode='conflict')
            self.assertEqual(conflict[0]['attempt'],'WORK')
            self.assertEqual(set(conflict[4]['forms']),{'formed','reservation'})
            inhibited=self.run_arm(root/'inhibit.db','WORK',mode='inhibit')
            self.assertEqual(inhibited[0]['attempt'],'WAIT')
            self.assertEqual(inhibited[1]['accounts'],inhibited[2]['accounts'])

    def test_adult_initialization_to_actual_lived_reconstitution(self):
        with tempfile.TemporaryDirectory() as d:
            result,before,after,probe,actor=self.run_arm(Path(d)/'life.db','WORK',mode='afterlife')
            self.assertEqual(result['status'],'PERFORMED')
            form=actor['forms']['afterlife']
            receipt=form['historical_formation']
            self.assertEqual(receipt['source_form_refs'],['formed'])
            self.assertEqual(receipt['actor'],'parent')
            self.assertNotEqual(form['origin'],['fictional_init:parent'])
            self.assertTrue(any(e['event_ref']==receipt['event'] for e in actor['lived_genesis_episodes']))
            self.assertTrue(any(l['source']=='afterlife' and l['target']=='undertaking' for l in actor['activity_links']))

    def test_adversarial_initialization_atomicity(self):
        for mode in ('forged','too_much','overlap','leak','unissued_operation','wrong_cue',
                     'inert','absent_period','world_right','unissued_place','parallel','untyped_kind',
                     'mixed_alternatives','overlap_time'):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as d:
                rt=ConstitutiveRuntime(str(Path(d)/'a.db'),semantic=self.provider(mode,[]))
                try:
                    packet=source()
                    if mode in ('mixed_alternatives','overlap_time'):
                        alternative=packet['historically_supported_alternatives'][0]
                        second=copy(alternative['material_practice_constraints'][0]);second['id']='second'
                        if mode=='mixed_alternatives':
                            second_alt=copy(alternative);second_alt['source_ref']='fixture:other-alternative'
                            second_alt['material_practice_constraints']=[second]
                            packet['historically_supported_alternatives'].append(second_alt)
                        else:alternative['material_practice_constraints'].append(second)
                    with self.assertRaises(ValueError):rt.initialize([('parent','Parent',packet)])
                    self.assertEqual(rt.ledger.actors(),{})
                    for table in ('worlds','actors','source_seals','events'):
                        self.assertEqual(rt.ledger.conn.execute('SELECT count(*) FROM '+table).fetchone()[0],0)
                finally:rt.close()

if __name__=='__main__':unittest.main()
