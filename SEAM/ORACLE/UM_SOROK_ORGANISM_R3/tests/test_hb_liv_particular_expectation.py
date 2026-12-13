"""HB LIV deterministic component court; constructed actor-local receipts.

These are not settled organism events or a calibrated account of a person.
"""
import unittest
from copy import deepcopy
from um_sorok_organism import particular_expectation as h
from um_sorok_organism.types import stable_id,digest


def selected(other='b',op='SPEAK',pid='talk',event='e0'):
    sel={'actor':'a','status':'ACTOR_POLICY_PRACTICAL_ATTEMPT','project_id':pid,
         'selected_project_refs':[pid],'option_id':'option-'+event,
         'anticipated_difference':{'feature':'ordinary company','sign_tags':['speech']},
         'world_request':{'operation':op,'addressed_party_ref':other,'material_object_ref':None}}
    e={'actor':'a','ref':'ex-'+event,'own_action':op,'status':'PERFORMED','participated':True,
       'own_practical_selection':deepcopy(sel),'perceived_cues':[]}
    return sel,e


def receipt(other='b',event='e1',words='Not today.',**changes):
    cue={'id':'sign-'+event,'source_actor':other,'kind':'performed_speak','tags':['speech'],
         'lexical_acquisition_route':'VOLUNTARILY_ADDRESSED_TO_SELF',
         'utterance_grade':'SOURCEFREE_REALIZED_LEXICAL_OCCURRENCE',
         'spoken_text':words,'utterance_text_hash':digest(words)}
    cue.update(changes)
    e={'actor':'a','ref':'ex-'+event,'perceived_cues':[cue]}
    p={'event':event,'experience_ref':e['ref'],'received_cue_refs':[cue['id']],
       'lived_affect_signs_analytic_only':[{'ref':cue['id'],'kind':cue['kind'],
                                      'source_actor':cue['source_actor'],'tags':cue['tags']}],
       h.SIGN_KEY:h.received_signs(e)}
    return e,p


def make_course(other='b',event='e0'):
    a={'id':'a','evidence_paths':[],'expectations':[]}
    sel,e=selected(other,event=event)
    ctx=h.selected_context(a,sel,e,event)
    exp={'id':stable_id('expectation',{'actor':'a','event':event,'option':sel['option_id']}),
         'actor':'a','project_id':sel['project_id'],'practical_option_id':sel['option_id'],
         'origin_event':event,'origin_experience_ref':e['ref'],
         'anticipated_difference':deepcopy(sel['anticipated_difference']),
         'state':'STILL_PENDING','appraisal_history':[],h.KEY:ctx}
    a['expectations'].append(exp)
    a['evidence_paths'].append({'event':event,'experience_ref':e['ref'],
         'own_action':'SPEAK','purpose_status':'ACTOR_POLICY_SELECTED_PROJECT_COURSE',
         'selected_project_refs':[sel['project_id']],'practical_option_ref':sel['option_id'],
         'anticipated_difference_analytic_only':deepcopy(sel['anticipated_difference']),h.PATH_KEY:deepcopy(ctx)})
    return a,exp


def appraise(a,exp,e,p,state='ACTOR_INTERPRETS_DISAPPOINTED'):
    a['evidence_paths'].append(p)
    sign=e['perceived_cues'][0]['id'];basis=h.current_basis(a,exp,e,p['event'],sign)
    if basis is None:return False
    exp['state']=state
    exp['appraisal_history'].append({'event':p['event'],'experience_ref':e['ref'],
        'perceived_cue_ref':sign,'actual_received_sign_refs':[sign],'appraisal':state,
        'particular_address_appraisal_basis':basis})
    return True


def option(other='b',op='SPEAK',pid='talk',status='EXACT_CURRENT_VOLUNTARY_SPEECH_ADDRESS'):
    return {'project_id':pid,'option_id':str((other,op,pid)),'score':.4,
            'world_request':{'operation':op,'addressed_party_ref':other,'material_object_ref':None},
            'binding_status':status}


class HBParticularExpectation(unittest.TestCase):
    def test_selected_context_exact_and_not_assent(self):
        a={'id':'a'};s,e=selected();c=h.selected_context(a,s,e,'e0')
        self.assertEqual(c['recipient_ref'],'b');self.assertTrue(c['not_assent_or_success'])
        self.assertEqual(h.selected_context(a,s,{**e,'status':'BLOCKED'},'e0'),c)
        for changed in ({**e,'actor':'b'},{**e,'participated':False},{**e,'own_action':'WAIT'},
                        {**e,'own_practical_selection':None},{**e,'status':'OBSERVED'}):
            self.assertIsNone(h.selected_context(a,s,changed,'e0'))
        for other in ('a',None,''):
            q,x=selected(other);self.assertIsNone(h.selected_context(a,q,x,'e0'))
        q,x=selected(op='CARE');self.assertIsNone(h.selected_context(a,q,x,'e0'))
        q=deepcopy(s);q['world_request']['addressed_party_ref']='c'
        self.assertIsNone(h.selected_context(a,q,e,'e0'))
        self.assertIsNone(h.selected_context(a,{**s,'possible_end_trial':{}},e,'e0'))

    def test_actual_direct_receipt_only(self):
        e,p=receipt();r=h.received_signs(e)
        self.assertEqual(len(r),1);self.assertEqual(r[0]['source_actor'],'b')
        self.assertEqual(r[0]['utterance_text_hash'],digest('Not today.'))
        self.assertNotIn('spoken_text',r[0])
        for change in ({'source_actor':None},{'source_actor':'a'},{'kind':'coactor_present'},
                       {'lexical_acquisition_route':'AUDIBLE_NOT_ADDRESSED_TO_SELF'},
                       {'utterance_grade':'unknown'},{'spoken_text':'Altered'},
                       {'utterance_text_hash':'forged'},{'tags':'speech'}):
            x,_=receipt(**change);self.assertEqual(h.received_signs(x),[])
        x=deepcopy(e);x['perceived_cues']*=2;self.assertEqual(h.received_signs(x),[])

    def test_particular_history_and_future_scope(self):
        a,exp=make_course();self.assertTrue(h.origin_stands(a,exp))
        e,p=receipt(other='c');self.assertFalse(appraise(a,exp,e,p))
        e,p=receipt(event='e2');self.assertTrue(appraise(a,exp,e,p))
        b=deepcopy(a);opts=[option(),option('c'),option(None),option(op='WORK'),option(pid='other'),
                           option(status='UNBOUND_PARTY_NOT_PRESENT')]
        h.annotate_options(a,opts);self.assertEqual(a,b)
        self.assertEqual(opts[0]['particular_address_appraisals'][0]['state'],'ACTOR_INTERPRETS_DISAPPOINTED')
        self.assertEqual(opts[0]['particular_address_appraisals'][0]['received_sign_ref'],'sign-e2')
        self.assertTrue(all('particular_address_appraisals' not in q for q in opts[1:]))
        self.assertTrue(all(q['score']==.4 for q in opts))
        wrong=deepcopy(opts[0]);wrong['world_request']['addressed_party_ref']='c'
        h.annotate_options(a,[wrong]);self.assertNotIn('particular_address_appraisals',wrong)
        q=option();h.annotate_options({'id':'a','expectations':[]},[q]);self.assertNotIn('particular_address_appraisals',q)

    def test_cold_cuts_and_latest_no_rewind(self):
        a,exp=make_course();e,p=receipt();self.assertTrue(appraise(a,exp,e,p))
        e,p=receipt(event='e2',words='There is time now.');self.assertTrue(appraise(a,exp,e,p,'ACTOR_INTERPRETS_SUPPORTED'))
        q=option();h.annotate_options(a,[q]);self.assertEqual(q['particular_address_appraisals'][0]['state'],'ACTOR_INTERPRETS_SUPPORTED')
        for cut in ('origin','option','receipt','sign','source','hash','order','duplicate','scope','appraisal'):
            b=deepcopy(a)
            if cut=='origin':b['evidence_paths'][0].pop(h.PATH_KEY)
            if cut=='option':b['evidence_paths'][0]['practical_option_ref']='forged'
            if cut=='receipt':b['evidence_paths'][-1].pop(h.SIGN_KEY)
            if cut=='sign':b['evidence_paths'][-1]['received_cue_refs']=[]
            if cut=='source':b['evidence_paths'][-1]['lived_affect_signs_analytic_only'][0]['source_actor']='c'
            if cut=='hash':b['evidence_paths'][-1][h.SIGN_KEY][0]['utterance_text_hash']='forged'
            if cut=='order':b['evidence_paths'].reverse()
            if cut=='duplicate':b['evidence_paths'].append(deepcopy(b['evidence_paths'][-1]))
            if cut=='scope':b['expectations'][0][h.KEY]['recipient_ref']='c'
            if cut=='appraisal':b['expectations'][0]['appraisal_history'][-1]['appraisal']='forged'
            x=option();h.annotate_options(b,[x]);self.assertNotIn('particular_address_appraisals',x,cut)
        h.annotate_options(a,[q]);self.assertEqual(q['particular_address_appraisals'][0]['state'],'ACTOR_INTERPRETS_SUPPORTED')
        self.assertEqual(len(exp['appraisal_history']),2)

    def test_same_project_different_persons_and_lawful_pending(self):
        a,ea=make_course();b,eb=make_course('c','e00')
        a['evidence_paths']+=b['evidence_paths'];a['expectations']+=b['expectations']
        x,p=receipt('b','e1');self.assertTrue(appraise(a,ea,x,p))
        x,p=receipt('c','e2',words='Gladly.');self.assertTrue(appraise(a,eb,x,p,'ACTOR_INTERPRETS_SUPPORTED'))
        opts=[option('b'),option('c')];h.annotate_options(a,opts)
        self.assertEqual([q['particular_address_appraisals'][0]['state'] for q in opts],
                         ['ACTOR_INTERPRETS_DISAPPOINTED','ACTOR_INTERPRETS_SUPPORTED'])
        ea['state']='STILL_PENDING';h.annotate_options(a,opts)
        self.assertNotIn('particular_address_appraisals',opts[0]);self.assertIn('particular_address_appraisals',opts[1])


if __name__=='__main__':unittest.main()
