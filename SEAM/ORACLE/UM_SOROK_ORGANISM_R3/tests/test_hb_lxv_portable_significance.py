"""Controlled comparison-source component court; no native life settlement."""
import unittest
from copy import deepcopy
from um_sorok_organism import expectation_afterlife as ea
from um_sorok_organism.types import digest


def scenario(second='c', tags=None):
    a={'id':'a','evidence_paths':[],'participation_history':[]}
    opts=[]
    for i,other,site,kind in ((1,'b','home','performed_speak'),(2,second,'workshop','performed_speak')):
        ev=f'e{i}';ex=f'x{i}';ref=f's{i}'
        words=['speech','consideration','patience',other] if tags is None else tags[i-1]
        sign={'ref':ref,'kind':kind,'source_actor':other,'tags':words}
        r={'actor':'a','event_ref':ev,'experience_ref':ex,'clock':i,'location':site,'signs':[sign],
           'no_own_attempt_or_other_mind_inferred':True}
        p={'event':ev,'experience_ref':ex,'own_action':None,'received_cue_refs':[ref],
           'received_event_source_analytic_only':r,'lived_affect_signs_analytic_only':[deepcopy(sign)]}
        a['evidence_paths'].append(p)
        w={'actor':'a','event_ref':ev,'experience_ref':ex,'clock':i,'location':site,
           'source_actor':other,'sign_kind':kind,'sign_ref':ref,'memory_ref':f'm{i}',
           'path_digest':digest(p),'received_source_digest':digest(r)}
        opts.append({'as_of_clock':4,'memory_event_ref':ev,'memory_experience_ref':ex,
                     'memory_ref':w['memory_ref'],'historical_received_cue_refs':[ref],'received_event_memory':w})
    e={'actor':'a','event_ref':'private','experience_ref':'xp','clock':5,'location':'park','actor_felt_attempt':'WAIT'}
    a['evidence_paths'].append({'event':'private','experience_ref':'xp','own_action':'WAIT'})
    a['participation_history'].append({'actor':'a','event_ref':'private','experience_ref':'xp','own_attempted_operation':'WAIT','own_status':'PERFORMED'})
    r={'actor':'a','realization_mode':'ACTOR_LIMITED_SELF_LANGUAGE','comparison_sources':[{'option':q} for q in opts]}
    return a,e,r,opts


def read(a,e,r,opts):return ea._particular_received_comparison_basis(a,e,r,opts,{'source_kind':'PRIVATE_COMPARISON'})


def sign(other='d',tags=('consideration','patience'),kind='performed_speak'):
    return {'source_actor':other,'kind':kind,'tags':list(tags)}


class PortableSignificance(unittest.TestCase):
    def test_actual_shared_features_not_names_or_generic_sign(self):
        a,e,r,opts=scenario();before=deepcopy((a,e,r,opts));b=read(a,e,r,opts)
        s=b['particular_received_comparison_scope']
        self.assertEqual(s['shared_received_features'],['consideration','patience'])
        self.assertEqual(s['source_other_refs'],['b','c']);self.assertEqual(s['origin_event_refs'],['e1','e2'])
        self.assertEqual(b['comparison_digest'],digest(r));self.assertEqual((a,e,r,opts),before)
        for tags in ((['speech','b'],['speech','b']),(['speech','consideration'],['speech','humor'])):
            self.assertIsNone(read(*scenario(tags=tags)))

    def test_historical_sources_and_actual_private_performance_required(self):
        for cut in ('path','receipt','source','actor','clock','sign','memory','comparison_mode','performance','duplicate_path'):
            a,e,r,opts=scenario()
            if cut=='path':a['evidence_paths'].pop(0)
            if cut=='receipt':a['evidence_paths'][0]['received_cue_refs']=[]
            if cut=='source':a['evidence_paths'][0]['received_event_source_analytic_only']['signs'][0]['tags']=['humor']
            if cut=='actor':opts[1]['received_event_memory']['actor']='z'
            if cut=='clock':opts[1]['received_event_memory']['clock']=5
            if cut=='sign':opts[1]['historical_received_cue_refs']=['wrong']
            if cut=='memory':opts[1]['memory_ref']='wrong'
            if cut=='comparison_mode':r.pop('realization_mode')
            if cut=='performance':a['participation_history'][0]['own_status']='BLOCKED'
            if cut=='duplicate_path':a['evidence_paths'].append(deepcopy(a['evidence_paths'][0]))
            self.assertIsNone(read(a,e,r,opts),cut)

    def test_actual_new_sign_not_current_presence_or_association_alone(self):
        s=read(*scenario())['particular_received_comparison_scope']
        self.assertTrue(ea.particular_received_affect_solicited(s,'home',[sign()]))
        self.assertTrue(ea.particular_received_affect_solicited(s,'workshop',[sign('c')]))
        for loc,received in [('park',sign()),('home',sign('a')),('home',sign(None)),('home',sign('')),
                             ('home',sign(tags=['speech'])),('home',sign(tags=['consideration'])),
                             ('home',sign(kind='coactor_present')),('home',sign(kind='performed_work'))]:
            self.assertFalse(ea.particular_received_affect_solicited(s,loc,[received]),(loc,received))
        self.assertFalse(ea.particular_received_affect_solicited(s,'home',[sign('d',['consideration']),sign('e',['patience'])]))

    def test_new_particular_valuation_conserves_parent_and_stops_substitution(self):
        s=read(*scenario())['particular_received_comparison_scope'];before=deepcopy(s)
        child=ea._received_comparison_descendant_scope(s,'home',sign(),'later')
        self.assertEqual(child,{'other_ref':'d','contexts':[{'location':'home','sign_kind':'performed_speak'}],'origin_event_refs':['later']})
        self.assertTrue(ea.particular_received_affect_solicited(child,'home',[sign('d')]))
        self.assertFalse(ea.particular_received_affect_solicited(child,'home',[sign('e')]))
        self.assertIsNone(ea._received_comparison_descendant_scope(child,'home',sign('e'),'newer'))
        self.assertEqual(ea._received_comparison_descendant_scope(s,'home',sign('b'),'later'),s)
        self.assertIsNone(ea._received_comparison_descendant_scope(s,'park',sign(),'later'));self.assertEqual(s,before)

    def test_legacy_particular_comparison_keeps_exact_shape(self):
        b=read(*scenario(second='b'));s=b['particular_received_comparison_scope']
        self.assertEqual(s,{'other_ref':'b','contexts':[{'location':'home','sign_kind':'performed_speak'},
            {'location':'workshop','sign_kind':'performed_speak'}],'origin_event_refs':['e1','e2']})
        self.assertEqual(b['cue_terms'],['performed_speak']);self.assertTrue(ea.particular_received_affect_solicited(s,'home',[sign('b',[])]))
        self.assertFalse(ea.particular_received_affect_solicited(s,'home',[sign('c')]))


if __name__=='__main__':unittest.main()
