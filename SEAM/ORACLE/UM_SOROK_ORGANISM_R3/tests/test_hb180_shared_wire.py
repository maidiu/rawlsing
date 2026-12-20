"""Actual HB178 local reconstitution through inherited R28 offer lowering."""
import tempfile,unittest
from pathlib import Path
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism.semantics import CallbackLLMProvider
from um_sorok_organism.inference_handoffs import expand_development_decisions
from test_hb178_shared_relation import HB178_SharedRelation as Witness
FIELD='historically_possible_reconstitutive_relation_revisions'
class SharedWire(unittest.TestCase):
    def test_real_shared_revision_offers(self):
        original=CallbackLLMProvider.propose;observed=[]
        def bridge(provider,task,p):
            out=original(provider,task,p)
            if task!='development':return out
            for i,c in enumerate(out.get('candidates',[])):
                if c.get('kind')!='REVALUE_RELATION' or 'reconstitution_basis_ref' not in c:continue
                rows=p[FIELD];idx,=[j for j,q in enumerate(rows) if q['basis_ref']==c['reconstitution_basis_ref']];b=rows[idx]['basis']
                if 'shared_origin_contexts' not in b:continue
                self.assertEqual(b['contexts'],[p['experience']['location']]);self.assertEqual(b['shared_origin_contexts'],['home','workshop'])
                v={'new_relation':c['new_relation']}
                def lower(packet,augment):return expand_development_decisions(packet,{'task':'development','decisions':[{'offer':FIELD,'index':idx,'construct':'RECONSTITUTIVE_RELATION_REVISION','augment':augment}]})['candidates'][0]
                self.assertEqual(lower(p,v),c);observed.append((b['contexts'][0],v['new_relation']))
                with self.assertRaises(ValueError):lower(p,{**v,'contexts':['workshop' if b['contexts']==['home'] else 'home']})
                with self.assertRaises(ValueError):lower(p,{'new_relation':b['previous_relation']})
                bad=deepcopy(p);bad[FIELD][idx]['basis']['contexts']=b['shared_origin_contexts']
                with self.assertRaises(ValueError):lower(bad,v)
                bad=deepcopy(p);bad[FIELD][idx]['basis']['current_receipt']['experience_ref']='invented'
                with self.assertRaises(ValueError):lower(bad,v)
                out['candidates'][i]=lower(p,v)
            return out
        with patch.object(CallbackLLMProvider,'propose',bridge):
            with tempfile.TemporaryDirectory() as d:Witness().arm(str(Path(d)/'life'),'inhabited','both')
        self.assertEqual(observed,[('home','SUPPORTS'),('home','INHIBITS'),('workshop','SUPPORTS')])
