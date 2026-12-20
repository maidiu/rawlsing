"""Actual two-setting life and differentiated future recruitment via one concern."""
import tempfile,unittest
from pathlib import Path
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,newborn,blank_world,copy
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.constitution import materialize,actor_access,compose
from um_sorok_organism.historical_cross_setting import cross_setting_basis_standing
from um_sorok_organism.development import InvalidDevelopment

class CrossSettingLife(unittest.TestCase):
    def arm(self,db,mode):
        state={'phase':'learn','offers':0,'selections':[]}
        def policy(task,p):
            aid=p.get('actor',{}).get('id')
            if task=='expression':return {'task':task,'surface':'Ordinary singing.'}
            if task=='actor_attempt':
                if aid=='nadia' and not p.get('requesting_actor'):
                    location=p['accessible']['location'];pid='song-ab' if location=='home' else 'song-cd'
                    candidates=[o for o in p.get('ensemble_options',[]) if o.get('project_id')==pid]
                    if state['phase']=='learn' and candidates:return {'task':task,'practical_option_id':candidates[0]['option_id']}
                    if state['phase']=='future':
                        courses=[c for o in p['options'] if o['action']=='SING' for c in o.get('project_courses',[]) if c.get('project_id')==pid]
                        if any('FORM_LINK:across_places' in c.get('recruitment_basis',[]) for c in courses) and candidates:
                            state['selections'].append((location,pid));return {'task':task,'practical_option_id':candidates[0]['option_id']}
                if p.get('requesting_actor')=='nadia':
                    for option in p.get('practical_options',[]):
                        if option.get('operation')=='SING' and option.get('project_id')=='song-'+aid:
                            return {'task':task,'practical_option_id':option['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='development':
                offers=p.get('historically_possible_cross_setting_concerns',[])
                if aid!='nadia' or not offers or state['phase']!='learn':return {'task':task,'candidates':[]}
                self.assertEqual(len(offers),1);state['offers']+=1
                if mode=='abstain':return {'task':task,'candidates':[]}
                b=offers[0];earlier,later=b['courses']
                self.assertEqual([s['location'] for s in b['courses']],['home','workshop'])
                c={'kind':'ADD_FORM','cross_setting_concern_basis_ref':b['id'] if mode!='forged' else 'invented',
                   'form':{'id':'across_places','kind':'RELATIONAL_INVESTMENT',
                           'content':'The different ways of singing with these people can be parts of my own continuing practice.',
                           'cues':['coactor'],'enables':['SING'],'scope':{'locations':['home','workshop']}},
                   'formation_basis':{'experience_ref':p['experience']['ref'],'cue_refs':later['received_sign_refs'],
                                      'prior_episode_refs':[earlier['episode_ref']],'source_form_refs':[]},
                   'activity_refs':['song-ab','song-cd']}
                return {'task':task,'candidates':[c]}
            raise AssertionError(task)
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        def runtime():return ConstitutiveRuntime(str(db),semantic=svc)
        rt=runtime()
        try:
            n=newborn('nadia','Nadia');n['age_days']=1000;n['body'].update(motor=.78,sensor=.85,language=.7,rest=.9)
            n['projects']=[{'id':'song-ab','object':'sing with first group','means':['SING'],'status':'active'},
                           {'id':'song-cd','object':'sing with second group','means':['SING'],'status':'active'}]
            people=[adult(a,a,location='home' if a in 'ab' else 'workshop') for a in 'abcd']
            for a in people:a['projects']=[{'id':'song-'+a['id'],'object':'sing together','means':['SING'],'status':'active'}]
            rt.ledger.initialize(blank_world(),[n]+people)
            self.assertEqual((rt.step('nadia')['status']), 'PERFORMED')
            self.assertEqual(rt.step('nadia',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
            before=(rt.ledger.actors(),rt.ledger.world(),rt.verify()['events'])
            if mode=='forged':
                with self.assertRaisesRegex(InvalidDevelopment,'CROSS_SETTING_CONCERN_UNQUALIFIED_SOURCE'):rt.step('nadia')
                self.assertEqual(before,(rt.ledger.actors(),rt.ledger.world(),rt.verify()['events']));return
            r=rt.step('nadia');self.assertEqual((r['attempt'],r['status']),('SING','PERFORMED'))
            self.assertEqual(state['offers'],1)
            formed=mode=='formed';a=rt.ledger.actor('nadia')[1]
            self.assertEqual('across_places' in a['forms'],formed)
            if formed:
                b=a['forms']['across_places']['historical_formation']['cross_setting_concern_basis'];self.assertTrue(cross_setting_basis_standing(a,b))
                links=[l for l in a['activity_links'] if l['source']=='across_places']
                self.assertEqual({(l['target'],tuple(l['contexts'])) for l in links},{('song-ab',('home',)),('song-cd',('workshop',))})
                for field in ('evidence_paths','lived_genesis_episodes','participation_history'):
                    broken=copy(a);broken[field]=[];self.assertFalse(cross_setting_basis_standing(broken,b))
                    w=rt.ledger.world()[1];self.assertNotIn('across_places',{f['id'] for f in compose(materialize(broken,w),actor_access(broken,w)).recruited})
            rt.close();rt=runtime();state['phase']='future'
            def local_recruitment(pid,other):
                a=rt.ledger.actor('nadia')[1];w=rt.ledger.world()[1]
                s=compose(materialize(a,w),actor_access(a,w));courses=[c for o in s.candidate_actions if o['action']=='SING' for c in o.get('project_courses',[])]
                linked={c['project_id'] for c in courses if 'FORM_LINK:across_places' in c.get('recruitment_basis',[])}
                self.assertEqual(linked,{pid} if formed else set());self.assertNotIn(other,linked)
            local_recruitment('song-cd','song-ab')
            self.assertEqual(rt.step('nadia')['attempt'],'SING' if formed else 'WAIT')
            self.assertEqual(rt.step('nadia',requested_action='MOVE',object_ref='home')['status'],'PERFORMED')
            local_recruitment('song-ab','song-cd')
            self.assertEqual(rt.step('nadia')['attempt'],'SING' if formed else 'WAIT')
            self.assertEqual(rt.step('b',requested_action='MOVE',object_ref='workshop')['status'],'PERFORMED')
            self.assertEqual(rt.step('nadia')['attempt'],'WAIT')
            if formed:self.assertEqual(state['selections'],[('workshop','song-cd'),('home','song-ab')])
            else:self.assertEqual(state['selections'],[])
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
    def test_distinct_local_courses_recruited_after_cold_open(self):
        for mode in ('formed','abstain'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)
    def test_forged_basis_refused_atomically(self):
        with tempfile.TemporaryDirectory() as d:self.arm(Path(d)/'life','forged')

if __name__=='__main__':unittest.main()
