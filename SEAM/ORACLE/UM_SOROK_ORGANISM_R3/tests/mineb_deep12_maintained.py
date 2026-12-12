"""Continue exact R2k actor to twelve actual alternating institutional encounters."""
import sys, hashlib, pathlib
p=pathlib.Path(sys.argv[1]);b=p.read_bytes()
if hashlib.sha256(b).hexdigest()!='400c5a5a521b736f85bb1e07db778333b20441075bd7a9126166f7b721c3d561' or sys.argv[2]!='400c5a5a521b736f85bb1e07db778333b20441075bd7a9126166f7b721c3d561':raise ValueError('R2K court hash')
s=b.decode()
def rep(a,b):
 global s
 if s.count(a)!=1:raise ValueError(a[:80])
 s=s.replace(a,b,1)
rep("w['accounts']['music_venue']=6.","w['accounts']['music_venue']=24.;w['sites']['home']['food']=60")
rep("                    if stage['second']==3:","""                    if type(stage['second']) is int and stage['second']>=4:
                        target='UNPAID_SINGING' if stage['second']%2==0 else 'REMUNERATED_SINGING'
                        dep=[q for q in qs if q['target_singing_course_context']['kind']==target and q.get('related_exercised_affect_use')]
                        self.assertEqual(len(dep),1);q=dep[0]
                        self.assertEqual(q['related_exercised_affect_use']['exercised_course_revision_receipt']['revision_ref'],stage['prior_revision'])
                        from um_sorok_organism.inference_handoffs import expand_development_decisions
                        v={'affect_name':'reconsidered course','personal_sense':'The changed course I actually exercised can matter to this further reconsideration.','course_orientation':'APPROACH' if q['previous_orientation']=='WITHHOLD' else 'WITHHOLD'}
                        return expand_development_decisions(p,{'task':'development','decisions':[{'offer':'historically_possible_course_affect_revisions','index':qs.index(q),'construct':'COURSE_AFFECT_REVISION','augment':v}]})
                    if stage['second']==3:""")
a="            return {'arm':reconstitution,'before2':before2,'second_matched':second_matched,'before3':before3,'match3':match3,'third_cold':q['attempt'],'wage':world()['accounts']['a']-before,'cuts':thirdcuts,'original_pair_unchanged':{k:v[1] for k,v in carriers(actor()).items()}=={k:v[1] for k,v in original.items()}}"
b="""            from um_sorok_organism import expectation_afterlife as ea
            def revisions(a):return sorted([v for e in a['expectations'] for v in e.get('course_value_revisions',[])],key=lambda q:q['basis']['clock'])
            history=[{'count':3,'orientation':orientation(actor()),'clock':world()['clock']}]
            for n in range(4,13):
                stage['prior_revision']=revisions(actor())[-1]['id'];stage['choice']='paid' if n%2==0 else 'ordinary';x=r.step('a');stage['choice']=None
                self.assertEqual((x['attempt'],x['status']),('SING','PERFORMED'))
                r.step('a',requested_action='REST')
                maintenance=[]
                # Actually replenish the finite bodily reserves of the three
                # separate people. No hidden state edits or new entitlement.
                for who in ('a','b','c'):
                    body=r.ledger.actor(who)[1]['body']
                    if body['nutrition']<.35:
                        old_food=world()['sites']['home']['food'];meal=r.step(who,requested_action='EAT')
                        self.assertEqual((meal['attempt'],meal['status']),('EAT','PERFORMED'))
                        self.assertGreater(r.ledger.actor(who)[1]['body']['nutrition'],body['nutrition'])
                        self.assertLess(world()['sites']['home']['food'],old_food)
                        maintenance.append([who,'EAT'])
                    if who=='b' and body['rest']<.5:
                        recovery=r.step(who,requested_action='REST');self.assertEqual((recovery['attempt'],recovery['status']),('REST','PERFORMED'))
                        self.assertGreater(r.ledger.actor(who)[1]['body']['rest'],body['rest']);maintenance.append([who,'REST'])
                old={x['id'] for x in world()['public_notices']};stage.update(sanction=True,second=n);x=r.step('b');stage['sanction']=False
                self.assertEqual((x['attempt'],x['status']),('SUSPEND_WAGE_WORK','PERFORMED'))
                new,=[x['id'] for x in world()['public_notices'] if x['id'] not in old and x.get('public_terms')==['employment_suspension','income_access']];stage['inspect_notice']=new
                x=r.step('a');stage['inspect_notice']=None;self.assertEqual((x['attempt'],x['status']),('INSPECT','PERFORMED'))
                self.assertEqual(len(revisions(actor())),n);self.assertEqual(revisions(actor())[-1]['basis']['related_exercised_affect_use']['exercised_course_revision_receipt']['revision_ref'],stage['prior_revision'])
                r.background(5,[]);r.step('a',requested_action='REST');self.assertEqual(work_permission(world(),'a','home',operation='SING'),'QUALIFIED_WORK_CONTRACT_ACTIVE')
                history.append({'count':n,'orientation':orientation(actor()),'clock':world()['clock'],'maintenance':maintenance,'food':world()['sites']['home']['food']})
            a=actor();rs=revisions(a);self.assertEqual(len(rs),12);original_state=deepcopy(a);state_digest=digest(a);expected=orientation(a)
            self.assertEqual(expected,{'REMUNERATED_SINGING':'WITHHOLD','UNPAID_SINGING':'APPROACH'})
            # Re-read one identical object, mutate it in place between separate
            # read scopes, restore it, and require exact valid-prefix behavior.
            ev=rs[1]['basis']['related_exercised_affect_use']['event_ref'];paths=a['evidence_paths'];a['evidence_paths']=[x for x in paths if x['event']!=ev]
            self.assertEqual(orientation(a),{'REMUNERATED_SINGING':'APPROACH','UNPAID_SINGING':'APPROACH'})
            a['evidence_paths']=paths;self.assertEqual(orientation(a),expected);self.assertEqual(digest(a),state_digest);self.assertEqual(a,original_state)
            self.assertEqual({k:v[1] for k,v in carriers(actor()).items()},{k:v[1] for k,v in original.items()})
            if hasattr(ea,'_course_read_scope'):self.assertIsNone(ea._course_read_scope.get())
            # Save controlled fictional actor snapshot for exact same-state read
            # profiling in each source cut, not a new durable organism store.
            Path(sys.argv[3]).write_text(json.dumps(a,sort_keys=True))
            self.assertTrue(r.verify()['valid'])
            return {'arm':reconstitution,'before2':before2,'second_matched':second_matched,'before3':before3,'match3':match3,'history':history,'state_digest':state_digest,'first_exercise_cut_restore':True} """
rep(a,b)
rep("for r in ('third_dep','third_direct','third_decline')","for r in ('third_dep',)")
rep("ns={'__name__':'derived_pressure','sys':sys}","ns={'__name__':'derived_pressure','sys':sys,'json':json}")
sys.argv=[str(p),sys.argv[3],'adapted',sys.argv[4]]
exec(compile(s,'<checked_r2k_deep_derivation>','exec'),{'__name__':'__main__'})
