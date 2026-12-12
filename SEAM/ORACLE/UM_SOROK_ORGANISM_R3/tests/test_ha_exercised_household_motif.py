"""HA XIX: an earlier household valuation mediates a distinct actual REST.

Independent acquired REST form, actual material courses and controlled
semantic formation. No live model or psychological empirical claim.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from tests.test_h40_m2_household_reproduction import household_world
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import actor_access,compose,materialize
from um_sorok_organism.relational_metabolism import exercised_lived_affect_motif_sources
from um_sorok_organism.expectation_afterlife import lived_affect_standing

class ExercisedHouseholdMotif(unittest.TestCase):
    def test_optional_mediation_and_further_valuation(self):
        for mode in ('no_motif','approach_decline','approach_form','withhold'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:
                self.arm(Path(d)/'life',mode)

    def arm(self,db,mode):
        state={'stage':'idle','root':None,'offers':[]}
        def cb(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            aid=p['actor']['id'];stage=state['stage']
            if task=='actor_attempt':
                if aid!='mother':return {'task':task,'action':'WAIT'}
                if stage=='deliver':
                    rows=[q for q in p['practical_options'] if q.get('grounds_status')=='OWN_LIVED_HOUSEHOLD_PURCHASE_CONTINUATION']
                elif stage in ('rest_origin','motif','exercise'):
                    rows=[q for q in p['practical_options'] if q['operation']=='REST' and q.get('binding_status')=='UNATTRIBUTED_OPERATION']
                else:rows=[]
                self.assertLessEqual(len(rows),1)
                return {'task':task,'practical_option_id':rows[0]['option_id']} if rows else {'task':task,'action':'WAIT'}
            if task!='development':raise AssertionError(task)
            if aid!='mother':return {'task':task,'candidates':[]}
            ex=p['experience'];cs=[]
            if stage=='rest_origin' and ex.get('own_action')=='REST':
                signs=[c for c in ex['perceived_cues'] if c.get('kind')=='performed_rest' and c.get('source_actor')==aid]
                peers=[c for c in ex['perceived_cues'] if c.get('kind')=='coactor_present']
                self.assertEqual(len(signs),1);self.assertTrue(peers)
                cs=[{'kind':'ADD_FORM','form':{'id':'ordinary-rest','kind':'MEDIATOR',
                     'content':'There can be a quiet interval in company.','cues':['coactor_present'],
                     'enables':['REST'],'scope':{'locations':['home']},'access':'tacit'},
                     'formation_basis':{'experience_ref':ex['ref'],'cue_refs':[signs[0]['id'],peers[0]['id']],
                     'prior_episode_refs':[],'source_form_refs':[]}}]
            elif stage=='deliver':
                rows=[q for q in p.get('historically_possible_lived_affects',[]) if
                      q.get('source_kind')=='OWN_SELECTED_HOUSEHOLD_COURSE' and q.get('object_affect_ref') is None]
                self.assertEqual(len(rows),1)
                cs=[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':rows[0],'affect_name':'satisfaction',
                     'personal_sense':'Bringing the goods home myself has a significance.','course_orientation':'NO_DIRECT_TENDENCY'}]
            elif stage=='motif' and ex.get('own_action')=='REST':
                rows=[q for q in p.get('historically_possible_affective_motifs',[]) if
                      q['kind']=='ACQUIRE_RELATIONAL_MOTIF' and q['basis']['source_forms']==[state['root'],'ordinary-rest']
                      and q['basis']['mediated_action']=='REST']
                self.assertEqual(len(rows),1)
                if mode!='no_motif':
                    b=rows[0]['basis'];pol='WITHHOLD' if mode=='withhold' else 'APPROACH'
                    cs=[{'kind':'ACQUIRE_RELATIONAL_MOTIF','affective_motif_basis_ref':rows[0]['basis_ref'],
                         'motif':{'source_forms':b['source_forms'],'locations':['home'],'cue_terms':[],
                         'effects':[{'kind':'RELATION_MEDIATION','source':state['root'],'target':'ordinary-rest',
                                     'relation':'INHIBITS' if pol=='WITHHOLD' else 'SUPPORTS','mediated_action':'REST','polarity':pol}]}}]
            elif stage=='exercise':
                rows=[q for q in p.get('historically_possible_lived_affects',[]) if q.get('source_kind')=='EXERCISED_LIVED_AFFECT_MOTIF']
                state['offers'].extend(deepcopy(rows))
                if mode=='approach_form' and len(rows)==1:
                    cs=[{'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':rows[0],'affect_name':'ambivalence',
                         'personal_sense':'The satisfaction and the need for quiet need not coincide.',
                         'course_orientation':'WITHHOLD'}]
            return {'task':task,'candidates':cs}

        svc=ValidatingSemanticService(CallbackLLMProvider(cb));r=ConstitutiveRuntime(str(db),semantic=svc)
        def actor():return r.ledger.actor('mother')[1]
        def world():return r.ledger.world()[1]
        def step(who,op,obj=None):
            self.assertEqual(r.step(who,requested_action=op,object_ref=obj)['status'],'PERFORMED')
        def situ(a=None):
            a=actor() if a is None else a;w=world()
            return compose(materialize(a,w),actor_access(a,w))
        try:
            w,people=household_world()
            for edge in w['ordinary_route_network']['edges']:edge['last_clock']=1000
            for a in people:
                if a['id']=='mother':a['projects']=[]
            r.ledger.initialize(w,people)
            for who,op,obj in [('father','WORK',None),('father','MOVE','home'),('father','CONTRIBUTE_HOUSEHOLD_CASH','household'),
                               ('mother','MOVE','workshop'),('mother','BUY_HOUSEHOLD_FOOD','household'),('mother','MOVE','home')]:step(who,op,obj)
            state['stage']='rest_origin';self.assertEqual(r.step('mother')['attempt'],'REST')
            self.assertIn('ordinary-rest',actor()['forms'])
            state['stage']='deliver';self.assertEqual(r.step('mother')['attempt'],'DELIVER_HOUSEHOLD_FOOD')
            roots=[f for f in actor()['forms'].values() if f.get('lived_affect')]
            self.assertEqual(len(roots),1);state['root']=roots[0]['id']
            state['stage']='idle'
            for who in ('father','mother'):
                for _ in range(2):step(who,'REST')
            for who,op,obj in [('father','MOVE','workshop'),('father','WORK',None),('father','MOVE','home'),
                               ('father','CONTRIBUTE_HOUSEHOLD_CASH','household'),('mother','MOVE','workshop'),
                               ('mother','BUY_HOUSEHOLD_FOOD','household'),('mother','MOVE','home')]:step(who,op,obj)
            self.assertTrue({state['root'],'ordinary-rest'}<={f['id'] for f in situ().recruited})
            state['stage']='motif';self.assertEqual(r.step('mother')['attempt'],'REST')
            a=actor();self.assertEqual(len(a['relational_motifs']),int(mode!='no_motif'))
            self.assertFalse(a['projects'])
            snapshot=(world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=svc)
            self.assertEqual(snapshot,(world(),r.ledger.actors()))
            s=situ();curr=[c for c in s.currents if c.get('kind')=='RELATIONALLY_MEDIATED_ACTION_CURRENT'
                           and c.get('action')=='REST']
            self.assertEqual([c['polarity'] for c in curr],[] if mode=='no_motif' else ['WITHHOLD' if mode=='withhold' else 'APPROACH'])
            self.assertEqual(any(o['action']=='REST' for o in s.candidate_actions),mode!='withhold')
            if mode!='no_motif':
                cut=deepcopy(a);cut['relational_motifs']=[]
                self.assertTrue(any(o['action']=='REST' for o in situ(cut).candidate_actions))
                self.assertTrue(lived_affect_standing(materialize(cut,world()),roots[0]))
            state['stage']='exercise';x=r.step('mother')
            self.assertEqual(x['attempt'],'WAIT' if mode=='withhold' else 'REST')
            self.assertEqual(x['status'],'PERFORMED')
            self.assertEqual(len(state['offers']),int(mode.startswith('approach')))
            a=actor();forms=[f for f in a['forms'].values() if f.get('lived_affect')]
            self.assertEqual(len(forms),1+int(mode=='approach_form'))
            if mode=='approach_form':
                f=next(f for f in forms if f['id']!=state['root']);b=f['lived_affect']['basis']
                self.assertEqual(f['lived_affect']['depth'],2)
                self.assertTrue(lived_affect_standing(materialize(a,world()),f))
                self.assertEqual(f['enables'],[])
                source=b['exercised_lived_affect_motif_source']
                self.assertEqual(exercised_lived_affect_motif_sources(a,b['current_event_ref'],b['current_experience_ref']),[source])
                self.assertEqual(source['effect_at_exercise']['polarity'],'APPROACH')
                for field in ('situated_coactivation_analytic_only','practical_option_ref'):
                    cut=deepcopy(a)
                    for path in cut['evidence_paths']:
                        if path['event']==b['current_event_ref']:path.pop(field,None)
                    self.assertFalse(lived_affect_standing(cut,f))
                    self.assertTrue(lived_affect_standing(cut,roots[0]))
                cut=deepcopy(a);cut['relational_motifs']=[]
                self.assertFalse(lived_affect_standing(cut,f))
                self.assertTrue(lived_affect_standing(cut,roots[0]))
            if mode=='withhold':
                # Injection remains possible as an external intervention,
                # but never confers actor-elected historical exercise.
                step('mother','REST');self.assertEqual(state['offers'],[])
            self.assertFalse(actor()['projects']);self.assertTrue(r.verify()['valid'])
        finally:r.close()

if __name__=='__main__':unittest.main()
