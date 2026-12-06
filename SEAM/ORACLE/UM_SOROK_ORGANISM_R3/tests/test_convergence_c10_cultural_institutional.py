"""C10: actual cultural inquiry -> further purpose -> independent institution
-> exercised/withheld practice -> optional reconstitution -> later recruitment.

Particular authored hall and provisional learner powers, controlled policies.
No inferred conscious reason, lexical mastery, endogenous charter or live model.
"""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult, newborn, blank_world
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService
from um_sorok_organism.material_conjunction import admit_authored_structural_history, evaluate_material_conjunction
from um_sorok_organism.institutional_reproduction import PRACTICE_OPENING_KIND
from um_sorok_organism.historical_formation import historical_form_standing, exercised_formation_source_rows

class CulturalInstitutionalAfterlife(unittest.TestCase):
    def test_actual_acquired_purpose_meets_finite_place(self):
        rows=[]
        with tempfile.TemporaryDirectory() as d:
            for places,admit in ((2,True),(2,False),(1,False)):
                with self.subTest(places=places,admit=admit):
                    rows.append(self.arm(Path(d)/f'{places}-{admit}.db',places,admit))
        self.assertEqual(len(rows),3)
        self.assertEqual(rows[0]['before'],rows[1]['before'])
        self.assertEqual(rows[0]['after'],rows[1]['after'])
        self.assertEqual([x['later'] for x in rows],['PRACTICE','WAIT','WAIT'])
        print('C10_CULTURAL_INSTITUTIONAL_AFTERLIFE',rows,flush=True)

    def arm(self,db,places,admit):
        ctl={'stage':'quiet','cultural':None,'use':None}
        def choose(p,project,operation):
            rows=[q for q in p.get('practical_options',[]) if q.get('project_id')==project and q['operation']==operation
                  and not q.get('invited_actor_refs') and q['world_request'].get('addressed_party_ref') is None]
            if not rows:return {'task':'actor_attempt','action':'WAIT'}
            return {'task':'actor_attempt','practical_option_id':rows[0]['option_id']}
        def policy(task,p):
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            who=p['actor']['id'];stage=ctl['stage']
            if task=='actor_attempt':
                if who=='teacher' and p.get('requesting_actor'):return {'task':task,'action':'MAKE_SPACE'}
                if who=='adult' and stage=='occupy':return {'task':task,'action':'SING'}
                if who=='nadia':
                    if stage in ('learn','inquiry'):
                        grade='UNTESTED_PERSONALLY_HEARD_PUBLIC_OBJECT_REFERENCE' if stage=='learn' else 'ACTOR_ACQUIRED_SITUATED_CULTURAL_REFERENCE'
                        q,=[q for q in p['practical_options'] if q.get('grounds_status')==grade and q['world_request'].get('material_object_ref')==ctl['object']]
                        return {'task':task,'practical_option_id':q['option_id']}
                    if stage=='form':return choose(p,'movement','SING')
                    if stage=='open':return choose(p,'return-to-song','SING')
                    if stage=='practice':return choose(p,'movement','PRACTICE')
                    if stage=='later':return choose(p,'continue-practice','PRACTICE')
                return {'task':task,'action':'WAIT'}
            self.assertEqual(task,'development')
            if who!='nadia':return {'task':task,'candidates':[]}
            exp=p['experience']
            if stage=='learn':return {'task':task,'candidates':p.get('historically_possible_cultural_references',[])}
            if stage=='form' and exp.get('own_action')=='SING':
                sources=p.get('historically_exercised_cultural_inquiry_sources',[])
                q,=[q for q in sources if q['object_ref']==ctl['object']]
                ctl['cultural']=deepcopy(q)
                sign,=[c for c in exp['perceived_cues'] if c.get('kind')=='performed_sing' and c.get('source_actor')=='nadia']
                presence,=[c for c in exp['perceived_cues'] if c.get('kind')=='coactor_present' and c.get('source_actor')=='teacher']
                return {'task':task,'candidates':[{'kind':'ADD_FORM',
                    'formation_basis':{'experience_ref':exp['ref'],'cue_refs':[sign['id'],presence['id']],
                        'prior_episode_refs':[q['episode_ref']],'source_form_refs':[],'exercised_cultural_inquiry_source_ref':q['id']},
                    'form':{'id':'shared-song','kind':'MEDIATOR','content':'The demonstrated object opens a further occasion for song.',
                        'cues':['teacher'],'enables':['SING'],'scope':{'locations':['hall']}},
                    'new_undertaking':{'id':'return-to-song','object':'Return to expressive activity in this hall',
                        'motive':'Another occasion for expression','means':['SING'],'priority':.8}}]}
            if stage=='practice' and exp.get('own_action')=='PRACTICE' and exp.get('status')=='PERFORMED':
                q,=[q for q in p.get('historically_exercised_formation_sources',[]) if q['source_form_ref']=='shared-song']
                ctl['use']=deepcopy(q)
                if admit:
                    sign,=[c for c in exp['perceived_cues'] if c.get('kind')=='performed_practice' and c.get('source_actor')=='nadia']
                    presence,=[c for c in exp['perceived_cues'] if c.get('kind')=='coactor_present' and c.get('source_actor')=='teacher']
                    return {'task':task,'candidates':[{'kind':'ADD_FORM',
                        'formation_basis':{'experience_ref':exp['ref'],'cue_refs':[sign['id'],presence['id']],
                            'prior_episode_refs':[q['prior_episode_ref']],'source_form_refs':['shared-song'],'exercised_form_source_refs':['shared-song']},
                        'source_links':[{'source_form_ref':'shared-song','relation':'DERIVED_FROM'}],
                        'form':{'id':'practice-after-song','kind':'MEDIATOR','content':'The expressive occasion can be followed by further bodily practice.',
                            'cues':['teacher'],'enables':['PRACTICE'],'scope':{'locations':['hall']}},
                        'new_undertaking':{'id':'continue-practice','object':'Take up further practice','motive':'Return to movement',
                            'means':['PRACTICE'],'priority':.9}}]}
            return {'task':task,'candidates':[]}
        def runtime():return ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(policy)))
        r=runtime()
        def w():return r.ledger.world()[1]
        def n():return r.ledger.actor('nadia')[1]
        def openings():return [x for x in w()['positioned_material_records'] if x['kind']==PRACTICE_OPENING_KIND]
        try:
            world=blank_world();board=world['institutions']['hall_board'];board['members']=['teacher']
            world['sites']['hall'].update(access='public',stock=8,material_use_grants=['teacher'])
            charter={'id':'hall:practice','source_ref':'fiction:c10-finite-cultural-place','duration_ticks':30,'concurrent_places':places}
            board['practice_opening_procedure']=charter
            learner=newborn('nadia','Nadia');learner['body'].update(motor=.45,rest=1.,nutrition=.9)
            learner['projects']=[{'id':'movement','object':'ordinary bodily and vocal practice','means':['SING','PRACTICE'],'status':'active'}]
            competitor=adult('adult','Adult');competitor['projects']=[{'id':'music','object':'own music','means':['SING'],'status':'active'}]
            teacher=adult('teacher','Teacher');teacher['projects']=[{'id':'culture','object':'share cultural activity','means':['MAKE_SPACE','SPEAK','MAKE_OBJECT'],'status':'active'}]
            people=[learner,competitor,teacher]
            for a in people:a['location']='hall';a['body'].update(rest=1.,nutrition=.9)
            spec={'grade':'EXPLICIT_SOURCEFREE_STRUCTURAL_HISTORY','source_ref':charter['source_ref'],'positions':[],
                'rules':[{'id':'practice-window','operation':'PRACTICE','location':'hall','source_ref':charter['source_ref'],
                'effective_from':0,'effective_until':None,'all_of':[{'kind':'INSTITUTIONAL_PRACTICE_OPENING','procedure_ref':charter['id']},{'kind':'HAS_SITE_PERMISSION'}]}]}
            admit_authored_structural_history(world,{a['id'] for a in people},spec)
            r.ledger.initialize(world,people,source_seals=[('hall_charter','FICTIONAL_WORLD_CONDITIONING',{'structural':spec,'charter':charter})])
            for a in people:
                if w()['positions'][a['id']]!='hall':self.assertEqual(r.step(a['id'],requested_action='MOVE',object_ref='hall')['status'],'PERFORMED')
            self.assertEqual(r.step('teacher',requested_action='MAKE_OBJECT')['status'],'PERFORMED')
            ctl['object']=next(iter(w()['material_objects']))
            self.assertEqual(r.step('teacher',requested_action='SPEAK',object_ref=ctl['object'])['status'],'PERFORMED')
            ctl['stage']='learn';self.assertEqual(r.step('nadia')['status'],'PERFORMED')
            self.assertEqual(len(n()['cultural_reference_practices']),1)
            ctl['stage']='inquiry';self.assertEqual(r.step('nadia')['status'],'PERFORMED')
            ctl['stage']='form';x=r.step('nadia')
            self.assertEqual((x['attempt'],x['status']),('SING','PERFORMED'))
            self.assertEqual(openings(),[])
            first=n()['forms']['shared-song'];self.assertTrue(historical_form_standing(n(),first))
            self.assertEqual(first['historical_formation']['exercised_cultural_inquiry_use'],ctl['cultural'])
            ctl['stage']='occupy';x=r.step('adult',target='teacher');self.assertEqual((x['attempt'],x['coactor'],x['status']),('SING','MAKE_SPACE','PERFORMED'))
            self.assertEqual([q['actor'] for q in openings()],['adult'])
            ctl['stage']='open';x=r.step('nadia',target='teacher')
            self.assertEqual((x['attempt'],x['coactor'],x['status']),('SING','MAKE_SPACE','PERFORMED'))
            # Caller supplies the invitation target, not the chosen project,
            # the independent response, the charter allocation or its effects.
            self.assertEqual([q['actor'] for q in openings()],['adult','nadia'] if places==2 else ['adult'])
            uses=exercised_formation_source_rows(n(),first,'hall',w()['clock']+1)
            self.assertTrue(uses);self.assertEqual(uses[0]['project_ref'],'return-to-song')
            allowed=places==2
            self.assertEqual(evaluate_material_conjunction(w(),'nadia','hall','PRACTICE')['decision'],'PERMITTED_BY_ALL_RULES' if allowed else 'BLOCKED')
            before=n()['body']['motor'];ctl['stage']='practice'
            # Only the admitted course is independently selected: explicitly
            # request the denied operation to expose actual world refusal.
            x=r.step('nadia') if allowed else r.step('nadia',requested_action='PRACTICE')
            self.assertEqual((x['attempt'],x['status']),('PRACTICE','PERFORMED' if allowed else 'BLOCKED'))
            after=n()['body']['motor'];self.assertAlmostEqual(after-before,.008 if allowed else 0.)
            self.assertEqual(bool(ctl['use']),allowed)
            self.assertEqual('practice-after-song' in n()['forms'],admit)
            if admit:
                second=n()['forms']['practice-after-song'];self.assertTrue(historical_form_standing(n(),second))
                u,=second['historical_formation']['exercised_formation_uses']
                self.assertEqual(u['event_ref'],uses[0]['event_ref'])
                # Source severance cannot be replaced by the institutional grant.
                bad=deepcopy(n());bad['evidence_paths']=[q for q in bad['evidence_paths'] if q['event']!=u['event_ref']]
                self.assertFalse(historical_form_standing(bad,second))
            frozen=(r.ledger.world(),r.ledger.actors());r.close();r=runtime()
            self.assertEqual(frozen,(r.ledger.world(),r.ledger.actors()))
            ctl['stage']='later';x=r.step('nadia')
            self.assertEqual(x['attempt'],'PRACTICE' if admit else 'WAIT')
            self.assertEqual(x['status'],'PERFORMED')
            self.assertAlmostEqual(n()['body']['motor']-after,.008 if admit else 0.)
            self.assertTrue(r.verify()['valid'])
            return {'places':places,'admit':admit,'before':before,'after':after,'source':bool(ctl['use']),
                    'later':x['attempt'],'later_motor':n()['body']['motor']}
        finally:r.close()

if __name__=='__main__':unittest.main()
