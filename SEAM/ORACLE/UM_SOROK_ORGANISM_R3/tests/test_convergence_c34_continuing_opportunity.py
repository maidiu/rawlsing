"""H44: actual cold mixed-history cuts with scarce detail opportunities.

The controlled callback selects WAIT independently for each actor. This
tests representation of situated opportunities, not a theory of volition.
"""
import tempfile,unittest
from pathlib import Path
from collections import Counter
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import adult,blank_world
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService

def service():
    def callback(task,packet):
        if task=='actor_attempt':return {'task':task,'action':'WAIT'}
        if task=='development':return {'task':task,'candidates':[]}
        if task=='expression':return {'task':task,'surface':'Ordinary time.'}
        raise RuntimeError(task)
    return ValidatingSemanticService(CallbackLLMProvider(callback))

class ContinuingOpportunity(unittest.TestCase):
    def arm(self,path,cuts,ids):
        r=ConstitutiveRuntime(str(path),semantic=service())
        try:
            people=[adult(a,a) for a in ids]
            r.ledger.initialize(blank_world(),people)
            prefix=[]
            for target in cuts:
                result=r.continue_mixed_history(target,ordinary_span=1,detail_beats=3)
                self.assertEqual(result['actual_modeled_clock'],target)
                self.assertEqual(result['status'],'MODELED_HISTORY_CUT_REACHED')
                events=r.ledger.events()
                self.assertEqual(events[:len(prefix)],prefix)
                prefix=events
                self.assertTrue(r.verify()['valid'])
                r.close()
                r=ConstitutiveRuntime(str(path),semantic=service())
                self.assertEqual(r.ledger.events(),prefix)
            beats=[e for e in prefix if e['kind']=='ACTOR_LIFE_TRANSITION']
            ids_seen=[e['actor_id'] for e in beats]
            self.assertEqual(len(ids_seen),12)
            self.assertEqual(set(ids_seen),set(ids))
            self.assertEqual(dict(Counter(ids_seen)),r.ledger.actor_life_counts_after(r.world_id,0,16))
            self.assertTrue(all(ids_seen.count(a)>0 for a in ids))
            return ids_seen
        finally:r.close()

    def test_repeated_short_windows_do_not_erase_the_same_people(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);ids=['a','b','c','d','e']
            full=self.arm(root/'full.sqlite',[16],ids)
            split=self.arm(root/'split.sqlite',[4,8,12,16],ids)
            self.assertEqual(full,split)
            renamed=self.arm(root/'renamed.sqlite',[4,8,12,16],['v','w','x','y','z'])
            self.assertEqual(sorted(Counter(full).values()),sorted(Counter(renamed).values()))
