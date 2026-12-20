"""Actual differently situated pressure contexts may constitute local self meaning."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.constitution import materialize
from um_sorok_organism.historical_self_organization import project_qualified_self_model
from um_sorok_organism.development import InvalidDevelopment


class SituatedCrossContextSelf(unittest.TestCase):
    def arm(self,db,mode):
        state={'stage':'home_form','offers':[],'home_ref':None,'work_ref':None,'revision_offers':[]}
        def policy(task,p):
            stage=state['stage']
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='actor_attempt':return {'task':task,'action':'REST'}
            if task!='development':raise AssertionError(task)
            if p['actor']['id']!='a':return {'task':task,'candidates':[]}
            if stage in ('home_form','work_form'):
                return {'task':task,'candidates':[{'kind':'ACQUIRE_HISTORICAL_ORIENTATION',
                    'operation':'REST','orientation_mode':'APPROACH'}]}
            if stage=='revise_home':
                return {'task':task,'candidates':[{'kind':'REVISE_HISTORICAL_ORIENTATION',
                    'orientation_ref':state['home_ref'],'revision_mode':'OPPOSE'}]}
            if stage in ('oppose_work','reinstate_work'):
                return {'task':task,'candidates':[{'kind':'REVISE_HISTORICAL_ORIENTATION',
                    'orientation_ref':state['work_ref'],'revision_mode':'OPPOSE' if stage=='oppose_work' else 'REINSTATE'}]}
            if stage in ('self_probe','self_decline','self_forge','self_inhibit','self_reinstate'):
                rows=[q for q in p.get('historically_possible_related_self_reconstitutions',[])
                      if 'cross_context_self_revision_basis' in q]
                state['revision_offers']=deepcopy(rows)
                if stage in ('self_forge','self_inhibit','self_reinstate'):
                    wanted='REINSTATE' if stage=='self_reinstate' else 'INHIBIT'
                    q=deepcopy(next(x for x in rows if x['revision_mode']==wanted))
                    if stage=='self_forge':q['cross_context_self_revision_basis']['prior_context_digest']='invented'
                    return {'task':task,'candidates':[q]}
            if stage=='receive':
                rows=p.get('historically_possible_cross_context_self_organizations',[])
                state['offers'].extend(deepcopy(rows))
                if rows and mode!='decline':
                    self.assertEqual(len(rows),1)
                    b=deepcopy(rows[0])
                    if mode=='forge':b['earlier_context']['receipt_ref']='invented'
                    return {'task':task,'candidates':[{'kind':'ACTOR_SELF_MODEL',
                        'operative_action':'REST','orientation_mode':'WITHHOLD',
                        'claim':'At home rest is mine; here I feel I should not linger.',
                        'cross_context_self_basis':b}]}
            return {'task':task,'candidates':[]}
        svc=ValidatingSemanticService(CallbackLLMProvider(policy))
        def reopen():return ConstitutiveRuntime(str(db),semantic=svc)
        rt=reopen()
        def actor():return rt.ledger.actor('a')[1]
        def step(op=None,**kw):
            q=rt.step('a',requested_action=op,**kw) if op else rt.step('a')
            self.assertEqual(q['status'],'PERFORMED',str(q));return q
        def context_rows(a):return [p['historical_pressure_context_analytic_only']
            for p in a['evidence_paths'] if p.get('historical_pressure_context_analytic_only')]
        try:
            rt.ledger.initialize(blank_world(),[adult('a','A'),adult('b','B')])
            step();home=actor()['historical_orientations'][0]['id'];state['home_ref']=home
            state['stage']='home_use';step('REST' if mode=='requested_prior' else None)
            self.assertEqual(len(context_rows(actor())),int(mode!='requested_prior'))
            state['stage']='quiet'
            if mode!='same_context':step('MOVE',object_ref='workshop')
            state['stage']='work_form';step()
            receiving=actor()['historical_orientations'][-1]['id'];state['work_ref']=receiving
            state['stage']='receive'
            before=(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events'])
            if mode=='forge':
                with self.assertRaisesRegex(InvalidDevelopment,'CROSS_CONTEXT_SELF_NOT_QUALIFIED'):rt.step('a')
                self.assertEqual((rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']),before)
                return
            step('REST' if mode=='requested_receiving' else None)
            expected=mode in ('accept','decline')
            self.assertEqual(bool(state['offers']),expected)
            a=actor();rows=a['self_model'].get('operative',[])
            self.assertEqual(len(rows),int(mode=='accept'))
            self.assertEqual(len(a['historical_orientations']),2)
            self.assertFalse(a['projects'])
            self.assertFalse(rt.ledger.actor('b')[1]['self_model'].get('operative',[]))
            if rows:
                sf=rows[0];b=sf['cross_context_self_basis']
                self.assertEqual(b['earlier_context']['location'],'home')
                self.assertEqual(b['receiving_context']['location'],'workshop')
                self.assertEqual(b['earlier_context']['particular_pressure']['orientation_ref'],home)
                self.assertEqual(b['receiving_context']['particular_pressure']['orientation_ref'],receiving)
                self.assertEqual(project_qualified_self_model(a),a['self_model'])
                for context in ('earlier_context','receiving_context'):
                    for key in ('participation_history','lived_genesis_episodes','evidence_paths','historical_orientations'):
                        c=b[context];cut=deepcopy(a)
                        if key=='historical_orientations':
                            cut[key]=[x for x in cut[key] if x['id']!=c['particular_pressure']['orientation_ref']]
                        else:
                            event_key='event' if key=='evidence_paths' else 'event_ref'
                            cut[key]=[x for x in cut[key] if x.get(event_key)!=c['event_ref']]
                        self.assertFalse(project_qualified_self_model(cut).get('operative',[]),(context,key))
                        self.assertFalse(materialize(cut,rt.ledger.world()[1]).self_model.get('operative',[]))
                        self.assertEqual(cut['self_model']['operative'],rows)
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()
        rt=reopen()
        try:
            state['stage']='quiet'
            a=actor();refs=[x['id'] for x in a['self_model'].get('operative',[])]
            view=rt.situated('a')
            currents=[x for x in view['currents'] if x.get('kind')=='HISTORICALLY_RECRUITED_PRE_CUE_PRESSURE']
            self.assertEqual([x['polarity'] for x in currents if x['ref'] in refs],['WITHHOLD'] if refs else [])
            self.assertTrue(any(x['ref']==receiving and x['polarity']=='APPROACH' for x in currents))
            if mode!='same_context':step('MOVE',object_ref='home')
            currents=rt.situated('a')['currents']
            self.assertFalse(any(x.get('ref') in refs for x in currents))
            self.assertTrue(any(x.get('ref')==home and x.get('polarity')=='APPROACH' for x in currents))
            if mode=='accept':
                state['stage']='revise_home';step()
                self.assertEqual(project_qualified_self_model(actor()),actor()['self_model'])
                self.assertEqual(len(actor()['historical_orientations'][0]['revisions']),1)
                state['stage']='quiet';step('MOVE',object_ref='workshop')
                state['stage']='self_probe';step();self.assertFalse(state['revision_offers'])
                state['stage']='oppose_work';step()
                state['stage']='self_probe';step('REST');self.assertFalse(state['revision_offers'])
                state['stage']='self_decline';step()
                self.assertTrue(state['revision_offers'])
                self.assertFalse(actor()['self_model']['operative'][0]['revisions'])
                state['stage']='self_forge';before=(rt.ledger.world(),rt.ledger.actors(),rt.verify()['events'])
                with self.assertRaisesRegex(InvalidDevelopment,'CROSS_CONTEXT_SELF_REVISION_UNQUALIFIED'):rt.step('a')
                self.assertEqual((rt.ledger.world(),rt.ledger.actors(),rt.verify()['events']),before)
                state['stage']='self_inhibit';step()
                self.assertEqual([x['mode'] for x in actor()['self_model']['operative'][0]['revisions']],['INHIBIT'])
                self.assertFalse(any(x.get('ref') in refs for x in rt.situated('a')['currents']))
                state['stage']='self_probe';step();self.assertFalse(state['revision_offers'])
                state['stage']='reinstate_work';step()
                state['stage']='self_reinstate';step()
                aa=actor();rr=aa['self_model']['operative'][0]['revisions']
                self.assertEqual([x['mode'] for x in rr],['INHIBIT','REINSTATE'])
                self.assertEqual(project_qualified_self_model(aa),aa['self_model'])
                for i,rev in enumerate(rr):
                    cut=deepcopy(aa)
                    cut['participation_history']=[x for x in cut['participation_history'] if x['event_ref']!=rev['event']]
                    self.assertEqual(project_qualified_self_model(cut)['operative'][0]['revisions'],rr[:i])
                    self.assertEqual(cut['self_model']['operative'][0]['revisions'],rr)
                self.assertTrue(any(x.get('ref') in refs and x.get('polarity')=='WITHHOLD'
                    for x in rt.situated('a')['currents']))
            self.assertTrue(rt.verify()['valid'])
        finally:rt.close()

    def test_distinct_actual_contexts_and_locally_recruited_self(self):
        for mode in ('accept','decline','requested_prior','requested_receiving','same_context','forge'):
            with self.subTest(mode=mode),TemporaryDirectory() as d:self.arm(Path(d)/'life',mode)
