"""Source/consumer discriminators independent of provider transport."""
import unittest
from copy import deepcopy
from types import SimpleNamespace
from um_sorok_organism.types import stable_id
from um_sorok_organism.historical_cross_setting import (
    possible_cross_setting_concerns,qualify_cross_setting_concern,
    cross_setting_basis_standing,cross_setting_basis_available,cross_setting_link_available)


def fixture():
    owner={'id':'child','forms':{},'projects':[],'evidence_paths':[],
           'participation_history':[],'lived_genesis_episodes':[]}
    for i,site,members in ((1,'home',['a','b','child']),(2,'workshop',['c','child','d'])):
        ev='e'+str(i);ex='x'+str(i);pid='p'+str(i);option='o'+str(i)
        signs=[{'cue_ref':kind+member,'kind':kind,'source_actor':member} for member in members if member!='child'
               for kind in ('performed_ensemble_sing','coactor_present')]
        refs=[x['cue_ref'] for x in signs]
        row={'actor':'child','project_ref':pid,'operation':'SING','location':site,'recipient':None,
             'food_origin':None,'coactivity_group':members,'ensemble_occurrence_ref':'g'+str(i),
             'event_ref':ev,'experience_ref':ex,'clock':i,'not_future_undertaking_or_observed_daily_history':True}
        owner['evidence_paths'].append({'event':ev,'experience_ref':ex,'own_action':'SING','purpose_status':'ACTOR_POLICY_SELECTED_PROJECT_COURSE',
            'selected_project_refs':[pid],'practical_option_ref':option,'received_cue_refs':refs,'routine_exercise_analytic_only':row})
        owner['lived_genesis_episodes'].append({'id':stable_id('personally_lived_genesis_episode',{'actor':'child','event':ev,'experience':ex}),
            'actor':'child','clock':i,'location':site,'event_ref':ev,'experience_ref':ex,'actor_felt_attempt':'SING',
            'selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE','selected_project_refs':[pid],
            'selected_practical_option_ref':option,'received_sign_refs':refs,'personally_perceived_sign_sources':signs})
        owner['participation_history'].append({'actor':'child','event_ref':ev,'experience_ref':ex,
            'own_attempted_operation':'SING','own_status':'PERFORMED'})
        owner['projects'].append({'id':pid,'means':['SING'],'status':'active',
            'operational_history':[{'event':ev,'project':pid,'operation':'SING','performed_status':'PERFORMED','selected_at_actor_attempt':True,
                'intent_attribution':'ACTOR_POLICY_SELECTED_PROJECT_COURSE','objective_outcome':'PLURAL_VOCAL_ACTIVITY_PERFORMED'}],
            'lived_attempt_history':[{'event':ev,'project':pid,'attempted_operation':'SING','felt':'SOMATIC_ATTEMPT_ONLY','accessible_cue_refs':refs}]})
    exp={'actor':'child','ref':'x2','clock':2,'location':'workshop','own_ensemble_group_basis':{'members':['c','child','d'],'ensemble_occurrence_ref':'g2'}}
    return owner,exp


def encounter(site,members):
    return SimpleNamespace(location=site,cues=[{'kind':'coactor_present','source_actor':m} for m in members])


def admitted(owner,exp):
    b=possible_cross_setting_concerns(owner,exp,'e2')[0]
    assert 'ensemble_occurrence_ref' not in str(b) and 'food_origin' not in str(b)
    c={'cross_setting_concern_basis_ref':b['id']};f={'kind':'RELATIONAL_INVESTMENT','enables':['SING'],'cues':['coactor'],'scope':{'locations':['home','workshop']}}
    q={'activity_refs':['p1','p2'],'prior_episodes':[{'ref':b['courses'][0]['episode_ref']}],
        'received_signs':[{'ref':r} for r in b['courses'][1]['received_sign_refs']]}
    b=qualify_cross_setting_concern(owner,exp,'e2',c,f,q)
    owner['forms']['concern']={**f,'historical_formation':{'cross_setting_concern_basis':b}}
    return b,c,f,q

class CrossSettingSource(unittest.TestCase):
    def test_local_binding_and_standing(self):
        a,x=fixture();b,*_=admitted(a,x)
        self.assertTrue(cross_setting_basis_standing(a,b))
        self.assertEqual(possible_cross_setting_concerns(a,x,'e2'),[])
        for site,group,pid in [('home',['a','b'],'p1'),('workshop',['c','d'],'p2')]:
            access=encounter(site,group)
            self.assertTrue(cross_setting_basis_available(a,access,b))
            link={'source':'concern','target':pid,'contexts':[site],'origin':['e2'],'evidence':{'cross_setting_concern_basis':b}}
            self.assertTrue(cross_setting_link_available(a,access,link))
            for k,v in [('target','p2' if pid=='p1' else 'p1'),('contexts',[]),('origin',['e1']),('evidence',{})]:
                altered=deepcopy(link);altered[k]=v;self.assertFalse(cross_setting_link_available(a,access,altered))
            self.assertFalse(cross_setting_basis_available(a,encounter(site,group[:1]),b))
            self.assertFalse(cross_setting_basis_available(a,encounter(site,group+['visitor']),b))
        self.assertFalse(cross_setting_basis_available(a,encounter('third',['a','b']),b))
        # An ended local project is not restored; neither its historical
        # episode nor the other still available project is destroyed.
        a['projects'][0]['status']='ended'
        self.assertTrue(cross_setting_basis_standing(a,b))
        self.assertFalse(cross_setting_basis_available(a,encounter('home',['a','b']),b))
        self.assertTrue(cross_setting_basis_available(a,encounter('workshop',['c','d']),b))

    def test_exact_source_severance_and_duplicate(self):
        a,x=fixture();b,*_=admitted(a,x)
        for name in ('evidence_paths','participation_history','lived_genesis_episodes','projects'):
            for i in (0,1):
                for action in ('remove','duplicate'):
                    with self.subTest(name=name,i=i,action=action):
                        broken=deepcopy(a)
                        if action=='remove':broken[name].pop(i)
                        else:broken[name].append(deepcopy(broken[name][i]))
                        self.assertFalse(cross_setting_basis_standing(broken,b))
        altered=deepcopy(a);altered['lived_genesis_episodes'][0]['selection_source']='EXTERNAL_RESEARCH_OPERATION'
        self.assertFalse(cross_setting_basis_standing(altered,b))
        altered=deepcopy(a);altered['projects'][1]['operational_history'][0]['objective_outcome']='SOLO_VOCAL_ACTIVITY'
        self.assertFalse(cross_setting_basis_standing(altered,b))
        altered=deepcopy(a);altered['evidence_paths'][0]['received_cue_refs'].pop()
        self.assertFalse(cross_setting_basis_standing(altered,b))

    def test_invalid_scope_and_means_do_not_create_common_concern(self):
        a,x=fixture();b,c,f,q=admitted(a,x);a['forms'].clear()
        for target,key,val in [('c','cross_setting_concern_basis_ref','invented'),('c','new_undertaking',{}),
                              ('f','scope',{'locations':['home','third']}),('f','enables',['CARE']),
                              ('q','activity_refs',['p2']),('q','prior_episodes',[]),('q','received_signs',[])]:
            d,e,g=deepcopy((c,f,q));{'c':d,'f':e,'q':g}[target][key]=val
            with self.subTest(target=target,key=key),self.assertRaisesRegex(ValueError,'CROSS_SETTING_CONCERN_UNQUALIFIED'):
                qualify_cross_setting_concern(a,x,'e2',d,e,g)
        # Merely identical setting, identical roster, or no actual episode
        # is not the differentiated experience that this route qualifies.
        for field,val in [('location','workshop'),('coactivity_group',['c','child','d']),('project_ref','p2')]:
            broken=deepcopy(a);broken['evidence_paths'][0]['routine_exercise_analytic_only'][field]=val
            self.assertEqual(possible_cross_setting_concerns(broken,x,'e2'),[])
        self.assertEqual(possible_cross_setting_concerns(a,{**x,'own_ensemble_group_basis':None},'e2'),[])

if __name__=='__main__':unittest.main()
