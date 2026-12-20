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
rep('def arm(self,db,mode):','def arm(self,db,mode,pressure,reconstitution):')
rep('offered=[];seen=[]','offered=[];seen=[];observed={};probe_offers={};stage.update(sanction=False,probe=None,inspect_notice=None);reconstitution_offers=[];reconstitution_candidates=[]')
rep("                if p['actor']['id']!='a':return {'task':task,'action':'WAIT'}", """                if p['actor']['id']!='a':
                    if p['actor']['id']=='b' and stage['sanction'] and pressure!='abstain':
                        target='a' if pressure=='sanction' else 'c'
                        q,=[x for x in p['practical_options'] if x['operation']=='SUSPEND_WAGE_WORK' and x['world_request'].get('addressed_party_ref')==target]
                        return {'task':task,'practical_option_id':q['option_id']}
                    return {'task':task,'action':'WAIT'}
                if stage['inspect_notice']:
                    q,=[q for q in p['practical_options'] if q.get('operation')=='INSPECT' and q.get('world_request',{}).get('material_object_ref')==stage['inspect_notice']]
                    return {'task':task,'practical_option_id':q['option_id']}
                if stage['probe']:
                    rows=[q for q in p['practical_options'] if q.get('project_id') and q['operation']=='SING' and q.get('singing_course_context')]
                    rows=[q for q in rows if q['world_request'].get('addressed_party_ref') is None and q['world_request'].get('material_object_ref') is None]
                    observed[stage['probe']]=deepcopy(rows)
                    paid=[q for q in rows if q['singing_course_context']['kind']=='REMUNERATED_SINGING']
                    ordinary=[q for q in rows if q['singing_course_context']['kind']=='UNPAID_SINGING']
                    self.assertEqual(len(ordinary),1)
                    # Same controlled policy in every arm, both carrier orientations matter.
                    accepted=[q for q in paid+ordinary if any(x['course_orientation']=='APPROACH' for x in q.get('course_affective_organizations',[]) if x.get('basis',{}).get('singing_course_context')) and not any(x['course_orientation']=='WITHHOLD' for x in q.get('course_affective_organizations',[]))]
                    return {'task':task,'practical_option_id':accepted[0]['option_id']} if accepted else {'task':task,'action':'WAIT'}""")
rep("                if p['actor']['id']!='a':return {'task':task,'candidates':[]}","""                if p['actor']['id']!='a':return {'task':task,'candidates':[]}
                if stage['inspect_notice']:
                    qs=p.get('historically_possible_course_affect_revisions',[]);reconstitution_offers.extend(deepcopy(qs));reconstitution_candidates.append(deepcopy(p))
                    self.assertEqual(len(qs),2 if pressure=='sanction' and mode=='affect' else 0)
                    kinds={'paid':['REMUNERATED_SINGING'],'unpaid':['UNPAID_SINGING'],'both':['REMUNERATED_SINGING','UNPAID_SINGING'],'reverse':['UNPAID_SINGING','REMUNERATED_SINGING'],'missingissuer':['REMUNERATED_SINGING','UNPAID_SINGING'],'duplicate':['REMUNERATED_SINGING','REMUNERATED_SINGING']}.get(reconstitution,[])
                    if qs and kinds:
                        from um_sorok_organism.inference_handoffs import expand_development_decisions
                        field='historically_possible_course_affect_revisions';ds=[];cs=[]
                        for target in kinds:
                            q,=[q for q in qs if q['target_singing_course_context']['kind']==target];v={'affect_name':'changed practical valuation','personal_sense':'The encountered public statement can change how this course matters in relation to the other course.','course_orientation':'APPROACH' if target=='REMUNERATED_SINGING' else 'WITHHOLD'}
                            cs.append({'kind':'REVISE_ACTIVITY_AFFECT','basis':q,**v});ds.append({'offer':field,'index':qs.index(q),'construct':'COURSE_AFFECT_REVISION','augment':v})
                        if reconstitution=='duplicate':return {'task':task,'candidates':cs}
                        native=expand_development_decisions(p,{'task':'development','decisions':ds})
                        self.assertEqual(native['candidates'],cs);return native
                    return {'task':task,'candidates':[]}
                if stage['probe']:
                    probe_offers[stage['probe']]={'activity':deepcopy(p.get('historically_possible_activity_affects',[])), 'relation':deepcopy(p.get('historically_possible_reconstitutive_relation_revisions',[])), 'signs':deepcopy(p['experience']['perceived_cues'])}
                    return {'task':task,'candidates':[]}""")
rep("w['accounts']['music_venue']=.1 if mode=='shortfall' else 2.","w['accounts']['music_venue']=4.")
start=s.index("            self.assertEqual(r.step('a',requested_action='WORK')['status'],'BLOCKED')");end=s.index('    def test_paid_unpaid_declined_untrained_and_shortfall',start)
s=s[:start]+'''            from um_sorok_organism.expectation_afterlife import _affect_history,project_course_affect
            from um_sorok_organism.labor_dependency import work_permission
            from um_sorok_organism.types import digest
            from um_sorok_organism.development import InvalidDevelopment
            from unittest.mock import patch
            import um_sorok_organism.runtime as native
            def actor():return r.ledger.actor('a')[1]
            def world():return r.ledger.world()[1]
            def claim_count():return sum(q.get('worker')=='a' and q.get('contribution_operation')=='SING' for q in world()['material_claims'])
            def carriers(a):return {f['id']:(e,f) for e in a['expectations'] for f in e.get('affective_organizations',[]) if f.get('basis',{}).get('singing_course_context')}
            def orientation(a):return {f['basis']['singing_course_context']['kind']:project_course_affect(a,e,f)['course_orientation'] for e,f in carriers(a).values()}
            original=deepcopy(carriers(actor()));self.assertEqual(len(original),2);self.assertTrue(all(_affect_history(actor(),*row) for row in original.values()))
            original_orient=orientation(actor());self.assertEqual(original_orient,{'REMUNERATED_SINGING':'WITHHOLD','UNPAID_SINGING':'APPROACH'})
            start_money=world()['accounts']['a'];payer=world()['accounts']['music_venue'];start_claims=claim_count()
            stage.update(choice=None,affect_phase=None,sanction=True);sanc=r.step('b');stage['sanction']=False
            self.assertEqual((sanc['attempt'],sanc['status']),('SUSPEND_WAGE_WORK','PERFORMED'))
            self.assertEqual(world()['accounts']['music_venue'],payer-1.);self.assertEqual(world()['accounts']['a'],start_money)
            self.assertEqual(work_permission(world(),'a','home',operation='SING'),'EMPLOYER_SANCTION_PREVENTS_PAID_WORK')
            notice,=[n['id'] for n in world()['public_notices'] if n.get('public_terms')==['employment_suspension','income_access']];stage['inspect_notice']=notice
            prior=deepcopy((world(),r.ledger.actors(),r.ledger.events()));pre_digest=digest(prior)
            if reconstitution in ('missingissuer','duplicate'):
                orig=native.admit
                def missing(*a,**kw):return orig(*a,**{**kw,'issued_course_affect_revisions':kw['issued_course_affect_revisions'][:1]})
                from contextlib import nullcontext
                with (patch.object(native,'admit',missing) if reconstitution=='missingissuer' else nullcontext()):
                    with self.assertRaisesRegex(InvalidDevelopment,'COURSE_AFFECT_REVISION_UNQUALIFIED_HISTORY'):r.step('a')
                self.assertEqual((world(),r.ledger.actors(),r.ledger.events()),prior);self.assertTrue(r.verify()['valid']);return {'arm':reconstitution,'atomic_refusal':True,'pre':pre_digest}
            inspected=r.step('a');stage['inspect_notice']=None
            self.assertEqual((inspected['attempt'],inspected['status'],inspected['objective_outcome']),('INSPECT','PERFORMED','PUBLIC_NOTICE_INSPECTED'));self.assertEqual(len(reconstitution_offers),2)
            pay=reconstitution in ('paid','both','reverse');unpay=reconstitution in ('unpaid','both','reverse');expected={'REMUNERATED_SINGING':'APPROACH' if pay else 'WITHHOLD','UNPAID_SINGING':'WITHHOLD' if unpay else 'APPROACH'};self.assertEqual(orientation(actor()),expected)
            inspection_digest=digest({'world':world(),'body':actor()['body'],'others':{k:v for k,v in r.ledger.actors().items() if k!='a'}})
            revisions=[q for e in actor()['expectations'] for q in e.get('course_value_revisions',[])];self.assertEqual(len(revisions),int(pay)+int(unpay))
            cuts=[]
            if revisions:
                # Each target prefix is independent of the other's newly admitted revision.
                for rev in revisions:
                    cut=deepcopy(actor());kind=rev['basis']['target_singing_course_context']['kind'];e=next(e for e in cut['expectations'] if e['id']==rev['basis']['target_expectation_ref']);e['course_value_revisions']=[q for q in e['course_value_revisions'] if q['id']!=rev['id']];self.assertEqual(orientation(cut),{**expected,kind:original_orient[kind]});cuts.append('single_revision:'+kind)
                b=revisions[0]['basis']
                for key,field in [('notice_exposures','notice_exposure_ref'),('evidence_paths','event_ref'),('lived_genesis_episodes','event_ref'),('participation_history','event_ref')]:
                    cut=deepcopy(actor());v=b[field];cut[key]=[q for q in cut[key] if q.get('id' if key=='notice_exposures' else 'event' if key=='evidence_paths' else 'event_ref')!=v];self.assertEqual(orientation(cut),original_orient);cuts.append('common:'+key)
            stage['probe']='during';result=r.step('a');stage['probe']=None
            self.assertEqual((result['attempt'],result['status']),('WAIT' if unpay else 'SING','PERFORMED'));during=result['attempt'];self.assertEqual(claim_count(),start_claims);self.assertEqual(world()['accounts']['a'],start_money)
            self.assertFalse(any(q['singing_course_context']['kind']=='REMUNERATED_SINGING' for q in observed['during']))
            # Restore actual feasibility without forcing the learned response.
            r.background(5,[]);r.step('a',requested_action='REST');self.assertEqual(work_permission(world(),'a','home',operation='SING'),'QUALIFIED_WORK_CONTRACT_ACTIVE')
            snap=(r.ledger.world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(str(db),semantic=svc);self.assertEqual((r.ledger.world(),r.ledger.actors()),snap)
            before=world()['accounts']['a'];n=claim_count();stage['probe']='after';result=r.step('a');stage['probe']=None
            self.assertEqual((result['attempt'],result['status']),('SING' if pay or not unpay else 'WAIT','PERFORMED'));self.assertEqual(world()['accounts']['a']-before,.25 if pay else 0.);self.assertEqual(claim_count()-n,int(pay))
            self.assertEqual({q['singing_course_context']['kind']:[f['course_orientation'] for f in q['course_affective_organizations'] if f.get('basis',{}).get('singing_course_context')] for q in observed['after']},{k:[v] for k,v in expected.items()});self.assertEqual({k:v[1] for k,v in carriers(actor()).items()},{k:v[1] for k,v in original.items()});self.assertTrue(r.verify()['valid'])
            return {'arm':reconstitution,'pre':pre_digest,'inspection_world_body_others':inspection_digest,'revisions':len(revisions),'during':during,'after':result['attempt'],'wage':world()['accounts']['a']-before,'orientations':orientation(actor()),'cuts':cuts,'original_pair_unchanged':True}
        finally:r.close()
''' + s[end:]
ns={'__name__':'derived_pressure'};exec(compile(s,'<derived_pressure>','exec'),ns)
with tempfile.TemporaryDirectory() as d:
 rows=[ns['RemuneratedCulturalCourse']().arm(Path(d)/r,'affect','sanction',r) for r in ('decline','paid','unpaid','both','reverse','missingissuer','duplicate')]
 if len({r['pre'] for r in rows})!=1 or len({r['inspection_world_body_others'] for r in rows if 'inspection_world_body_others' in r})!=1:raise RuntimeError('matched world/body/others lost')
print(json.dumps(rows,sort_keys=True,indent=2))
