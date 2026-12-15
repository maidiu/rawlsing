"""R95 native diagnostic derivative of exact HB J13 test: distinguish corrupt-world refusal from a lawful standing read."""
import hashlib, pathlib, sys, unittest
p=pathlib.Path("tests/test_ag104r_remunerated_cultural_course.py")
b=p.read_bytes()
if hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()!="67bdc61b1a37b7c390a12747546039b400d978c6":raise ValueError("SOURCE_PIN")
s=b.decode()
old="""                            altered=compose(materialize(extra,bad),actor_access(extra,bad))
                            self.assertNotIn('wage-care',{q['id'] for q in altered.recruited})
                            original=compose(materialize(extra,ww),actor_access(extra,ww))
                            def ordinary(s):
                                return [(q.get('project_id'),q.get('grounds_status')) for o in s.candidate_actions if o.get('action')=='SING'
                                        for q in o.get('practical_alternatives',[]) if q.get('grounds_status')=='AVAILABLE_SINGLE_PROJECT_COURSE']
                            self.assertEqual(ordinary(altered),ordinary(original))"""
new="""                            # Payment sign deletion makes the entire remunerated claim
                            # provenance invalid; actor_access cannot treat that as a lawful world.
                            with self.assertRaisesRegex(ValueError,'R19_UNQUALIFIED_REMUNERATED_WAGE_PROVENANCE'):
                                actor_access(extra,bad)
                            original=compose(materialize(extra,ww),actor_access(extra,ww))
                            print('R95_PAYMENT_WORLD_REFUSED',mode,flush=True)"""
if s.count(old)!=1:raise ValueError("ANCHOR")
s=s.replace(old,new)
ns={'__name__':'r95_hb_derivative'}
exec(compile(s,str(p),'exec'),ns)
cls=ns['RemuneratedCulturalCourse']
suite=unittest.TestSuite([cls('test_remunerated_singing_care_concern_does_not_inhibit_unpaid_song')])
result=unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(not result.wasSuccessful())
