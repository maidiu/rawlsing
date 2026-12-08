#!/usr/bin/env python3
"""Construct a read-only, exact-version proposed compositional view of existing MINE.
No new database or runtime owner; no native state writes. Source declarations != proof.
"""
import argparse,ast,hashlib,json,sqlite3,struct,zipfile,pathlib,collections
H=lambda b:hashlib.sha256(b).hexdigest()
G=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
BASE='49a3a8e6fcba8194e00f1a35a16887df46fd3c25aa5245f9e18d260efb980da4'
R20='4c291f1b2f532a769e343a7ffbbde8d09ebdb436'
H48='37657fae8fef09c5c80bf657d355e903960e634e'
ARCHIVE='c393be1173db7d3c91fada675b328cf22a4bf65d51901774bffac8602d3be1b6'
P='SEAM/ORACLE/UM_SOROK_ORGANISM_R3/um_sorok_organism/'
def need(ok,msg):
 if not ok:raise ValueError(msg)
def decode(c,ref):
 d,t,n,r,e=c.execute('select digest,value_type,nbytes,recipe,external from nm_payload where id=?',(ref,)).fetchone();need(e is None,'EXTERNAL_PAYLOAD');b=[]
 for i in struct.unpack('<'+'I'*(len(r)//4),r):
  h,s,x=c.execute('select digest,nbytes,body from nm_chunk where id=?',(i,)).fetchone();need(len(x)==s and hashlib.sha256(x).digest()==h,'CHUNK_MISMATCH');b.append(x)
 b=b''.join(b);need(len(b)==n and hashlib.sha256(b).digest()==d,'PAYLOAD_MISMATCH');return json.loads(b),H(b)
def pin(c,i):
 row=c.execute('select v.version,v.grade,v.relation_type,v.payload,v.provenance,o.kind from org_head h join org_version_nm v on v.version=h.version join org_object o on o.id=h.object_id where h.object_id=?',(i,)).fetchone();need(row is not None,'UNKNOWN_NATIVE:'+i);v,g,t,p,pr,k=row;payload,digest=decode(c,p);prov,_=decode(c,pr)
 return {'id':i,'version':v,'grade':g,'relation_type':t,'kind':k,'payload_sha256':digest,'payload':payload,'provenance':prov}
def parts(c,v):
 rows=[dict(zip(('ordinal','endpoint_id','endpoint_version','native_reference','role','binding_grade'),r)) for r in c.execute('select ordinal,endpoint_id,endpoint_version,native_reference,role,binding_grade from org_participant where version=? order by ordinal',(v,))]
 for r in rows:
  if r['endpoint_version']:
   x=c.execute('select object_id from org_version_nm where version=?',(r['endpoint_version'],)).fetchone();need(x and x[0]==r['endpoint_id'],'NATIVE_PARTICIPANT_MISMATCH')
 return rows
# Deliberate first slice, not all 272 identities. Memberships overlap. Each relationship
# has a specific claim and a ceiling; no relevance-only all-to-all edges.
COMPLEXES={
 'ACQUISITION':('Historically acquired means and standing',['B21:child','HISTORICAL_CONSTITUTION:genesis','HISTORICAL_CONSTITUTION:genealogy','MINE_B27:objectified_sign_and_learned_reference','MINE_B36:institutional_signs_and_acquired_interpretive_means','MINE_B34:acquired_method_vs_compositional_hypothesis'],['historical_formation.py::historical_form_standing','historical_formation.py::qualify_formation','development.py::admit','reflective_regulation.py::qualify_nondeclarative_trace'],'Bounded origins, personally received signs and acquired means; actual generalized conceptual appropriation, not mere exposure, remains to be joined.'),
 'SITUATED':('Situated recruitment, inhibition and practical availability',['B16:recruitment','B17:orientation','MINE_B24:standing_conscious_field','MINE_B41:contextual_partition_and_higher_order_relations','MINE_B41:indirect_efficacy_and_source_qualification','MINE_B27:physical_access_distinct_from_attention_and_attribution'],['constitution.py::actor_access','constitution.py::compose','runtime.py::ConstitutiveRuntime._actor_plan','relational_metabolism.py::derive_relational_metabolism'],'Existing source-qualified conditional activity; co-available histories do not imply conscious recognition, and availability is not selection.'),
 'REFLEXIVE':('Private activity and access to acquired organization',['B18:private','B19:memory','MINE_B24:relation_object_higher_order','MINE_B41:contradiction_without_compulsory_self_explanation','GENERATIVE:private_operation_and_later_actual_behavior','B22_SPEAKABILITY:limited_tip_actual_new_meaning'],['reflective_regulation.py::offer_private_comparisons','reflective_regulation.py::perform_private_rehearsal','reflective_regulation.py::private_comparison_standing','reflective_regulation.py::private_product_memory_standing','historical_formation.py::reconstitutive_formation_standing'],'Private comparison, products and standing qualified at bounded source; full self-application and historically acquired defensive means are unresolved.'),
 'SYMBOLIC':('Symbolic reception, expression and generative acquisition',['B18:vocal','ACTUAL_COURSES:expression','MINE_B40:actual_lexical_occurrence_and_independent_receipt','MINE_B30:expression_occurrence_binding','MINE_B30:read_projection_and_actor_specific_generability','MINE_B25:deceptive_intent_vs_sincere_error','B22_SPEAKABILITY:strategic_actor_owned_expression'],['runtime.py::ConstitutiveRuntime.step','constitution.py::actor_access','development.py::admit'],'Actual utterance and personally received occurrence versus post-admission expression; productive articulation and actor-historically available conceptual means need causal tests.'),
 'AUTHORITY':('Material authority, dependency and distribution of consequences',['B07:join_legitimacy_to_objective_reproduction','B07:authority_absent_origin','MINE_B37:independent_harm_and_recipient_undergoing','MINE_B37:material_authority_resistance_and_alternative','ACTUAL_PROPERTY:dependence','WAGE:material_terms_and_household','REPRO:joined_contradictory_reproduction','MINE_B28:institutions_as_historically_reproduced_power'],['world.py::resolve','runtime.py::ConstitutiveRuntime.step','constitution.py::actor_access','relational_metabolism.py::possible_care_authority_revaluations'],'Material settlement and independent consequences distinct from legitimacy and consent; actual costs, alternatives, consequence insulation and durable critique need broader compounds.'),
 'RECONSTITUTION':('Historically consequential reconstitution and later exercise',['B16:generative','B18:affect','B20:motif','MINE_B35:distinct_valuation_and_opposed_affective_courses','MINE_B41:temporal_retention_refunction_and_opposed_courses','MINE_B43:recursive_fallible_expectation_and_material_revision','HISTORICAL_CONSTITUTION:ultimacy','RELATIONAL_POWERS:organization'],['historical_formation.py::qualify_formation','historical_formation.py::install_source_links','development.py::admit','constitution.py::compose','reflective_regulation.py::perform_private_rehearsal'],'New historical relations can alter later availability; no inference of wisdom, integration, correct interpretation or generality from bounded formation.')}
DIALECTICS={
 'RUH_DUNYA':'Historically living powers / independent material-social conditions',
 'ICEBERG_TIP':'Native historical organization / actual generative and symbolic activity',
 'IDENTIFICATION_ALIENATION':'Through-visibility / objectification of constitutive relation; neither guarantees emancipation',
 'DETERMINATION_GENERATIVITY':'Pressures and limits / production of historically new means and relations',
 'DEPENDENCY_SOVEREIGNTY':'Materially conditioned participation / power to transform conditions',
 'DOMINANT_RESIDUAL_EMERGENT':'Uneven longitudinal efficacy and changing recruitment of historical organizations',
 'ARTICULATION_ACTUALITY':'Fallible actor self-understanding / independently settled reality',
 'INTEGRATION_FRAGMENTATION':'Historically differentiated availability of own constitutive relations to own activity',
 'WISDOM_CLOSURE':'Critical self-application / acquired defense of constitutive identification',
 'FINITE_HORIZON':'Particular identifications / capacity to relativize and transform them without abolishing dependence'}
# source, target, type, status, bounded relation or required discriminator
RELATIONS=[
 ('ACQUISITION','SITUATED','SUPPLIES_ACQUIRED_MEANS','BOUNDED_EXISTING','Historical standing and scope govern which acquired formations can recruit; H48 later exercise after historical acquisition.'),
 ('SITUATED','REFLEXIVE','CONDITIONS_AVAILABILITY','BOUNDED_EXISTING','Current access, available operations and actual actor-local comparison offers qualify the private act; retained ancestry alone is insufficient.'),
 ('AUTHORITY','SITUATED','ESTABLISHES_MATERIAL_CONDITIONS','BOUNDED_EXISTING','Objective material settlement and access independently constrain actor activity; permission not desire.'),
 ('REFLEXIVE','RECONSTITUTION','SUPPLIES_HISTORICAL_PRODUCT','BOUNDED_EXISTING','Actual performed comparison may ground optional admitted formation; no fabricated future comparison receipt.'),
 ('RECONSTITUTION','SITUATED','TRANSFORMS_FUTURE_RECRUITMENT','BOUNDED_EXISTING','H48 differentiated private comparison/access and later activity; new form must retain exact source ancestry.'),
 ('SYMBOLIC','ACQUISITION','SUPPLIES_RECEIVED_SIGN','BOUNDED_EXISTING','Actual selected address and personally received sign may qualify historical memory; exposure does not entail appropriation.'),
 ('SITUATED','SYMBOLIC','CONDITIONS_ACTUAL_EXERCISE','BOUNDED_EXISTING','Selected speech and actual lexical settlement differ from after-the-fact expression.'),
 ('SYMBOLIC','RECONSTITUTION','PRODUCTIVE_ARTICULATION','REQUIRED_JOIN','Test own actual articulation producing a previously unavailable distinction, followed by optional appropriation; not just generated description.'),
 ('AUTHORITY','REFLEXIVE','CONDITIONS_SELF_IMPLICATING_INQUIRY','REQUIRED_JOIN','Vary actual costs of recognizing own domination and independently available material alternatives; do not infer defensiveness from dependence.'),
 ('RECONSTITUTION','AUTHORITY','TRANSFORMS_MATERIAL_RELATION','REQUIRED_JOIN','After acknowledgment and qualified reconstitution independently exercise actual repair, restitution, refusal or renewal; no moral efficacy inferred from words.'),
 ('REFLEXIVE','ACQUISITION','PRODUCES_REUSABLE_MEANS','REQUIRED_JOIN','Test historical acquisition of critical or defensive procedures, then changed later exercise and cost; no token-only proxy.'),
 ('ACQUISITION','SYMBOLIC','QUALIFIES_GENERATIVE_RESOURCES','REQUIRED_JOIN','Distinguish actual cultural exposure, conceptual acquisition, self-application and novel symbolic production; model apparatus intelligence not actor intelligence.')]
MATRIX=[
 ('AUTHORITY','RUH_DUNYA','Independent objective conditions and personally received effects are distinct.','BOUNDED_EXISTING'),
 ('SITUATED','ICEBERG_TIP','Composition constrains actual semantic selection without prefiguring it.','BOUNDED_EXISTING'),
 ('REFLEXIVE','ICEBERG_TIP','Actual private products may be retained and later compared; focal process not model identity.','BOUNDED_EXISTING'),
 ('ACQUISITION','DETERMINATION_GENERATIVITY','Qualified acquired means enable later activities; novel conceptual powers require stronger witness.','BOUNDED_EXISTING'),
 ('RECONSTITUTION','DETERMINATION_GENERATIVITY','Optional new graph form can change later practical availability.','BOUNDED_EXISTING'),
 ('AUTHORITY','DEPENDENCY_SOVEREIGNTY','Material alternatives, permissions and practical action distinct; general liberation not inferred.','BOUNDED_EXISTING'),
 ('RECONSTITUTION','DOMINANT_RESIDUAL_EMERGENT','Retained historical organizations may become differently recruited; longitudinal dominance not yet qualified.','REQUIRED_JOIN'),
 ('SYMBOLIC','ARTICULATION_ACTUALITY','Actual utterance is not truth; post-event expression distinct from productive symbolic act.','BOUNDED_EXISTING'),
 ('REFLEXIVE','IDENTIFICATION_ALIENATION','External judgment versus own implicated relation as object must be distinguished through actual history.','REQUIRED_JOIN'),
 ('REFLEXIVE','INTEGRATION_FRAGMENTATION','Test concurrent access, own application and continued optionality, not global integration score.','REQUIRED_JOIN'),
 ('REFLEXIVE','WISDOM_CLOSURE','The same acquired means can be exercised toward revision or rationalization; compare actual subsequent courses.','REQUIRED_JOIN'),
 ('RECONSTITUTION','FINITE_HORIZON','Repeatedly relativize own and oppositional identifications via actual consequences without predetermined destination.','REQUIRED_JOIN'),
 ('ACQUISITION','WISDOM_CLOSURE','Acquisition and exercise of defensive intelligence can deepen closure independently of skill.','REQUIRED_JOIN'),
 ('AUTHORITY','INTEGRATION_FRAGMENTATION','Actual consequence distribution, support and dependency can condition continued availability.','REQUIRED_JOIN'),
 ('SYMBOLIC','INTEGRATION_FRAGMENTATION','Inadequate historically available language can coexist with emerging organization; no imposed clinical interpretation.','REQUIRED_JOIN')]
EXISTING={'ACQUISITION':['ACTUAL-REL:R87:B67_PARENT_ENTRANCE:positioned_world_and_fictional_abduction','ACTUAL-REL:R87:B73:cultural_practical_genesis'],'SITUATED':['ACTUAL-REL:R87:B72:available_not_recruited'],'REFLEXIVE':['ACTUAL-REL:R87:B72:affective_object_and_course'],'SYMBOLIC':['ACTUAL-REL:R87:B72:expressive_actuality_and_opacity','ACTUAL-REL:R87:B72:conversational_selectivity'],'AUTHORITY':['ACTUAL-REL:R87:B70:institutional_power_and_public_receipt'],'RECONSTITUTION':['ACTUAL-REL:R87:B68_SEMANTIC_FORMATION:json_orientation_to_recruitment']}
def build(db,archive):
 need(H(db.read_bytes())==BASE,'STALE_NATIVE_BASE');need(H(archive.read_bytes())==ARCHIVE,'WRONG_H48_ARCHIVE');c=sqlite3.connect('file:'+str(db.resolve())+'?mode=ro',uri=True);need(c.execute('pragma integrity_check').fetchone()==('ok',) and not c.execute('pragma foreign_key_check').fetchall(),'INTEGRITY');z=zipfile.ZipFile(archive);m=json.loads(z.read('H48_MANIFEST.json'));need(m['head']==H48,'OWNER_CUT');lock={x['path']:x for x in m['projection']};native={};owner={};nodes={};edges=[]
 def np(i):
  if i not in native:
   n=pin(c,i);n['participants']=parts(c,n['version']);native[i]=n
  return i
 def add_edge(a,b,t,g,claim):edges.append({'from':a,'to':b,'type':t,'qualification':g,'claim':claim})
 for key,(title,ts,ss,limit) in COMPLEXES.items():
  nodes[key]={'kind':'candidate_compound_view','title':title,'limit':limit,'authority':'PROPOSED_NOT_RECEIVED'}
  for t in ts:
   i=np('TRANSFORMATION:R87:'+t);add_edge(key,i,'RECRUITS_EXISTING_TRANSFORMATION','NATIVE_EXACT_CURRENT_PIN','Existing residual is relevant to this specific complex; not a constituent implementation or completion claim.')
  for i in EXISTING[key]:add_edge(key,np(i),'REUSES_EXISTING_FUNCTIONAL_COMPLEX','NATIVE_EXACT_CURRENT_PIN','Existing native complex retained with original historical source and grade.')
  for s in ss:
   file,symbol=s.split('::');path=P+file;blob=z.read('source/'+path);q=lock[path];need(H(blob)==q['sha256'] and G(blob)==q['sha'],'SOURCE_LOCK:'+path);tree=ast.parse(blob);cur=tree
   for segment in symbol.split('.'):
    hits=[x for x in cur.body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and x.name==segment];need(len(hits)==1,'SYMBOL:'+s);cur=hits[0]
   sid='OWNER:H48:'+path+'::'+symbol
   if sid not in owner:
    owner[sid]={'cut':H48,'path':path,'symbol':symbol,'git_blob':q['sha'],'sha256':q['sha256'],'lines':[cur.lineno,cur.end_lineno],'source_slice_sha256':H(b'\n'.join(blob.splitlines()[cur.lineno-1:cur.end_lineno])),'qualification':'SOURCE_DEFINITION_VERIFIED_NOT_REACHABILITY'}
    historical='ACTUAL:'+path+'::'+symbol
    if c.execute('select 1 from org_head where object_id=?',(historical,)).fetchone():add_edge(sid,np(historical),'SAME_NAMED_HISTORICAL_SURFACE','NAME_AND_PATH_CORRESPONDENCE_NOT_EQUIVALENCE','R87 native definition versus authenticated H48 owner definition; exact different versions, not proof of unchanged semantics.')
   add_edge(key,sid,'CONSTITUENT_SOURCE_SURFACE','SOURCE_INSPECTED_CANDIDATE','Exact owner symbol is a relevant implementation surface. Actual complete call/consumer join requires evidence.')
 for d,label in DIALECTICS.items():nodes[d]={'kind':'theoretical_dialectic','title':label,'authority':'ANALYTICAL_NOT_RUNTIME'}
 for a,b,t,g,claim in RELATIONS:add_edge(a,b,t,g,claim)
 for a,b,claim,g in MATRIX:add_edge(a,b,'DIALECTICAL_SIGNIFICANCE',g,claim)
 # connect exact front membership without rebinding historical member pins.
 fronts={}
 for i,v,p in c.execute("select h.object_id,h.version,v.payload from org_head h join org_version_nm v on v.version=h.version where h.object_id like 'REL:R87:G4_A62_FRONT:%:FULL_CONTEXT' order by h.object_id"):
  payload,_=decode(c,p);members=payload['exact_member_versions'];fronts[i]={'version':v,'title':payload.get('title',i),'original_member_count':len(members),'selected_members':{k:p for k,p in members.items() if k in native}}
  for k,p in fronts[i]['selected_members'].items():need(c.execute('select object_id from org_version_nm where version=?',(p,)).fetchone()==(k,),'FRONT_PIN_MISMATCH')
 allids=set(nodes)|set(native)|set(owner);need(all(e['from'] in allids and e['to'] in allids for e in edges),'DANGLING_EDGE');need(len({(e['from'],e['to'],e['type']) for e in edges})==len(edges),'DUPLICATE_EDGE');need(H(db.read_bytes())==BASE,'NATIVE_MUTATED')
 c.close();z.close()
 return {'schema':'NAHAG_COMPOSITION_VIEW_R1','native_head':R20,'native_db_sha256':BASE,'owner_archive_sha256':ARCHIVE,'owner_cut':H48,'owner_m2_parent':m['m2'],'scope':'First bounded read-only compositional view; not new master inventory, native CAS, authority, completeness, owner integration or empirical claim. Historical R87 source pins and H48 owner source distinct. BOUNDED_EXISTING cross-complex relationships derive from pinned existing mechanisms and evidence, not newly executed global joins.','nodes':nodes,'native':native,'owner_sources':owner,'edges':edges,'front_membership_projection':fronts}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('db',type=pathlib.Path);p.add_argument('owner_zip',type=pathlib.Path);p.add_argument('out',type=pathlib.Path);a=p.parse_args();x=build(a.db,a.owner_zip);a.out.write_text(json.dumps(x,indent=2,ensure_ascii=False,sort_keys=True)+'\n');print('built',len(x['nodes']),len(x['native']),len(x['owner_sources']),len(x['edges']),collections.Counter(e['qualification'] for e in x['edges']))
