"""Actual culturally mediated cross-object attention + independent body practice.
Controlled sourcefree callbacks, no lexical or developmental law claimed.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.historical_formation import historical_form_standing,world_qualified_formation_view
from modern_generation_port_r28 import exercised_power_candidate,exercised_power_meaning_check

class CulturalCompound(unittest.TestCase):
    def arm(self,db,mode):
        s={'stage':'quiet'}
        def cb(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary activity.'}
            aid=p['actor']['id'];stage=s['stage']
            if task=='actor_attempt':
                if aid!='nadia':return {'task':task,'action':'WAIT'}
                if stage in ('acquire','cross'):
                    if stage=='acquire':rows=[q for q in p['practical_options'] if q.get('grounds_status')=='UNTESTED_PERSONALLY_HEARD_PUBLIC_OBJECT_REFERENCE']
                    else:
                        rows=[q for q in p['practical_options'] if q['operation']=='INSPECT' and q.get('world_request',{}).get('material_object_ref')==s['new'] and q.get('project_id') is None]
                        preferred=[q for q in rows if q.get('cross_object_attention_analytic_only')]
                        self.assertEqual(bool(preferred),mode!='no_reference')
                        rows=preferred or rows
                    self.assertEqual(len(rows),1,(stage,rows));return {'task':task,'practical_option_id':rows[0]['option_id']}
                op={'origin':'PRACTICE','exercise':'PRACTICE','receive':'ORIENT','later':'ORIENT','further':'REST'}.get(stage)
                if op:
                    q,=[q for q in p['practical_options'] if q['operation']==op and q.get('project_id') is None]
                    if stage in ('exercise','later'):
                        fid='own-practice' if stage=='exercise' else 'cultural-attention'
                        rows=[x for x in q.get('historical_form_exercise_choices',[]) if x['source_form_ref']==fid]
                        self.assertEqual(bool(rows),stage=='exercise' or mode=='accept')
                        if not rows:return {'task':task,'action':'WAIT'}
                        return {'task':task,'practical_option_id':q['option_id'],'historical_form_exercise_ref':rows[0]['id']}
                    return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            self.assertEqual(task,'development');e=p['experience'];cs=[]
            if aid!='nadia':return {'task':task,'candidates':[]}
            if stage=='acquire' and mode!='no_reference':cs=p.get('historically_possible_cultural_references',[])
            if stage=='origin':
                sign=next(q for q in e['perceived_cues'] if q['kind']=='performed_practice' and q.get('source_actor')==aid)
                cs=[{'kind':'ADD_FORM','form':{'id':'own-practice','kind':'PRACTICE','content':'Movement here.','cues':['performed_practice'],'enables':['PRACTICE'],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],'prior_episode_refs':[],'source_form_refs':[]}}]
            if stage=='receive':
                rows=[q for q in p.get('historically_exercised_cultural_inquiry_sources',[]) if q.get('source_kind')=='ACTUALLY_EXERCISED_CROSS_OBJECT_ATTENTION']
                self.assertEqual(len(rows),int(mode!='no_reference'))
                if rows:
                    q=rows[0];s['cultural']=deepcopy(q);self.assertEqual(q['object_ref'],s['new']);self.assertEqual(q['earlier_object_ref'],s['old'])
                    f=next(x for x in p['historically_exercised_formation_sources'] if x['source_form_ref']=='own-practice' and x.get('actual_use_occurrence_ref'))
                    v={'form':{'id':'cultural-attention','kind':'PRACTICE','content':'The things brought into shared attention matter to my own activity.','cues':['performed_orient'],'enables':['ORIENT'],'scope':{'locations':['home']},'access':'tacit'},'receiving_signs':[{'kind':'performed_orient','source_actor':aid}],'additional_power_matches':[{'kind':'EXERCISED_CULTURAL_INQUIRY_FORMATION','source_ref':q['id'],'prior_episode_ref':q['episode_ref']}]}
                    exercised_power_meaning_check('EXERCISED_FORM_CONTINUATION',v);c=exercised_power_candidate('EXERCISED_FORM_CONTINUATION',f,v,p);self.assertIsNotNone(c)
                    if mode=='accept':cs=[c]
            if stage=='further' and mode=='accept':
                q=next(q for q in p['historically_exercised_formation_sources'] if q['source_form_ref']=='cultural-attention' and q.get('actual_use_occurrence_ref'))
                a=q['historical_ingredient']['acquisition_apprehension_ancestry']['sources'];self.assertTrue(any(x.get('source_kind')=='ACTUALLY_EXERCISED_CROSS_OBJECT_ATTENTION' and x.get('object_ref')==s['new'] for x in a))
                v={'form':{'id':'cultural-pause','kind':'PRACTICE','content':'Pause can retain the significance of looking.','cues':['rest'],'enables':['REST'],'scope':{'locations':['home']},'access':'tacit'},'receiving_signs':[{'kind':'performed_rest','source_actor':aid}],'additional_ingredient_matches':[]}
                c=exercised_power_candidate('EXERCISED_FORM_CONTINUATION',q,v,p);self.assertIsNotNone(c);cs=[c]
            return {'task':task,'candidates':cs}
        svc=ValidatingSemanticService(CallbackLLMProvider(cb));r=ConstitutiveRuntime(str(db),semantic=svc)
        try:
            n=newborn('nadia','Synthetic older child');n['age_days']=450;n['body'].update(motor=.75,sensor=.85,rest=.95,nutrition=.95,language=.35)
            r.ledger.initialize(blank_world(),[n,adult('father','Father'),adult('mother','Mother')]);self.assertEqual(r.step('father',requested_action='MAKE_OBJECT')['status'],'PERFORMED');s['old']=next(iter(r.ledger.world()[1]['material_objects']))
            self.assertEqual(r.step('father',requested_action='SPEAK',object_ref=s['old'])['status'],'PERFORMED');s['stage']='acquire';self.assertEqual(r.step('nadia')['attempt'],'INSPECT')
            self.assertEqual(len(r.ledger.actor('nadia')[1]['cultural_reference_practices']),int(mode!='no_reference'))
            s['stage']='quiet';r.step('mother',requested_action='REST');self.assertEqual(r.step('father',requested_action='MAKE_OBJECT')['status'],'PERFORMED');s['new']=next(x for x in r.ledger.world()[1]['material_objects'] if x!=s['old'])
            s['stage']='cross';self.assertEqual(r.step('nadia')['attempt'],'INSPECT')
            for stage in ('origin','exercise','receive'):
                s['stage']=stage;self.assertEqual(r.step('nadia')['status'],'PERFORMED')
            a=r.ledger.actor('nadia')[1];w=r.ledger.world()[1];self.assertEqual('cultural-attention' in a['forms'],mode=='accept')
            if mode=='accept':
                f=a['forms']['cultural-attention'];b=f['historical_formation'];self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),f));self.assertEqual(b['exercised_cultural_inquiry_use'],s['cultural']);self.assertEqual(len(b['prior_episodes']),2)
                damaged=deepcopy(a);damaged['forms'][f['id']]['historical_formation']['exact_composition_world_receipts'].pop('cultural_inquiry_occurrences');self.assertFalse(historical_form_standing(damaged,damaged['forms'][f['id']]))
                cut=deepcopy(a);cut['cultural_demonstrations']=[];self.assertFalse(historical_form_standing(world_qualified_formation_view(w,cut),f));self.assertTrue(historical_form_standing(cut,cut['forms']['own-practice']))
                cut=deepcopy(a);cut['evidence_paths']=[p for p in cut['evidence_paths'] if p.get('event')!=s['cultural']['event_ref']];self.assertFalse(historical_form_standing(cut,f))
                receipts=b['exact_composition_world_receipts']['cultural_inquiry_occurrences']['occurrences']
                self.assertEqual(set(receipts),{'demonstration','acquisition_inquiry','independent_making','exercised_inquiry'})
                for label,receipt in receipts.items():
                    cut=deepcopy(w);cut['public_history']=[row for row in cut['public_history'] if row.get('primary_occurrence_cue_ref')!=receipt['sign_ref']]
                    self.assertLess(len(cut['public_history']),len(w['public_history']),label)
                    view=world_qualified_formation_view(cut,a);self.assertFalse(historical_form_standing(view,f),label)
                    self.assertTrue(historical_form_standing(view,a['forms']['own-practice']),label)
                s['culture_signs']=[x['sign_ref'] for x in receipts.values()]
            r.close();r=ConstitutiveRuntime(str(db),semantic=svc);s['stage']='later';self.assertEqual(r.step('nadia')['attempt'],'ORIENT' if mode=='accept' else 'WAIT')
            s['stage']='further';self.assertEqual(r.step('nadia')['status'],'PERFORMED');a=r.ledger.actor('nadia')[1];self.assertEqual('cultural-pause' in a['forms'],mode=='accept');self.assertFalse(a['projects']);self.assertTrue(r.verify()['valid'])
            if mode=='accept':
                w=r.ledger.world()[1];f=a['forms']['cultural-pause'];self.assertTrue(historical_form_standing(world_qualified_formation_view(w,a),f))
                for sign in s['culture_signs']:
                    cut=deepcopy(w);cut['public_history']=[row for row in cut['public_history'] if row.get('primary_occurrence_cue_ref')!=sign]
                    self.assertFalse(historical_form_standing(world_qualified_formation_view(cut,a),f))

        finally:r.close()
    def test_cultural_exercise_and_own_practice(self):
        for mode in ('accept','decline','no_reference'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)
