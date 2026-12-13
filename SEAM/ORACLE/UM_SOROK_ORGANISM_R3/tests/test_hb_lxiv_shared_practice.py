"""Common HA/HB scope and receipt component court; controlled native receipt ports."""
import unittest
from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import patch
from um_sorok_organism import expectation_afterlife as ea, relational_metabolism as rm, historical_symbolic_means as hm
from um_sorok_organism.constitution import _joint_qualified_recruitment as join
from um_sorok_organism.types import stable_id


def scope(target='practice',project='song',op='SING',site='home',hb=False):
    return {('particular_practice_scope' if hb else 'mediated_practice_scope'):{
        ('practice_form_ref' if hb else 'target_form_ref'):target,'project_ref':project,'operation':op,'location':site}}


def forms():
    return {'cue':{},'practice':{'enables':['SING']},
            'ha':{'lived_affect':{'basis':scope(),'course_orientation':'APPROACH','personal_sense':'playfulness','depth':2}},
            'hb':{'lived_affect':{'basis':scope(hb=True),'course_orientation':'WITHHOLD','personal_sense':'apprehension','depth':1}}}


def option(project='song',op='SING'):
    return {'actor':'a','as_of_clock':10,'project_id':project,'operation':op,'score':.4,
            'binding_status':'NO_ADDRESSED_PARTY','grounds_status':'AVAILABLE_SINGLE_PROJECT_COURSE',
            'world_request':{'operation':op,'addressed_party_ref':None,'material_object_ref':None}}


def history(op='SING'):
    owner={'id':'a','forms':{'practice':{'origin':['formation'],'enables':[op]},'source':{'lived_affect':{'basis':{}}}},
           'projects':[{'id':'song','operational_history':[]}],'lived_genesis_episodes':[],'evidence_paths':[]}
    for ev,clock in [('old',2),('current',9)]:
        ex='ex-'+ev;sign='sign-'+ev
        oid=stable_id('practical_option',{'actor':'a','clock':clock-1,'action':op,'project_ref':'song','expected_difference':None,'addressed_party_ref':None})
        owner['lived_genesis_episodes'].append({'id':'ep-'+ev,'actor':'a','event_ref':ev,'experience_ref':ex,'clock':clock,'location':'home',
            'actor_felt_attempt':op,'selected_project_refs':['song'],'selected_practical_option_ref':oid,
            'selection_source':'ACTOR_SITUATED_CANDIDATE_SELECTED_SOURCEFREE','received_sign_refs':[sign],
            'personally_perceived_sign_sources':[{'source_actor':'a','kind':'performed_'+op.lower(),'cue_ref':sign}]})
        owner['evidence_paths'].append({'event':ev,'experience_ref':ex,'purpose_status':'ACTOR_POLICY_SELECTED_PROJECT_COURSE',
            'selected_project_refs':['song'],'own_action':op,'practical_option_ref':oid,
            'pre_event_affective_recruitment_analytic_only':['practice'],'received_cue_refs':[sign]})
        owner['projects'][0]['operational_history'].append({'event':ev,'project':'song','operation':op,'performed_status':'PERFORMED',
            'selected_at_actor_attempt':True,'intent_attribution':'ACTOR_POLICY_SELECTED_PROJECT_COURSE'})
    return owner,{'affective_motif_origin':{'basis':{'clock':5}}},{'source':'source','target':'practice','mediated_action':op}


class SharedPractice(unittest.TestCase):
    def test_distinct_ancestry_common_scope(self):
        f=forms();before=deepcopy(f)
        a=f['ha']['lived_affect']['basis'];b=f['hb']['lived_affect']['basis']
        self.assertNotEqual(a,b);self.assertEqual(ea.practice_affect_scope(a),ea.practice_affect_scope(b))
        self.assertIsNone(ea.practice_affect_scope({**a,**b}))
        self.assertTrue(ea.has_practice_affect_scope({'mediated_practice_scope':None}))
        self.assertIsNone(ea.practice_affect_scope({'mediated_practice_scope':None}));self.assertEqual(f,before)

    def test_shared_closure_independent_world_and_history(self):
        f=forms();deps={'ha','hb'};projects=[{'id':'song','means':['SING']}]
        def run(world,links,negative):
            return join({'cue'},set(f),links,negative,lambda a,b:{'recruitment_candidates':[]},deps,
                        lambda s:ea.available_practice_affects(f,deps,s,projects if world else [],'home'))
        edge={'source':'cue','target':'practice'}
        self.assertEqual(run(True,[edge],[])[0],set(f))
        self.assertEqual(run(False,[edge],[])[0],{'cue','practice'})
        self.assertEqual(run(True,[],[])[0],{'cue'})
        self.assertEqual(run(True,[edge],[edge])[0],{'cue'})
        self.assertEqual(run(True,[edge],[edge])[5],deps)
        f['practice']['enables']=[];self.assertEqual(run(True,[edge],[])[0],{'cue','practice'})

    def test_exact_course_opposed_and_stale(self):
        f=forms();c=SimpleNamespace(actor='a',clock=10);x=SimpleNamespace(location='home')
        qs=[option(),option('other'),option(op='REST'),option(),option(),option()]
        qs[3]['actor']='b';qs[4]['as_of_clock']=9;qs[5]['world_request']['material_object_ref']='obj'
        rows=[{'practical_alternatives':qs}];before=deepcopy(f)
        ea.annotate_mediated_practice_affects(c,x,rows,f)
        key='mediated_practice_affective_organizations'
        self.assertEqual([z['orientation'] for z in qs[0][key]],['APPROACH','WITHHOLD'])
        self.assertTrue(all(key not in q for q in qs[1:]));self.assertEqual(f,before)
        self.assertEqual([q['score'] for q in qs],[.4]*6)
        ea.annotate_mediated_practice_affects(c,x,rows,{k:v for k,v in f.items() if k!='practice'})
        self.assertTrue(all(key not in q for q in qs));self.assertEqual(len(qs),6)

    def test_exact_receiving_course_and_source_scope(self):
        for op in ('SING','REST','WORK','PLAY','PRACTICE'):
            a,m,ef=history(op)
            def received(owner,ev,ex):
                q=[(p,e) for p,e in zip(owner['evidence_paths'],owner['lived_genesis_episodes']) if e['event_ref']==ev and e['experience_ref']==ex]
                return q[0] if len(q)==1 else None
            with patch.object(hm,'performed_episode',return_value=True),patch.object(ea,'_lived_receipt',side_effect=received):
                def read():return rm._mediated_practice_course(a,a['evidence_paths'][-1],a['lived_genesis_episodes'][-1],m,ef)
                before=deepcopy(a);s=read();self.assertEqual(s['independent_earlier_practice']['event_ref'],'old')
                self.assertEqual(s['current_mediated_practice']['event_ref'],'current');self.assertEqual(a,before)
                for hb in (False,True):
                    a['forms']['source']['lived_affect']['basis']=scope(project='song',op=op,hb=hb)
                    self.assertIsNone(read())
                    a['forms']['source']['lived_affect']['basis']=scope(project='different',op=op,hb=hb)
                    self.assertEqual(read(),s)
                a['forms']['source']['lived_affect']['basis']={**scope(),**scope(hb=True)};self.assertIsNone(read())
                a['forms']['source']['lived_affect']['basis']={}
                a['evidence_paths'][0]['received_cue_refs']=[];self.assertIsNone(read())
                a['evidence_paths'][0]['received_cue_refs']=['sign-old'];self.assertEqual(read(),s)
                a['projects'][0]['operational_history'][-1]['performed_status']='BLOCKED';self.assertIsNone(read())

    def test_bound_or_unperformed_receipt_refused(self):
        a,m,ef=history();p=a['evidence_paths'][-1];e=a['lived_genesis_episodes'][-1];project=a['projects'][0]
        def read():return rm._own_project_practice_receipt(a,p,e,project,'SING','practice')
        with patch.object(hm,'performed_episode',return_value=False):self.assertIsNone(read())
        with patch.object(hm,'performed_episode',return_value=True):
            self.assertIsNotNone(read())
            e['selected_addressed_party_ref']='b';self.assertIsNone(read());e.pop('selected_addressed_party_ref')
            e['selected_practical_option_ref']='forged';self.assertIsNone(read());e['selected_practical_option_ref']=p['practical_option_ref']
            p['pre_event_affective_recruitment_analytic_only']=[];self.assertIsNone(read())


if __name__=='__main__':unittest.main()
