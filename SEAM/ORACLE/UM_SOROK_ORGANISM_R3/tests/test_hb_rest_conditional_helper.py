import unittest
from copy import deepcopy
from um_sorok_organism.private_activity_carrier import conditional_rest_choice, rest_carrier_available, attach_rest_options, rest_nomination, rest_packet, rest_marker, rest_path, carrier_for_rows
from um_sorok_organism.types import canonical


def fixture():
    row={'actor':'a','as_of_clock':10,'location':'home','rehearsal_id':'r',
         'carrier_operation':'REST','not_current_perception_or_inner_speech':True,
         'source':{'actor':'a','trace_ref':'t','form_ref':'f','event_ref':'old','clock':1}}
    packet={'actor':{'id':'a'},'accessible':{'actor':'a','world_clock':10,'location':'home'},
            'situated':{'actor':'a','clock':10},'requesting_actor':None,'options':[{'action':'REST'},{'action':'WAIT'}],
            'nondeclarative_rest_options':[row]}
    rule={'carrier_operation':'REST','primary':{'trace_ref':'t'}}
    return row,packet,rule


class RestConditionalHelper(unittest.TestCase):
    def test_exact_choice_and_refusals(self):
        row,p,r=fixture();before=deepcopy(p)
        expected={'task':'actor_attempt','action':'REST','nondeclarative_rehearsal_id':'r'}
        self.assertEqual(conditional_rest_choice(r,p),expected)
        self.assertEqual(p,before)
        self.assertTrue(rest_nomination(expected))
        for key,value in [('requesting_actor','b'),('options',[{'action':'WAIT'}]),('nondeclarative_rest_options',[]),('nondeclarative_rest_options',[row,row])]:
            self.assertIsNone(conditional_rest_choice(r,{**p,key:value}))
        for key,value in [('actor','b'),('as_of_clock',9),('location','work'),('carrier_operation','WAIT'),('not_current_perception_or_inner_speech',False)]:
            self.assertIsNone(conditional_rest_choice(r,{**p,'nondeclarative_rest_options':[{**row,key:value}]}))
        for key,value in [('actor','b'),('clock',10),('trace_ref','unmatched')]:
            self.assertIsNone(conditional_rest_choice(r,{**p,'nondeclarative_rest_options':[{**row,'source':{**row['source'],key:value}}]}))
        for rr in ({**r,'companion':{'form_ref':'f'}},{**r,'carrier_operation':'WAIT'},{**r,'primary':{'source_kind':'TYPED_AFFECT'}}):
            self.assertIsNone(conditional_rest_choice(rr,p))
        for key,val in [('project_id','p'),('private_rehearsal_content','words'),('nondeclarative_companion_id','other')]:
            self.assertFalse(rest_nomination({**expected,key:val}))

    def test_default_target_and_budget(self):
        row,p,r=fixture();base={k:v for k,v in p.items() if k!='nondeclarative_rest_options'}
        exact=len(canonical(p).encode('utf-8'))
        self.assertEqual(attach_rest_options(base,[row],raw_cap=exact),p)
        self.assertIs(attach_rest_options(base,[row],raw_cap=exact-1),base)
        for target,obj in [('b',None),(None,'chair')]:
            alt={'project_id':None,'world_request':{'operation':'REST','addressed_party_ref':target,'material_object_ref':obj}}
            opts=[{'action':'REST','practical_alternatives':[alt]}]
            self.assertFalse(rest_carrier_available(opts))
            self.assertIsNone(conditional_rest_choice(r,{**p,'options':opts}))
        self.assertTrue(rest_carrier_available([{'action':'REST'}]))
        self.assertFalse(rest_carrier_available([{'action':'REST'},{'action':'REST'}]))

    def test_packet_and_retained_path(self):
        row,_,_=fixture();sel={'actor':'a','as_of_clock':10,'option_id':'o','status':'ACTOR_POLICY_PRACTICAL_ATTEMPT','selected_project_refs':[],
                'world_request':{'operation':'REST','addressed_party_ref':None,'material_object_ref':None},'private_rehearsal':{'nondeclarative_options':[row]}}
        path={'own_action':'REST','purpose_status':'ACTOR_POLICY_NO_ATTESTED_PROJECT_PURPOSE','selected_project_refs':[],
              'practical_option_ref':'o','concurrent_nondeclarative_carrier_analytic_only':rest_marker(sel),
              'nondeclarative_representation_analytic_only':['r']}
        ep={'selected_practical_option_ref':'o','actor_felt_attempt':'REST','selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE','selected_project_refs':[]}
        packet={'experience':{'actor':'a','clock':11,'own_action':'REST','status':'PERFORMED','participated':True,'own_practical_selection':sel},'evidence_path':path}
        rec={'concurrent_carrier_operation':'REST','representation_sources':[row]}
        self.assertTrue(rest_packet(packet,rec));self.assertTrue(rest_path(path,ep))
        self.assertEqual(carrier_for_rows([row]),'REST');self.assertIsNone(carrier_for_rows([row,row]))
        for key,value in [('status','BLOCKED'),('participated',False),('clock',12),('actor','b')]:
            self.assertFalse(rest_packet({**packet,'experience':{**packet['experience'],key:value}},rec))
        for key,value in [('selected_project_refs',['p']),('practical_option_ref','wrong'),('concurrent_nondeclarative_carrier_analytic_only','REST')]:
            self.assertFalse(rest_packet({**packet,'evidence_path':{**path,key:value}},rec))
        self.assertFalse(rest_path(path,{**ep,'selection_source':'INJECTED'}))


if __name__=='__main__':unittest.main()
