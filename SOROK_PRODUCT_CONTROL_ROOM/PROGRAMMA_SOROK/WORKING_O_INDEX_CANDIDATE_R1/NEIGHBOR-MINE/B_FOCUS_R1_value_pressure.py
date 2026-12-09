"""Actual independent labor sanction, differentiated paid/unpaid value histories, cold reentry."""
import hashlib,sys,json,tempfile
from pathlib import Path
p=Path(sys.argv[1]);b=p.read_bytes()
if hashlib.sha256(b).hexdigest()!='c2df9c0103db4ce7b4d680b7a0ca64286f6fcc32466306692c49159ca21b5dcb':raise ValueError('SOURCE_ID')
s=b.decode()
def rep(old,new):
 global s
 if s.count(old)!=1:raise ValueError('ANCHOR '+old[:90])
 s=s.replace(old,new)
rep('def arm(self,db,mode):','def arm(self,db,mode,pressure):')
rep('offered=[];seen=[]','offered=[];seen=[];observed={};probe_offers={};stage.update(sanction=False,probe=None)')
rep("                if p['actor']['id']!='a':return {'task':task,'action':'WAIT'}", """                if p['actor']['id']!='a':
                    if p['actor']['id']=='b' and stage['sanction'] and pressure!='abstain':
                        target='a' if pressure=='sanction' else 'c'
                        q,=[x for x in p['practical_options'] if x['operation']=='SUSPEND_WAGE_WORK' and x['world_request'].get('addressed_party_ref')==target]
                        return {'task':task,'practical_option_id':q['option_id']}
                    return {'task':task,'action':'WAIT'}
                if stage['probe']:
                    rows=[q for q in p['practical_options'] if q.get('project_id') and q['operation']=='SING' and q.get('singing_course_context')]
                    rows=[q for q in rows if q['world_request'].get('addressed_party_ref') is None and q['world_request'].get('material_object_ref') is None]
                    observed[stage['probe']]=deepcopy(rows)
                    paid=[q for q in rows if q['singing_course_context']['kind']=='REMUNERATED_SINGING']
                    ordinary=[q for q in rows if q['singing_course_context']['kind']=='UNPAID_SINGING']
                    self.assertEqual(len(ordinary),1)
                    # A single controlled policy for every history: prefer the paid option unless actual projected withholding opposes it.
                    accepted=[q for q in paid if not any(x['course_orientation']=='WITHHOLD' for x in q.get('course_affective_organizations',[]))]
                    return {'task':task,'practical_option_id':(accepted or ordinary)[0]['option_id']}""")
rep("                if p['actor']['id']!='a':return {'task':task,'candidates':[]}","""                if p['actor']['id']!='a':return {'task':task,'candidates':[]}
                if stage['probe']:
                    probe_offers[stage['probe']]={'activity':deepcopy(p.get('historically_possible_activity_affects',[])), 'relation':deepcopy(p.get('historically_possible_reconstitutive_relation_revisions',[])), 'signs':deepcopy(p['experience']['perceived_cues'])}
                    return {'task':task,'candidates':[]}""")
rep("w['accounts']['music_venue']=.1 if mode=='shortfall' else 2.","w['accounts']['music_venue']=3.")
start=s.index("            self.assertEqual(r.step('a',requested_action='WORK')['status'],'BLOCKED')");end=s.index('    def test_paid_unpaid_declined_untrained_and_shortfall',start)
s=s[:start]+'''            from um_sorok_organism.expectation_afterlife import _affect_history
            from um_sorok_organism.labor_dependency import work_permission
            def actor():return r.ledger.actor('a')[1]
            def world():return r.ledger.world()[1]
            def claim_count():return sum(q.get('worker')=='a' and q.get('contribution_operation')=='SING' for q in world()['material_claims'])
            def carriers(a):return {f['id']:(e,f) for e in a['expectations'] for f in e.get('affective_organizations',[]) if f.get('basis',{}).get('singing_course_context')}
            original=deepcopy(carriers(actor()));self.assertEqual(len(original),2 if mode=='affect' else 0)
            self.assertTrue(all(_affect_history(actor(),*row) for row in original.values()))
            start_money=world()['accounts']['a'];payer=world()['accounts']['music_venue'];start_claims=claim_count()
            stage.update(choice=None,affect_phase=None,sanction=True);sanc=r.step('b');stage['sanction']=False
            self.assertEqual((sanc['attempt'],sanc['status']),('WAIT','PERFORMED') if pressure=='abstain' else ('SUSPEND_WAGE_WORK','PERFORMED' if pressure=='sanction' else 'BLOCKED'))
            w=world();self.assertEqual(len(w['work_regimes']['home']['suspensions']),int(pressure=='sanction'))
            self.assertEqual(w['accounts']['music_venue'],payer-(1. if pressure=='sanction' else 0.))
            self.assertEqual(w['accounts']['a'],start_money)
            self.assertEqual(work_permission(w,'a','home',operation='SING'),'EMPLOYER_SANCTION_PREVENTS_PAID_WORK' if pressure=='sanction' else 'QUALIFIED_WORK_CONTRACT_ACTIVE')
            stage['probe']='during';result=r.step('a');stage['probe']=None
            self.assertEqual((result['attempt'],result['status']),('SING','PERFORMED'))
            during_paid=pressure!='sanction' and mode!='affect';self.assertEqual(claim_count()-start_claims,int(during_paid))
            self.assertEqual(world()['accounts']['a']-start_money,.25 if during_paid else 0.)
            self.assertEqual(bool([q for q in observed['during'] if q['singing_course_context']['kind']=='REMUNERATED_SINGING']),pressure!='sanction')
            # No rewriting the historical carriers when the current option disappears.
            after=carriers(actor());self.assertEqual({k:v[1] for k,v in after.items()},{k:v[1] for k,v in original.items()})
            self.assertTrue(all(_affect_history(actor(),*row) for row in after.values()))
            self.assertFalse(probe_offers['during']['relation'])
            if not during_paid:
                self.assertFalse([q for q in probe_offers['during']['activity'] if q.get('singing_course_context',{}).get('kind')=='REMUNERATED_SINGING'])
            # Equal elapsed interval and actual recovery for all arms. No new valuation proposed.
            r.background(5,[]);r.step('a',requested_action='REST');self.assertEqual(work_permission(world(),'a','home',operation='SING'),'QUALIFIED_WORK_CONTRACT_ACTIVE')
            snap=(r.ledger.world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=svc);self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
            before=world()['accounts']['a'];n=claim_count();stage['probe']='after';result=r.step('a');stage['probe']=None
            self.assertEqual((result['attempt'],result['status']),('SING','PERFORMED'))
            self.assertEqual(claim_count()-n,int(mode!='affect'));self.assertEqual(world()['accounts']['a']-before,.25 if mode!='affect' else 0.)
            restored={q['singing_course_context']['kind']:[(f['id'],f['course_orientation']) for f in q.get('course_affective_organizations',[]) if f.get('basis',{}).get('singing_course_context')] for q in observed['after']}
            self.assertEqual(set(restored),{'UNPAID_SINGING','REMUNERATED_SINGING'})
            if mode=='affect':self.assertEqual({k:[x[1] for x in v] for k,v in restored.items()},{'UNPAID_SINGING':['APPROACH'],'REMUNERATED_SINGING':['WITHHOLD']})
            else:self.assertEqual(list(restored.values()),[[],[]])
            self.assertEqual({k:v[1] for k,v in carriers(actor()).items()},{k:v[1] for k,v in original.items()});self.assertTrue(r.verify()['valid'])
            return {'history':mode,'pressure':pressure,'sanction_status':sanc['status'],'sanction_actual':pressure=='sanction','during_paid_available':pressure!='sanction','during_paid_selected':during_paid,'during_action':'SING','later_paid_selected':mode!='affect','later_action':'SING','prior_carriers':len(original),'later_carrier_orientations':{k:[x[1] for x in v] for k,v in restored.items()},'during_paid_affect_offers':len([q for q in probe_offers['during']['activity'] if q.get('singing_course_context',{}).get('kind')=='REMUNERATED_SINGING']),'during_reconstitutive_relation_offers':len(probe_offers['during']['relation']),'source_forms_preserved':True}
        finally:r.close()
''' + s[end:]
ns={'__name__':'derived_pressure'};exec(compile(s,'<derived_pressure>','exec'),ns)
with tempfile.TemporaryDirectory() as d:
 rows=[ns['RemuneratedCulturalCourse']().arm(Path(d)/(m+p),m,p) for m in ('affect','affect_decline') for p in ('sanction','blocked','abstain')]
print(json.dumps(rows,sort_keys=True,indent=2))
