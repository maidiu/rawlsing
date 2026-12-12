"""Source-bounded missing-power comparisons in the incumbent graph; no runtime or schema change."""
from collections import Counter
import json
from neighbor_mine import require,blob,sha,GIT_ROOT
from neighbor_mine_broad_r87 import P,STATUS,CUT
BASE='1a794a55404ec8e564a9e40f5f02f772ca2773193f97395d96e8ba9ec5928d2b'
HEAD='75c888958b57444ee00b12203b1a8ec397083917'
O='SEAM/ORACLE/UM_SOROK_ORGANISM_R3/um_sorok_organism/'
N='SEAM/NEIGHBORMULCH/neighbor_runtime.py::'
PARTIAL={'CO-A:CO-A-R10.C03.01','CO-B:B-CO-R010.01','NEIGHBOR-B:NB-R027.C2','NEIGHBOR-B:NB-R041.C3','NEIGHBOR-B:NB-R042.C2','NEIGHBOR-A:NEI-A-R056.C01','NEIGHBOR-A:NEI-A-R056.C04','CO-B:B-CO-R169.01','CO-B:B-CO-R169.03'}
def endpoint(s):return 'ACTUAL:'+(O+s[2:] if s.startswith('O:') else N+s[2:])
def extend(bundle,g):
    file=bundle/'missing_power_focus.json';d=json.loads(file.read_text());require(d['base_manifest']==BASE and d['actual_cut']==CUT,'MISSING_POWER_BASE');require(all(g.head.get(i)==v for i,v in d['expected_versions'].items()),'MISSING_POWER_PINS')
    lock={x['path']:x['blob'] for x in json.loads((bundle/'actual_source_lock.json').read_text())['files']};vv={v[0]:v for v in g.versions};c=Counter();seen=set();prior_c={v[0] for v in g.versions if v[3]=='required_actual_correspondence' and g.head.get(v[1])==v[0]};prior_targets={x[2] for x in g.members if x[0] in prior_c and x[5] in ('specified_requirement','specified_constituent')}
    # Positive syntactic anchors on precisely locked actual owners, not word-search-based global absence.
    for path,need in [(N.split('::')[0],['# Private ATTEND remains MII-only.','remains a separate, unimplemented projection.',"{'spoken_text': cover_text if operation == 'LOOK' else text}","'authored_text': text", "world['clock'] += 1"]),(O+'material_objects.py',["'maker':actor_id,'owner':owner,'possessor':owner","'ownership_not_transferred_by_repair':True","if action not in ('INSPECT','REPAIR')"]),(O+'runtime.py',["'sourcefree_branch_premise_not_biological_or_consent_inference':True",'child=newborn(path[']), (O+'ordinary_life.py',["max(.12,b['nutrition']-.0008*days)",'mature(a,days)'])]:
        raw=(bundle/'actual_source'/path).read_bytes();require(blob(raw)==lock[path] and all(x in raw.decode() for x in need),'MISSING_POWER_SOURCE_ANCHOR:'+path)
    for f in d['families']:
        actual=[];src=[];refs=[{'base_manifest_sha256':BASE,'author_input':file.name,'sha256':sha(file.read_bytes()),'focus':f['id']}];parts=[]
        for s,lines in f['sources']:
            a=endpoint(s);p=a[7:].split('::')[0];raw=(bundle/'actual_source'/p).read_bytes();require(blob(raw)==lock[p],'MISSING_POWER_SOURCE:'+p);src.append(a);parts.append((a,'inspected_actual_owner_surface',True));refs.append({'cut':CUT,'path':p,'blob':lock[p],'lines':lines,'projected_version':g.head[a],'qualification':'Exact source inspection, not executed failure or global absence'})
        for s in f['witnesses']:
            a='ACTUAL-REL:R87:'+s;v=vv[g.head[a]];actual.append({'id':a,'version':v[0],'inherited_grade':v[4]});parts.append((a,'adjacent_non_equivalent_source_boundary',True));refs.append({'projected_version':v[0],'qualification':'Prior bounded evidence conserved; not duplicate execution or new proof'})
        for i in f['targets']+([f['parent']] if 'parent' in f else []):
            require(i not in seen,'MISSING_POWER_DUP');seen.add(i);kind=g.objects[i];parent=kind=='source_requirement';require(parent or kind=='source_constituent','MISSING_POWER_NATIVE_KIND');grade='P' if parent or i in PARTIAL else 'M';oid=P+i if parent else 'CORRESPONDENCE:R87:MISSING_POWER_FOCUS:'+i;require(oid not in g.head,'MISSING_POWER_EXISTING:'+i);q=json.loads(vv[g.head[i]][5]);statement=q.get('statement',q.get('proposition',q.get('requirement')));require(isinstance(statement,str),'MISSING_POWER_STATEMENT')
            body={'judgment':STATUS[grade],'constructional_disposition':STATUS[grade],'assessment_scope':'PARENT_NATIVE_MINIMUM_OR_BOUNDED_MISSING_POWER_FIRST_PASS' if parent else 'CONSTITUENT_MISSING_POWER_AT_INSPECTED_R87_OWNER_ROUTE','assessment_closure':'NOT_COMPLETE','effective_demand':{'native_id':i,'version':g.head[i],'statement':statement},'missing_power':f['id'],'missing_power_kind':f['kind'],'finding':f['finding'],'remaining_transformation':f['remaining'],'next_owner':f['owner'],'actual_evidence':actual,'scope':'Specific missing stage in inspected owner route. Parent and mixed constituents partial; no inference of entire requirement absence or independent receiving. No new organism execution. Prior adjacent and positive evidence conserved.'}
            g.add(oid,'comparison',body,'AUTHOR_SOURCE_BOUNDED_CONSTRUCTIONAL_GAP',[{'projected_version':g.head[i]}]+refs,'required_actual_correspondence',[(i,'specified_requirement' if parent else 'specified_constituent',True)]+parts);c[('parent' if parent else 'leaf')+'_'+grade]+=1;c['prior_direct_target' if i in prior_targets else 'new_direct_target']+=1
    return {'families':len(d['families']),'comparisons':len(seen),'counts':dict(c),'exact_before_pins':len(d['expected_versions']),'no_new_runtime_execution':True,'scope':'Missing stages at inspected R87 owner routes, not independent receiving or complete assessment.'}
