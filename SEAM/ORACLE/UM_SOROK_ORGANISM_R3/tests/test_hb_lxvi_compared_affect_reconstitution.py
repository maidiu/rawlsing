"""Extracted formation standing and existing composition; controlled comparison port.
No full native admission, actual person history or autonomous action claimed.
"""
import unittest
from copy import deepcopy
from unittest.mock import patch
from um_sorok_organism import historical_formation as hf, expectation_afterlife as ea
from um_sorok_organism.constitution import _joint_qualified_recruitment as join
from um_sorok_organism.types import digest


def affect(fid,person,event,clock):
    return {'id':fid,'actor':'a','origin':[event],'enables':[],
            'lived_affect':{'id':fid,'depth':1,'personal_sense':'valued '+person,
                'course_orientation':'APPROACH','basis':{'clock':clock,
                    'particular_received_comparison_scope':{'other_ref':person,
                        'contexts':[{'location':'home','sign_kind':'performed_speak'}],
                        'origin_event_refs':['sign-'+event]}}}}


def sign(other,kind='performed_speak'):
    return {'source_actor':other,'kind':kind,'tags':['speech']}


def edge(target,relation):
    return {'source_form_ref':target,'relation':relation,'direction':'FROM_NEW_FORM','contexts':['home']}


class ComparedAffectReconstitution(unittest.TestCase):
    def setUp(self):
        def record(a,ref):
            return a['rec'] if ref=='compare' and a.get('comparison_stands',True) else None
        def current(a,f):
            return a['private'] if f.get('private_comparison_ref')=='compare' and a.get('interval_stands',True) else None
        for mod,key,fn in ((ea,'_comparison_record',record),(hf,'_reconstitutive_current_witness',current)):
            p=patch.object(mod,key,side_effect=fn);p.start();self.addCleanup(p.stop)

    def scenario(self):
        a={'id':'a','forms':{'attachment':affect('attachment','b','earlier',2),
                          'attraction':affect('attraction','c','later',4)}}
        a['forms']['sibling']=affect('sibling','c','later',4)
        a['rec']={'id':'compare','actor':'a','clock':9,'realization_mode':'ACTOR_LIMITED_SELF_LANGUAGE',
                  'comparison_sources':[{'option':{'memory_event_ref':f['origin'][0],
                      'lived_affect_object':ea._lived_affect_object(a,f)}} for f in list(a['forms'].values())[:2]]}
        a['private']={'kind':'PRIVATE_COMPARISON','comparison_ref':'compare','comparison_digest':digest(a['rec']),
                     'source_events':['earlier','later'],'location':'home'}
        pair=hf._compared_affect_reconstitution_sources(a,a['private'])
        self.assertEqual([q['form_ref'] for q in pair],['attachment','attraction'])
        formation={'actor':'a','event':'comparison-event','experience_ref':'comparison-ex','private_comparison_ref':'compare',
                   'source_form_refs':['attachment','attraction'],'compared_affect_object_refs':['attachment','attraction'],
                   'compared_affect_source_witnesses':pair,'prior_episodes':[],'qualified_operations':[],'activity_refs':[],
                   'reconstitutive_current_witness':deepcopy(a['private']),
                   'reconstitutive_source_links':[edge('attraction','INHIBITS')]}
        formation['reconstitutive_target_witnesses']=hf._reconstitutive_target_witnesses(a,formation)
        form={'id':'new','actor':'a','origin':['comparison-event'],'kind':'MEDIATOR','enables':[],
              'scope':{'locations':['home']},'historical_formation':formation}
        return a,form

    def test_exact_objects_and_distinct_optional_target(self):
        a,f=self.scenario();before=deepcopy((a,f));self.assertTrue(hf.reconstitutive_formation_standing(a,f))
        b=f['historical_formation'];self.assertEqual([q['form_ref'] for q in b['reconstitutive_target_witnesses']],['attraction'])
        self.assertEqual((a,f),before)
        b['reconstitutive_source_links']=[edge('attachment','SUPPORTS'),edge('attraction','INHIBITS')]
        b['reconstitutive_target_witnesses']=hf._reconstitutive_target_witnesses(a,b)
        self.assertTrue(hf.reconstitutive_formation_standing(a,f));self.assertEqual(a,before[0])
        self.assertEqual([q['form_ref'] for q in b['reconstitutive_target_witnesses']],['attachment','attraction'])

    def test_cold_source_cuts_and_restoration(self):
        for cut in ('comparison','interval','digest','affect','origin','actor','future','sibling','missing_scope','same_origin','object','shape'):
            a,f=self.scenario();original=deepcopy((a,f))
            if cut=='comparison':a['comparison_stands']=False
            if cut=='interval':a['interval_stands']=False
            if cut=='digest':a['rec']['clock']=10
            if cut=='affect':a['forms']['attachment']['lived_affect']['personal_sense']='replacement'
            if cut=='origin':a['forms']['attachment']['origin']=['unrelated']
            if cut=='actor':a['forms']['attachment']['actor']='z'
            if cut=='future':a['forms']['attachment']['lived_affect']['basis']['clock']=9
            if cut=='sibling':a['forms'].pop('attraction')
            if cut=='missing_scope':a['forms']['attachment']['lived_affect']['basis'].pop('particular_received_comparison_scope')
            if cut=='same_origin':a['forms']['attachment']['origin']=['later']
            if cut=='object':a['rec']['comparison_sources'][0]['option']['relation_object']={}
            if cut=='shape':a['rec']['comparison_sources'].pop()
            self.assertFalse(hf.reconstitutive_formation_standing(a,f),cut)
            self.assertTrue(hf.reconstitutive_formation_standing(*original),cut)

    def test_no_sibling_same_origin_or_new_means_or_scope_transfer(self):
        for cut in ('sibling','pair_order','witness','extra_source','duplicate_target','site','scope','means','operation','project','direction','missing_marker'):
            a,f=self.scenario();b=f['historical_formation']
            if cut=='sibling':b['reconstitutive_source_links']=[edge('sibling','INHIBITS')]
            if cut=='pair_order':b['compared_affect_object_refs'].reverse()
            if cut=='witness':b['compared_affect_source_witnesses'][0]['received_scope']['other_ref']='z'
            if cut=='extra_source':b['source_form_refs'].append('sibling')
            if cut=='duplicate_target':b['reconstitutive_source_links'].append(edge('attraction','SUPPORTS'))
            if cut=='site':b['reconstitutive_source_links'][0]['contexts']=['park']
            if cut=='scope':f['scope']={'locations':['home','park']}
            if cut=='means':f['enables']=['SPEAK']
            if cut=='operation':b['qualified_operations']=['SPEAK']
            if cut=='project':b['activity_refs']=['talk']
            if cut=='direction':b['reconstitutive_source_links'][0]['direction']='TO_NEW_FORM'
            if cut=='missing_marker':b.pop('compared_affect_object_refs')
            self.assertFalse(hf.reconstitutive_formation_standing(a,f),cut)

    def test_current_field_not_both_others_required_or_generic_presence(self):
        a,f=self.scenario();b=f['historical_formation'];before=deepcopy((a,f))
        for who in ('b','c'):self.assertTrue(hf.compared_affect_reconstitution_available(b,'home',[sign(who)]))
        for location,cues in [('home',[]),('home',[sign('z')]),('park',[sign('b')]),('home',[sign('c','coactor_present')])]:
            self.assertFalse(hf.compared_affect_reconstitution_available(b,location,cues))
        self.assertTrue(hf.compared_affect_reconstitution_available({},'park',[]));self.assertEqual((a,f),before)

    def test_existing_graph_uses_new_relation_not_attachment_penalty(self):
        a,f=self.scenario();b=f['historical_formation'];before=deepcopy((a,f))
        def compose(cues,relation=None,formed=True):
            active={fid for fid in ('attachment','attraction') if ea.particular_received_affect_solicited(
                a['forms'][fid]['lived_affect']['basis']['particular_received_comparison_scope'],'home',cues)}
            if formed and hf.compared_affect_reconstitution_available(b,'home',cues):active.add('new')
            qualified=set(active)
            pos=[{'source':'new','target':'attraction'}] if relation=='SUPPORTS' else []
            neg=[{'source':'new','target':'attraction'}] if relation=='INHIBITS' else []
            return join(active,qualified,pos,neg,lambda a,b:{'recruitment_candidates':[]})[0]
        self.assertEqual(compose([sign('c')],'INHIBITS'),{'new'})
        self.assertEqual(compose([sign('c')],'SUPPORTS'),{'new','attraction'})
        self.assertEqual(compose([sign('c')],formed=False),{'attraction'})
        self.assertEqual(compose([sign('b')],'SUPPORTS'),{'new','attachment'})
        self.assertEqual(compose([sign('b'),sign('c')],'INHIBITS'),{'attachment','new'})
        self.assertEqual(compose([sign('z')],'SUPPORTS'),set());self.assertEqual((a,f),before)


if __name__=='__main__':unittest.main()
