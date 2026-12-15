"""Authenticate MINE-B23/B24 original rows, retain independent overlap judgments and exact B22 successor ancestry. No organism edits."""
import json,os,zipfile
from pathlib import Path
from collections import Counter
from neighbor_mine import require,sha,blob,GIT_ROOT
from neighbor_mine_org import digest
from neighbor_mine_broad_r87 import CUT
LOCKS=[
 {'id':'B23','name':'NEIGHBOR_MINE_B23_EVIDENCE.zip','sha':'b2c1af3d1c8b79f44711f38466383980b8d06154c5865f10b13a64278b10105c','manifest':'15afa25236502225d467342cd42ad723a5ec44f92c9786c039b7e292462e0465','delta':'9fb811441ddad3d1032735590912664546c1714b3dbbcb7f35a97ab40d57fb69','cut':'dc32512761301cd6ea6fbf6d7b1b9825ba9ba654','report':'B23_BREADTH_FIRST_IMPLEMENTATION_ASSESSMENT.md','blob':'aef5f48eac0b3ed09c90c3c14212876ebce14e19'},
 {'id':'B24','name':'NEIGHBOR_MINE_B24_EVIDENCE.zip','sha':'04cf0a678814ac81974f17e81a484456329409d9938b2e1c3ac7f78fb23eaeb9','manifest':'7b448b0b15b24c03b9cd5adbb3a997e50e511c37d5d7eb63c1a405db611918ab','delta':'4b72d3cda26a6c67518fc8156e25dfd96a7678952b738a6b5cc23ff5f03ac44e','missing':'5fc90e79248884d66dc3d15b6ab4073a3024c3cc8454472f0bae6a8819b68d40','cut':'cf405656f45ea350a5403ea1c228fc6df0d2b59d','report':'B24_BREADTH_FIRST_PSYCHIC_ARCHITECTURE_AND_MISSING_ROUTES.md','blob':'200714f85e3b057439ecff94b010886cce21db85'}]
MOVED={'ACTUAL-REL:R87:'+i for i in ['B20:formal_control_after_enforcement_expiry','B20:withdrawn_labor_earned_relief','B21:particular_care_pledge_discharge','B21:joint_motif_third_form_care','B21:object_custody_unrepresented']}
def explicit(g):
 p={};versions={v[0]:v for v in g.versions}
 for i,v in g.head.items():
  row=versions[v]
  if row[3]!='required_actual_correspondence':continue
  d=json.loads(row[5]);native=d.get('effective_demand',{});e=native.get('native_id') if isinstance(native,dict) else None;grade=d.get('constructional_disposition')
  if grade and g.objects.get(e)=='source_requirement':p.setdefault(e,set()).add(grade)
 return p

def authenticated(bundle,l):
 n=l['id'];p=Path(os.environ.get('NM_'+n+'_EVIDENCE',str(bundle.parent/'intake'/l['name'])));require(sha(p.read_bytes())==l['sha'],'BREADTH3_ARCHIVE:'+n)
 with zipfile.ZipFile(p) as z:
  raw=z.read(n+'_MANIFEST.json');require(sha(raw)==l['manifest'] and z.testzip() is None,'BREADTH3_MANIFEST:'+n);m=json.loads(raw);manifest=m.get('payloads',m.get('files'));require(set(z.namelist())==set(manifest)|{n+'_MANIFEST.json'},'BREADTH3_ARCHIVE_SCOPE:'+n)
  for f,x in manifest.items():raw=z.read(f);require(sha(raw)==x['sha256'] and len(raw)==x['bytes'],'BREADTH3_PAYLOAD:'+f)
  out=[]
  for suffix,key in [('_delta.json','delta')]+([('_missing_routes_delta.json','missing')] if n=='B24' else []):
   raw=z.read(n+suffix);require(sha(raw)==l[key],'BREADTH3_DELTA:'+n);out.append((key,json.loads(raw)))
  return out

def replay(g,l,key,d):
 n=l['id'];require(d['actual_cut']==CUT,'BREADTH3_ACTUAL_CUT');rows=d['rows'];kinds=dict(rows['org_object']);heads=dict(rows['org_head']);orig={v[0]:v for v in rows['org_version']};vv={v[0]:v for v in g.versions};members={}
 for v,*p in rows['org_participant']:members.setdefault(v,[]).append(p)
 require(len(kinds)==len(heads)==len(orig),'BREADTH3_OBJECT_SCOPE');moves={}
 for i,v in d['expected_before_versions'].items():
  current=g.head.get(i);require(current is not None,'BREADTH3_BEFORE_MISSING:'+i)
  if current!=v:
   require(n=='B23' and i in MOVED and v in vv and vv[v][1]==i,'BREADTH3_BEFORE_SCOPE:'+i);q=current
   while q is not None and q!=v:q=vv[q][2]
   require(q==v,'BREADTH3_BEFORE_ANCESTRY:'+i);moves[i]=[v,current]
 require(set(moves)==(MOVED if n=='B23' else set()),'BREADTH3_EXPECTED_MOVED_ROOTS')
 mapping={};versions={};ct=Counter();rebases=[];overlap=[]
 for v,i,old,t,grade,payload,prov in rows['org_version']:
  pp=sorted(members.get(v,[]));obj=json.loads(payload);refs=json.loads(prov);kind=kinds[i]
  require(old is None and heads[i]==v and [a[0] for a in pp]==list(range(len(pp))) and digest([i,kind,None,t,grade,obj,refs,[tuple(a[1:]) for a in pp]])==v,'BREADTH3_ORIGINAL_VERSION:'+i)
  for _,ep,ev,native,role,bg in pp:
   require(ep==native and bg=='EXACT_PROJECTED_VERSION' and (heads.get(ep) or d['expected_before_versions'].get(ep))==ev,'BREADTH3_ORIGINAL_ENDPOINT:'+i+':'+native)
  dest=i
  if i in g.objects:
   require(n=='B23' and kind=='comparison' and i.startswith('CORRESPONDENCE:R87:BROAD_FIRST_PASS:'),'BREADTH3_UNAUTHORIZED_COLLISION:'+i)
   dest=i.replace('BROAD_FIRST_PASS:','MINE_B23_INDEPENDENT_FIRST_PASS:',1);require(dest not in g.objects,'BREADTH3_INDEPENDENT_ID');overlap.append(i)
  participants=[];changes=[]
  for _,ep,ev,native,role,bg in pp:
   target=mapping.get(ep,ep);new=g.head.get(target);require(new is not None,'BREADTH3_ORDER:'+ep)
   if target!=ep or ev!=new:
    require((ep in moves and moves[ep]==[ev,new]) or (ep in mapping and versions.get(ep)==[ev,new]),'BREADTH3_ENDPOINT_REBIND:'+ep);changes.append([ep,ev,target,new])
   participants.append((target,role,True))
  if dest!=i or changes:
   original={'original_id':i,'original_version':v,'original_archive_sha256':l['sha'],'original_delta_sha256':l[key],'cut':l['cut'],'path':GIT_ROOT+'NEIGHBOR-MINE/'+l['report'],'blob':l['blob'],'endpoint_changes':changes,'qualification':'Independent original remains immutable in detached authenticated archive. Existing common judgment preserved; only exact version ancestry and independent identity remapping, no grade change.'}
   # Original claims are retained. Only current evidence version pointers follow verified B22 ancestry.
   for ev in obj.get('actual_evidence',[]):
    if ev.get('id') in moves and ev.get('version')==moves[ev['id']][0]:ev['original_independent_version']=ev['version'];ev['version']=moves[ev['id']][1]
   obj['independent_receiving_provenance']=original;refs=refs+[original];ct['rebased']+=1
  else:ct['exact']+=1
  got=g.add(dest,kind,obj,grade,refs,t,participants)
  if dest==i and not changes:require(got==v,'BREADTH3_EXACT_REPLAY:'+i)
  else:rebases.append([i,v,dest,got,changes])
  mapping[i]=dest;versions[i]=[v,got];ct[kind]+=1
 require(sum(ct[k] for k in set(kinds.values()))==len(kinds),'BREADTH3_REPLAY_COUNT')
 return {'original_objects':len(kinds),'original_bindings':len(rows['org_participant']),'before_pins':len(d['expected_before_versions']),'moved_roots':moves,'collisions_preserved':overlap,'counts':dict(ct),'rebased_originals':rebases}

def extend(bundle,g):
 before=explicit(g);out={}
 # Independently inspect the two newly reported source boundaries, not merely trust labels.
 O='SEAM/ORACLE/UM_SOROK_ORGANISM_R3/um_sorok_organism/';locked={x['path']:x['blob'] for x in json.loads((bundle/'actual_source_lock.json').read_text())['files']}
 for f,anchors in [('runtime.py',["'conscious_availability':'NOT_INFERRED'","'selected_trial_is_not_conscious_intention'"]),('development.py',["elif op=='LINK_FORMS':","a not in actor['forms'] or b not in actor['forms']","validate_motif(update,actor['forms'])"]),('relational_metabolism.py',['def validate_motif(motif, forms):','RELATION_MEDIATION','RECRUIT_FORM'])]:
  raw=(bundle/'actual_source'/ (O+f)).read_bytes();require(blob(raw)==locked[O+f] and all(x in raw.decode() for x in anchors),'BREADTH3_OWNER_SOURCE:'+f)
 for l in LOCKS:
  for key,d in authenticated(bundle,l):out[l['id']+'_'+key]=replay(g,l,key,d)
 after=explicit(g);require(len(before)==232 and len(after)==491,'BREADTH3_EXPLICIT_SCOPE');counts=Counter(' + '.join(sorted(v)) for v in after.values());out['first_pass']={'before':len(before),'after':len(after),'new':len(after.keys()-before.keys()),'remaining':612-len(after),'exclusive_dispositions':dict(counts),'by_family':dict(Counter(x.split(':')[0] for x in after)),'competing':{i:sorted(v) for i,v in after.items() if len(v)>1}}
 return out
