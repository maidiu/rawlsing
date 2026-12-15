#!/usr/bin/env python3
"""Source-derived organization and versioned proposals. Native source remains the master."""
import argparse,copy,json,shutil,sqlite3,sys
from pathlib import Path
from neighbor_mine import authenticate_query,conn,dump,read,require,sha,blob,verify,GIT_ROOT
from neighbor_mine_r2 import rehash,validate as validate_r2
B03={"cut":"45589034bf85356ad0c8fcc0fa7127aaa927b502","path":GIT_ROOT+"NEIGHBOR-MINE/B03_RECURSIVE_ORGANIZATION_MULCH_COURT.md","blob":"cf0a02de65232f3fd614997dd737e75dc5111504"}
GROUP="GROUP:B03:expressive_act_independent_receptions_optional_reentry"
SCHEMA="NEIGHBOR_MINE_ORGANIZATION_V1"
DDL="""CREATE TABLE org_object(id TEXT PRIMARY KEY,kind TEXT NOT NULL);
CREATE TABLE org_version(version TEXT PRIMARY KEY,object_id TEXT NOT NULL REFERENCES org_object(id),previous_version TEXT REFERENCES org_version(version),relation_type TEXT,grade TEXT NOT NULL,payload TEXT NOT NULL,provenance TEXT NOT NULL,UNIQUE(object_id,version));
CREATE TABLE org_head(object_id TEXT PRIMARY KEY REFERENCES org_object(id),version TEXT NOT NULL UNIQUE,FOREIGN KEY(object_id,version) REFERENCES org_version(object_id,version));
CREATE TABLE org_participant(version TEXT REFERENCES org_version(version),ordinal INTEGER NOT NULL,endpoint_id TEXT REFERENCES org_object(id),endpoint_version TEXT REFERENCES org_version(version),native_reference TEXT NOT NULL,role TEXT NOT NULL,binding_grade TEXT NOT NULL,PRIMARY KEY(version,ordinal));
CREATE UNIQUE INDEX org_successor ON org_version(previous_version) WHERE previous_version IS NOT NULL;
CREATE INDEX org_member ON org_participant(endpoint_id);
CREATE INDEX org_object_versions ON org_version(object_id);
CREATE INDEX org_relation_type ON org_version(relation_type);"""
TABLES=("org_object","org_version","org_head","org_participant")
def digest(x):return sha(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode())
def key(ns,x):return ns+":"+x
def loc(row):return dict(zip(("source_id","ordinal","coordinate","cut","path","blob"),row[:6]))
def raw_records(c,ns,roles,types):
    q="SELECT s.id,r.ordinal,r.coordinate,s.cut,s.path,s.blob,r.payload FROM r2_record r JOIN r2_source s ON r.source_id=s.id WHERE s.namespace=?";args=[ns]
    if roles:q+=" AND s.role IN ("+",".join("?" for _ in roles)+")";args+=roles
    if types:q+=" AND r.record_type IN ("+",".join("?" for _ in types)+")";args+=types
    return [(loc(row),json.loads(row[-1])) for row in c.execute(q+" ORDER BY s.path,r.ordinal",args)]
class Graph:
    def __init__(self):self.objects={};self.versions=[];self.head={};self.members=[]
    def add(self,ident,kind,payload,grade,refs,typ=None,participants=()):
        require(bool(refs) and self.objects.get(ident,kind)==kind,"ORG_ID_OR_PROVENANCE")
        self.objects[ident]=kind;prior=self.head.get(ident)
        parts=[]
        for endpoint,role,pin in participants:
            ei=endpoint if endpoint in self.objects else None;ev=self.head.get(ei) if pin and ei else None
            parts.append((ei,ev,endpoint,role,"EXACT_PROJECTED_VERSION" if ev else "NATIVE_ID_ONLY_HISTORICAL_SCOPE" if ei else "UNRESOLVED_REFERENCE"))
        version=digest([ident,kind,prior,typ,grade,payload,refs,parts])
        self.versions.append((version,ident,prior,typ,grade,dump(payload),dump(refs)));self.head[ident]=version
        self.members.extend((version,i,*part) for i,part in enumerate(parts))
        return version
    def rows(self):return {"org_object":list(self.objects.items()),"org_version":self.versions,"org_head":list(self.head.items()),"org_participant":self.members}
def apply_field(x,a):
    f=a["field"]
    require(f not in ("id","record_type") and f in x and x[f]==a["expected_before"],"CO_B_EXPECTED_BEFORE:"+a["id"])
    x[f]=copy.deepcopy(a["replacement"])
def derive(bundle,c):
    m=read(bundle/"MANIFEST.json");locks=read(bundle/"r2_source_locks.json")
    g=Graph();criteria={};functions={};base={};r075="CO-B:B-CO-R075"
    def cref(path,selector):return {"cut":m["source_commit"],"path":GIT_ROOT+path,"blob":m["source_locks"][path]["git_blob"],"selector":selector}
    def cicref(o,sel):return cref("CIC_PARTITIONS/obligations/"+o+".json",sel)
    for ident,raw in c.execute("SELECT id,payload FROM original_function ORDER BY ordinal"):
        x=json.loads(raw);functions[ident]=x;g.add(key("FUNC",ident),"source_function",x,"NATIVE_REGISTRY_RECORD",[cref("01_SOURCE_OF_TRUTH_REGISTRY.json",ident)])
    for oid,raw in c.execute("SELECT id,payload FROM obligation ORDER BY ordinal"):
        o=json.loads(raw)
        for x in o["criteria"]:
            cid=x["id"];criteria[cid]=(o,x)
            g.add(key("CIC",cid),"source_criterion",x,"NATIVE_CRITERION",[cicref(oid,cid)])
    for ns,roles in [("CO-A",["BASE_PARTITION"]),("CO-B",["BASE_PARTITION"]),("NEIGHBOR-A",["TERMINAL_ROOT"]),("NEIGHBOR-B",["BASE_PARTITION","TERMINAL_ROOT"])]:
        for ref,x in raw_records(c,ns,roles,["CAPABILITY","REQUIREMENT"]):
            ident=key(ns,x["id"]);require(ident not in base,"DUPLICATE_SOURCE_ID:"+ident);base[ident]=(ref,x)
            g.add(ident,"source_"+x["record_type"].lower(),x,"NATIVE_BASE_OR_ROOT_NOT_EFFECTIVE",[ref])
    # Extend actual inherited replay over its seven remaining capability-field operations;
    # also reconstruct the exact R075 ancestry, cross-checking the inherited final parent.
    replay=read(bundle/"CO_B_SCOPED_EFFECTIVE_REPLAY.json")
    parents={key("CO-B",x["id"]):x for x in replay["projection"]["parents"]}
    cap_ids=[i for i,(ref,x) in base.items() if i.startswith("CO-B:") and x["record_type"]=="CAPABILITY"]
    states={i:copy.deepcopy(base[i][1]) for i in cap_ids+[r075]};refs={i:[base[i][0]] for i in states}
    outside=[];r075ids=[];amendments={}
    for path in locks["ordered_amendments"]["CO-B"]:
        for ref,a in raw_records(c,"CO-B",["ORDERED_AMENDMENT"],["FIELD_AMENDMENT","EFFECTIVE_REPLACEMENTS"]):
            if ref["path"]!=path:continue
            if a["record_type"]=="EFFECTIVE_REPLACEMENTS":
                for v in a.get("records",[]):
                    i=key("CO-B",v["id"])
                    if i in states:
                        for f,val in v["fields"].items():require(states[i][f]==val,"CO_B_EFFECTIVE_PROJECTION:"+i+":"+f)
                continue
            i=key("CO-B",a["target_id"]);require(a["id"] not in amendments,"AMENDMENT_ID_COLLISION");amendments[a["id"]]=ref
            if i not in states:continue
            old=g.head[i];apply_field(states[i],a);refs[i].append(ref)
            new=g.add(i,g.objects[i],copy.deepcopy(states[i]),"ORDERED_NATIVE_FIELD_REPLAY_AUTHOR_SCOPE",list(refs[i]))
            # A judgment's identity is the original amendment identity, NOT endpoint+grade.
            g.add("JUDGMENT:CO-B:"+a["id"],"judgment",{"native_amendment":a,"before_version":old,"after_version":new},"NATIVE_ORDERED_AMENDMENT_RECORD",[ref],"native_field_replacement",[(i,"amended_source_identity",False)])
            if i==r075:r075ids.append(a["id"])
            else:outside.append((a["id"],a["target_id"],a["field"]))
    expected=[(a["id"],a["target_id"],a["field"]) for a in replay["unapplied_field_amendments"] if a["target_record_type"]=="CAPABILITY"]
    require(len(expected)==len(replay["unapplied_field_amendments"]) and expected==outside,"CO_B_OUTSIDE_SCOPE_MISMATCH")
    require(states[r075]==parents[r075]["effective_parent"] and r075ids==[a["id"] for a in parents[r075]["applied_amendments"]],"R075_INHERITED_REPLAY_MISMATCH")
    for i in cap_ids:
        if len(refs[i])==1:g.add(i,g.objects[i],states[i],"UNCHANGED_CAPABILITY_AFTER_REPLAY_AUTHOR_SCOPE",refs[i])
    for i,x in parents.items():
        if i==r075:continue
        ref,raw=base[i];require(ref["blob"]==x["base_blob"],"PARENT_BASE_BLOB")
        g.add(i,"source_requirement",x["effective_parent"],"INHERITED_PARENT_REPLAY_AUTHOR_SCOPE",[ref]+[amendments[a["id"]] for a in x["applied_amendments"]])
    # Required navigation and recorded evidence are separate objects; no actual-side match is manufactured.
    for i in cap_ids:
        x=states[i];members=x["constituent_requirement_ids"]
        require(all(key("CO-B",j) in parents for j in members),"CAPABILITY_CONSTITUENT")
        g.add("REL:"+i+":constituents","relation",{"native_members":members,"actual_realization":None},"NATIVE_SPEC_MEMBERSHIP_NOT_REALIZATION",[{"projected_version":g.head[i]}],"native_capability_membership",[(i,"capability",True)]+[(key("CO-B",j),"requirement",True) for j in members])
        for n,d in enumerate(x.get("essential_dependencies",[])):
            g.add("REL:"+i+":dependency:"+str(n),"relation",{"native_dependency":d,"actual_correspondence":None,"qualification":"Scoped related-function navigation; not universal conjunction."},"NATIVE_REQUIRED_RELATION_ACTUAL_UNASSESSED",[{"projected_version":g.head[i]}],"native_scoped_required_relationship",[(i,"capability",True)]+[(key("CO-B",j),"related_requirement",True) for j in d.get("requirement_ids",[])])
    for ns in ("NEIGHBOR-A","NEIGHBOR-B"):
        for ref,x in raw_records(c,ns,["ORDERED_AMENDMENT"],["AB_CORRESPONDENCE"]):
            aa=x.get("a_requirement_ids",x.get("A_requirement_ids",[]));bb=x.get("b_requirement_ids",x.get("B_requirement_ids",[]))
            g.add("CMP:"+ns+":"+x["id"],"comparison",x,"NATIVE_HISTORICAL_COMPARISON_NOT_CURRENT_ADJUDICATION",[ref],"native_ab_correspondence",[(key("NEIGHBOR-A",j),"A_requirement",False) for j in aa]+[(key("NEIGHBOR-B",j),"B_requirement",False) for j in bb])
    # B03 is an existing independent candidate receipt. This is a pinned source adapter, not new semantic authorship.
    text=(bundle/"B03_RECURSIVE_ORGANIZATION_MULCH_COURT.md").read_text()
    lines=text.splitlines()
    def exact(fragment):
        rows=[(n+1,s) for n,s in enumerate(lines) if fragment in s]
        require(len(rows)==1,"B03_ANCHOR:"+fragment)
        return {**B03,"line":rows[0][0],"exact_text":rows[0][1]}
    group_anchor=exact("Proposal only: grouping expressive act/independent reception/optional reentry")
    movement_anchor=group_anchor
    b03_members=[]
    for fragment,ids in [
      ("- CO-CIC-014.01/.03/.04",["CO-CIC-014.01","CO-CIC-014.03","CO-CIC-014.04"]),
      ("- CO-CIC-029.03/.05",["CO-CIC-029.03","CO-CIC-029.05"]),
      ("- NEIGHBOR-CIC-012.02/.03/.04",["NEIGHBOR-CIC-012.02","NEIGHBOR-CIC-012.03","NEIGHBOR-CIC-012.04"])]:
        ref=exact(fragment)
        for cid in ids:
            require(cid in criteria,"B03_CIC_ID:"+cid);b03_members.append((key("CIC",cid),ref))
    specs=[("CO-A:CO-A-R54","fa8622999a16b512b69e6cb4c2dfa143fa38fd21","line:32"),(r075,"4f40f0eb67efd12acb4c9c3b93f618e2a1f0d4fb","/records/34"),("NEIGHBOR-A:NEI-A-R052","829c68da07c382ed1f24b28d686e17040e772982","/records/75"),("NEIGHBOR-B:NB-R062","2ca15a26f1b5bac6f88630bbff62331a9f330904","line:29")]
    spec_anchor=exact("- Actual R2 source-coordinate rows:")
    for ident,expected_blob,coordinate in specs:
        ref,_=base[ident];require(ref["blob"]==expected_blob and ref["coordinate"]==coordinate and expected_blob in spec_anchor["exact_text"],"B03_SPEC_LOCATOR:"+ident)
        b03_members.append((ident,spec_anchor))
    correction=exact("**Real revision that must survive any grouping:**")
    group_payload={"label":"Expressive act, independent receptions, optional reentry","definition":"B03 proposed joint construction investigation; not a semantic equivalence or a mandatory sequence.","membership_types":["candidate_group_membership"],"trigger":["Remaining effective replay","Actual consumer or implementation evidence change","Consequential construction-front choice"],"unresolved_question":"Distinguish current self-reception from later formation, actual event from renderer exposure, and independent actor/visitor receipt; compare effective source and actual first consumers before synthesis.","prospective_utility":"Joint expressive, sensory and reception construction with optional reentry; preserve lawful nulls and differing thresholds.","receiving_owner":"Existing competent G4/HOME owners; B03 is proposed, not received."}
    g.add(GROUP,"group",group_payload,"B03_PROVISIONAL_GROUP_NOT_SEMANTIC_RECEIVING",[group_anchor,correction])
    for ident,ref in b03_members:
        g.add("MEM:B03:"+ident,"membership",{"reason":ref["exact_text"],"force":"B03 enumerated candidate lead; no equivalent requirement or actual causal claim"},"B03_PROPOSED_MEMBERSHIP",[ref,{"projected_version":g.head[ident]}],"candidate_group_membership",[(GROUP,"group",True),(ident,"member",True)])
    g.add("REL:B03:required_movement","relation",{"native_proposal":movement_anchor["exact_text"],"actual_correspondence":None,"qualification":"Candidate multi-participant causal question; no compulsory sequence or implementation claim."},"B03_PROPOSED_REQUIRED_RELATION_ACTUAL_UNASSESSED",[movement_anchor], "candidate_required_movement",[(GROUP,"group",True)]+[(i,"source_lead",True) for i,_ in b03_members])
    # Discover navigation from actual native records, not lexical matching or causal inference.
    for ident,_ in b03_members:
        if not ident.startswith("CIC:"):continue
        cid=ident[4:];o,x=criteria[cid]
        for f in o["function_refs"]:
            require(f in functions,"FUNCTION_REF_UNKNOWN")
            g.add("NAV:B03:"+cid+":"+f+":cluster","relation",{"basis":"obligation.function_refs","criterion":cid,"scope":"Coarse member-to-function navigation; not dependency"},"COARSE_GROUP_FUNCTION_LEAD",[cicref(o["id"],"function_refs")],"group_function_navigation",[(GROUP,"group",True),(ident,"member",True),(key("FUNC",f),"function",True)])
        for n,e in enumerate(x["evidence"]):
            f=e["original_id"];require(f in functions,"EVIDENCE_FUNCTION_UNKNOWN")
            g.add("NAV:B03:"+cid+":"+str(n)+":direct","relation",{"basis":"criterion.evidence","native_evidence":e,"scope":"Recorded evidence, not current actual consumer proof"},"DIRECT_RECORDED_GROUP_EVIDENCE",[cicref(o["id"],cid+"/evidence/"+str(n))],"group_function_navigation",[(GROUP,"group",True),(ident,"member",True),(key("FUNC",f),"function",True)])
    from neighbor_mine_effective import extend
    neighbor_effective=extend(bundle,c,g,raw_records)
    from neighbor_mine_co import co_a, co_b
    co_a_effective=co_a(bundle,c,g,raw_records);co_b_auxiliary=co_b(bundle,c,g,raw_records)
    actual_implementation=None
    if (bundle/"actual_source_lock.json").exists():
        from neighbor_mine_actual import extend as actual_extend
        actual_implementation=actual_extend(bundle,c,g)
    cic_delta=None
    if (bundle/"cic_delta_target.json").exists():
        from neighbor_mine_cic_delta import extend as extend_cic_delta
        cic_delta=extend_cic_delta(bundle,c,g)
    reciprocal=None
    if (bundle/"reciprocal_b_lock.json").exists():
        from neighbor_mine_reciprocal import extend_b,extend_cic
        reciprocal={"B":extend_b(bundle,g),"CIC":extend_cic(bundle,c,g)}
    economy=None
    if (bundle/"economy_boundary_probe_receipt.json").exists():
        from neighbor_mine_actual_economy import extend_economy
        economy=extend_economy(bundle,g)
    a22=None;continuity=None
    if (bundle/"cic_delta_a22.json").exists():
        from neighbor_mine_reciprocal import extend_cic_a22
        a22=extend_cic_a22(bundle,c,g)
    if (bundle/"continuity_source_receipt.json").exists():
        from neighbor_mine_actual_continuity import extend_continuity
        continuity=extend_continuity(bundle,g)
    a23=None;owner_witness=None
    if (bundle/"cic_delta_a23.json").exists():
        from neighbor_mine_reciprocal import extend_cic_a23
        a23=extend_cic_a23(bundle,c,g)
    if (bundle/"owner_witness_receipt.json").exists():
        from neighbor_mine_actual_owner_witness import extend_owner_witness
        owner_witness=extend_owner_witness(bundle,g)
    late_b=None
    if (bundle/"reciprocal_b16_b17_lock.json").exists():
        from neighbor_mine_reciprocal import extend_b
        late_b=extend_b(bundle,g,"reciprocal_b16_b17_lock.json")
    a24=None;human=None
    if (bundle/"cic_delta_a24.json").exists():
        from neighbor_mine_a24 import extend_cic,extend_human
        a24=extend_cic(bundle,c,g);human=extend_human(bundle,g)
    b18=None;a25=None;correspondence=None
    if (bundle/"reciprocal_b18_lock.json").exists():
        from neighbor_mine_reciprocal import extend_b
        b18=extend_b(bundle,g,"reciprocal_b18_lock.json")
    if (bundle/"cic_delta_a25.json").exists():
        from neighbor_mine_a25 import extend_cic,extend_correspondence
        a25=extend_cic(bundle,c,g);correspondence=extend_correspondence(bundle,g)
    a26=None;rights=None
    if (bundle/"cic_delta_a26.json").exists():
        from neighbor_mine_a26 import extend_cic,extend_rights
        a26=extend_cic(bundle,c,g);rights=extend_rights(bundle,g)
    b19=None;b21=None
    if (bundle/"reciprocal_b19_lock.json").exists():
        from neighbor_mine_reciprocal import extend_b
        b19=extend_b(bundle,g,"reciprocal_b19_lock.json")
    if (bundle/"cic_delta_b21.json").exists():
        from neighbor_mine_b21 import extend_cic
        b21=extend_cic(bundle,c,g)
    b20=None;a27=None
    if (bundle/"reciprocal_b20_lock.json").exists():
        from neighbor_mine_reciprocal import extend_b
        b20=extend_b(bundle,g,"reciprocal_b20_lock.json",prior_intake=b19)
    if (bundle/"cic_delta_a27.json").exists():
        from neighbor_mine_a27 import extend_cic
        a27=extend_cic(bundle,c,g)
    b22=None;speakability=None
    if (bundle/"cic_delta_b22.json").exists():
        from neighbor_mine_b22 import extend_cic,extend_speakability
        b22=extend_cic(bundle,c,g);speakability=extend_speakability(bundle,g)
    mine_b21=None;a28=None
    if (bundle/"reciprocal_b21_lock.json").exists():
        from neighbor_mine_reciprocal import extend_b
        mine_b21=extend_b(bundle,g,"reciprocal_b21_lock.json",prior_intake=b20)
    if (bundle/"cic_delta_a28.json").exists():
        from neighbor_mine_a28 import extend_cic
        a28=extend_cic(bundle,c,g)
    broad=None
    if (bundle/"broad_r87_pins.json").exists():
        from neighbor_mine_broad_r87 import extend
        broad=extend(bundle,g)
    breadth2=None
    if (bundle/"breadth2_pins.json").exists():
        from neighbor_mine_breadth2 import extend as extend_breadth2
        breadth2=extend_breadth2(bundle,g)
    missing_power=None
    if (bundle/"missing_power_focus.json").exists():
        from neighbor_mine_missing_power import extend as extend_missing_power
        missing_power=extend_missing_power(bundle,g)
    higher_order=None
    if (bundle/"higher_order_focus.json").exists():
        from neighbor_mine_higher_order import extend as extend_higher_order
        higher_order=extend_higher_order(bundle,g)
    breadth3=None
    if (bundle/"neighbor_mine_breadth3.py").exists():
        from neighbor_mine_breadth3 import extend as extend_breadth3
        breadth3=extend_breadth3(bundle,g)
    breadth4=None
    if (bundle/"breadth4_pins.json").exists():
        from neighbor_mine_breadth4 import extend as extend_breadth4
        breadth4=extend_breadth4(bundle,g)
    sensory=None
    if (bundle/"sensory_r87_pins.json").exists():
        from neighbor_mine_sensory_r87 import extend as extend_sensory
        sensory=extend_sensory(bundle,g)
    historical_world=None
    if (bundle/"historical_world_r87_pins.json").exists():
        from neighbor_mine_historical_world_r87 import extend as extend_historical_world
        historical_world=extend_historical_world(bundle,g)
    social_life=None
    if (bundle/"social_life_r87_pins.json").exists():
        from neighbor_mine_social_life_r87 import extend as extend_social_life
        social_life=extend_social_life(bundle,g)
    relational_powers=None
    if (bundle/"relational_powers_r87_pins.json").exists():
        from neighbor_mine_relational_powers_r87 import extend as extend_relational_powers
        relational_powers=extend_relational_powers(bundle,g)
    practical_economy=None
    if (bundle/"practical_economy_r87_pins.json").exists():
        from neighbor_mine_practical_economy_r87 import extend as extend_practical_economy
        practical_economy=extend_practical_economy(bundle,g)
    property_integrated=None
    if (bundle/"property_r87_pins.json").exists():
        from neighbor_mine_property_r87 import extend as extend_property
        property_integrated=extend_property(bundle,g)
    provider_integrated=None
    if (bundle/"provider_r87_pins.json").exists():
        from neighbor_mine_provider_r87 import extend as extend_provider
        provider_integrated=extend_provider(bundle,g)
    entrance_integrated=None
    if (bundle/"entrance_r87_pins.json").exists():
        from neighbor_mine_entrance_r87 import extend as extend_entrance
        entrance_integrated=extend_entrance(bundle,g)
    course_integrated=None
    if (bundle/"course_r87_pins.json").exists():
        from neighbor_mine_course_r87 import extend as extend_course
        course_integrated=extend_course(bundle,g)
    ordinary_scope=None
    if (bundle/"ordinary_scope_r87_pins.json").exists():
        from neighbor_mine_ordinary_scope_r87 import extend as extend_ordinary_scope
        ordinary_scope=extend_ordinary_scope(bundle,g)
    cultural_obligation=None
    if (bundle/"cultural_obligation_r87_pins.json").exists():
        from neighbor_mine_cultural_obligation_r87 import extend as extend_cultural_obligation
        cultural_obligation=extend_cultural_obligation(bundle,g)
    finite_time=None
    if (bundle/"finite_time_r87_pins.json").exists():
        from neighbor_mine_finite_time_r87 import extend as extend_finite_time
        finite_time=extend_finite_time(bundle,g)
    g4_b31=None
    if (bundle/"g4_b31_source_receipt.json").exists():
        from neighbor_mine_g4_b31 import extend as extend_g4_b31
        g4_b31=extend_g4_b31(bundle,g)
    coactor_material=None
    if (bundle/"coactor_material_r87_pins.json").exists():
        from neighbor_mine_coactor_material_r87 import extend as extend_coactor_material
        coactor_material=extend_coactor_material(bundle,g)
    external_history=None
    if (bundle/"external_history_pins.json").exists():
        from neighbor_mine_external_history_r87 import extend as extend_external_history
        external_history=extend_external_history(bundle,g)
    empirical_expression=None
    if (bundle/"empirical_expression_pins.json").exists():
        from neighbor_mine_empirical_expression_r87 import extend as extend_empirical_expression
        empirical_expression=extend_empirical_expression(bundle,g)
    b41=None
    if (bundle/"B41_native_receiving.json").exists():
        from neighbor_mine_coactor_material_r87 import receive, B41_LOCK
        b41=receive(bundle,g,locks=[B41_LOCK])["B41"]
        require(b41==read(bundle/"B41_native_receiving.json")["exact_replay"],"B41_DERIVED_RECEIPT_MISMATCH")
    counts={"co_a_effective":co_a_effective,"co_b_auxiliary":co_b_auxiliary,"neighbor_effective":neighbor_effective,"objects":len(g.objects),"versions":len(g.versions),"participants":len(g.members),"co_b_capabilities":len(cap_ids),"co_b_capability_field_replacements":len(outside),"co_b_parent_records":len(parents),"native_ab_comparisons":sum(i.startswith("CMP:") for i in g.objects),"native_co_b_overlay_comparisons":sum(i.startswith("CORRESPONDENCE:CO-B:") for i in g.objects),"b03_members":len(b03_members),"r075_ordered_amendments":r075ids,"unresolved_native_participant_refs":sum(x[2] is None for x in g.members)}
    if actual_implementation is not None:counts["actual_implementation"]=actual_implementation
    if cic_delta is not None:counts["targeted_cic_delta"]=cic_delta
    if reciprocal is not None:counts["reciprocal_intake"]=reciprocal
    if economy is not None:counts["economy_boundaries"]=economy
    if a22 is not None:counts["a22_cic_intake"]=a22
    if continuity is not None:counts["continuity_source_boundaries"]=continuity
    if a23 is not None:counts["a23_cic_intake"]=a23
    if owner_witness is not None:counts["owner_witness_execution"]=owner_witness
    if late_b is not None:counts["late_independent_intake"]=late_b
    if a24 is not None:counts["a24_cic_intake"]=a24;counts["a24_human_correspondence"]=human
    if b18 is not None:counts["b18_intake"]=b18
    if a25 is not None:counts["a25_cic_intake"]=a25;counts["a25_correspondence"]=correspondence
    if a26 is not None:counts["a26_cic_intake"]=a26;counts["a26_rights_endings"]=rights
    if b19 is not None:counts["b19_intake"]=b19
    if b21 is not None:counts["b21_cic_intake"]=b21
    if b20 is not None:counts["b20_intake"]=b20
    if a27 is not None:counts["a27_cic_intake"]=a27
    if b22 is not None:counts["b22_cic_intake"]=b22;counts["b22_speakability"]=speakability
    if mine_b21 is not None:counts["mine_b21_intake"]=mine_b21
    if a28 is not None:counts["a28_cic_intake"]=a28
    if broad is not None:counts["broad_first_pass"]=broad
    if breadth2 is not None:counts["breadth2"]=breadth2
    if missing_power is not None:counts["missing_power_focus"]=missing_power
    if higher_order is not None:counts["higher_order_focus"]=higher_order
    if breadth3 is not None:counts["breadth3_intake"]=breadth3
    if breadth4 is not None:counts["breadth4_intake"]=breadth4
    if sensory is not None:counts["sensory_r87_intake"]=sensory
    if historical_world is not None:counts["historical_world_r87_intake"]=historical_world
    if social_life is not None:counts["social_life_r87_intake"]=social_life
    if relational_powers is not None:counts["relational_powers_r87_intake"]=relational_powers
    if practical_economy is not None:counts["practical_economy_r87_intake"]=practical_economy
    if property_integrated is not None:counts["property_r87_intake"]=property_integrated
    if provider_integrated is not None:counts["provider_r87_intake"]=provider_integrated
    if entrance_integrated is not None:counts["entrance_r87_intake"]=entrance_integrated
    if course_integrated is not None:counts["course_r87_intake"]=course_integrated
    if ordinary_scope is not None:counts["ordinary_scope_r87_intake"]=ordinary_scope
    if cultural_obligation is not None:counts["cultural_obligation_r87_intake"]=cultural_obligation
    if finite_time is not None:counts["finite_time_r87_intake"]=finite_time
    if g4_b31 is not None:counts["g4_b31_recovery_intake"]=g4_b31
    if coactor_material is not None:counts["coactor_material_r87_intake"]=coactor_material
    if external_history is not None:counts["external_history_r87_intake"]=external_history
    if empirical_expression is not None:counts["empirical_expression_r87_intake"]=empirical_expression
    if b41 is not None:counts["b41_intake"]=b41
    return g,counts,outside
def meta(bundle,counts,outside):
    return {"schema":SCHEMA,"source_lock_sha256":sha((bundle/"r2_source_locks.json").read_bytes()),"counts":counts,"capability_amendments":[list(v) for v in outside],"scope":"Derived organization, source-qualified author replay and B03 proposed grouping; no new semantic or protected receiving or separate deferred backlog. Any actual relation witnesses are explicitly scoped to the pinned source and named execution; no whole realization proof. Four pinned requirement replay adapters plus CO-B auxiliary and full coverage replay at author scope; no whole historical/actual implementation completeness."}
def materialize(bundle,b03):
    require(not (bundle/"ORG_MANIFEST.json").exists(),"ORG_ALREADY_MATERIALIZED")
    require(blob(b03.read_bytes())==B03["blob"],"B03_BLOB")
    shutil.copyfile(b03,bundle/"B03_RECURSIVE_ORGANIZATION_MULCH_COURT.md")
    for n in ("neighbor_mine_org.py","test_neighbor_mine_org.py","neighbor_mine_effective.py","test_neighbor_mine_effective.py","neighbor_mine_co.py","test_neighbor_mine_co.py","test_neighbor_mine_b04.py","neighbor_mine_reverse_impact.py"):shutil.copyfile(Path(__file__).with_name(n),bundle/n)
    c=conn(bundle/"neighbor_mine.sqlite",False);g,counts,outside=derive(bundle,c)
    with c:
        c.executescript(DDL)
        for t,rows in g.rows().items():
            if rows:c.executemany("INSERT INTO "+t+" VALUES("+",".join("?" for _ in rows[0])+")",rows)
    c.close();(bundle/"ORG_MANIFEST.json").write_text(json.dumps(meta(bundle,counts,outside),indent=2)+"\n");rehash(bundle)
def validate(bundle,lock):
    require(sha((bundle/"r2_source_locks.json").read_bytes())==lock,"ORG_LOCK")
    require(blob((bundle/"B03_RECURSIVE_ORGANIZATION_MULCH_COURT.md").read_bytes())==B03["blob"],"B03_BLOB")
    c=conn(bundle/"neighbor_mine.sqlite")
    require(c.execute("PRAGMA integrity_check").fetchall()==[("ok",)] and not c.execute("PRAGMA foreign_key_check").fetchall(),"ORG_DB_INTEGRITY")
    g,counts,outside=derive(bundle,c)
    for t,rows in g.rows().items():require(set(c.execute("SELECT * FROM "+t))==set(rows) and c.execute("SELECT count(*) FROM "+t).fetchone()[0]==len(rows),"ORG_ROUNDTRIP:"+t)
    result=meta(bundle,counts,outside);require(result==read(bundle/"ORG_MANIFEST.json"),"ORG_META");c.close();return result
def trusted(bundle,expected):
    m=authenticate_query(bundle,expected);require(sha((bundle/"ORG_MANIFEST.json").read_bytes())==m["payloads"]["ORG_MANIFEST.json"]["sha256"],"ORG_METADATA_HASH")
    return conn(bundle/"neighbor_mine.sqlite")
def object_at(c,i,version,expand=False):
    row=c.execute("SELECT o.kind,v.version,v.previous_version,v.relation_type,v.grade,v.payload,v.provenance FROM org_object o JOIN org_version v ON v.object_id=o.id WHERE o.id=? AND v.version=?",(i,version)).fetchone()
    require(row is not None,"ORG_VERSION_IDENTITY_MISMATCH:"+str(i)+":"+str(version))
    k,v,p,t,g,data,refs=row;out={"id":i,"kind":k,"version":v,"previous_version":p,"relation_type":t,"grade":g,"provenance":json.loads(refs)}
    if expand:out["payload"]=json.loads(data)
    return out
def current(c,i,expand=False):
    row=c.execute("SELECT version FROM org_head WHERE object_id=?",(i,)).fetchone()
    require(row is not None,"ORG_ID_NOT_LOCATED_NO_ABSENCE_CLAIM:"+str(i))
    return object_at(c,i,row[0],expand)
def endpoint_binding(c,i,v,native,role,grade,expand=False):
    if i is None:return {"native_reference":native,"role":role,"binding_grade":grade,"asserted_endpoint":None,"current_endpoint":None,"disposition":"UNRESOLVED_NATIVE_REFERENCE"}
    now=current(c,i,expand)
    pin=object_at(c,i,v,expand) if v else None
    def compact(q):
        if q is None:return None
        if expand:return q
        return {k:q[k] for k in ("id","kind","version","previous_version","grade","relation_type")}
    return {"native_reference":native,"role":role,"binding_grade":grade,"asserted_endpoint":compact(pin),"current_endpoint":compact(now),"disposition":"HISTORICAL_PIN_DIVERGED_REVIEW_REQUIRED" if pin and pin["version"]!=now["version"] else "EXACT_PIN_CURRENT" if pin else "IDENTITY_ONLY_NO_VERSION_BINDING"}
def participant_bindings(c,version,expand=False):
    return [endpoint_binding(c,*r,expand=expand) for r in c.execute("SELECT endpoint_id,endpoint_version,native_reference,role,binding_grade FROM org_participant WHERE version=? ORDER BY ordinal",(version,))]
def group_contract(payload):
    if not isinstance(payload,dict):return False
    return bool(isinstance(payload.get("label"),str) and payload["label"].strip() and isinstance(payload.get("membership_types"),list) and all(isinstance(x,str) and x.strip() for x in payload["membership_types"]) and len(set(payload["membership_types"]))==len(payload["membership_types"]) and isinstance(payload.get("trigger"),list) and payload["trigger"] and all(isinstance(x,str) and x.strip() for x in payload["trigger"]))
def resolve(c,i):
    if i is None:return None
    for x in (i,"CIC:"+i,"FUNC:"+i):
        if c.execute("SELECT 1 FROM org_object WHERE id=?",(x,)).fetchone():return x
    raise ValueError("ORG_FOCUS_NOT_LOCATED_NO_ABSENCE_CLAIM:"+i)
def related(c,i,limit,offset):
    return [current(c,r[0]) for r in c.execute("SELECT DISTINCT v.object_id FROM org_participant p JOIN org_version v ON v.version=p.version JOIN org_head h ON h.version=v.version WHERE p.endpoint_id=? ORDER BY v.object_id LIMIT ? OFFSET ?",(i,limit,offset))]
def groups(c,i):
    if i is None:return [x[0] for x in c.execute("SELECT id FROM org_object WHERE kind='group' ORDER BY id")]
    if current(c,i)["kind"]=="group":return [i]
    return [x[0] for x in c.execute("""SELECT DISTINCT g.endpoint_id FROM org_participant p JOIN org_head h ON h.version=p.version JOIN org_participant g ON g.version=p.version AND g.role='group' JOIN org_object o ON o.id=g.endpoint_id AND o.kind='group' WHERE p.endpoint_id=? ORDER BY g.endpoint_id""",(i,))]
def opportunity(c,i,lane,limit,offset):
    group=current(c,i,True);members=[]
    if not group_contract(group["payload"]):
        return {"opportunity_id":digest(["HELD_QUERY_CONTRACT",group["version"],lane]),"group":group,"member_count_at_scope":0,"membership_judgment_count_at_scope":0,"members":[],"trigger":[],"scope":"HELD_GROUP_QUERY_CONTRACT_NOT_ABSENCE"}
    sql="""SELECT v.object_id,p.endpoint_id,p.endpoint_version,p.native_reference,p.role,p.binding_grade,g.endpoint_id,g.endpoint_version,g.native_reference,g.role,g.binding_grade FROM org_head h JOIN org_version v ON v.version=h.version JOIN org_participant g ON g.version=v.version AND g.role='group' JOIN org_participant p ON p.version=v.version AND p.role='member' WHERE g.endpoint_id=? ORDER BY v.object_id,p.ordinal,g.ordinal"""
    for rid,eid,ev,en,er,eg,gid,gv,gn,gr,gg in c.execute(sql,(i,)):
        ref=eid or en
        if lane and ref.startswith("CIC:") and not ref.startswith("CIC:"+lane+"-"):continue
        if lane and not ref.startswith("CIC:") and not ref.startswith(lane+"-"):continue
        membership=current(c,rid,True);mb=endpoint_binding(c,eid,ev,en,er,eg,False);gb=endpoint_binding(c,gid,gv,gn,gr,gg,False)
        if mb["disposition"]=="HISTORICAL_PIN_DIVERGED_REVIEW_REQUIRED" and mb["current_endpoint"]["kind"]=="group":mb=endpoint_binding(c,eid,ev,en,er,eg,True)
        if gb["disposition"]=="HISTORICAL_PIN_DIVERGED_REVIEW_REQUIRED":gb=endpoint_binding(c,gid,gv,gn,gr,gg,True)
        pinned_group=gb["asserted_endpoint"]
        typ=membership["relation_type"]
        was_in=bool(pinned_group and typ in object_at(c,gid,gv,True)["payload"].get("membership_types",[]));now_in=typ in group["payload"]["membership_types"]
        # Keep older type bindings even if the current grouping no longer selects that type.
        if not (was_in or now_in):continue
        q=mb["asserted_endpoint"] or {"id":ref,"version":None,"disposition":"NO_ASSERTED_ENDPOINT_VERSION"}
        if eid and eid.startswith("CIC:") and mb["disposition"]=="EXACT_PIN_CURRENT":
            row=c.execute("SELECT native_status,residual FROM criterion WHERE id=?",(eid[4:],)).fetchone();q={**q,"native_status":row[0],"remaining_boundary":row[1]}
        members.append({"member":{k:v for k,v in q.items() if k!="payload"},"membership":membership,"member_binding":mb,"group_binding":gb,"type_scope":{"asserted_group_selected":was_in,"current_group_selected":now_in},"disposition":"REVIEW_REQUIRED_NO_AUTOMATIC_REBIND" if mb["disposition"]!="EXACT_PIN_CURRENT" or gb["disposition"]!="EXACT_PIN_CURRENT" or not was_in or not now_in else "EXACT_HISTORICAL_BINDING_STILL_CURRENT"})
    for m in members:
        prior=m["membership"]["previous_version"]
        if prior:
            m["prior_membership"]={"asserted":{k:v for k,v in object_at(c,m["membership"]["id"],prior).items() if k!="provenance"},"bindings":participant_bindings(c,prior),"disposition":"HISTORICAL_RELATION_MEANING_RETAINED_CURRENT_PROPOSAL_NOT_AUTOMATIC_READJUDICATION"}
    resolution=[[m["membership"]["version"],m["member_binding"]["asserted_endpoint"]["version"] if m["member_binding"]["asserted_endpoint"] else None,m["member_binding"]["current_endpoint"]["version"] if m["member_binding"]["current_endpoint"] else None,m["group_binding"]["asserted_endpoint"]["version"] if m["group_binding"]["asserted_endpoint"] else None,m["type_scope"],m["disposition"]] for m in members]
    return {"opportunity_id":digest(["DEFERRED_MULCH_VERSIONED_RESOLUTION",group["version"],lane,resolution]),"group":group,"member_count_at_scope":len({m["member"]["id"] for m in members}),"membership_judgment_count_at_scope":len({m["membership"]["id"] for m in members}),"members":members[offset:offset+limit],"trigger":group["payload"]["trigger"],"version_expansion":"Use neighbor_mine_org.py inspect-version BUNDLE ID VERSION --expected-package-manifest-sha256 DIGEST for exact full historical/current bodies and participants.","scope":"Source-anchored proposed movement; historical bindings and changed current endpoints are distinct. No automatic rebind, semantic synthesis or new open-task inventory."}
def query(bundle,cmd,ident=None,lane=None,limit=5,offset=0,expected=None,focus=None,expand=False):
    require(1<=limit<=30 and offset>=0,"ORG_QUERY_BOUND");c=trusted(bundle,expected);i=resolve(c,focus if cmd=="frontier" else ident)
    if cmd=="impact" and ident and ident.startswith("REL:R87:"):
        require(i==ident and current(c,i)["relation_type"]=="proposed_shared_construction_relationship","NOT_SHARED_CONSTRUCTION_RELATION")
    data={"scope":"AUTHENTICATED_PINNED_DERIVED_ORGANIZATION_NOT_REALIZATION","focus":i}
    if cmd in ("frontier","impact"):data["deferred_mulch"]=[opportunity(c,g,lane,limit,offset) for g in groups(c,i)[:limit]]
    if cmd=="impact" and i:
        from neighbor_mine_reverse_impact import constructional_reverse_impact
        data["constructional_reverse_impact"]=constructional_reverse_impact(c,i,limit,offset)
    if cmd not in ("frontier","impact"):
        data["object"]=current(c,i,expand);data["relationships"]=related(c,i,limit,offset)
        data["groups"]=[current(c,g) for g in groups(c,i)[:limit]]
        data["ancestry"]=[dict(zip(("version","previous_version","grade"),x)) for x in c.execute("SELECT version,previous_version,grade FROM "+("org_version_nm" if c.execute("SELECT 1 FROM sqlite_master WHERE name='org_version_nm'").fetchone() else "org_version")+" WHERE object_id=? ORDER BY rowid",(i,))]
        data["participants"]=[dict(zip(("endpoint_id","endpoint_version","native_reference","role","binding_grade"),x)) for x in c.execute("SELECT endpoint_id,endpoint_version,native_reference,role,binding_grade FROM org_participant WHERE version=? ORDER BY ordinal",(data["object"]["version"],))]
        data["participant_bindings"]=participant_bindings(c,data["object"]["version"])
    if i and i.startswith(("CO-A:","CO-B:","NEIGHBOR-A:","NEIGHBOR-B:")):
        data["historical_comparisons"]=[x for x in related(c,i,limit,offset) if x["kind"]=="comparison"]
    c.close();return data
# Record-level proposal mechanics, isolated from any authoritative source write. Preview is the only public RECEIVE.
def prepare_delta(c,p):
    i=p["identity"];kind=p["kind"];require(i.startswith("PROPOSAL:") and kind in ("group","membership","comparison","relation"),"RECEIVE_PROPOSAL_SCOPE")
    require(p["grade"]=="PROVISIONAL_ORGANIZATION_PROPOSAL","RECEIVE_AUTHORITY_PROMOTION")
    row=c.execute("SELECT h.version,o.kind FROM org_head h JOIN org_object o ON o.id=h.object_id WHERE h.object_id=?",(i,)).fetchone();old=row[0] if row else None
    require(not row or row[1]==kind,"RECEIVE_KIND_IDENTITY_CONFLICT")
    require(old==p["expected_version"],"RECEIVE_EXPECTED_BEFORE_CONFLICT")
    require(kind!="group" or group_contract(p["payload"]),"RECEIVE_GROUP_QUERY_CONTRACT")
    basis=p["basis_versions"];ancestry=p["ancestor_versions"]
    require(isinstance(basis,list) and isinstance(ancestry,list) and basis and ancestry and (old is None or old in ancestry),"RECEIVE_ANCESTRY_OR_BASIS_REQUIRED")
    for v in basis+ancestry:require(c.execute("SELECT 1 FROM org_version WHERE version=?",(v,)).fetchone(),"RECEIVE_UNKNOWN_VERSION")
    dest=current(c,p["existing_receiving_record"]);require(dest["kind"].startswith("source_"),"RECEIVE_COMPETENT_EXISTING_RECORD_REQUIRED")
    if "expected_receiving_version" in p:require(dest["version"]==p["expected_receiving_version"],"RECEIVE_DESTINATION_VERSION_CONFLICT")
    parts=[]
    for x in p["participants"]:
        q=current(c,x["id"]);v=x["expected_version"];historical=x.get("binding_mode")=="HISTORICAL_EXACT_PIN"
        require(historical or q["version"]==v,"RECEIVE_PARTICIPANT_VERSION_CONFLICT")
        object_at(c,x["id"],v);require(isinstance(x["role"],str) and x["role"].strip(),"RECEIVE_PARTICIPANT_ROLE")
        parts.append((x["id"],v,x["id"],x["role"],"PROVISIONAL_HISTORICAL_EXACT_PIN" if historical else "PROVISIONAL_EXACT_VERSION_PROPOSAL"))
    if kind=="membership":require(isinstance(p["relation_type"],str) and p["relation_type"].strip() and any(x[3]=="group" and current(c,x[0])["kind"]=="group" for x in parts) and any(x[3]=="member" for x in parts),"RECEIVE_MEMBERSHIP_QUERY_CONTRACT")
    base=p["base_manifest_sha256"];require(isinstance(base,str) and len(base)==64 and all(v in "0123456789abcdef" for v in base),"RECEIVE_BASE_FORMAT")
    refs=[{"basis_versions":basis,"ancestor_versions":ancestry,"existing_receiving_record":dest["id"],"expected_receiving_version":dest["version"],"base_manifest_sha256":base}]
    payload=p["payload"];v=digest([i,kind,old,p["relation_type"],p["grade"],payload,refs,parts])
    return {"identity":i,"kind":kind,"expected_version":old,"version_row":[v,i,old,p["relation_type"],p["grade"],dump(payload),dump(refs)],"participant_rows":[[v,n,*x] for n,x in enumerate(parts)],"receiving_record":dest,"base_manifest_sha256":base,"status":"PROPOSED_NOT_RECEIVED"}
def apply_disposable_delta(c,d,*,expected_base_manifest_sha256):
    """Validate actual content before append; only in caller-controlled disposable transaction."""
    require(c.in_transaction,"RECEIVE_DISPOSABLE_TRANSACTION_REQUIRED")
    require(d["base_manifest_sha256"]==expected_base_manifest_sha256,"RECEIVE_BASE_MISMATCH")
    i=d["identity"];kind=d["kind"];v,vid,prior,typ,grade,raw,refraw=d["version_row"]
    require(i==vid and prior==d["expected_version"] and i.startswith("PROPOSAL:") and grade=="PROVISIONAL_ORGANIZATION_PROPOSAL" and d["status"]=="PROPOSED_NOT_RECEIVED","RECEIVE_DELTA_IDENTITY_OR_AUTHORITY")
    refs=json.loads(refraw);payload=json.loads(raw);parts=d["participant_rows"]
    require(raw==dump(payload) and refraw==dump(refs) and all(len(x)==7 and x[:2]==[v,n] for n,x in enumerate(parts)),"RECEIVE_DELTA_CANONICAL_SHAPE")
    require(digest([i,kind,prior,typ,grade,payload,refs,[x[2:] for x in parts]])==v,"RECEIVE_DELTA_CONTENT_HASH")
    require(len(refs)==1 and refs[0]["base_manifest_sha256"]==expected_base_manifest_sha256,"RECEIVE_BASE_MISMATCH")
    ref=refs[0];row=c.execute("SELECT h.version,o.kind FROM org_head h JOIN org_object o ON o.id=h.object_id WHERE h.object_id=?",(i,)).fetchone();old=row[0] if row else None
    require(not row or row[1]==kind,"RECEIVE_KIND_IDENTITY_CONFLICT")
    if old==v:
        require(list(c.execute("SELECT * FROM org_version WHERE version=?",(v,)).fetchone())==d["version_row"] and [list(x) for x in c.execute("SELECT * FROM org_participant WHERE version=? ORDER BY ordinal",(v,))]==parts,"RECEIVE_IDEMPOTENT_CONTENT_CONFLICT");return "ALREADY_APPLIED"
    require(old==prior,"RECEIVE_EXPECTED_BEFORE_OR_AUTHORITY")
    proposal={"identity":i,"kind":kind,"expected_version":prior,"relation_type":typ,"grade":grade,"payload":payload,"basis_versions":ref["basis_versions"],"ancestor_versions":ref["ancestor_versions"],"existing_receiving_record":ref["existing_receiving_record"],"expected_receiving_version":ref["expected_receiving_version"],"base_manifest_sha256":expected_base_manifest_sha256,"participants":[{"id":x[2],"expected_version":x[3],"role":x[5],"binding_mode":"HISTORICAL_EXACT_PIN" if x[6]=="PROVISIONAL_HISTORICAL_EXACT_PIN" else "CURRENT_EXACT_PIN"} for x in parts]}
    checked=prepare_delta(c,proposal);require(checked==d,"RECEIVE_DELTA_REAUTHENTICATION_MISMATCH")
    if old is None:c.execute("INSERT INTO org_object VALUES(?,?)",(i,kind))
    c.execute("INSERT INTO org_version VALUES(?,?,?,?,?,?,?)",d["version_row"])
    c.executemany("INSERT INTO org_participant VALUES(?,?,?,?,?,?,?)",parts)
    if old:c.execute("UPDATE org_head SET version=? WHERE object_id=? AND version=?",(v,i,old))
    else:c.execute("INSERT INTO org_head VALUES(?,?)",(i,v))
    return "APPENDED"
def receive_preview(bundle,p,expected):
    c=trusted(bundle,expected);require(p["base_manifest_sha256"]==expected,"RECEIVE_BASE_MISMATCH")
    out=prepare_delta(c,p);c.close();return out
def main():
    p=argparse.ArgumentParser();s=p.add_subparsers(dest="cmd",required=True)
    q=s.add_parser("materialize");q.add_argument("bundle",type=Path);q.add_argument("b03",type=Path)
    q=s.add_parser("validate");q.add_argument("bundle",type=Path);q.add_argument("--expected-lock-sha256",required=True)
    q=s.add_parser("inspect-version");q.add_argument("bundle",type=Path);q.add_argument("identity");q.add_argument("version");q.add_argument("--expected-package-manifest-sha256",required=True)
    q=s.add_parser("receive");q.add_argument("bundle",type=Path);q.add_argument("proposal",type=Path);q.add_argument("--expected-package-manifest-sha256",required=True)
    a=p.parse_args()
    if a.cmd=="materialize":materialize(a.bundle.resolve(),a.b03.resolve())
    elif a.cmd=="validate":print(dump(validate(a.bundle.resolve(),a.expected_lock_sha256)))
    elif a.cmd=="inspect-version":
        c=trusted(a.bundle.resolve(),a.expected_package_manifest_sha256);print(dump({"object":object_at(c,a.identity,a.version,True),"participants":participant_bindings(c,a.version,True)}));c.close()
    else:print(dump(receive_preview(a.bundle.resolve(),read(a.proposal),a.expected_package_manifest_sha256)))
if __name__=="__main__":
    try:main()
    except (ValueError,KeyError,FileNotFoundError,sqlite3.Error) as e:print("REFUSED:",e,file=sys.stderr);sys.exit(1)
