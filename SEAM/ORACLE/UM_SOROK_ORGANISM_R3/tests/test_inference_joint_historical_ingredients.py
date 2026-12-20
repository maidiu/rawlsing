"""Jointly sourced formation: existing H48 actual H18/H19/H20 course."""
import unittest
from unittest.mock import patch
from copy import deepcopy
from modern_generation_port_r28 import bind_dependent_methods,RecursionRefusal
from um_sorok_organism.inference_handoffs import expand_development_decisions
from um_sorok_organism.semantics import CallbackLLMProvider
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.runtime import ConstitutiveRuntime

class JointHistoricalIngredients(unittest.TestCase):
    def test_actual_formed_inquiry_and_exercised_method(self):
        import test_h18_m1_developmental_reconstitution as h18
        import test_h19_m1_cross_setting_regulation as h19
        import test_h20_m1_exercised_formation as h20
        original=CallbackLLMProvider.propose;calls=[];completed=[]
        def bridge(self_provider,task,p):
            native=original(self_provider,task,p)
            if task!='development':return native
            for i,c in enumerate(native['candidates']):
                if c.get('form',{}).get('id')!='comparison-form':continue
                field='historically_exercised_formation_sources'
                q,=[q for q in p[field] if q['source_form_ref']=='new-cultural-form']
                m,=p['historically_exercised_regulatory_method_sources'];fid=m['method_ref']
                v={'method_matches':[{'method_ref':fid}]}
                out=bind_dependent_methods(c,v,p);self.assertIsNotNone(out)
                augment={'form':{k:x for k,x in c['form'].items() if k not in ('cues','enables','scope')},
                         'relation':'DERIVED_FROM',**v}
                item={'offer':field,'index':p[field].index(q),'construct':'EXERCISED_FORM_INQUIRY','augment':augment}
                actual=expand_development_decisions(p,{'task':'development','decisions':[item]})['candidates']
                self.assertEqual(actual,[out])
                self.assertEqual(out['formation_basis']['source_form_refs'],['new-cultural-form',fid])
                self.assertEqual(out['formation_basis']['prior_episode_refs'],[q['prior_episode_ref'],m['prior_episode_ref']])
                self.assertEqual(out['form'],c['form']);self.assertEqual(out['activity_refs'],c['activity_refs'])
                self.assertEqual(bind_dependent_methods(c,{},p),c)
                for bad in ([],[m,m],[dict(m,optional_source_not_new_operation_or_required_formation=False)],[dict(m,method_ref='other')]):
                    packet={**p,'historically_exercised_regulatory_method_sources':bad}
                    self.assertIsNone(bind_dependent_methods(c,v,packet))
                    with self.assertRaises((RecursionRefusal,ValueError)):
                        expand_development_decisions(packet,{'task':'development','decisions':[item]})
                for bad in ([],[{}],[{'method_ref':fid},{'meaning_hypothesis':m['meaning_hypothesis']}],[{'method_ref':fid,'future_operation':'SING'}]):
                    with self.assertRaises((RecursionRefusal,ValueError)):
                        expand_development_decisions(p,{'task':'development','decisions':[{**item,'augment':{**augment,'method_matches':bad}}]})
                calls.append((fid,m['prior_episode_ref']));native['candidates'][i]=actual[0]
            return native
        def after(db,obj,project):
            r=ConstitutiveRuntime(str(db))
            try:
                a=r.ledger.actor('nadia')[1];form=a['forms']['comparison-form'];f=form['historical_formation'];fid,prior=calls[-1]
                self.assertEqual(f['source_form_refs'],['new-cultural-form',fid]);self.assertEqual(len(f['exercised_formation_uses']),1);self.assertEqual(len(f['regulatory_method_uses']),1)
                self.assertEqual(f['regulatory_method_uses'][0]['episode_ref'],prior)
                self.assertTrue(historical_form_standing(a,form));self.assertTrue(r.verify()['valid'])
                bad=deepcopy(a);bad['forms']['comparison-form']['historical_formation']['regulatory_method_uses']=[]
                self.assertFalse(historical_form_standing(bad,bad['forms']['comparison-form']))
                self.assertTrue(historical_form_standing(bad,bad['forms']['new-cultural-form']))
                self.assertTrue(historical_form_standing(bad,bad['forms'][fid]))
                completed.append(True);print('JOINT_SOURCE_AFTERLIFE',len(f['source_form_refs']),len(f['exercised_formation_uses']),len(f['regulatory_method_uses']),flush=True)
            finally:r.close()
        with patch.object(CallbackLLMProvider,'propose',bridge):
            h18.DevelopmentalReconstitution().child_course(lambda db:h19.CrossSettingRegulation().continue_child(db,lambda d:h20.FurtherInquiry().inquiry_course(d,after,modes=('admit',))))
        self.assertEqual(len(calls),1);self.assertEqual(completed,[True])
if __name__=='__main__':unittest.main(verbosity=2)
