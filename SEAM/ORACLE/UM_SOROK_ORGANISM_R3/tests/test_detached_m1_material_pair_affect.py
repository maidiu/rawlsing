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
from um_sorok_organism.reflective_regulation import private_comparison_standing
from um_sorok_organism.types import canonical,digest
from um_sorok_organism.development import InvalidDevelopment
class Joined(unittest.TestCase):
 def arm(self,mode):
  ctl={'stage':'quiet','selected':{},'ref':None};secret='An optional private valuation of the difference between my two acquired material meanings.'
  def cb(task,p):
   stage=ctl['stage'];ref=ctl['ref']
   if task=='expression':self.assertNotIn(secret,canonical(p));return {'task':task,'surface':'Ordinary life.'}
   aid=p['actor']['id']
   if task=='actor_attempt':
    if aid=='father' and stage=='compare' and mode!='no_compare':
     rows=p.get('private_comparison_options',[]);q=[x for x in rows if 'material_investment_object' in x];self.assertEqual(len(q),2,rows)
     self.assertEqual({x['material_investment_object']['lived_context'] for x in q},{'home','workshop'});self.assertEqual({x['material_investment_object']['orientation'] for x in q},{'SUSTAIN','WITHHOLD'})
     if mode=='generic':q=[x for x in rows if x.get('affect_ref') is None and not any(k in x for k in ('material_investment_object','relation_object','lived_affect_object','affective_motif_object','private_motif_memory'))];self.assertEqual(len(q),2,q)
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
   if aid=='father' and stage=='compare' and mode!='no_compare':
    rec=p['actual_private_rehearsal_analyst_only'];self.assertTrue(rec);offers=[b for b in p.get('historically_possible_lived_affects',[]) if b.get('material_investment_objects')];self.assertEqual(len(offers),int(mode!='generic'),offers)
    if mode in ('both','value','forged'):
     b=deepcopy(offers[0]);self.assertEqual(len(b['material_investment_objects']),2)
     if mode=='forged':b['material_investment_objects'][0]['investment_ref']='forged'
     cs.append({'kind':'ACQUIRE_ACTIVITY_AFFECT','basis':b,'affect_name':'Ambivalence about a changing thing','personal_sense':secret,'course_orientation':'NO_DIRECT_TENDENCY'})
    if mode in ('both','graph'):
     cs.append({'kind':'ADD_FORM','form':{'id':'private-context-reconstitution','kind':'MEDIATOR','content':'A new relation to the prior home exploration','cues':['material_object'],'enables':[],'scope':{'locations':['home']},'access':'tacit'},'formation_basis':{'experience_ref':e['ref'],'cue_refs':[],'prior_episode_refs':[ctl['resituate_episode']],'source_form_refs':['home-exploration'],'private_comparison_ref':rec['id']},'source_links':[{'source_form_ref':'home-exploration','relation':'INHIBITS','direction':'FROM_NEW_FORM'}]})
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
    if mode=='forged':
     ctl['stage']='compare';ctl['selected']={}
     with self.assertRaisesRegex((ValueError,InvalidDevelopment),'LIVED_AFFECT_UNISSUED_HISTORY'):r.step('father')
     self.assertEqual(before,(r.ledger.world(),r.ledger.actors(),r.verify()['events']));print('RESULT',json.dumps({'mode':mode,'atomic':True},sort_keys=True));return
    act('father','WAIT','compare');formed=mode in ('both','value');graph=mode in ('both','graph');self.assertEqual(a()['material_investments'],before_inv);self.assertEqual(a()['projects'],before_projects)
    vals=[f for f in a()['forms'].values() if f.get('lived_affect',{}).get('basis',{}).get('material_investment_objects')];self.assertEqual(len(vals),int(formed));self.assertEqual('private-context-reconstitution' in a()['forms'],graph)
    if formed:
     self.assertTrue(lived_affect_standing(a(),vals[0]));
     for i in (0,1):
      bad=deepcopy(a());bad['material_investments'].pop(i);self.assertFalse(lived_affect_standing(bad,vals[0]));self.assertTrue(all(historical_form_standing(bad,bad['forms'][fid]) for fid in ('workshop-exploration','home-exploration')))
    if graph:self.assertTrue(historical_form_standing(a(),a()['forms']['private-context-reconstitution']))
    snap=(r.ledger.world(),r.ledger.actors());r.close();r=ConstitutiveRuntime(db,semantic=svc);self.assertEqual(snap,(r.ledger.world(),r.ledger.actors()))
    req('neighbor','CARRY_OBJECT',target='home',object_ref=ref);act('father','INSPECT','later','WAIT' if graph else 'INSPECT');req('father','TURN_OBJECT','BLOCKED',object_ref=ref);req('neighbor','TURN_OBJECT',object_ref=ref);self.assertTrue(r.verify()['valid']);self.assertAlmostEqual(sum(w()['accounts'].values()),total);self.assertNotIn(secret,canonical(w()));self.assertNotIn(secret,canonical(a('neighbor')));self.assertEqual(a()['material_investments'],before_inv)
    print('RESULT',json.dumps({'mode':mode,'pair_affect':formed,'new_graph':graph,'later':'WAIT' if graph else 'INSPECT','title':w()['material_objects'][ref]['owner'],'opening_world':opening_world,'opening_body':opening_body},sort_keys=True))
   finally:r.close()
 def test_attributed_compound_course(self):
  for mode in ('both', 'value', 'graph', 'abstain', 'generic', 'no_compare', 'forged'):
   with self.subTest(mode=mode):self.arm(mode)

if __name__=='__main__':
 for mode in sys.argv[1:] or ('both','value','graph','abstain','generic','no_compare','forged'):Joined().arm(mode)
