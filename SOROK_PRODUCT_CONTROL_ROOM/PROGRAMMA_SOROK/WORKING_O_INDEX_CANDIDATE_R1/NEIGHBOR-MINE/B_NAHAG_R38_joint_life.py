"""One born-life ledger, recurrent ordinary cultural course and distinct later local formation.
Derived from the two exact incumbent focal courts; no production edits.
"""
import hashlib,sys,json,unittest
from pathlib import Path
T=unittest.TestCase()
root=Path(sys.argv[1]);b=(root/'tests/test_ag104r_born_project_afterlife.py').read_bytes();r=(root/'tests/test_ag104r_native_cultural_recursive.py').read_bytes()
T.assertEqual(hashlib.sha256(b).hexdigest(),'00bb850d5c301cea4ca062495435f2e8b501136f72b14653f6629e7620f099ab');T.assertEqual(hashlib.sha256(r).hexdigest(),'dfbacfeb3dff4379ba4b6ebfb9a31e0e4569093ac1c38b88a464ccfc1a8f6d63')
s=b.decode();rec=r.decode()
def rep(old,new):
 global s
 if s.count(old)!=1:raise ValueError('ANCHOR '+old[:100])
 s=s.replace(old,new)
def span(text,start,end):
 i=text.index(start);j=text.index(end,i);return text[i:j]
rep('def arm(self,mode):','def arm(self,mode,elect,admit):')
rep("'later':False};selected=[];offers=[]","'later':False,'routine':False,'formation':False,'garden_later':False};selected=[];offers=[];elections=[];routine_offers=[];aggregate_offers=[]")
rep("            if task=='actor_attempt':",span(rec,"            if task=='prospective_course_election':","            if task=='actor_attempt':")+"            if task=='actor_attempt':")
rep("                    if stage['later']:","""                    if stage['garden_later']:
                        rows=[q for q in p['options'] if q.get('action')=='PRACTICE' and 'garden_play' in q.get('basis',[])]
                        return {'task':task,'action':'PRACTICE' if rows else 'WAIT'}
                    if stage['later']:""")
formation=span(rec,"                if p.get('actor',{}).get('id')=='nadia' and stage['routine']:","                if stage['takeup']:").replace('offers.extend(deepcopy(rows))','aggregate_offers.extend(deepcopy(rows))').replace('routine_aggregate_offers','routine_offers')
rep("            if task=='development':","            if task=='development':\n"+formation.rstrip())
# Insert recurrence and actual aggregate formation before the original material-object and later cross-site course.
old="""                stage['recruit']=True
                recruited=r.step('nadia')
                self.assertEqual((recruited['attempt'],recruited['status']),('PRACTICE','PERFORMED'))
                self.assertEqual(selected[0]['project_id'],project['id'])
                stage['recruit']=False"""
block=span(rec,"                from um_sorok_organism.routine_sources import acquired_routine_processes","                self.assertTrue(r.verify()['valid']);snap=")
# Local import of historical_form_standing/materialize/actor_access is already present in inherited arm; keep names.
block=block.replace('bool(offers),elect','bool(aggregate_offers),elect')
rep(old,block.rstrip())
# Original child moves out of garden at one year. Assert retained distinct historical form, no imported current recruitment.
rep("                stage['afterlife']=True", """                a=r.ledger.actor('nadia')[1];w=r.ledger.world()[1]
                if elect and admit:
                    f=a['forms']['garden_play'];self.assertTrue(historical_form_standing(materialize(a,w),f))
                    self.assertNotIn(f['id'],[q['id'] for q in compose(materialize(a,w),actor_access(a,w)).recruited])
                stage['afterlife']=True""")
rep("                    a=r.ledger.actor('nadia')[1];self.assertTrue(historical_form_standing(a,a['forms']['new-local-form']))", """                    a=r.ledger.actor('nadia')[1];self.assertTrue(historical_form_standing(a,a['forms']['new-local-form']))
                    stage['later']=False;stage['garden_later']=True
                    # Actual return is not automatic recruitment: only an independently acquired local form may offer it.
                    y=r.step('nadia');self.assertEqual(y['attempt'],'PRACTICE' if elect and admit else 'WAIT')
                    a=r.ledger.actor('nadia')[1];w=r.ledger.world()[1]
                    self.assertTrue(historical_form_standing(materialize(a,w),a['forms']['new-local-form']))
                    if elect and admit:self.assertTrue(historical_form_standing(materialize(a,w),a['forms']['garden_play']))
                return {'mode':mode,'elect':elect,'aggregate_admit':admit,'aggregate_formed':'garden_play' in r.ledger.actor('nadia')[1]['forms'],'cross_formed':'new-local-form' in r.ledger.actor('nadia')[1]['forms'],'aggregate_offers':len(aggregate_offers),'cross_offers':len(offers),'routine_offers':len(routine_offers),'actual_return':y['attempt'] if mode=='admit' else None,'ledger_valid':r.verify()['valid']}""")
ns={'__name__':'derived_joint'};exec(compile(s,'<exact-derived-joint-life>','exec'),ns)
rows=[]
for mode,elect,admit in [('admit',True,True),('admit',True,False),('admit',False,False),('decline',True,True)]:
 rows.append(ns['BornProjectAfterlife']().arm(mode,elect,admit))
print(json.dumps(rows,sort_keys=True,indent=2))
