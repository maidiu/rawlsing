"""Add first-pass constructional judgments to the existing versioned graph.
No new tables, registry, authority, organism runtime or progress apparatus.
The comparison bodies are author judgments with exact existing witness/source pins.
"""
from pathlib import Path
from collections import Counter
import json
from neighbor_mine import require,sha,blob,GIT_ROOT

BASE='29031923bbe39821d63298b29162607059f9b9015249fbf9377d5e4f19f12c66'
CANDIDATE='7f3a6998418b88fca740d571e577158cc0cc40b7'
CUT='9928a747bbedd0b9af9ac1b5c52a24b396b4aaac'
PROMPT='474be1c0a63d42d79a0d8a1cb25e0c7671c0d743'
A='4c2c934d1f7491c1d3b0dca845cd3fd7e6f3b033'
B='54f1f3e6a27a1e8823841f4c2e49636cc9a0a13c'
P='CORRESPONDENCE:R87:BROAD_FIRST_PASS:'
STATUS={'I':'IMPLEMENTED_AT_BOUNDED_NATIVE_MINIMUM','P':'PARTIALLY_IMPLEMENTED_OR_DISCONNECTED','M':'UNIMPLEMENTED_IN_INSPECTED_OWNER_SURFACE','U':'UNCERTAIN'}
N='SEAM/NEIGHBORMULCH/neighbor_runtime.py'; O='SEAM/ORACLE/UM_SOROK_ORGANISM_R3/um_sorok_organism/'
# Direct source reinspection anchors. The actual relation references in the judgments
# are separate inherited execution/source/negative evidence, not new executions.
CHANNEL=[N+'::NeighborEncounter.configure_sourcefree_correspondence',N+'::NeighborEncounter.send_correspondence',N+'::NeighborEncounter.settle_sourcefree_correspondence_delivery',O+'attention_field.py::offer_correspondence_attention']
WORLD=[O+'continuity_clock.py::qualify_contingent_world_notice']
PARENT=[O+'parents.py::construct_parent',O+'historical_parent_bridge.py::actor_only_interview_packet',O+'historical_parent_bridge.py::render_blind_interview']
ART=[O+'material_objects.py::produce_artifact',O+'material_objects.py::repair_artifact',O+'material_objects.py::advance_material_wear']
CLOCK=[O+'continuity_clock.py::next_discontinuity',O+'continuity_clock.py::continue_to_discontinuity',O+'continuity_clock.py::continue_mixed_history',N+'::NeighborEncounter.continue_absent_life_until']
SOURCE={}
for i in ['NEI-A-C20','NB-C28','NEI-A-R084','NEI-A-R085','NEI-A-R086','NB-R111','NB-R113','NB-R114']:SOURCE[i]=CHANNEL
for i in ['NEI-A-C06','NB-C07','NB-C08','CO-A-R121','B-CO-R156','NEI-A-R016','NEI-A-R017','NB-R021','NB-R022']:SOURCE[i]=WORLD
for i in ['CO-A-C21','CO-B-C28','NB-C16','NEI-A-C12','CO-A-R103','CO-A-R105','B-CO-R145','B-CO-R146']:SOURCE[i]=PARENT
for i in ['NEI-A-C07','NB-C09','NEI-A-R021','NB-R026','NB-R027']:SOURCE[i]=ART
for i in ['CO-A-C24','CO-B-C30','NEI-A-C19','NB-C27','CO-A-R124','B-CO-R159','NEI-A-R081','NEI-A-R083','NB-R109','NB-R110']:SOURCE[i]=CLOCK

def rows(bundle,g):
    for file,kind,role in [('broad_dispositions_r87.txt','source_capability','specified_capability'),('broad_parent_dispositions_r87.txt','source_requirement','specified_requirement')]:
        text=(bundle/file).read_text();seen=set()
        native={i.split(':')[-1]:i for i,k in g.objects.items() if k==kind}
        for n,line in enumerate(text.splitlines(),1):
            if not line or line.startswith('#'):continue
            key,grade,witness,residual,owner=line.split('|');native_key='B-CO-'+key[5:] if key.startswith('CO-B-') else key
            ident=native[native_key];require(ident not in seen,'BROAD_DUPLICATE:'+ident);seen.add(ident)
            aids=['ACTUAL-REL:R87:'+a for a in witness.split(';')];src=['ACTUAL:'+a for a in SOURCE.get(key,[])]
            require(grade in STATUS and aids and all(a in g.head for a in aids+src),'BROAD_WITNESS_ID:'+ident)
            yield (file,n,ident,kind,role,grade,aids,src,residual,owner)
        if kind=='source_capability':require(seen=={i for i,k in g.objects.items() if k==kind},'BROAD_FULL_GROUP_UNIVERSE')

def extend(bundle,g):
    lock=json.loads((bundle/'broad_r87_pins.json').read_text());require(lock['base_manifest']==BASE and lock['actual_cut']==CUT,'BROAD_BASE')
    require(all(g.head.get(i)==v for i,v in lock['expected_versions'].items()),'BROAD_BEFORE_VERSION')
    for file,h in lock['input_sha256'].items():require(sha((bundle/file).read_bytes())==h,'BROAD_INPUT:'+file)
    byversion={v[0]:v for v in g.versions};src_lock={x['path']:x['blob'] for x in json.loads((bundle/'actual_source_lock.json').read_text())['files']}
    counts={'source_capability':Counter(),'source_requirement':Counter()};witnesses=set();parent_before={p[2] for p in g.members if p[5]=='specified_requirement' and p[0] in {v[0] for v in g.versions if v[3]=='required_actual_correspondence' and g.head.get(v[1])==v[0]}}
    # Preserve all historic and current comparison versions. A new coarse judgment
    # is not a rewrite of an earlier constituent judgment, or automatic closure.
    for file,n,i,kind,role,grade,aids,src,residual,owner in rows(bundle,g):
        obj=P+i;require(obj not in g.objects,'BROAD_EXISTING_COMPARISON:'+i)
        native=json.loads(byversion[g.head[i]][5]);evidence=[];refs=[{'projected_version':g.head[i],'qualification':'Exact effective native demand; expand existing record rather than duplicate it'},{'cut':CANDIDATE,'path':GIT_ROOT+'NEIGHBOR-MINE/PROMPT_A.md','blob':PROMPT,'qualification':'Controlling assessment economy'},{'base_manifest_sha256':BASE,'author_input':file,'line':n,'sha256':lock['input_sha256'][file]},{'cut':A,'path':GIT_ROOT+'CURRENT_FRONTIER_G4_A.md','blob':'09c7dfb132753d4b4acd610d46e8fe1f985174eb','qualification':'Existing G4 synthesis/priority; not a new field receipt'},{'cut':B,'path':GIT_ROOT+'CURRENT_FRONTIER_G4_B.md','blob':'132b738e5e51e80a70df9ae40508baf9b8be44eb','qualification':'Existing independent G4 synthesis; no independence claim for this author judgment'}]
        parts=[(i,role,True)]
        for a in aids:
            row=byversion[g.head[a]];evidence.append({'id':a,'version':row[0],'inherited_grade':row[4]});refs.append({'projected_version':row[0],'qualification':'Original evidence and scope available through existing native actual relation; not newly executed or upgraded'})
            parts.append((a,'actual_relation_witness' if grade in ('P','I') else 'adjacent_non_equivalent_source_boundary',True));witnesses.add(a)
        for a in src:
            q=json.loads(byversion[g.head[a]][5]);path=q['path'];raw=(bundle/'actual_source'/path).read_bytes();require(blob(raw)==src_lock[path],'BROAD_SOURCE_BLOB:'+path)
            refs.append({'cut':CUT,'path':path,'blob':src_lock[path],'lines':q['line_span'],'projected_version':g.head[a],'qualification':'Source inspected; not fresh execution'});parts.append((a,'inspected_actual_owner_surface',True))
        payload={'judgment':STATUS[grade],'constructional_disposition':STATUS[grade],'assessment_scope':'CAPABILITY_GROUP_PROVISIONAL_MIXED_NO_PARENT_INHERITANCE' if kind=='source_capability' else 'PARENT_NATIVE_MINIMUM_OR_BOUNDED_MISSING_POWER_FIRST_PASS','assessment_closure':'NOT_COMPLETE','effective_demand':{'native_id':i,'version':g.head[i],'title':native.get('title')},'remaining_transformation':residual,'next_owner':owner,'actual_evidence':evidence,'scope':'Pinned R87 current owner source and inherited exact bounded evidence. Implemented means the stated narrow native minimum is evidenced, not complete requirement or group adequacy. Unimplemented means missing within inspected owner route only, not whole repo absence. No fresh execution, no independent review/authority upgrade. Group judgments do not automatically grade parents or constituents. Existing contrary evidence retained.'}
        g.add(obj,'comparison',payload,'AUTHOR_PROVISIONAL_BROAD_CONSTRUCTIONAL_DISPOSITION',refs,'required_actual_correspondence',parts);counts[kind][STATUS[grade]]+=1
    parents={i[len(P):] for i in g.objects if i.startswith(P) and g.objects.get(i[len(P):])=='source_requirement'}
    return {'group_dispositions':dict(counts['source_capability']),'parent_dispositions':dict(counts['source_requirement']),'groups_total':126,'parents_total':612,'parents_without_this_first_pass':612-len(parents),'previous_direct_parent_count':len(parent_before),'new_direct_parents':len(parents-parent_before),'prior_direct_parents_in_batch':len(parents&parent_before),'distinct_existing_actual_relations_recruited':len(witnesses),'new_runtime_execution':False,'assessment_complete':False,'scope':'First pass only; separate bounded parent minima, actual source missing owner route, uncertainty, prior comparison and no group-to-leaf propagation.'}
