"""M1: recurrent livelihood pressure changes related self across actual courses.

Deterministic callback, explicit fictional work regime, not empirical psychology.
"""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider, ValidatingSemanticService, HeuristicSemanticProvider
from um_sorok_organism.development import InvalidDevelopment
from um_sorok_organism.historical_self_organization import project_qualified_self_model
from um_sorok_organism.types import digest
import um_sorok_organism.historical_self_organization as hs

PARENT={'source_ref':'r19_fictional_not_PYAT','source_grade':'UNQUALIFIED_FICTIONAL_TEST_FIXTURE',
        'answers':{'r19_synthetic':'no_real_respondent_hypothesis'},'fictional_seed':{'projects':[]}}

def employment_spec():
    return {'grade':'EXPLICIT_SOURCEFREE_INSTITUTIONAL_SCENARIO',
        'source_ref':'r19_sourcefree_existing_enterprise_employment','site':'workshop',
        'controller':'workshop_steward','eligible_workers':['mother','father'],'delegates':['father']}


class RecurrentRelatedSelf(unittest.TestCase):
    def arm(self,db,mode):
        state={'stage':'quiet','offers':{}}
        refs={}
        def cb(task,p):
            stage=state['stage']
            if task=='adult_constructor':return HeuristicSemanticProvider().propose(task,p)
            if task=='expression':return {'task':task,'surface':'Ordinary life continues.'}
            if task=='actor_attempt':
                return {'task':task,'action':{'origin':'WORK','self':'WORK','restgood':'REST',
                    'restself':'REST','relief1':'DRAW_WAGE_RELIEF','reentry1':'WORK',
                    'relief2':'DRAW_WAGE_RELIEF','reentry2':'WORK'}.get(stage,'WAIT')}
            if task!='development':raise AssertionError(task)
            if p['actor']['id']!='mother':return {'task':task,'candidates':[]}
            e=p['experience'];cs=[]
            if stage=='origin':
                rows=p.get('historically_possible_recurrent_livelihood_orientation',[])
                if rows and not p.get('actor_historical_orientations_analyst_only'):
                    g=rows[0];cs=[{'kind':'ACQUIRE_HISTORICAL_ORIENTATION','operation':'WORK',
                        'orientation_mode':'APPROACH','perceived_cue_ref':g['current_received_work_sign_ref'],
                        'recurrent_work_practice':{k:g[k] for k in ('prior_exercised_work_refs',
                            'current_received_work_sign_ref','current_world_event_ref')}}]
            if stage=='self' and e['own_action']=='WORK' and e['status']=='PERFORMED':
                cs=[{'kind':'ACTOR_SELF_MODEL','operative_action':'WORK','orientation_mode':'APPROACH',
                     'source_orientation_ref':refs['origin'],'claim':'I am worthy through reliable work'}]
            if stage=='restgood' and e['own_action']=='REST' and e['status']=='PERFORMED':
                cs=[{'kind':'ACQUIRE_HISTORICAL_ORIENTATION','operation':'REST','orientation_mode':'APPROACH'}]
            if stage=='restself' and e['own_action']=='REST' and e['status']=='PERFORMED':
                cs=[{'kind':'ACTOR_SELF_MODEL','operative_action':'REST','orientation_mode':'APPROACH',
                     'source_orientation_ref':refs['restgood'],'claim':'Rest matters for itself'}]
            if stage in ('relief1','reentry1','relief2','reentry2'):
                rows=p.get('historically_possible_related_self_reconstitutions',[])
                state['offers'][stage]=deepcopy(rows)
                if stage=='relief1':cs=deepcopy(p.get('historically_possible_relief_reconstitution',[]))
                if rows and not ((stage=='relief2' and mode=='decline') or
                                 (stage=='relief1' and mode=='delayed')):
                    self.assertEqual(len(rows),1)
                    c=deepcopy(rows[0]);self.assertEqual(c['self_organization_ref'],refs['self'])
                    if stage=='relief2' and mode=='forge':
                        c['related_self_relief_basis']['prior_related_self_revision_digest']='invented'
                    cs.append(c)
            return {'task':task,'candidates':cs}
        svc=ValidatingSemanticService(CallbackLLMProvider(cb))
        def reopen():return ConstitutiveRuntime(str(db),semantic=svc)
        rt=reopen()
        def a():return rt.ledger.actor('mother')[1]
        def w():return rt.ledger.world('w1')[1]
        def step(aid,op=None,**kw):
            result=rt.step(aid,requested_action=op,**kw) if op else rt.step(aid)
            self.assertEqual(result['status'],'PERFORMED',str(result));return result
        def rest(n=2,aid='mother'):
            state['stage']='quiet'
            for _ in range(n):step(aid,'REST')
        def sanction():
            rest();rest(1,'father');step('father','WORK')
            step('father','CONTRIBUTE_WAGE_RELIEF')
            step('father','SUSPEND_WAGE_WORK',target='mother')
            self.assertEqual(rt.step('mother',requested_action='WORK')['status'],'BLOCKED')
        def own():
            return next(x for x in a()['self_model']['operative'] if x['id']==refs['self'])
        try:
            rt.initialize([('mother','Mother',PARENT),('father','Father',PARENT)])
            spec=rt.register_sourcefree_work_regime(employment_spec())
            for aid in ('mother','father'):
                step(aid,'MOVE',object_ref='workshop');step(aid,'INSPECT',object_ref=spec['terms_notice_ref'])
                step(aid,'ACCEPT_WORK_TERMS')
            for _ in range(3):
                rest();state['stage']='origin';self.assertEqual(step('mother')['attempt'],'WORK')
            refs['origin']=a()['historical_orientations'][0]['id']
            rest();state['stage']='self';step('mother')
            refs['self']=a()['self_model']['operative'][0]['id']
            rest();state['stage']='restgood';step('mother')
            refs['restgood']=next(x['id'] for x in a()['historical_orientations'] if x['operation']=='REST')
            state['stage']='restself';step('mother')
            independent=deepcopy(next(x for x in a()['self_model']['operative'] if x['operation']=='REST'))
            sanction();state['stage']='relief1';step('mother')
            self.assertEqual([x['mode'] for x in own()['revisions']],[] if mode=='delayed' else ['INHIBIT'])
            self.assertEqual(len(state['offers']['relief1']),1)
            rest(5);state['stage']='reentry1';step('mother','WORK' if mode=='requested' else None)
            self.assertEqual(bool(state['offers']['reentry1']),mode not in ('requested','delayed'))
            self.assertEqual([x['mode'] for x in own()['revisions']],
                [] if mode=='delayed' else ['INHIBIT'] if mode=='requested' else ['INHIBIT','REINSTATE'])
            sanction();state['stage']='relief2'
            before=(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events'])
            if mode=='forge':
                with self.assertRaisesRegex(InvalidDevelopment,'RELATED_SELF_RELIEF_REVISION_UNQUALIFIED'):
                    rt.step('mother')
                self.assertEqual((rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']),before)
                return
            cash=w()['accounts']['mother'];step('mother')
            self.assertAlmostEqual(w()['accounts']['mother']-cash,.25)
            self.assertEqual(bool(state['offers']['relief2']),mode!='requested')
            revisions=own()['revisions']
            want=['INHIBIT'] if mode in ('requested','delayed') else ['INHIBIT','REINSTATE']
            if mode=='accept':want.append('INHIBIT')
            self.assertEqual([x['mode'] for x in revisions],want)
            if mode=='delayed':
                self.assertNotIn('prior_related_self_revision_digest',revisions[0]['related_self_relief_basis'])
                self.assertNotEqual(revisions[0]['event'],a()['historical_orientations'][0]['revisions'][0]['event'])
            if mode=='accept':
                b=revisions[-1]['related_self_relief_basis']
                self.assertEqual(b['prior_related_self_revision_digest'],digest(revisions[-2]))
                self.assertNotEqual(b['current_typed_relief_basis']['unfinished_work_ref'],
                    revisions[0]['related_self_relief_basis']['current_typed_relief_basis']['unfinished_work_ref'])
            self.assertEqual(project_qualified_self_model(a()),a()['self_model'])
            self.assertEqual(next(x for x in a()['self_model']['operative'] if x['operation']=='REST'),independent)
            self.assertEqual(len(a()['historical_orientations'][0]['revisions']),1)
            rest(5);self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
        rt=reopen()
        try:
            state['stage']='reentry2';step('mother','WORK' if mode=='requested' else None)
            self.assertEqual(bool(state['offers']['reentry2']),mode in ('accept','delayed'))
            aa=a();row=own();revs=row['revisions']
            want=['INHIBIT','REINSTATE','INHIBIT','REINSTATE'] if mode=='accept' else (
                ['INHIBIT'] if mode=='requested' else ['INHIBIT','REINSTATE'])
            self.assertEqual([x['mode'] for x in revs],want)
            self.assertEqual(project_qualified_self_model(aa),aa['self_model'])
            if mode=='accept':
                for i,rev in enumerate(revs):
                    cut=deepcopy(aa)
                    cut['participation_history']=[x for x in cut['participation_history'] if x['event_ref']!=rev['event']]
                    projected=project_qualified_self_model(cut)
                    self.assertEqual(projected['operative'][0]['revisions'],revs[:i])
                    self.assertEqual(projected['operative'][1],independent)
                    self.assertEqual(len(cut['self_model']['operative'][0]['revisions']),4)
                view=rt.situated('mother')
                self.assertTrue(any(c.get('ref')==refs['self'] and c.get('polarity')=='APPROACH' for c in view['currents']))
            self.assertEqual(next(x for x in aa['self_model']['operative'] if x['operation']=='REST'),independent)
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()

    def test_actual_repeated_livelihood_history(self):
        for mode in ('accept','decline','requested','forge','delayed'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)


class OrderedRelatedSelfReader(unittest.TestCase):
    """Structural court: controlled source checker, no native-world claim."""
    def test_long_prefix_severance_and_independent_generic_revision(self):
        row={'id':'self','revisions':[]}
        for i in range(400):
            b={'id':i,'current_work_sign_ref':str(i)}
            row['revisions'].append({'event':str(i),'experience_ref':str(i),'mode':'INHIBIT' if i%2==0 else 'REINSTATE',
                'source':{'ref':str(i)},'related_self_relief_basis' if i%2==0 else 'related_self_reentry_basis':b})
        actor={'self_model':{'operative':[row]}};before=deepcopy(actor)
        def relief(owner,sf,rev,previous=None):
            i=int(rev['event'])
            return (i%2==0 and i!=owner.get('cut') and (previous is None if i==0 else int(previous['event'])==i-1))
        def reentry(owner,sf,prior,event,experience,*,previous=None):
            i=int(event)
            if i==owner.get('cut') or int(prior['event'])!=i-1:return None
            if i>1 and (previous is None or int(previous['event'])!=i-2):return None
            return {'id':i,'current_work_sign_ref':str(i)}
        with patch.object(hs,'_valid_related_relief_revision',relief),patch.object(hs,'_related_self_reentry_basis',reentry):
            self.assertTrue(hs._complete_related_self_prefix(actor,row))
            self.assertEqual(project_qualified_self_model(actor),actor['self_model'])
            self.assertEqual(actor,before)
            for i in (0,1,16,399):
                cut={**actor,'cut':i}
                self.assertEqual(hs._qualified_self_revisions(cut,row),row['revisions'][:i])
                self.assertFalse(hs._complete_related_self_prefix(cut,row))
            broken=deepcopy(row);broken['revisions'].insert(3,{'mode':'OPPOSE'})
            self.assertEqual(hs._qualified_self_revisions(actor,broken),broken['revisions'][:4])
            self.assertFalse(hs._complete_related_self_prefix(actor,broken))
