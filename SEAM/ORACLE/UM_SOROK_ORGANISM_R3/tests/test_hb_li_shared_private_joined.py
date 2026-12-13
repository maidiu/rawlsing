"""Proposed joined sourcefree court: actual received relation -> private comparison
elsewhere -> one historical site's changed recruitment -> actual ordinary speech.

This is deliberately separate from the mocked component court. Adult entrance
uses the existing adult fixture; it does not grant language to Nadia by age.
No real human/provider, source/scientific authority, or new world entitlement.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import unittest
from unittest.mock import patch
from um_sorok_organism import runtime as rm
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.types import adult, blank_world, canonical
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.relational_metabolism import qualified_relation_links, situated_relation_links
from um_sorok_organism.historical_formation import historical_form_standing


FIRST='A remembered conversation that mattered on its own terms.'
SIGN='A remembered independent address about the place of conversation.'
PRIVATE='What that earlier address means for conversation at home can change.'
WORDS='I would like to talk for a while.'


class HBLIJoinedPrivateRevision(unittest.TestCase):
    def arm(self, db, take, crowded=False):
        ctl={'phase':'origin','episodes':{}}
        native=rm.admit
        def policy(task,p):
            aid=p.get('actor',{}).get('id');ph=ctl['phase']
            if task=='expression':
                for secret in (FIRST,SIGN,PRIVATE):self.assertNotIn(secret,canonical(p))
                if p.get('expression_phase')=='LEXICAL_REALIZATION_BEFORE_EXPERIENCE':
                    return {'task':task,'speech':WORDS,'surface':WORDS}
                return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if aid=='b' and ph in ('found','later-sign'):
                    return {'task':task,'action':'SPEAK','project_id':'speak-b','speech_intent':'Offer an independent ordinary remark.'}
                if aid!='a':return {'task':task,'action':'WAIT'}
                if ph in ('origin','later'):
                    opts=[q for q in p['practical_options'] if q.get('project_id')=='ordinary' and q.get('operation')=='SPEAK']
                    if opts:return {'task':task,'practical_option_id':opts[0]['option_id']}
                if ph=='distractor':return {'task':task,'action':'REST'}
                if ph=='compare':
                    rows=p.get('private_comparison_options',[])
                    a=[q for q in rows if q.get('relation_object',{}).get('relation_ref')==ctl['edge']
                       and q.get('received_event_memory')]
                    companion=ctl['last_rest_memory'] if crowded else FIRST
                    b=[q for q in rows if q.get('remembered_content_hypothesis')==companion and q.get('affect_ref') is None
                       and not any(k in q for k in ('relation_object','lived_affect_object','affective_motif_object'))]
                    self.assertEqual((len(a),len(b)),(1,1))
                    if crowded:
                        self.assertGreaterEqual(len({q['memory_event_ref'] for q in rows if str(q.get('remembered_content_hypothesis','')).startswith('Ordinary pause ')}),10)
                        ctl['crowded_offer']=a[0]['rehearsal_id']
                    return {'task':task,'action':'WAIT','private_rehearsal_id':a[0]['rehearsal_id'],
                            'private_rehearsal_companion_id':b[0]['rehearsal_id'],'private_rehearsal_content':PRIVATE}
                return {'task':task,'action':'WAIT'}
            self.assertEqual(task,'development')
            if aid!='a':return {'task':task,'candidates':[]}
            e=p['experience'];cs=[]
            if ph in ('origin','workshop') and e.get('status')=='PERFORMED':
                ep=[q for q in p['recent_personally_lived_genesis_witnesses_analyst_only'] if q['experience_ref']==e['ref']]
                if len(ep)==1:ctl['episodes'][ph]=ep[0]['id']
            if ph=='origin' and e.get('own_action')=='SPEAK':
                signs=[q['id'] for q in e['perceived_cues'] if 'speak' in q.get('tags',[])]
                self.assertTrue(signs)
                cs=[{'kind':'ADD_FORM','form':{'id':'origin','kind':'MEDIATOR','content':'An ordinary shared conversation',
                        'cues':['speak'],'enables':['SPEAK'],'scope':{'locations':['home']},'access':'tacit'},
                     'formation_basis':{'experience_ref':e['ref'],'cue_refs':signs,'prior_episode_refs':[],'source_form_refs':[]},
                     'activity_refs':['ordinary']},
                    {'kind':'MEMORY','content':FIRST,'cue_terms':['speak']}]
            if ph=='distractor' and e.get('own_action')=='REST' and e.get('status')=='PERFORMED':
                self.assertTrue(any(q.get('source_actor')=='a' and q.get('kind')=='performed_rest'
                                    for q in e.get('perceived_cues',[])))
                text='Ordinary pause '+str(ctl['distractor_index'])
                ctl['last_rest_memory']=text
                cs=[{'kind':'MEMORY','content':text,'cue_terms':['rest']}]
            if ph=='found':
                offers=p.get('historically_possible_received_event_memories',[])
                signs=[q for q in e['perceived_cues'] if q.get('source_actor')=='b' and q.get('id') in
                       {o['received_event_memory_ref'] for o in offers}]
                if signs:
                    sign=signs[0]
                    self.assertIn('workshop',ctl['episodes'])
                    cs=[{'kind':'ADD_FORM','form':{'id':'shared','kind':'MEDIATOR','content':'Conversation can be held in reserve',
                         'cues':['speech'],'enables':[],'scope':{'locations':['home','workshop']},'access':'tacit'},
                         'formation_basis':{'experience_ref':e['ref'],'cue_refs':[sign['id']],
                            'prior_episode_refs':[ctl['episodes']['origin'],ctl['episodes']['workshop']],'source_form_refs':['origin']},
                         'source_links':[{'source_form_ref':'origin','relation':'INHIBITS','direction':'FROM_NEW_FORM'}]},
                        {'kind':'MEMORY','content':SIGN,'cue_terms':['speech'],'received_event_memory_ref':sign['id']}]
            if ph=='compare':
                rows=[q for q in p.get('historically_possible_reconstitutive_relation_revisions',[])
                      if q['basis']['relation_ref']==ctl['edge']]
                self.assertEqual({tuple(q['basis']['contexts']) for q in rows},{('home',),('workshop',)})
                self.assertEqual(e['location'],'workshop')
                q=next(q for q in rows if q['basis']['contexts']==['home'])
                self.assertEqual(q['basis']['shared_site_witness']['comparison_location'],'workshop')
                self.assertEqual(q['basis']['current_receipt']['received_signs'],[])
                ctl['offer']=q
                if take:cs=[{'kind':'REVALUE_RELATION','relation_id':ctl['edge'],
                             'contexts':['home'],'new_relation':'RECRUITS','reconstitution_basis_ref':q['basis_ref']}]
            return {'task':task,'candidates':cs}
        service=ValidatingSemanticService(CallbackLLMProvider(policy))
        def runtime():return ConstitutiveRuntime(str(db),semantic=service)
        rt=runtime()
        def actor():return rt.ledger.actor('a')[1]
        def relations(a):
            q=[l for l in qualified_relation_links(a) if l.get('id')==ctl['edge']]
            self.assertEqual(len(q),1)
            return [situated_relation_links(q,s)[0]['relation'] for s in ('home','workshop')]
        def register():
            clock=rt.ledger.world()[1]['clock']
            rt.register_sourcefree_recursive_encounter_paths({'grade':'SOURCEFREE_TEST_ONLY',
                'source_ref':'HB LI joined directional acoustic condition',
                'paths':[{'observer':'a','source_actor':'b','location':'home','from_clock':clock,
                          'through_clock':clock+20,'hearing':True,'sound_path':'audible','visual':True,
                          'light':'lit','sightline':'unobstructed','facing':'source'}]})
        def reject_forgery(a,experience,event,candidates,**kw):
            rows=[q for q in candidates if q.get('kind')=='REVALUE_RELATION']
            if rows:
                c,=rows
                for bad in ({**c,'contexts':['workshop']},{**c,'contexts':['home','workshop']},
                            {**c,'reconstitution_basis_ref':'unissued'}):
                    scratch=deepcopy(a);before=deepcopy(scratch)
                    with self.assertRaises(InvalidDevelopment):native(scratch,experience,event,[bad],**kw)
                    self.assertEqual(scratch,before)
            return native(a,experience,event,candidates,**kw)
        try:
            a=adult('a','A');b=adult('b','B')
            a['projects']=[{'id':'ordinary','object':'ordinary conversation','means':['SPEAK'],
                            'cue_terms':['first_occasion'],'contextual_only':True,'status':'active'}]
            b['projects']=[{'id':'speak-b','object':'ordinary remark','means':['SPEAK'],
                            'cue_terms':['home'],'priority':.2,'status':'active'}]
            a['body'].update(rest=.99,nutrition=.95)
            rt.ledger.initialize(blank_world(),[a,b])
            rt.cue(kind='domestic_occasion',tags=['first_occasion'],lasting_ticks=2)
            self.assertEqual((rt.step('a')['attempt']),'SPEAK')
            ctl['phase']='idle'
            self.assertEqual(rt.step('a',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
            ctl['phase']='workshop'
            self.assertEqual(rt.step('a',requested_action='REST')['status'],'PERFORMED')
            ctl['phase']='idle'
            self.assertEqual(rt.step('a',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
            ctl['phase']='found';register();self.assertEqual(rt.step('b')['attempt'],'SPEAK')
            a=actor();edge,=[q for q in a['links'] if q.get('source')=='shared' and q.get('historically_reconstitutive_edge')]
            ctl['edge']=edge['id'];self.assertEqual(relations(a),['INHIBITS','INHIBITS'])
            self.assertTrue(historical_form_standing(a,a['forms']['shared']))
            self.assertEqual(len([m for m in a['memories'] if m.get('content')==SIGN and m.get('received_event_memory')]),1)
            ctl['phase']='idle'
            self.assertEqual(rt.step('a',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
            rt.step('a',requested_action='REST')
            if crowded:
                ctl['phase']='distractor'
                for i in range(14):
                    ctl['distractor_index']=i
                    out=rt.step('a');self.assertEqual((out['attempt'],out['status']),('REST','PERFORMED'))
                self.assertEqual(len([m for m in actor()['memories'] if m.get('content','').startswith('Ordinary pause ')]),14)
            ctl['phase']='compare'
            with patch.object(rm,'admit',side_effect=reject_forgery):out=rt.step('a')
            self.assertEqual((out['attempt'],out['status']),('WAIT','PERFORMED'))
            self.assertIn('offer',ctl)
            if crowded:self.assertIn('crowded_offer',ctl)
            a=actor();self.assertEqual(relations(a),['RECRUITS' if take else 'INHIBITS','INHIBITS'])
            if take:
                rev,=[q for l in a['links'] if l['id']==ctl['edge'] for q in l['contextual_revaluations']]
                ref=rev['basis']['current_receipt']['private_comparison_ref']
                cut=deepcopy(a)
                for m in cut['memories']:m['private_rehearsals']=[q for q in m.get('private_rehearsals',[]) if q['id']!=ref]
                self.assertEqual(relations(cut),['INHIBITS','INHIBITS'])
                self.assertTrue(historical_form_standing(cut,cut['forms']['shared']))
            rt.close();rt=runtime()
            ctl['phase']='idle'
            self.assertEqual(rt.step('a',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
            rt.step('a',requested_action='REST')
            ctl['phase']='later-sign';register();self.assertEqual(rt.step('b')['attempt'],'SPEAK')
            ctl['phase']='later';out=rt.step('a')
            self.assertEqual((out['attempt'],out['status']),('SPEAK' if take else 'WAIT','PERFORMED'))
            self.assertEqual(relations(actor()),['RECRUITS' if take else 'INHIBITS','INHIBITS'])
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()

    def test_actual_independent_receipt_private_reconstitution_later_course(self):
        with TemporaryDirectory() as d:
            for take in (False,True):
                with self.subTest(take=take):self.arm(Path(d)/str(take),take)

    def test_old_received_relation_survives_fourteen_actual_new_memories(self):
        with TemporaryDirectory() as d:
            self.arm(Path(d)/'crowded',True,crowded=True)
