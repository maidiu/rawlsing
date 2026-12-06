"""A-G05: another person's acquired ways of following Nadia's expression
remain particular histories even when their material referent is identical.
The original HARMONIZER-A probe established the 1/0 offer defect. This
continuation uses the existing H19 life, finite authored material condition,
and the existing cultural-practice and developmental owners.
"""
import shutil, unittest
from copy import deepcopy
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.material_conjunction import admit_authored_structural_history
from um_sorok_organism.cultural_mediation import ACQUIRED, SUSPENDED, possible_reference_revision
from um_sorok_organism.development import InvalidDevelopment
import test_h18_m1_developmental_reconstitution as h18
import test_h19_m1_cross_setting_regulation as h19


class ParticularReferenceReconstitution(unittest.TestCase):
    def test_other_reconstitutes_particular_reference_and_continues(self):
        h18.DevelopmentalReconstitution().child_course(
            lambda db: h19.CrossSettingRegulation().continue_child(db, self.recipient_course))

    def recipient_course(self, base):
        ctl={'phase':'partial','mode':'admit','choices':[],'offers':[]}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':
                if p['actor']['id']!='mother':return {'task':task,'action':'REST'}
                rows=[q for q in p.get('practical_options',[]) if
                      q.get('grounds_status')=='ACTOR_ACQUIRED_SITUATED_CULTURAL_REFERENCE'
                      and q['world_request'].get('material_object_ref')==ctl['obj']]
                self.assertEqual(len(rows),1)
                ctl['choices'].append(deepcopy(rows[0]))
                return {'task':task,'practical_option_id':rows[0]['option_id']}
            self.assertEqual(task,'development')
            if p['actor']['id']!='mother':return {'task':task,'candidates':[]}
            rows=deepcopy(p.get('historically_possible_cultural_revisions',[]))
            ctl['offers'].append((rows,deepcopy(p['experience'])))
            if ctl['phase']!='partial' or ctl['mode'] in ('abstain','injected'):
                return {'task':task,'candidates':[]}
            self.assertEqual(len(rows),1)
            if ctl['mode']=='forge':rows[0]['practice_ref']=ctl['old']
            return {'task':task,'candidates':rows}
        service=ValidatingSemanticService(CallbackLLMProvider(policy))
        def runtime(db):return ConstitutiveRuntime(str(db),semantic=service)
        def state(rt):return rt.ledger.actor('mother')[1]
        def refs(rt):return {q['id']:q for q in state(rt)['cultural_reference_practices']}
        initial=runtime(base)
        try:
            old,new=sorted(refs(initial).values(),key=lambda q:q['origin_clock'])
            self.assertEqual(old['object_ref'],new['object_ref']);self.assertEqual(old['particular_speaker_ref'],'nadia')
            self.assertEqual(new['particular_speaker_ref'],'nadia')
            self.assertNotEqual(old['source_demonstration_ref'],new['source_demonstration_ref'])
            ctl.update(obj=new['object_ref'],old=old['id']);prior=deepcopy(state(initial))
            child=deepcopy(initial.ledger.actor('nadia')[1]['forms']['new-cultural-form'])
        finally:initial.close()
        for mode in ('admit','abstain','forge','injected'):
            with self.subTest(mode=mode):
                db=Path(base).with_name('h22-reference-'+mode+'.db');shutil.copyfile(base,db)
                rt=runtime(db);ctl.update(mode=mode,phase='partial',offers=[],choices=[])
                try:
                    v,w=rt.ledger.world();now=w['clock'];src='fiction:one-event-reference-condition'
                    spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':src,
                        'positions':[{'id':src+':father','actor':'father','field':src,'value':'open',
                                      'source_ref':src,'effective_from':now,'effective_until':now}],
                        'rules':[{'id':src+':rule','operation':'INSPECT','location':'home','source_ref':src,
                                  'target_object_ref':ctl['obj'],'effective_from':now,'effective_until':now,
                                  'all_of':[{'kind':'RECORDED_POSITION','field':src,'equals':'open'}]}]}
                    rt.ledger.seal_source(src,'FICTIONAL_WORLD_CONDITIONING',spec,expected_world=v)
                    v,w=rt.ledger.world();admit_authored_structural_history(w,set(rt.ledger.actors()),spec)
                    rt.ledger.commit(w['id'],v,w,{}, {},'SOURCEFREE_AUTHORED_PARTICULAR_CONDITION',None,
                                     {'source_ref':src,'not_actor_experience':True})
                    before=(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events'])
                    if mode=='forge':
                        with self.assertRaisesRegex(InvalidDevelopment,'CULTURE_REVISION_UNQUALIFIED'):rt.step('mother')
                        self.assertEqual((rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']),before)
                        continue
                    result=rt.step('mother',requested_action='INSPECT',object_ref=ctl['obj']) if mode=='injected' else rt.step('mother')
                    self.assertEqual((result['attempt'],result['status']),('INSPECT','PARTIAL'))
                    offers,experience=ctl['offers'][-1]
                    self.assertEqual(len(offers),0 if mode=='injected' else 1)
                    if offers:
                        self.assertEqual(offers[0]['practice_ref'],new['id'])
                        self.assertEqual(experience['own_practical_selection']['cultural_reference_ref'],new['id'])
                        event=offers[0]['source_failed_attempt_event']
                        # Detached reader controls: exact selection and original
                        # lived demonstration remain necessary, not object alone.
                        changed=deepcopy(experience);changed['own_practical_selection']['cultural_reference_ref']=old['id']
                        self.assertFalse(possible_reference_revision(prior,changed,event))
                        changed=deepcopy(experience);changed['own_practical_selection'].pop('cultural_reference_ref')
                        self.assertFalse(possible_reference_revision(prior,changed,event))
                        sever=deepcopy(prior);sever['cultural_demonstrations']=[d for d in sever['cultural_demonstrations'] if d['id']!=new['source_demonstration_ref']]
                        self.assertFalse(possible_reference_revision(sever,experience,event))
                    self.assertEqual(refs(rt)[old['id']],old)
                    self.assertEqual(refs(rt)[new['id']]['status'],SUSPENDED if mode=='admit' else ACQUIRED)
                    self.assertEqual(rt.ledger.actor('nadia')[1]['forms']['new-cultural-form'],child)
                    snap=(rt.ledger.world(),rt.ledger.actors());rt.close();rt=runtime(db)
                    self.assertEqual((rt.ledger.world(),rt.ledger.actors()),snap)
                    ctl['phase']='later';later=rt.step('mother')
                    self.assertEqual((later['attempt'],later['status']),('INSPECT','PERFORMED'))
                    self.assertEqual(ctl['choices'][-1]['cultural_reference_ref'],old['id'] if mode=='admit' else new['id'])
                    self.assertEqual(refs(rt)[old['id']],old)
                    self.assertEqual(rt.ledger.actor('nadia')[1]['forms']['new-cultural-form'],child)
                    self.assertTrue(rt.verify()['valid'])
                    print('H22 recipient',mode,'partial offers',len(offers),'later',later['status'],
                          'earlier reference used',ctl['choices'][-1]['cultural_reference_ref']==old['id'],flush=True)
                finally:rt.close()

if __name__=='__main__':unittest.main()
