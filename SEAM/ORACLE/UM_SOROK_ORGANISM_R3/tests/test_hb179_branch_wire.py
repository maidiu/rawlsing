"""Exercise actual historic branch decision through inherited indexed wire."""
import tempfile,unittest
from pathlib import Path
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism.semantics import CallbackLLMProvider
from um_sorok_organism.inference_handoffs import expand_development_decisions
from test_hb179_method_branch import HB179_MethodBranch as Witness
FIELD='historically_possible_regulatory_methods'
class BranchWire(unittest.TestCase):
    def test_real_branch_offer_and_lowering(self):
        original=CallbackLLMProvider.propose;observed=[]
        def bridge(provider,task,p):
            out=original(provider,task,p)
            if task!='development':return out
            for i,c in enumerate(out.get('candidates',[])):
                if c.get('kind')!='ACQUIRE_REFLECTIVE_REGULATION' or 'prior_method_disposition' not in c:continue
                if c['prior_method_disposition']=='REACTIVATE':continue
                rows=p[FIELD];idx,=[j for j,q in enumerate(rows) if q['basis_ref']==c['routine_reorganization_basis_ref']];self.assertTrue(rows[idx]['prior_method_ref'])
                v={k:deepcopy(x) for k,x in c.items() if k not in ('kind','routine_reorganization_basis_ref','historical_source_ref','perceived_cue_ref')}
                def lower(packet,augment):return expand_development_decisions(packet,{'task':'development','decisions':[{'offer':FIELD,'index':idx,'construct':'REGULATORY_METHOD','augment':augment}]})['candidates'][0]
                self.assertEqual(lower(p,v),c);observed.append(c['prior_method_disposition'])
                with self.assertRaises(ValueError):lower(p,{**v,'prior_method_disposition':'REACTIVATE'})
                with self.assertRaises(ValueError):lower(p,{**v,'prior_method_ref':'invented'})
                bad=deepcopy(p);bad[FIELD][idx]['prior_method_ref']=None
                with self.assertRaises(ValueError):lower(bad,v)
                out['candidates'][i]=lower(p,v)
            return out
        with patch.object(CallbackLLMProvider,'propose',bridge):
            for mode in ('retain','explicit-supersede'):
                with tempfile.TemporaryDirectory() as d:Witness().arm(Path(d)/'life',mode)
        self.assertEqual(observed,['RETAIN','SUPERSEDE'])
