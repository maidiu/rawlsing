"""Actual elected expressive investment -> independent Other -> recursively recruited value."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h162_material_play import play_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import drop_in_ref,history,occasion_terms,next_boundary
from um_sorok_organism.material_investments import material_investment_standing
from um_sorok_organism.development import InvalidDevelopment

class MaterialPlayRecursiveReconstitution(unittest.TestCase):
    def arm(self,db,mode):
        s={'stage':'read','offers':[],'options':[],'reconstitutions':[]}
        def policy(task,p):
            stage=s['stage']
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if stage=='trial':
                    rows=[q for q in p.get('possible_end_trials',[]) if q.get('selected_occasion_terms',{}).get('activity_object_ref')=='tile']
                    if rows:return {'task':task,'possible_end_trial_id':rows[0]['trial_id']}
                op='INSPECT' if stage=='read' else 'TURN_OBJECT'
                rows=[q for q in p.get('practical_options',[]) if q.get('operation')==op
                      and q.get('grounds_status')=='ACTOR_LOCAL_PREPROJECT_ORDINARY_OCCASION']
                if stage in ('read','own','later','exercise','probe') and rows:
                    s['options'].extend(rows)
                    result={'task':task,'practical_option_id':rows[0]['option_id']}
                    if stage=='exercise' and mode!='no_election':
                        choices=[q for q in rows[0].get('material_exercise_choices',[]) if q['orientation']=='SUSTAIN']
                        self.assertEqual(len(choices),1)
                        result['material_exercise_investment_ref']=choices[0]['investment_ref'] if mode!='forge_election' else 'invented'
                    return result
                return {'task':task,'action':'WAIT'}
            if task=='development':
                if p['actor']['id']!='a':return {'task':task,'candidates':[]}
                if stage=='form':
                    rows=p.get('historically_possible_material_play_ends',[])
                    if rows:
                        b=rows[-1]
                        return {'task':task,'candidates':[{'kind':'NOTICE_POSSIBLE_END',
                            'possible_object':'Explore the changing coloured surface for its own sake.',
                            'possible_means':['TURN_OBJECT'],'cue_terms':[],
                            'perceived_cue_ref':b['perceived_cue_ref'],'origin_material_object_ref':'tile',
                            'material_play_end_basis':b}]}
                if stage=='later':
                    rows=[b for q in p.get('historically_possible_material_meanings',[])
                          for b in q.get('historically_possible_play_trial_investments',[])]
                    s['offers'].extend(rows)
                    if rows:
                        b=deepcopy(rows[-1])
                        return {'task':task,'candidates':[{'kind':'INVEST_MATERIAL_OBJECT',
                            'material_object_ref':'tile','orientation':o,'material_play_investment_basis':b}
                            for o in ('SUSTAIN','WITHHOLD')]}
                if stage=='other':
                    rows=[b for q in p.get('historically_possible_material_meanings',[])
                          for b in q.get('historically_possible_play_reconstitutions',[])]
                    s['reconstitutions'].extend(rows)
                    if rows and mode!='decline_revision':
                        b=deepcopy(rows[-1])
                        if mode=='forge_revision':b['prior_investment_ref']='invented'
                        return {'task':task,'candidates':[{'kind':'INVEST_MATERIAL_OBJECT',
                            'material_object_ref':'tile','orientation':'UNRESOLVED','material_play_reconstitution_basis':b}]}
                return {'task':task,'candidates':[]}
            raise AssertionError(task)
        def reopen():return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
        def advance(r,clock):
            s['stage']='wait'
            while (world:=r.ledger.world()[1])['clock']<clock:
                now=world['clock'];days=min(4,clock-now)
                boundary=next_boundary(world,days)
                if boundary is not None:days=min(days,boundary['at']-now)
                self.assertGreater(days,0)
                r.background(days)
            self.assertEqual(r.ledger.world()[1]['clock'],clock)
        r=reopen()
        try:
            w=play_world()
            w['ordinary_occasion_charters']['evening']['series_occurrences']=5
            w['public_notices'][0]['ordinary_occasion_terms']=occasion_terms(w['ordinary_occasion_charters']['evening'])
            r.ledger.initialize(w,[adult('a','A'),adult('b','B'),adult('c','C','workshop')])
            self.assertEqual(r.step('a')['status'],'PERFORMED')
            advance(r,4);s['stage']='own';self.assertEqual(r.step('a')['status'],'PERFORMED')
            s['stage']='form';self.assertEqual(r.step('b',requested_action='TURN_OBJECT',object_ref=drop_in_ref('evening',4))['status'],'PERFORMED')
            advance(r,12);s['stage']='trial'
            r.step('a')
            a=r.ledger.actor('a')[1];self.assertFalse(a['projects'])
            self.assertEqual(sum(len(e.get('trial_history',[])) for e in a['possible_ends']),1)
            advance(r,20);self.assertTrue(r.verify()['valid'])
        finally:r.close()
        r=reopen()
        try:
            s['stage']='later'
            self.assertEqual(r.step('a')['status'],'PERFORMED')
            self.assertTrue(s['offers'])
            a=r.ledger.actor('a')[1];rs=a['material_investments']
            self.assertEqual(len(rs),2)
            self.assertFalse(a['projects'])
            for record in rs:
                self.assertTrue(material_investment_standing(a,record))
                b=record['material_play_investment_basis']
                for key,ref in (('object_encounters',b['prior_trial_course']['encounter']['encounter_ref']),
                               ('participation_history',b['later_independent_course']['participation_ref']),
                               ('possible_ends',b['possible_end_ref'])):
                    cut=deepcopy(a);cut[key]=[q for q in cut[key] if q['id']!=ref]
                    self.assertFalse(material_investment_standing(cut,record))
                cut=deepcopy(a)
                for e in cut['possible_ends']:e['trial_history']=[]
                self.assertFalse(material_investment_standing(cut,record))
            self.assertFalse(r.ledger.actor('b')[1]['material_investments'])
            advance(r,28)
            self.assertTrue(r.verify()['valid'])
        finally:r.close()
        r=reopen()
        try:
            s['stage']='exercise';s['options'].clear()
            if mode=='forge_election':
                before=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                with self.assertRaisesRegex(ValueError,'UNISSUED_MATERIAL_EXERCISE_INVESTMENT'):r.step('a')
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),before)
                return
            self.assertEqual(r.step('a')['status'],'PERFORMED')
            a=r.ledger.actor('a')[1]
            elected=[q for q in a['evidence_paths'] if q.get('selected_material_play_exercise_analytic_only')]
            self.assertEqual(len(elected),int(mode!='no_election'))
            self.assertEqual(len(a['material_investments']),2)
            s['stage']='other'
            if mode=='forge_revision':
                before=(r.ledger.world(),r.ledger.actors(),r.ledger.events())
                with self.assertRaisesRegex(InvalidDevelopment,'MATERIAL_PLAY_RECONSTITUTION_NOT_QUALIFIED'):
                    r.step('b',requested_action='TURN_OBJECT',object_ref=drop_in_ref('evening',28))
                self.assertEqual((r.ledger.world(),r.ledger.actors(),r.ledger.events()),before)
                return
            self.assertEqual(r.step('b',requested_action='TURN_OBJECT',object_ref=drop_in_ref('evening',28))['status'],'PERFORMED')
            self.assertEqual(bool(s['reconstitutions']),mode!='no_election')
            a=r.ledger.actor('a')[1];records=a['material_investments']
            self.assertEqual(len(records),3 if mode=='accept' else 2)
            if mode=='accept':
                record=records[-1];b=record['material_play_reconstitution_basis']
                self.assertEqual(b['other_as_received'],'b')
                self.assertTrue(material_investment_standing(a,record))
                for key,ref in (('material_investments',b['prior_investment_ref']),
                                ('object_encounters',b['later_other_encounter']['encounter_ref']),
                                ('participation_history',b['actual_exercise']['participation_ref'])):
                    cut=deepcopy(a);cut[key]=[q for q in cut[key] if q['id']!=ref]
                    self.assertFalse(material_investment_standing(cut,record))
                cut=deepcopy(a)
                for path in cut['evidence_paths']:path.pop('selected_material_play_exercise_analytic_only',None)
                self.assertFalse(material_investment_standing(cut,record))
                for original in records[:2]:self.assertTrue(material_investment_standing(a,original))
            self.assertFalse(a['projects'])
            self.assertFalse(r.ledger.actor('b')[1]['material_investments'])
            advance(r,36);self.assertTrue(r.verify()['valid'])
        finally:r.close()
        r=reopen()
        try:
            s['stage']='probe';s['options'].clear()
            r.plan('a')
            self.assertTrue(s['options'])
            option=s['options'][-1]
            self.assertEqual(option['acquired_object_orientations'],
                ['SUSTAIN','UNRESOLVED','WITHHOLD'] if mode=='accept' else ['SUSTAIN','WITHHOLD'])
            self.assertTrue(option['opposed_object_orientation_unresolved'])
            self.assertEqual(len(option['material_exercise_choices']),3 if mode=='accept' else 2)
        finally:r.close()

    def test_actual_exercise_then_independent_other_and_recruitment(self):
        for mode in ('accept','decline_revision','no_election','forge_election','forge_revision'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)
