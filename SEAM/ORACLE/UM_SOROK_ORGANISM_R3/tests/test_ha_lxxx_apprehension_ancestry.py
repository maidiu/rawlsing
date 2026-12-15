"""HA LXXX: bounded cultural ancestry within incumbent exercised-form offers.

Controlled projection records, not native admission or a claim that all
such records stand. The common historical standing reader precedes the
offer in production.
"""
from copy import deepcopy
import unittest
from um_sorok_organism import historical_formation as hf


def source(fid,kind='ACTUALLY_EXERCISED_CROSS_OBJECT_ATTENTION'):
    ref='culture-'+fid
    return {'id':fid,'historical_formation':{
        'exercised_cultural_inquiry_source_ref':ref,
        'exercised_cultural_inquiry_use':{'id':ref,'source_kind':kind,
           'episode_ref':'episode-'+fid,'reference_ref':'reference-'+fid,
           'speaker_ref':'b','object_ref':'new-'+fid,'location':'home',
           'earlier_object_ref':'old-'+fid,'earlier_received_description':'old description',
           'exercised_received_description':'new description'}}}


def derived(fid,parents,meaning=None):
    uses=[{'id':'use-'+fid+'-'+p,'source_form_ref':p,
        **({'semantic_substance_at_choice':{'content':meaning,'kind':'PRACTICE',
             'not_a_conscious_self_account':True}} if meaning is not None else {})} for p in parents]
    return {'id':fid,'historical_formation':{'source_form_refs':parents,
        'exercised_form_source_refs':parents,'exercised_formation_uses':uses}}


class ApprehensionAncestry(unittest.TestCase):
    def test_distinct_ancestry_and_as_of_mediation(self):
        a=source('a');b=source('b','DIRECT_ACQUIRED_REFERENCE_INQUIRY')
        d=derived('d',['a'],'earlier meaning');e=derived('e',['d','b'],'second meaning')
        owner={'forms':{q['id']:q for q in (a,b,d,e)}}
        before=deepcopy(owner)
        rows=hf._exercised_apprehension_ancestry_offer(owner,e)
        self.assertEqual([q['acquired_form_ref'] for q in rows['sources']],['b','a'])
        direct,old=rows['sources']
        self.assertNotIn('earlier_received_description',direct)
        self.assertEqual(old['earlier_received_description'],'old description')
        self.assertEqual(old['exercised_ancestry_depth'],2)
        self.assertEqual(old['mediating_exercise_ref'],'use-d-a')
        self.assertEqual(old['semantic_substance_at_mediation']['content'],'earlier meaning')
        self.assertFalse(rows['additional_ancestry_not_projected'])
        self.assertEqual(owner,before)
        # Current form prose cannot substitute for the historical mediation.
        a['content']='current different meaning'
        self.assertEqual(hf._exercised_apprehension_ancestry_offer(owner,e),rows)
        z=deepcopy(owner);z['forms']['d']['historical_formation']['exercised_form_source_refs']=[]
        self.assertEqual([q['acquired_form_ref'] for q in hf._exercised_apprehension_ancestry_offer(z,z['forms']['e'])['sources']],['b'])

    def test_legacy_and_no_merely_associated_source(self):
        a=source('a');d=derived('d',['a'])
        owner={'forms':{'a':a,'d':d}}
        r=hf._exercised_apprehension_ancestry_offer(owner,d)['sources'][0]
        self.assertEqual(r['semantic_substance_at_mediation_status'],'UNRECORDED_LEGACY_USE')
        self.assertNotIn('semantic_substance_at_mediation',r)
        d['historical_formation']['exercised_formation_uses']=[]
        self.assertIsNone(hf._exercised_apprehension_ancestry_offer(owner,d))
        self.assertIsNone(hf._exercised_apprehension_ancestry_offer(owner,{'id':'plain'}))

    def test_budget_excerpt_and_shared_source(self):
        fs={str(i):source(str(i)) for i in range(6)}
        root=derived('root',list(fs),'m'*600);fs['root']=root
        fs['0']['historical_formation']['exercised_cultural_inquiry_use']['exercised_received_description']='x'*600
        owner={'forms':fs};r=hf._exercised_apprehension_ancestry_offer(owner,root)
        self.assertEqual(len(r['sources']),4);self.assertTrue(r['additional_ancestry_not_projected'])
        self.assertEqual(len(r['sources'][0]['exercised_received_description']),512)
        self.assertTrue(r['sources'][0]['exercised_received_description_excerpt'])
        self.assertTrue(r['sources'][0]['mediation_content_excerpt'])
        x=derived('x',['0']);y=derived('y',['0']);z=derived('z',['x','y'])
        fs.update(x=x,y=y,z=z)
        shared=hf._exercised_apprehension_ancestry_offer(owner,z)
        self.assertEqual(len(shared['sources']),1)
        self.assertTrue(shared['alternate_exercised_routes_not_projected'])
        # A bounded traversal is not an assertion of absent acquisition.
        chain={str(i):derived(str(i),[str(i+1)]) for i in range(65)}
        chain['65']=source('65')
        limited=hf._exercised_apprehension_ancestry_offer({'forms':chain},chain['0'])
        self.assertEqual(limited['sources'],[])
        self.assertTrue(limited['additional_ancestry_not_projected'])

    def test_affect_projection_exact_meaning_and_mixed_budget(self):
        from um_sorok_organism.types import digest
        affect={'id':'affect','affect_name':'unease','personal_sense':'historical meaning','course_orientation':'WITHHOLD'}
        node=source('node');b=node['historical_formation']
        b.update(exercised_affect_source_ref='exercise',exercised_affect_use={'id':'exercise','affect_ref':'affect',
                 'affect_digest':digest(affect),'episode_ref':'old','location':'home','operation':'CARE'})
        fs={str(i):source(str(i)) for i in range(4)}
        root=derived('root',['node',*fs]);fs.update(node=node,root=root)
        owner={'forms':fs,'expectations':[{'affective_organizations':[affect]}]}
        rows=hf._exercised_apprehension_ancestry_offer(owner,root)
        self.assertEqual(len(rows['sources']),4);self.assertTrue(rows['additional_ancestry_not_projected'])
        actual=next(x for x in rows['sources'] if x['source_kind']=='EXERCISED_ACTIVITY_AFFECT')
        self.assertEqual(actual['constituted_affect']['personal_sense'],'historical meaning')
        affect['personal_sense']='later meaning'
        actual=next(x for x in hf._exercised_apprehension_ancestry_offer(owner,root)['sources'] if x['source_kind']=='EXERCISED_ACTIVITY_AFFECT')
        self.assertNotIn('constituted_affect',actual)
        self.assertEqual(actual['constituted_affect_status'],'EXACT_HISTORICAL_MEANING_NOT_PROJECTED')

    def test_existing_offer_includes_projection_without_new_identity(self):
        a=source('a');b=a['historical_formation'];owner={'forms':{'a':a}}
        u={'id':'actual-use','actor':'a','event_ref':'event','experience_ref':'exp',
           'episode_ref':'episode','episode_digest':'unmatched','received_sign_refs':['s'],
           'project_ref':None,'semantic_substance_at_choice':{'content':'as of use','kind':'PRACTICE','not_a_conscious_self_account':True}}
        before=deepcopy((owner,u))
        offer=hf._exercise_ingredient_offer(owner,a,u)
        self.assertEqual(offer['exercise_use_ref'],u['id'])
        self.assertEqual(offer['acquisition_apprehension_ancestry']['sources'][0]['cultural_exercise_ref'],b['exercised_cultural_inquiry_source_ref'])
        self.assertEqual(offer['semantic_substance_at_exercise']['content'],'as of use')
        self.assertEqual((owner,u),before)

    def test_optional_projection_cannot_displace_incumbent_packet(self):
        from um_sorok_organism.types import canonical
        a=source('a')
        u={'id':'use','actor':'a','event_ref':'e','experience_ref':'x','episode_ref':'e',
           'episode_digest':'none','received_sign_refs':['s'],'project_ref':None}
        row={'source_form_ref':'a','historical_ingredient':hf._exercise_ingredient_offer({'forms':{'a':a}},a,u)}
        key='historically_exercised_formation_sources'
        original=[row];base=hf.without_apprehension_projections(original)
        p={key:base,'historically_possible_recurrent_formations':[{'id':'incumbent'}]}
        before=deepcopy((p,original))
        self.assertEqual(hf.attach_apprehension_projections(p,original)[key],original)
        self.assertEqual((p,original),before)
        # Fill almost all spare capacity with legitimate incumbent content.
        p['padding']='z'*(128000-len(canonical({**p,'padding':''}).encode('utf-8'))-2)
        self.assertLessEqual(len(canonical(p).encode('utf-8')),128000)
        self.assertEqual(hf.attach_apprehension_projections(p,original),p)
        self.assertEqual(p['historically_possible_recurrent_formations'],[{'id':'incumbent'}])
        p2={key:[{'source_form_ref':'different'}]}
        self.assertEqual(hf.attach_apprehension_projections(p2,original),p2)

if __name__=='__main__':unittest.main()
