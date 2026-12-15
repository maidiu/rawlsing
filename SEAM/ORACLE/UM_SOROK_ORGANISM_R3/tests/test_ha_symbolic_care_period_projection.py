"""Controlled projection ports. Native period consumer execution is separate."""
import unittest
from copy import deepcopy
from types import SimpleNamespace
from um_sorok_organism.prospective_course_selection import particular_symbolic_care_currents as read

class SymbolicCarePeriod(unittest.TestCase):
    def fixture(self):
        a={'id':'mother'}
        w={'clock':12,'routine_source_registry':{'r':{'actor':'mother','location':'home','operation':'CARE',
           'process':{'kind':'QUALIFIED_REPRODUCTIVE_CARE','recipient':'nadia','routine_project_ref':'p'}}}}
        q={'actor':'mother','start_clock':12,'operation':'CARE','kind':'QUALIFIED_REPRODUCTIVE_CARE',
           'location':'home','source_ref':'r','project_ref':'p'}
        alt={'actor':'mother','as_of_clock':12,'operation':'CARE','project_id':'p','option_id':'o',
           'grounds_status':'AVAILABLE_SINGLE_PROJECT_COURSE','binding_status':'QUALIFIED_AS_PRESENT',
           'world_request':{'addressed_party_ref':'nadia'}}
        fs=[];cs=[]
        for ref,pol in [('a','APPROACH'),('b','WITHHOLD')]:
            fs.append({'id':ref,'actor':'mother','kind':'TENSION','scope':{'locations':['home'],'counterpart':'nadia'},
              'content':ref,'tendencies':[{'action':'CARE','polarity':pol}],
              'historical_formation':{'symbolic_participation_basis':{'id':'basis_'+ref,'clock':10,
                 'event_ref':'origin_'+ref,'receiving_operation':'CARE','location':'home',
                 'receiving_care':{'target':'nadia','project_ref':'p'}}}})
            cs.append({'kind':'ACQUIRED_ACTION_CURRENT','action':'CARE','polarity':pol,'form_ref':ref})
        return w,a,SimpleNamespace(actor='mother',clock=12,recruited=fs,currents=cs),q,{'practical_alternatives':[alt]}
    def test_exact_opposed_currents_do_not_elect(self):
        args=self.fixture();before=deepcopy(args);rows=read(*args)
        self.assertEqual([r['polarity'] for r in rows],['APPROACH','WITHHOLD'])
        self.assertEqual([r['source_practical_option_ref'] for r in rows],['o','o'])
        self.assertEqual(args,before)
        args[2].currents.append(deepcopy(args[2].currents[0]))
        self.assertEqual(read(*args),rows)
    def test_unavailable_foreign_and_mismatched_courses(self):
        for mutation in ('absent','recipient','project','source_actor','clock','operation','ambiguous','site','dormant','inhibited'):
            w,a,s,q,o=self.fixture()
            if mutation=='absent':o['practical_alternatives'].clear()
            elif mutation=='recipient':w['routine_source_registry']['r']['process']['recipient']='other'
            elif mutation=='project':q['project_ref']='other'
            elif mutation=='source_actor':w['routine_source_registry']['r']['actor']='other'
            elif mutation=='clock':q['start_clock']=11
            elif mutation=='operation':q['operation']='FEED'
            elif mutation=='ambiguous':o['practical_alternatives']*=2
            elif mutation=='site':q['location']='elsewhere'
            elif mutation=='dormant':s.recruited.clear()
            elif mutation=='inhibited':s.currents.clear()
            with self.subTest(mutation=mutation):self.assertEqual(read(w,a,s,q,o),[])
    def test_particular_source_scope_and_current_each_required(self):
        for mutation in ('target','project','scope','polarity','future','foreign_form'):
            w,a,s,q,o=self.fixture();f=s.recruited[0];b=f['historical_formation']['symbolic_participation_basis']
            if mutation=='target':b['receiving_care']['target']='other'
            elif mutation=='project':b['receiving_care']['project_ref']='other'
            elif mutation=='scope':f['scope']['counterpart']='other'
            elif mutation=='polarity':f['tendencies'][0]['polarity']='WITHHOLD'
            elif mutation=='future':b['clock']=13
            elif mutation=='foreign_form':f['actor']='other'
            with self.subTest(mutation=mutation):
                self.assertEqual([r['form_ref'] for r in read(w,a,s,q,o)],['b'])
