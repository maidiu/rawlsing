"""Actual independent institutionally recognized support opens finite practice.
No skill or motive is inferred from access. Existing temporal owner withholds
practice outside the same rule that governs fine-grained action.
"""
import tempfile
import unittest
from pathlib import Path
from copy import deepcopy
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.material_conjunction import admit_authored_structural_history,evaluate_material_conjunction,next_material_gate_discontinuity
from um_sorok_organism.constitution import actor_access
from um_sorok_organism.institutional_reproduction import PRACTICE_OPENING_KIND

class InstitutionalPractice(unittest.TestCase):
    def runtime(self,db,reply='MAKE_SPACE'):
        def model(task,p):
            if task=='actor_attempt':
                if p.get('requesting_actor'):
                    self.assertIn(reply,{o['action'] for o in p['options']})
                    return {'task':task,'action':reply}
                return {'task':task,'action':'REST'}
            if task=='development':return {'task':task,'candidates':[]}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            raise AssertionError(task)
        return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))

    def initialize(self,rt,member=True,*,duration=5,second_rule=False):
        w=blank_world();board=w['institutions']['hall_board']
        board['members']=['teacher'] if member else ['boarder']
        board['practice_opening_procedure']={'id':'hall:practice','source_ref':'fictional:hall-charter','duration_ticks':duration}
        n=newborn('nadia','Nadia');n['body'].update(motor=.45,rest=.9)
        n['projects']=[{'id':'practice','object':'ordinary movement practice','means':['PRACTICE'],'status':'active'}]
        teacher=adult('teacher','Teacher');teacher['projects']=[{'id':'hall_culture','object':'cultural activity','means':['MAKE_SPACE'],'status':'active'}]
        other=adult('other','Other');other['body']['sensor']=.01
        actors=[n,teacher,other,adult('boarder','Boarder')]
        rule={'id':'practice-window','operation':'PRACTICE','location':'hall','source_ref':'fictional:hall-charter','effective_from':0,'effective_until':None,
              'all_of':[{'kind':'INSTITUTIONAL_PRACTICE_OPENING','procedure_ref':'hall:practice'},{'kind':'HAS_SITE_PERMISSION'}]}
        rules=[rule]
        if second_rule:rules.append({'id':'additional','operation':'PRACTICE','location':'hall','source_ref':'fictional:extra-rule','effective_from':0,'effective_until':None,'all_of':[{'kind':'CURRENT_SITE','equals':'home'}]})
        spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':'fictional:hall-charter','positions':[],'rules':rules}
        admit_authored_structural_history(w,{a['id'] for a in actors},spec)
        rt.ledger.initialize(w,actors,source_seals=[('hall_charter','FICTIONAL_WORLD_CONDITIONING',{'structural':spec,'charter':board['practice_opening_procedure']})])
        return w

    def open_hall(self,rt):
        def step(a,op,**kw):return rt.step(a,requested_action=op,**kw)
        self.assertEqual(step('nadia','MOVE',object_ref='hall')['status'],'BLOCKED')
        self.assertEqual(step('teacher','SIGN_HALL_PETITION')['status'],'PERFORMED')
        self.assertEqual(step('boarder','SIGN_HALL_PETITION')['status'],'PERFORMED')
        self.assertEqual(rt.ledger.world()[1]['sites']['hall']['access'],'public')
        for a in ('teacher','nadia','other','boarder'):
            self.assertEqual(step(a,'MOVE',object_ref='hall')['status'],'PERFORMED')
        step('nadia','REST');step('teacher','REST')

    def test_actual_cultural_support_opens_finite_practice_then_expires(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'life.db';rt=self.runtime(db)
            self.initialize(rt);self.open_hall(rt)
            def w():return rt.ledger.world()[1]
            def gate(a='nadia'):return evaluate_material_conjunction(w(),a,'hall','PRACTICE')['decision']
            self.assertEqual(gate(),'BLOCKED')
            self.assertEqual(rt.step('nadia',requested_action='PRACTICE')['status'],'BLOCKED')
            before=rt.snapshot('nadia')['body']['motor'];rest=rt.snapshot('teacher')['body']['rest']
            self.assertEqual(rt.step('nadia',requested_action='SING',target='teacher')['status'],'PERFORMED')
            self.assertEqual(rt.snapshot('nadia')['body']['motor'],before)
            self.assertLess(rt.snapshot('teacher')['body']['rest'],rest)
            self.assertEqual(gate(),'PERMITTED_BY_ALL_RULES');self.assertEqual(gate('other'),'BLOCKED')
            rows=[r for r in w()['positioned_material_records'] if r.get('kind')==PRACTICE_OPENING_KIND]
            self.assertEqual(len(rows),1);r=rows[0]
            self.assertEqual(r['support_actor'],'teacher');self.assertEqual(r['effective_from'],w()['clock'])
            self.assertIn(r['id'],evaluate_material_conjunction(w(),'nadia','hall','PRACTICE')['readset'])
            for field in ('relations','public_history'):
                bad=deepcopy(w());bad[field]={} if field=='relations' else []
                with self.assertRaisesRegex(ValueError,'PRACTICE_OPENING_NO_EXACT_ACTUAL_CONTRIBUTION'):
                    evaluate_material_conjunction(bad,'nadia','hall','PRACTICE')
            bad=deepcopy(w());bad['positioned_material_records'].append(deepcopy(r))
            with self.assertRaisesRegex(ValueError,'PRACTICE_OPENING_AMBIGUOUS_ACTIVE_RECORD'):
                evaluate_material_conjunction(bad,'nadia','hall','PRACTICE')
            c=next(c for c in w()['cues'] if 'institutional_practice_opening' in c['tags'])
            self.assertIn(c['id'],actor_access(rt.ledger.actors()['nadia'],w()).access_receipts)
            self.assertNotIn(c['id'],actor_access(rt.ledger.actors()['other'],w()).access_receipts)
            self.assertNotIn('practice_opening_record_ref',w()['public_history'][-1])
            self.assertEqual(rt.step('nadia',requested_action='PRACTICE')['status'],'PERFORMED')
            self.assertGreater(rt.snapshot('nadia')['body']['motor'],before)
            now=w()['clock'];remaining=r['effective_until']-now+1
            source=rt.register_historical_routine_source({'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'hall','start_clock':now,'end_clock':now+remaining+2,'max_hours_per_active_day':1,'description':'finite practice'})['source_ref']
            process={'kind':'QUALIFIED_ROUTINE_PRACTICE','actor':'nadia','location':'hall','source_ref':source,'operation':'PRACTICE','mode':'SOLO_COMPONENT_PRACTICE','hours_per_active_day':1,'provisional_exposure_fraction':1.}
            self.assertEqual(next_material_gate_discontinuity(w(),rt.ledger.actors(),20)['at'],r['effective_until']+1)
            old=w();events=rt.verify()['events']
            with self.assertRaisesRegex(ValueError,'HISTORICAL_TIME_SPLIT_AT_STRUCTURAL_GATE'):
                rt.background(remaining+1,[process])
            self.assertEqual(w(),old);self.assertEqual(rt.verify()['events'],events)
            rt.background(remaining,[process]);self.assertEqual(gate(),'BLOCKED')
            count=len(rt.snapshot('nadia').get('practice_exposures',[]))
            withheld=rt.background(1,[process])['period'];self.assertTrue(withheld['structurally_withheld_processes'])
            self.assertEqual(len(rt.snapshot('nadia').get('practice_exposures',[])),count)
            snapshot=w();rt.close();rt=self.runtime(db)
            try:
                self.assertEqual(w(),snapshot);self.assertEqual(gate(),'BLOCKED')
                self.assertEqual(rt.step('nadia',requested_action='PRACTICE')['status'],'BLOCKED')
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

    def test_refusal_nonmember_and_additional_rule_are_distinct(self):
        with tempfile.TemporaryDirectory() as d:
            for member,reply,extra in ((True,'REFUSE',False),(False,'MAKE_SPACE',False),(True,'MAKE_SPACE',True)):
                with self.subTest(member=member,reply=reply,extra=extra):
                    rt=self.runtime(Path(d)/f'{member}-{reply}-{extra}.db',reply)
                    try:
                        self.initialize(rt,member,second_rule=extra);self.open_hall(rt)
                        r=rt.step('nadia',requested_action='SING',target='teacher')
                        self.assertEqual(r['status'],'PARTIAL' if reply=='REFUSE' else 'PERFORMED')
                        w=rt.ledger.world()[1];self.assertEqual(len(w['positioned_material_records']),int(extra))
                        self.assertEqual(rt.step('nadia',requested_action='PRACTICE')['status'],'BLOCKED')
                        self.assertTrue(rt.verify()['valid'])
                    finally:rt.close()

    def test_membership_not_access_to_everyone_and_actual_denial(self):
        with tempfile.TemporaryDirectory() as d:
            rt=self.runtime(Path(d)/'deny.db')
            try:
                self.initialize(rt,duration=20);self.open_hall(rt)
                self.assertEqual(rt.step('nadia',requested_action='SING',target='teacher')['status'],'PERFORMED')
                self.assertEqual(rt.step('other',requested_action='DENY_HALL')['status'],'BLOCKED')
                self.assertEqual(rt.step('teacher',requested_action='DENY_HALL')['status'],'PERFORMED')
                self.assertEqual(rt.step('nadia',requested_action='PRACTICE')['status'],'BLOCKED')
                self.assertEqual(rt.step('teacher',requested_action='OPEN_HALL')['status'],'PERFORMED')
                self.assertEqual(rt.step('nadia',requested_action='PRACTICE')['status'],'PERFORMED')
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

    def test_actual_renewal_after_expiry_not_automatic_extension(self):
        with tempfile.TemporaryDirectory() as d:
            rt=self.runtime(Path(d)/'renew.db')
            try:
                self.initialize(rt,duration=3);self.open_hall(rt)
                self.assertEqual(rt.step('nadia',requested_action='SING',target='teacher')['status'],'PERFORMED')
                first=deepcopy(rt.ledger.world()[1]['positioned_material_records'][0])
                self.assertEqual(rt.step('nadia',requested_action='SING',target='teacher')['status'],'PERFORMED')
                self.assertEqual(rt.ledger.world()[1]['positioned_material_records'],[first])
                rt.step('teacher',requested_action='REST');rt.step('nadia',requested_action='REST')
                w=rt.ledger.world()[1]
                self.assertEqual(evaluate_material_conjunction(w,'nadia','hall','PRACTICE')['decision'],'BLOCKED')
                self.assertEqual(rt.step('nadia',requested_action='SING',target='teacher')['status'],'PERFORMED')
                rows=rt.ledger.world()[1]['positioned_material_records']
                self.assertEqual(rows[0],first);self.assertEqual(len(rows),2)
                self.assertGreater(rows[1]['effective_from'],first['effective_until'])
                self.assertEqual(rt.step('nadia',requested_action='PRACTICE')['status'],'PERFORMED')
                self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

if __name__=='__main__':unittest.main()
