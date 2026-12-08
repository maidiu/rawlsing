"""Same enduring artifact, independently situated private meanings and recursive valuation."""
import tempfile,json,unittest,sys
from pathlib import Path
from copy import deepcopy
from test_h49_m2_title_succession import fixture,produced,FORM,OFFER,ACCEPT
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
from um_sorok_organism.historical_productive_reciprocity import reciprocal_basis_standing,TITLE_KIND,RESITUATED_TITLE_KIND
from um_sorok_organism.expectation_afterlife import lived_affect_standing
from um_sorok_organism.historical_formation import historical_form_standing
from um_sorok_organism.reflective_regulation import private_comparison_standing,private_lived_affect_memory_witness
from um_sorok_organism.types import canonical,digest
from um_sorok_organism.development import InvalidDevelopment
class PrivateAffectAccess(unittest.TestCase):
 def arm(self,mode,cross_setting=False):
  ctl={'stage':'quiet','selected':{},'ref':None};secret='An optional private valuation of the difference between my two acquired material meanings.'
  def cb(task,p):
   stage=ctl['stage'];ref=ctl['ref']
   if task=='expression':self.assertNotIn(secret,canonical(p));return {'task':task,'surface':'Ordinary life.'}
   aid=p['actor']['id']
   if task=='actor_attempt':
    if aid=='father' and stage in ('second','after'):
     rows=p.get('private_comparison_options',[]);typed=[x for x in rows if 'private_lived_affect_memory' in x];ctl['second_options']=len(typed)
     self.assertEqual(len(typed),int(stage=='second' or mode in ('restore','no_loss')),typed)
     if typed:self.assertEqual([x for x in rows if x['memory_ref']==typed[0]['memory_ref']],typed,'private-origin memory has no generic alias')
     if not typed:return {'task':task,'action':'WAIT'}
     companion=[x for x in rows if x.get('remembered_content_hypothesis')=='Earlier workshop inspection' and x.get('affect_ref') is None and not any(k in x for k in ('material_investment_object','relation_object','lived_affect_object','affective_motif_object','private_motif_memory','private_lived_affect_memory'))];self.assertEqual(len(companion),1)
     return {'task':task,'action':'WAIT','private_rehearsal_id':typed[0]['rehearsal_id'],'private_rehearsal_companion_id':companion[0]['rehearsal_id'],'private_rehearsal_content':'Reconsider my earlier private affect.'}
    if aid=='father' and stage in ('compare','renew'):
     rows=p.get('private_comparison_options',[]);q=[x for x in rows if 'material_investment_object' in x];self.assertEqual(len(q),2,rows)
     self.assertEqual({x['material_investment_object']['lived_context'] for x in q},{'home','workshop'});self.assertEqual({x['material_investment_object']['orientation'] for x in q},{'SUSTAIN','WITHHOLD'})
     if stage=='renew' and mode=='wrong_sources':q=[x for x in rows if x.get('affect_ref') is None and not any(k in x for k in ('material_investment_object','relation_object','lived_affect_object','affective_motif_object','private_motif_memory'))];self.assertEqual(len(q),2,q)
     return {'task':task,'action':'WAIT','private_rehearsal_id':q[0]['rehearsal_id'],'private_rehearsal_companion_id':q[1]['rehearsal_id'],'private_rehearsal_content':secret}
    op=ctl['selected'].get(aid,'WAIT');rows=[q for q in p['practical_options'] if q['operation']==op and q.get('world_request',{}).get('material_object_ref')==ref and q.get('project_id') is None]
    if op in (OFFER,ACCEPT):rows=[q for q in rows if q['world_request'].get('addressed_party_ref')==('neighbor' if aid=='father' else 'father')]
    if stage=='later' and aid=='father':
     active={x['id'] for x in p['situated']['recruited']};ctl['active']=sorted(active)
     if 'home-exploration' not in active:rows=[]
    if rows:self.assertEqual(len(rows),1,(aid,stage,rows));return {'task':task,'practical_option_id':rows[0]['option_id']}
    return {'task':task,'action':'WAIT'}
   self.assertEqual(task,'development');e=p['experience'];cs=[]
   if aid=='father' and stage in ('initial','resituate') and e.get('own_action')=='INSPECT' and e['status']=='PERFORMED':
    kind=TITLE_KIND if stage=='initial' else RESITUATED_TITLE_KIND
    offers=[b for b in p.get('historically_possible_reciprocal_material_meanings',[]) if b.get('historical_relation_kind')==kind];b,=offers
    cs=[{'kind':'INVEST_MATERIAL_OBJECT','material_object_ref':ref,'reciprocal_material_basis_ref':b['basis_ref'],'orientation':'SUSTAIN' if stage=='initial' else 'WITHHOLD','personal_meaning':'Earlier workshop significance' if stage=='initial' else 'Distinct home significance'}, {'kind':'MEMORY','content':'Earlier workshop inspection' if stage=='initial' else 'Later home inspection','cue_terms':['material_object']}]
    cues=[q['id'] for q in e['perceived_cues'] if q.get('kind')=='performed_inspect' and q.get('source_actor')==aid];self.assertEqual(len(cues),1)
    ep,=[q for q in p['recent_personally_lived_genesis_witnesses_analyst_only'] if q['experience_ref']==e['ref']];ctl[stage+'_episode']=ep['id']
    fid='workshop-exploration' if stage=='initial' else 'home-exploration'
    cs.append({'kind':'ADD_FORM','form':{'id':fid,'kind':'MEDIATOR','content':'Explore this material situation','cues':['material_object'],'enables':['INSPECT'],'scope':{'locations':[e['location']]},'access':'tacit'},'formation_basis':{'experience_ref':e['ref'],'cue_refs':cues,'prior_episode_refs':[],'source_form_refs':[]}})
   if aid=='father' and stage=='compare':
    rec=p['actual_private_rehearsal_analyst_only'];self.assertTrue(rec);offers=[b for b in p.get('historically_possible_lived_affects',[]) if b.get('material_investment_objects')];self.assertEqual(len(offers),1,offers)
    b=offers[0];self.assertEqual(len(b['material_investment_objects']),2)
    cs.append({'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,'affect_name':'Ambivalence about a changing thing','personal_sense':secret,'course_orientation':'NO_DIRECT_TENDENCY'})
    if mode!='no_memory':
     mb=deepcopy(b)
     if mode=='forge_memory':mb['location']='forged'
     cs.append({'kind':'MEMORY','content':'My earlier private affective activity','cue_terms':[],'private_lived_affect_memory_basis':mb})
   if aid=='father' and stage in ('second','after') and (stage=='second' or mode in ('restore','no_loss')):
    af=[b for b in p.get('historically_possible_lived_affects',[]) if b.get('object_affect_ref')==ctl['parent'] and b['source_kind']=='PRIVATE_COMPARISON'];self.assertEqual(len(af),1,af)
    if True:cs.append({'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':af[0],'affect_name':'Affective reconsideration','personal_sense':'A further personally hypothesized sense of that earlier affect.','course_orientation':'APPROACH'})
   if aid=='father' and stage=='second' and mode!='no_loss':
    losses=[b for b in p.get('historically_possible_memory_access_decreases',[]) if b['basis'].get('private_affect_origin_digest')]
    self.assertEqual(len(losses),1,losses);cs.append(losses[0])
   if aid=='father' and stage=='renew':
    offers=[b for b in p.get('historically_possible_memory_reaccess',[]) if b['basis'].get('private_affect_origin_digest')]
    self.assertEqual(len(offers),int(mode in ('restore','decline','forge')),offers)
    if mode in ('restore','forge'):
     opt=deepcopy(offers[0]);
     if mode=='forge':opt['basis']['current_receipt_digest']='forged'
     cs.append(opt)
   if aid=='father' and stage=='later' and mode=='recursive_external':
    self.assertIn(ctl['child'],ctl['active']);af=[b for b in p.get('historically_possible_lived_affects',[]) if b.get('object_affect_ref')==ctl['child'] and b['source_kind']=='RECEIVED_SIGN'];self.assertEqual(len(af),1,af)
    cs.append({'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':af[0],'affect_name':'Further material encounter','personal_sense':'New affect on an actually returned material thing.','course_orientation':'NO_DIRECT_TENDENCY'})
   return {'task':task,'candidates':cs}
  with tempfile.TemporaryDirectory() as d:
   db=str(Path(d)/'w');svc=ValidatingSemanticService(CallbackLLMProvider(cb));r=ConstitutiveRuntime(db,semantic=svc)
   def w():return r.ledger.world()[1]
   def a(who='father'):return r.ledger.actor(who)[1]
   def act(who,op,stage='quiet',expected=None):
    ctl['stage']=stage;ctl['selected']={who:op};x=r.step(who);self.assertEqual((x['attempt'],x['status']),(expected or op,'PERFORMED'),(mode,stage,x));return x
   def req(who,op,status='PERFORMED',**kw):
    ctl['stage']='quiet';x=r.step(who,requested_action=op,**kw);self.assertEqual((x['attempt'],x['status']),(op,status),x);return x
   try:
    world,people=fixture();total=sum(world['accounts'].values());r.ledger.initialize(world,people);req('father','MAKE_OBJECT',object_ref=FORM);ref=produced(r);ctl['ref']=ref;req('father','MARK_OBJECT',target='circle',object_ref=ref);act('father','INSPECT');act('neighbor','INSPECT');act('father',OFFER);act('neighbor',ACCEPT);act('father','INSPECT','initial');req('neighbor','CARRY_OBJECT',target='home',object_ref=ref);req('father','MOVE',object_ref='home');act('father','INSPECT','resituate');self.assertEqual(len(a()['material_investments']),2)
    req('neighbor','CARRY_OBJECT',target='workshop',object_ref=ref);self.assertEqual(w()['material_objects'][ref]['location'],'workshop');self.assertEqual(a()['location'],'home')
    before_inv=deepcopy(a()['material_investments']);before_projects=deepcopy(a()['projects']);before=(r.ledger.world(),r.ledger.actors(),r.verify()['events']);opening_world=digest(w());opening_body=digest(a()['body'])
    if mode=='forge_memory':
     ctl['stage']='compare';ctl['selected']={}
     with self.assertRaisesRegex((ValueError,InvalidDevelopment),'PRIVATE_LIVED_AFFECT_MEMORY_UNQUALIFIED'):r.step('father')
     self.assertEqual(before,(r.ledger.world(),r.ledger.actors(),r.verify()['events']));print('RESULT',json.dumps({'mode':mode,'atomic':True},sort_keys=True));return
    act('father','WAIT','compare');self.assertEqual(a()['material_investments'],before_inv);self.assertEqual(a()['projects'],before_projects)
    vals=[f for f in a()['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('material_investment_objects')];parent,=vals;ctl['parent']=parent['id'];self.assertTrue(lived_affect_standing(a(),parent))
    ms=[m for m in a()['memories'] if m.get('private_lived_affect_memory')];self.assertEqual(len(ms),int(mode!='no_memory'))
    if ms:
     m=ms[0];self.assertEqual(m['cue_terms'],[]);self.assertEqual(private_lived_affect_memory_witness(a(),m,parent['id']),m['private_lived_affect_memory'])
    snap=(r.ledger.world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(db,semantic=svc);self.assertEqual(snap,(r.ledger.world(),r.ledger.actors()))
    act('father','WAIT','second');formed=True;children=[f for f in a()['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('object_affect_ref')==parent['id']];self.assertEqual(len(children),int(formed));self.assertTrue(lived_affect_standing(a(),parent));self.assertEqual(a()['material_investments'],before_inv)
    if formed:
     child,=children;ctl['child']=child['id'];self.assertEqual(child['lived_affect']['depth'],2);self.assertTrue(lived_affect_standing(a(),child));bad=deepcopy(a());bad['memories']=[m for m in bad['memories'] if not m.get('private_lived_affect_memory')];self.assertFalse(lived_affect_standing(bad,child));self.assertTrue(lived_affect_standing(bad,parent));bad=deepcopy(a());bad['material_investments'].pop();self.assertFalse(lived_affect_standing(bad,child));self.assertFalse(lived_affect_standing(bad,parent))
    def remembered():return next(m for m in a()['memories'] if m.get('private_lived_affect_memory'))
    self.assertEqual(remembered()['status'],'ACTOR_ACCESSIBLE' if mode=='no_loss' else 'ACTOR_INACCESSIBLE')
    self.assertTrue(lived_affect_standing(a(),parent));self.assertTrue(lived_affect_standing(a(),child))
    # Retained history and earlier descendant remain operative even while access is lost.
    snap=(r.ledger.world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(db,semantic=svc);self.assertEqual(snap,(r.ledger.world(),r.ledger.actors()))
    if cross_setting:req('father','MOVE',object_ref='workshop')
    if mode=='forge':
     ctl['stage']='renew';before=(r.ledger.world(),r.ledger.actors(),r.verify()['events'])
     with self.assertRaisesRegex((ValueError,InvalidDevelopment),'MEMORY_ACCESS_RESTORE_UNQUALIFIED_HISTORY'):r.step('father')
     self.assertEqual(before,(r.ledger.world(),r.ledger.actors(),r.verify()['events']));return
    if mode!='loss_only':act('father','WAIT','renew')
    self.assertEqual(remembered()['status'],'ACTOR_ACCESSIBLE' if mode in ('restore','no_loss') else 'ACTOR_INACCESSIBLE')
    self.assertTrue(lived_affect_standing(a(),child))
    before_count=len(a()['forms']);act('father','WAIT','after');new_count=len(a()['forms']);self.assertEqual(new_count-before_count,int(mode in ('restore','no_loss')))
    if mode=='restore':
     new_affects=[f for f in a()['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('object_affect_ref')==parent['id'] and f['id']!=child['id']];late,=new_affects
     bad=deepcopy(a());rr=remembered()['accessibility_transitions'][-1]['event_ref'];bad['evidence_paths']=[p for p in bad['evidence_paths'] if p.get('event')!=rr]
     self.assertTrue(lived_affect_standing(bad,parent));self.assertTrue(lived_affect_standing(bad,child));self.assertFalse(lived_affect_standing(bad,late))
    if cross_setting:req('father','MOVE',object_ref='home')
    req('neighbor','CARRY_OBJECT',target='home',object_ref=ref);act('father','INSPECT','later');req('father','TURN_OBJECT','BLOCKED',object_ref=ref);req('neighbor','TURN_OBJECT',object_ref=ref);self.assertTrue(r.verify()['valid']);self.assertAlmostEqual(sum(w()['accounts'].values()),total);self.assertNotIn(secret,canonical(w()));self.assertNotIn(secret,canonical(a('neighbor')));self.assertEqual(a()['material_investments'],before_inv)
    later=[f for f in a()['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('object_affect_ref')==ctl.get('child') and ctl.get('child')];self.assertEqual(len(later),int(mode=='recursive_external'))
    if later:self.assertEqual(later[0]['lived_affect']['depth'],3);self.assertTrue(lived_affect_standing(a(),later[0]))
    print('RESULT',json.dumps({'mode':mode,'cross_setting':cross_setting,'memory':bool(ms),'depth2':formed,'depth3':bool(later),'later':'INSPECT','title':w()['material_objects'][ref]['owner'],'opening_world':opening_world,'opening_body':opening_body},sort_keys=True))
   finally:r.close()
 def test_attributed_compound_course(self):
  for mode in ('restore','decline','wrong_sources','loss_only','no_loss','forge'):
   with self.subTest(mode=mode):self.arm(mode)

 def test_cross_setting_affective_reconstitution(self):
  for mode in ('restore','decline','wrong_sources','forge'):
   with self.subTest(mode=mode):self.arm(mode,cross_setting=True)

if __name__=='__main__':unittest.main()
