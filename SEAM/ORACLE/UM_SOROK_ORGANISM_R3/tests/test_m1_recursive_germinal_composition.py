"""Native continuing-life discriminator for recursive germinal acquisition.

Controlled sourcefree semantic choices, no model quality or human claim.
Both early powers are actually acquired and exercised. Their conjunction
is not a third original endowment, and its subsequent exercise is itself
a source for another formation through the identical continuation route.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from modern_generation_port_r28 import (current_historical_form_exercises,
    receipt_construct_candidate, exercised_power_candidate)
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.historical_formation import (historical_form_standing,
    world_qualified_formation_view,qualified_exercised_occurrence)
from test_h129_native_ordinary_material_sense import habitat


class RecursiveGerminalComposition(unittest.TestCase):
    def arm(self,mode):
        roots=['surface-investigation','surface-familiarity']
        composite='rest-as-investigative-interval'
        descendant='renewed-orientation-after-rest'
        stage={'name':'root'}
        observed={}
        def orient_options(p):
            return [q for q in p['practical_options'] if q.get('operation')=='ORIENT'
                    and q.get('grounds_status')=='ACTOR_ACCESSIBLE_AMBIENT_ORIENTATION'
                    and q.get('modality')=='visual']
        def callback(task,p):
            name=stage['name'];aid=p.get('actor',{}).get('id')
            if task=='expression':return {'task':task,'surface':'An ordinary moment.'}
            if task=='actor_attempt':
                if aid!='child':return {'task':task,'action':'WAIT'}
                if name in ('root','first','second','descend'):
                    options=orient_options(p);option,=options
                    out={'task':task,'practical_option_id':option['option_id']}
                    if name in ('first','second'):
                        fid=roots[0 if name=='first' else 1]
                        (actual,use),=current_historical_form_exercises(p,aid,options,fid)
                        self.assertEqual(actual,option)
                        if not (mode=='omit_second' and name=='second'):
                            out['historical_form_exercise_ref']=use['id']
                    return out
                if name=='reexercise':
                    options=[q for q in p['practical_options'] if q.get('operation')=='REST']
                    (actual,use),=current_historical_form_exercises(p,aid,options,composite)
                    return {'task':task,'practical_option_id':actual['option_id'],
                            'historical_form_exercise_ref':use['id']}
                return {'task':task,'action':'REST'}
            if task!='development' or aid!='child':return {'task':task,'candidates':[]}
            if name=='root':
                cs=[]
                for fid,meaning in zip(roots,('The visible surface solicits looking.',
                                              'The familiar surface affords repeated attention.')):
                    rule={'receipt_construct':'MATERIAL_ORIENTATION_FORM','match':{},
                          'augment':{'form':{'id':fid,'content':meaning,
                            'cues':['performed_orient'],'access':'tacit'},'polarity':'APPROACH'}}
                    c=receipt_construct_candidate(rule,p);self.assertIsNotNone(c);cs.append(c)
                return {'task':task,'candidates':cs}
            if name not in ('receive','descend'):return {'task':task,'candidates':[]}
            wanted=roots if name=='receive' else [composite]
            offers=[q for q in p.get('historically_exercised_formation_sources',[])
                    if q.get('source_form_ref') in wanted and q.get('actual_use_ref')]
            observed[name]=deepcopy(offers)
            if name=='receive' and mode=='omit_second':
                self.assertEqual({q['source_form_ref'] for q in offers},{roots[0]})
                return {'task':task,'candidates':[]}
            self.assertEqual({q['source_form_ref'] for q in offers},set(wanted))
            byform={q['source_form_ref']:q for q in offers}
            self.assertEqual(len(byform),len(offers))
            if name=='receive' and mode=='decline':return {'task':task,'candidates':[]}
            op='REST' if name=='receive' else 'ORIENT'
            fid=composite if name=='receive' else descendant
            cue='performed_'+op.lower()
            # The current own occurrence is selected, not an old accessible sign.
            signs=[q for q in p['experience']['perceived_cues']
                   if q.get('kind')==cue and q.get('source_actor')==aid]
            self.assertTrue(signs)
            sign=signs[-1]
            v={'form':{'id':fid,'kind':'TENSION','content':'Rest opens and also interrupts looking.'
                    if name=='receive' else 'Looking resumes through the acquired interval.',
                    'access':'tacit','cues':[cue],'enables':[op],
                    'scope':{'locations':['home']},
                    'tendencies':[{'action':op,'polarity':'APPROACH'},
                                  {'action':op,'polarity':'WITHHOLD'}]},
                'receiving_signs':[{'id':sign['id']}],
                'additional_ingredient_matches':[{'source_form_ref':q,
                    'actual_use_ref':byform[q]['actual_use_ref']} for q in wanted[1:]]}
            c=exercised_power_candidate('EXERCISED_FORM_CONTINUATION',byform[wanted[0]],v,p)
            self.assertIsNotNone(c)
            return {'task':task,'candidates':[c]}
        svc=ValidatingSemanticService(CallbackLLMProvider(callback))
        with TemporaryDirectory() as d:
            db=Path(d)/'life';r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                r.ledger.initialize(habitat(),[adult('a','A'),newborn('child','Nadia')])
                for name in ('root','first','second','receive'):
                    stage['name']=name
                    self.assertEqual(r.step('child')['status'],'PERFORMED',name)
                a=r.ledger.actor('child')[1];w=r.ledger.world()[1]
                self.assertTrue(set(roots)<=set(a['forms']))
                self.assertEqual(composite in a['forms'],mode=='admit')
                if mode=='admit':
                    f=a['forms'][composite];b=f['historical_formation']
                    self.assertEqual(set(b['exact_exercised_form_use_refs']),set(roots))
                    self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),f))
                    for name in ('reexercise','descend'):
                        stage['name']=name
                        self.assertEqual(r.step('child')['status'],'PERFORMED',name)
                    a=r.ledger.actor('child')[1];w=r.ledger.world()[1]
                    f=a['forms'][composite];last=a['forms'][descendant]
                    self.assertEqual(set(last['historical_formation']['exact_exercised_form_use_refs']),{composite})
                    self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),last))
                    for u in f['historical_formation']['exercised_formation_uses']:
                        actual=qualified_exercised_occurrence(w,a,u);self.assertIsNotNone(actual)
                        cut=deepcopy(w)
                        cut['public_history']=[q for q in cut['public_history']
                            if q.get('primary_occurrence_cue_ref')!=actual['own_sign_ref']]
                        self.assertLess(len(cut['public_history']),len(w['public_history']))
                        view=world_qualified_formation_view(cut,a)
                        self.assertFalse(historical_form_standing(view,f))
                        self.assertFalse(historical_form_standing(view,last))
                        self.assertIn(u['source_form_ref'],a['forms'])
                self.assertFalse(a['projects'])
                self.assertEqual(a['body']['language'],0.)
                self.assertTrue(r.verify()['valid'])
                snap=(w,r.ledger.actors())
            finally:r.close()
            r=ConstitutiveRuntime(str(db),semantic=svc)
            try:
                self.assertEqual((r.ledger.world()[1],r.ledger.actors()),snap)
                self.assertTrue(r.verify()['valid'])
            finally:r.close()
    def test_recursive_constitution_and_two_negative_arms(self):
        for mode in ('admit','decline','omit_second'):
            with self.subTest(mode=mode):self.arm(mode)
