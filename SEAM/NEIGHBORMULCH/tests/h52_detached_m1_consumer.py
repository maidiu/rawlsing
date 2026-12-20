"""Detached H51 M1 receiving overlay: independently selected temporal courses."""
from pathlib import Path
import tempfile,unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.ordinary_occasions import OFFER,ACCEPT,DECLINE,FLEX_POLICY,history
from test_h51_m2_ordinary_occasions import fixture

class DetachedTemporalConsumer(unittest.TestCase):
    def test_actor_selection_and_counterproposal_without_seeded_window_preferences(self):
        state={};seen={}
        def model(task,p):
            if task=='actor_attempt':
                a=p['actor']['id']; op,terms=state.get(a,('WAIT',None))
                for q in p.get('practical_options',[]):
                    if (q.get('operation')==op and q.get('grounds_status')=='ACTOR_LOCAL_ORDINARY_OCCASION_COURSE'
                            and (terms is None or q.get('occasion_terms')==terms)):
                        seen[a]=q['world_request'];return {'task':task,'practical_option_id':q['option_id']}
                return {'task':task,'action':'WAIT'}
            if task=='expression':return {'task':task,'surface':'Ordinary life.'}
            if task=='development':return {'task':task,'candidates':[]}
            raise AssertionError(task)
        def select(r,a,op,terms=None):
            state[a]=(op,terms);out=r.step(a);self.assertEqual(out['attempt'],op);self.assertEqual(out['status'],'PERFORMED')
        with tempfile.TemporaryDirectory() as d:
            for second in (ACCEPT,DECLINE):
                state.clear();seen.clear();r=ConstitutiveRuntime(str(Path(d)/second),semantic=ValidatingSemanticService(CallbackLLMProvider(model)))
                try:
                    w,p=fixture();w['ordinary_occasion_charters']['song'].update(policy=FLEX_POLICY,start=10,end=30)
                    for i,other in ((0,'neighbor'),(1,'father')):
                        p[i]['projects'].append({'id':'occasion','object':'a shared song','means':[OFFER,ACCEPT,DECLINE,'SING'],'status':'active','ordinary_occasion_program_ref':'song','ordinary_occasion_partner_ref':other})
                    r.ledger.initialize(w,p)
                    select(r,'father',OFFER,{'activity':'SING','start':10,'end':14})
                    select(r,'neighbor',DECLINE)
                    select(r,'neighbor',OFFER,{'activity':'SING','start':18,'end':22})
                    select(r,'father',second)
                    state['neighbor']=('WAIT',None);r.step('neighbor')
                    w=r.ledger.world()[1];r.background(18-w['clock'],[])
                    state.update(father=('SING',None),neighbor=('SING',None))
                    x=r.step('father');y=r.step('neighbor')
                    self.assertEqual([x['attempt'],y['attempt']],['SING','SING'] if second==ACCEPT else ['WAIT','WAIT'])
                    _,offers,accepted,closed,acts=history(r.ledger.world()[1]);self.assertEqual(sorted((q['start'],q['end']) for q in offers.values()),[(10,14),(18,22)])
                    self.assertEqual(len(accepted),1 if second==ACCEPT else 0)
                    self.assertEqual(sum(len(v) for v in acts.values()),2 if second==ACCEPT else 0)
                    self.assertTrue(r.verify()['valid'])
                finally:r.close()
