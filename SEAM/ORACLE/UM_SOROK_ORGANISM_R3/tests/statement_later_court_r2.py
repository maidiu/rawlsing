"""Derive a bounded actual later own-statement method use court from HA2.
Preserves original actual origin, distinct realized course, acquired method,
world registration, source cuts and cold further formation. Later application
is a genuinely elected and personally inspected own REST course report.
"""
import hashlib,sys
from pathlib import Path
p=Path('tests/test_ha_statement_method_recursion.py')
b=p.read_bytes();h=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
if h!='3c942a1441e2a2b73c58bf0e20c285dff64e5033':raise ValueError('HA2 TEST PREIMAGE '+h)
s=b.decode();adapted='adapted' in sys.argv

def e(old,new):
 global s
 if s.count(old)!=1:raise ValueError('ANCHOR '+old[:120])
 s=s.replace(old,new)
e("if task=='prospective_course_election':return {'task':task,'selected_option_ids':[q['option']['option_id'] for q in p['options'] if q['option']['operation']=='EAT' and q['scope']=='RELEASE']}","if task=='prospective_course_election':return {'task':task,'selected_option_ids':[q['option']['option_id'] for q in p['options'] if (q['option']['operation']==course_operation and q['scope']=='ORDINARY_OWN') if ctl['phase']=='elect_later'] if ctl['phase']=='elect_later' else [q['option']['option_id'] for q in p['options'] if q['option']['operation']=='EAT' and q['scope']=='RELEASE']}")
e("if phase=='inspect' and q['operation']=='INSPECT' and q.get('grounds_status')=='ACTOR_ACCESSIBLE_COURSE_STATEMENT_DESK'", "if phase in ('inspect','use') and q['operation']=='INSPECT' and q.get('grounds_status')=='ACTOR_ACCESSIBLE_COURSE_STATEMENT_DESK'")
e("phase in ('rest_train','form','use')", "phase in ('rest_train','form')")
e("if q['basis']['operation']==course_operation:\n                        ctl['applications']", "if q['basis']['operation']==course_operation and q['basis'].get('own_course_statement_basis'):\n                        ctl['applications']")
e("                with patch.object(rm,'admit',side_effect=rt_capture):step('use',course_operation)\n                applied=expected and mode!='decline_use';self.assertEqual(bool(ctl['applications']),expected)","""                ctl['phase']='elect_later';elected=r.background(2,[],electing_actor_ids=['mother']);ctl['phase']='quiet'
                self.assertTrue(any(p.get('source_ref')==rest['source_ref'] for p in elected['period']['processes']),'later elected course actual')
                self.assertEqual(len(elected['prospective_course_policy_elections']),1)
                self.assertTrue(elected['prospective_course_policy_elections'][0]['selected_option_ids'])
                with patch.object(rm,'admit',side_effect=rt_capture):step('use','INSPECT')
                applied=expected and ADAPTED and mode!='decline_use';self.assertEqual(bool(ctl['applications']),expected and ADAPTED)
                if applied:
                    later_rev=next(q for p in a()['projects'] for q in p.get('recurrent_routines',[]) if q['operation']==course_operation)['revisions'][-1]
                    self.assertEqual(later_rev['basis']['own_attempt']['selected_project_refs'],[])
                    self.assertTrue(statement_revision_standing(w(),a(),later_rev))
                    self.assertEqual(later_rev['regulatory_method_ref'],forms[0]['id'])
                print('LATER_STATEMENT',course_operation,mode,'method',expected,'offer',bool(ctl['applications']),'applied',applied,flush=True)""")
# Original actual source and cold assertions remain; add later statement cut
# after existing later application cut block, when a descendant actually formed.
anchor="                    keys={'form':'issued_statement_methods','use':'issued_statement_method_applications','descendant':'issued_statement_method_uses'}"
e(anchor,"""                    if formed:
                        q=later_rev['basis']['own_course_statement_basis'];ww,aa=deepcopy(w()),deepcopy(a())
                        ww['cues']=[z for z in ww['cues'] if z['id']!=q['statement_cue_ref']]
                        self.assertTrue(method_world_standing(ww,aa,f),'old method survives later inquiry cut')
                        from um_sorok_organism.routine_sources import possible_routine_revisions
                        _,ba,be,bev,bcs,bkw,_=next(t for t in captured if t[0]=='use')
                        def current_offers(world):
                            return [m for o in possible_routine_revisions(statement_method_world_view(world,ba),be,bev,world=world) if o['basis']==bcs[0]['basis'] for m in o.get('historically_available_regulatory_methods',[])]
                        self.assertEqual(len(current_offers(w())),1,'exact current world offer')
                        self.assertFalse(current_offers(ww),'severed current world offer')
                        self.assertNotIn('reusable_applications',current_offers(w())[0])
                        print('LATER_WORLD_OFFER_CUT',course_operation,'PASS',flush=True)
                        self.assertFalse(historical_form_standing(materialize(aa,ww),aa['forms']['reconsidered_movement']),'later inquiry world ancestry')
                        aa=deepcopy(a());aa['evidence_paths']=[z for z in aa['evidence_paths'] if z['event']!=later_rev['event_ref']]
                        self.assertTrue(method_standing(aa,f),'original method survives later local cut')
                        self.assertFalse(historical_form_standing(aa,aa['forms']['reconsidered_movement']),'later inquiry local ancestry')
"""+anchor)
ns={'__name__':'mineb_later_statement','ADAPTED':adapted};exec(compile(s,str(p),'exec'),ns)
if 'tape' in sys.argv:
 ns['StatementMethodRecursion']().test_exact_native_issuer_and_profile_replay()
elif 'practice' in sys.argv:
 for mode in ('empty','decline_use','decline_method','decline_descendant'):
  ns['StatementMethodRecursion']().arm(0,mode,course_operation='PRACTICE')
else:
 for mode in ('empty','decline_use','decline_method','decline_descendant'):
  ns['StatementMethodRecursion']().arm(0,mode)
print('LATER_STATEMENT_COURT_PASS',adapted,flush=True)
