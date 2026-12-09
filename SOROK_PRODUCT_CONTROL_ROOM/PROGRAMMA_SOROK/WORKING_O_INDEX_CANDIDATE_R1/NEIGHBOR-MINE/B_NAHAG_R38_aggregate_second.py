"""Actually traverse a second native aggregate generation from the first."""
import hashlib,sys
from pathlib import Path
p=Path(sys.argv[1]);b=p.read_bytes()
if hashlib.sha256(b).hexdigest()!='68150654da2df838768965b1e1d992277f617ad8e8999cf905e61bbf8befa292':raise ValueError('BASE_SCRIPT')
s=b.decode()
def rep(old,new):
 global s
 if s.count(old)!=1:raise ValueError('ANCHOR '+old[:100])
 s=s.replace(old,new)
rep("if mode!='no_elect' else []", "if mode!='no_elect' and not (ctl.get('second') and mode=='second_no_elect') else []")
rep("rows=p.get('historically_possible_ordinary_course_ends',[]);T.assertTrue(rows);q=rows[0];T.assertNotIn('source_kind',q['source'])", "rows=p.get('historically_possible_ordinary_course_ends',[]);rows=[q for q in rows if q['source'].get('practice_ref')==ctl['first_native']] if ctl.get('second') else rows;T.assertTrue(rows);q=rows[0];T.assertNotIn('source_kind',q['source'])")
rep("'possible_object':'Explore recurring movement'", "'possible_object':'Revisit acquired movement in another way' if ctl.get('second') else 'Explore recurring movement'")
rep("if stage=='takeup':return {'task':task,'candidates':p.get('historically_possible_ordinary_course_takeups',[])[:1]}", "if stage=='takeup':return {'task':task,'candidates':[] if ctl.get('second') and mode=='second_decline_takeup' else p.get('historically_possible_ordinary_course_takeups',[])[:1]}")
rep("if rows and mode!='decline_routine':", "if rows and mode!='decline_routine' and not (ctl.get('second') and mode=='second_decline_routine'):")
rep("            return {'mode':mode,'routine':bool(routines),'option':bool(options),'actual_native_receipt':bool(fresh),'qualified_project_anchor':anchor,'qualified_aggregate':qualified,'later_offer':bool(ctl['new_offers']),'later_formed':'new_aggregate_form' in a['forms']}", """            T.assertTrue(qualified);T.assertIn('new_aggregate_form',a['forms']);root_ref=basis['source']['practice_ref'];first_ref=fresh[0]['id'];first_routine=routines[0]['source_ref'];ctl.update(second=True,first_native=first_ref,stage='quiet')
            # End only the bounded first routine window, not the acquired history.
            old=next(rr for pp in a['projects'] for rr in pp.get('recurrent_routines',[]) if rr['id']==first_routine);rt.background(old['through_clock']-rt.ledger.world()[1]['clock']+1,[])
            rt.step('nadia',requested_action='REST');rt.step('nadia',requested_action='REST')
            ctl['stage']='notice';T.assertEqual((x:=rt.step('nadia'))['status'],'PERFORMED');T.assertEqual(x['attempt'],'PRACTICE');a=fixture.child(rt);ends=[e for e in a['possible_ends'] if e.get('ordinary_course_end_basis',{}).get('source',{}).get('practice_ref')==first_ref];T.assertEqual(len(ends),1);second_end=ends[0]
            ctl['stage']='quiet';T.assertEqual(rt.step('nadia')['attempt'],'WAIT');ctl['stage']='trial';x=rt.step('nadia');T.assertEqual((x['attempt'],x['status']),('PRACTICE','PERFORMED'));ctl['stage']='takeup';T.assertEqual(rt.step('nadia')['status'],'PERFORMED');a=fixture.child(rt);new_projects=[p for p in a['projects'] if p.get('possible_end_ref')==second_end['id']];T.assertEqual(len(new_projects),int(mode!='second_decline_takeup'))
            if not new_projects:return {'mode':mode,'first_native':True,'second_project':False,'second_routine':False,'second_native':False,'ledger_valid':rt.verify()['valid']}
            second_project=new_projects[0];T.assertNotEqual(second_project['id'],project['id']);ctl.update(project=second_project['id'],stage='quiet');rt.step('nadia',requested_action='REST');rt.step('nadia',requested_action='REST');ctl['stage']='train'
            for _ in range(3):x=rt.step('nadia');T.assertEqual((x['attempt'],x['status']),('PRACTICE','PERFORMED'))
            ctl['stage']='quiet';rt.step('nadia',requested_action='REST');a=fixture.child(rt);w=rt.ledger.world()[1];second_routines=[q for q in acquired_routine_processes(w) if q['routine_project_ref']==second_project['id']];T.assertEqual(len(second_routines),int(mode!='second_decline_routine'));second_options=ordinary_own_course_options(w,a,2);T.assertEqual(len(second_options),len(second_routines));T.assertTrue(all(o['project_ref']==second_project['id'] for o in second_options));n=len(a['practice_exposures']);rt.background(2,[],electing_actor_ids=['nadia']);a=fixture.child(rt);w=rt.ledger.world()[1];second=a['practice_exposures'][n:];T.assertEqual(len(second),int(mode not in ('second_decline_routine','second_no_elect')))
            T.assertIsNotNone(settled_aggregate_practice_witness(w,a,root_ref));T.assertIsNotNone(settled_aggregate_practice_witness(w,a,first_ref))
            if second:
                q=second[0];T.assertEqual(q['practice_project_ref'],second_project['id']);T.assertIsNotNone(settled_aggregate_practice_witness(w,a,q['id']))
                # Directed ancestry: removal of a later receipt cannot invalidate its predecessor.
                for cut in (root_ref,first_ref,q['id']):
                    actor=deepcopy(a);actor['practice_exposures']=[p for p in actor['practice_exposures'] if p['id']!=cut]
                    T.assertEqual(settled_aggregate_practice_witness(w,actor,first_ref) is not None,cut==q['id'])
                    T.assertIsNone(settled_aggregate_practice_witness(w,actor,q['id']))
                T.assertLess(basis['source']['end_clock'],second_end['ordinary_course_end_basis']['source']['end_clock']);T.assertLess(second_end['ordinary_course_end_basis']['source']['end_clock'],q['start_clock'])
            snap=(rt.ledger.world(),rt.ledger.actors());rt.close();rt=ConstitutiveRuntime(db,semantic=svc);T.assertEqual((rt.ledger.world(),rt.ledger.actors()),snap);T.assertTrue(rt.verify()['valid'])
            return {'mode':mode,'first_native':True,'second_project':True,'second_routine':bool(second_routines),'second_native':bool(second),'ledger_valid':rt.verify()['valid']}""")
rep("('accept','no_elect','decline_routine','underexercise','decline_formation')", "('second_accept','second_no_elect','second_decline_routine','second_decline_takeup')")
sys.argv=[sys.argv[0],'repaired'];exec(compile(s,'<aggregate-second-generation>','exec'),{'__name__':'__main__'})
