#!/usr/bin/env python3
"""Contemporary actual implementation projection. Static definition/call syntax is not runtime reachability.
Actual scoped comparisons are proposed, source-qualified existing B05 judgments tested against R87.
No independent archival denominator, no organism engineering or authority grant."""
import argparse,ast,json,shutil,subprocess
from pathlib import Path
from neighbor_mine import require,read,blob,sha,dump
CO="SEAM/ORACLE/UM_SOROK_ORGANISM_R3/"
NEI="SEAM/NEIGHBORMULCH/"
PKG=CO+"um_sorok_organism/"
LOCK_BLOB="f96cb6e68dc560230d47bae29aed3c840ce286ed"
LOCK_NAME="actual_source_lock.json"
REVIEW_NAME="B05_EXPRESSIVE_RECEPTION_CONSTRUCTION_MULCH.md"
def git(repo,*args):return subprocess.check_output(["git","-C",str(repo),*args])
def scope(p):
    return (p.startswith(PKG) and p.endswith(".py") or p.startswith(CO) and "/" not in p[len(CO):] and p.endswith(".py") and not p[len(CO):].startswith("test_") or p.startswith(NEI) and "/" not in p[len(NEI):] and p.endswith(".py"))
def source_id(path,name=None):return "ACTUAL:"+path+("::"+name if name else "")
def load_lock(bundle):
    raw=(bundle/LOCK_NAME).read_bytes();require(blob(raw)==LOCK_BLOB,"ACTUAL_LOCK_EXTERNAL_BLOB")
    return json.loads(raw)
def prepare(bundle,checkout,review,lock_path,b06_review,b07_review):
    require(not (bundle/LOCK_NAME).exists(),"ACTUAL_ALREADY_PREPARED")
    require(blob(lock_path.read_bytes())==LOCK_BLOB,"ACTUAL_LOCK_EXTERNAL_BLOB")
    lock=read(lock_path);require(git(checkout,"rev-parse","HEAD").decode().strip()==lock["cut"],"ACTUAL_CHECKOUT_CUT")
    require(git(checkout,"rev-parse","HEAD^{tree}").decode().strip()==lock["tree"],"ACTUAL_TREE_ID")
    names=git(checkout,"ls-tree","-r","--name-only",lock["cut"]).decode().splitlines()
    expected={x["path"] for x in lock["files"] if x["role"]=="IMPLEMENTATION_PYTHON"}
    require({p for p in names if scope(p)}==expected,"ACTUAL_DECLARED_TREE_SCOPE")
    for x in lock["files"]:
        raw=git(checkout,"show",lock["cut"]+":"+x["path"])
        require(blob(raw)==x["blob"] and len(raw)==x["bytes"],"ACTUAL_SOURCE_BYTES:"+x["path"])
        out=bundle/"actual_source"/x["path"];out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(raw)
    rr=lock["review"];require(git(review,"rev-parse","HEAD").decode().strip()==rr["cut"],"B05_CHECKOUT_CUT")
    raw=git(review,"show",rr["cut"]+":"+rr["path"]);require(blob(raw)==rr["blob"],"B05_SOURCE_BYTES")
    (bundle/REVIEW_NAME).write_bytes(raw)
    rr=lock["review_b06"];require(git(b06_review,"rev-parse","HEAD").decode().strip()==rr["cut"],"B06_CHECKOUT_CUT")
    raw=git(b06_review,"show",rr["cut"]+":"+rr["path"]);require(blob(raw)==rr["blob"],"B06_SOURCE_BYTES")
    (bundle/"B06_PREPROJECT_ORDINARY_LIFE_CORRESPONDENCE.md").write_bytes(raw)
    rr=lock["review_b07"];require(git(b07_review,"rev-parse","HEAD").decode().strip()==rr["cut"],"B07_CHECKOUT_CUT")
    raw=git(b07_review,"show",rr["cut"]+":"+rr["path"]);require(blob(raw)==rr["blob"],"B07_SOURCE_BYTES")
    (bundle/"B07_INSTITUTIONAL_POWER_CORRESPONDENCE.md").write_bytes(raw)
    shutil.copyfile(lock_path,bundle/LOCK_NAME)
    # Mandatory stages consume exact reproduction and Other evidence. Optional
    # stage modules may be imported on a cold bundle, but their activation locks
    # are deliberately not copied here; the existing presence guards govern.
    for n in ("neighbor_mine_actual.py","test_neighbor_mine_actual.py",
              "neighbor_mine_actual_b06.py","neighbor_mine_actual_b07.py",
              "neighbor_mine_actual_wage.py","wage_spec_pins.json",
              "neighbor_mine_actual_reproduction.py","reproduction_floor_probe_receipt.json",
              "probe_reproductive_care_floor.py","reproduction_spec_pins.json","reproduction_residuals.json",
              "neighbor_mine_actual_other.py","probe_triadic_afterlife.py",
              "triadic_afterlife_probe_receipt.json","other_spec_pins.json","other_residuals.json",
              "neighbor_mine_actual_routine.py","neighbor_mine_b13_receive.py",
              "neighbor_mine_actual_visitor.py","neighbor_mine_actual_generative.py",
              "neighbor_mine_shared_context.py"):
        shutil.copyfile(Path(__file__).with_name(n),bundle/n)
class DirectCalls(ast.NodeVisitor):
    def __init__(self):self.calls=[]
    def visit_FunctionDef(self,n):pass
    visit_AsyncFunctionDef=visit_FunctionDef
    visit_ClassDef=visit_FunctionDef
    def visit_Call(self,n):
        # Source range plus unparsed callee syntax is a nomination, never an actual edge.
        self.calls.append({"line":n.lineno,"column":n.col_offset,"callee_syntax":ast.unparse(n.func)})
        self.generic_visit(n)
class Declarations(ast.NodeVisitor):
    def __init__(self):self.stack=[];self.rows=[];self.names=set()
    def record(self,n,kind):
        base=".".join(self.stack+[n.name]);name=base
        if name in self.names:name=base+"@"+str(n.lineno)
        require(name not in self.names,"ACTUAL_DECLARATION_COLLISION");self.names.add(name)
        calls=DirectCalls()
        for b in n.body:calls.visit(b)
        self.rows.append((name,kind,n.lineno,n.end_lineno,calls.calls))
        self.stack.append(name.rsplit(".",1)[-1]);self.generic_visit(n);self.stack.pop()
    def visit_FunctionDef(self,n):self.record(n,"actual_function")
    def visit_AsyncFunctionDef(self,n):self.record(n,"actual_async_function")
    def visit_ClassDef(self,n):self.record(n,"actual_class")
def extend(bundle,c,g):
    lock=load_lock(bundle);require(lock["schema"]=="NEIGHBOR_MINE_ACTUAL_SOURCE_LOCK_V1","ACTUAL_SCHEMA")
    review=lock["review"];raw=(bundle/REVIEW_NAME).read_bytes();require(blob(raw)==review["blob"],"B05_SOURCE_BYTES")
    source={};lines={};defs={};n_calls=0
    for d in lock["files"]:
        path=d["path"];raw=(bundle/"actual_source"/path).read_bytes();require(blob(raw)==d["blob"] and len(raw)==d["bytes"],"ACTUAL_SOURCE_BYTES:"+path)
        source[path]={"cut":lock["cut"],"path":path,"blob":d["blob"]};lines[path]=raw.decode("utf-8").splitlines()
        if d["role"]!="IMPLEMENTATION_PYTHON":continue
        astree=ast.parse(raw,filename=path);v=Declarations();v.visit(astree)
        calls=DirectCalls()
        for n in astree.body:calls.visit(n)
        module=source_id(path)
        g.add(module,"actual_module",{"path":path,"role":"DECLARED_CONTEMPORARY_PYTHON_SURFACE","bytes":d["bytes"],"declarations":len(v.rows),"top_level_call_sites":calls.calls,"reachability":"UNASSESSED","scope":"Actual source, not execution or product entrypoint proof."},"CONTEMPORARY_SOURCE_INSPECTED_STATIC",[source[path]])
        n_calls+=len(calls.calls)
        for name,kind,a,b,call in v.rows:
            i=source_id(path,name);require(i not in defs,"ACTUAL_ID_COLLISION")
            ref={**source[path],"lines":[a,b],"selector":name}
            defs[i]=ref;n_calls+=len(call)
            g.add(i,kind,{"path":path,"symbol":name,"line_span":[a,b],"call_sites":call,"call_sites_grade":"STATIC_SYNTAX_ONLY_NOT_RESOLVED_OR_EXECUTED","reachability":"UNASSESSED"},"CONTEMPORARY_SOURCE_DEFINITION_NOT_REACHABILITY",[ref],participants=[(module,"declared_in",True)])
    def anchor(path,a,b,needle):
        require(1<=a<=b<=len(lines[path]) and needle in "\n".join(lines[path][a-1:b]),"ACTUAL_SOURCE_ANCHOR:"+path+":"+str(a))
        return {**source[path],"lines":[a,b],"selector":needle}
    def sym(file,name):return source_id(PKG+file,name)
    runtime=sym("runtime.py","ConstitutiveRuntime.step")
    writer=sym("world.py","attach_actual_utterance")
    reader=sym("world.py","project_recursive_actor_sign")
    selfrec=sym("expectation_afterlife.py","own_vocal_reception")
    offer=sym("expectation_afterlife.py","possible_self_expression_affects")
    admit=sym("expectation_afterlife.py","admit_activity_affect")
    dispatch=sym("development.py","_admit_in_place")
    recruit=sym("expectation_afterlife.py","annotate_activity_affects")
    compose=sym("constitution.py","compose")
    surface=source_id(NEI+"neighbor_runtime.py","NeighborEncounter.private_surface")
    beat=source_id(NEI+"neighbor_runtime.py","NeighborEncounter.independent_actor_beat")
    contrib=source_id(NEI+"neighbor_runtime.py","NeighborEncounter.contribute")
    r57=CO+"tests/test_expressive_self_reconstitution_r57.py"
    r35=NEI+"tests/test_neighbor_expressive_reentry_r35.py"
    r39=NEI+"tests/test_neighbor_lexical_occurrence_r39.py"
    ev57=[anchor(r57,138,147,"test_same_performed_expression_different_psychological_afterlife"),{"execution":lock["execution"][0]}]
    ev35=[anchor(r35,264,286,"test_positive_acquired_cadence_actual_acknowledgement_and_private_afterlife"),{"execution":lock["execution"][1]}]
    ev39=[anchor(r39,73,136,"test_actual_words_actor_specific_receipts_and_cold_finite_surface"),{"execution":lock["execution"][1]}]
    # Distinct relation objects: code-inspected exact paths, named sourcefree witness only at stated scope.
    relations=[
      ("ACTUAL-REL:R87:performed_lexical_occurrence","actual_expression_writer",[(runtime,"dispatch"),(writer,"world_writer")],[anchor(PKG+"runtime.py",1014,1031,"attach_actual_utterance(world,principal,summary"),anchor(PKG+"world.py",143,183,"LEXICAL_REALIZATION_NOT_ACTUAL_SPEAK")]+ev39,"Actual locally settled actor-selected SPEAK gets lexical realization on same objective cue/history; malformed writer input aborts. Not new act, truth, universal verbal or nonverbal expression."),
      ("ACTUAL-REL:R87:directional_actor_sign","actual_world_sign_access",[(writer,"source_writer"),(reader,"actor_access_projection"),(runtime,"personal_cue_consumer")],[anchor(PKG+"world.py",185,255,"not_actor_attention_or_understanding=True"),anchor(PKG+"runtime.py",1067,1095,"personal_cues")]+ev39,"Qualified actual cue to differentiated actor access; own source bypasses other channel condition; lexical eligibility is not attention or comprehension."),
      ("ACTUAL-REL:R87:own_vocal_evidence","actual_own_vocal_evidence",[(reader,"access_projection"),(selfrec,"own_receipt_constructor"),(runtime,"experience_writer")],[anchor(PKG+"expectation_afterlife.py",406,422,"if len(signs)!=1:return None"),anchor(PKG+"runtime.py",1257,1272,"own_vocal_reception(actors[aid],experience)")]+ev57,"Own performed participated SPEAK and unique perceived auditory cue yields receipt/cadence; receipt is not independently varied noticing and not self-explanation. R57 receipt exists in both formation arms."),
      ("ACTUAL-REL:R87:optional_affective_afterlife","actual_optional_formation_and_recruitment",[(selfrec,"receipt_basis"),(offer,"formation_offer"),(runtime,"development_payload"),(dispatch,"admission_dispatch"),(admit,"affect_writer"),(recruit,"later_option_annotation"),(compose,"situated_composition")],[anchor(PKG+"expectation_afterlife.py",511,579,"possible_self_expression_affects"),anchor(PKG+"runtime.py",1514,1518,"historically_possible_self_expression_affects"),anchor(PKG+"development.py",825,829,"admit_activity_affect"),anchor(PKG+"constitution.py",795,799,"annotate_activity_affects")]+ev57,"Optional historically qualified formation enters actual later situated option; controlled test WAIT vs SPEAK with same HALTING performance after cold reopen, forged receipt rollback. Not general self-noticing, spontaneous provider affect or universal formation."),
      ("ACTUAL-REL:R87:finite_visitor_lexical_exposure","actual_visitor_surface_consumer",[(writer,"world_writer"),(surface,"visitor_finite_surface")],[anchor(NEI+"neighbor_runtime.py",1740,1795,"human_comprehension':'NOT_ESTABLISHED"),anchor(PKG+"world.py",143,183,"utterance_text_hash")]+ev39,"Actual event/cue/text identity bound into finite visitor presentation with access and no comprehension/truth guarantee."),
      ("ACTUAL-REL:R87:independent_beat","actual_independent_actor_dispatch",[(beat,"visitor_side_scheduler"),(runtime,"independent_actor_runtime")],[anchor(NEI+"neighbor_runtime.py",1096,1105,"self.runtime.step(actor_id)  # NEVER pass requested_action")]+ev35,"Visitor side invokes continuing actor's own plan without supplied requested action; does not alone demonstrate independent originating motives for every circumstance."),
    ]
    for i,t,parts,refs,desc in relations:
        require(all(x in defs for x,_ in parts),"ACTUAL_REL_ENDPOINT:"+i)
        g.add(i,"relation",{"operative_form":desc,"actual_cut":lock["cut"],"execution_grade":"EXACT_SHA_SOURCEFREE_NAMED_COURT_OBSERVED","adequacy":"BOUNDED_SOURCE_AND_TEST_WITNESS_NOT_FULL_HOMESPEC"},"ACTUAL_SOURCE_INSPECTED_NAMED_SOURCEFREE_WITNESS",refs,t,[(x,role,True) for x,role in parts])
    # B05 is a previously independently authored, proposed correspondence, not a new editable master.
    # Verify exact versions and actual source/consumer anchors before exposing it against R87.
    reviewlines=(bundle/REVIEW_NAME).read_text(encoding="utf-8").splitlines()
    matches=[i+1 for i,l in enumerate(reviewlines) if "**New construction-facing judgment:**" in l]
    require(len(matches)==1,"B05_JUDGMENT_ANCHOR")
    b05ref={**review,"line":matches[0],"selector":"New construction-facing judgment"}
    spec=[
      ("CO-A:CO-A-R54","f5280337f2e47e452b56a465891390cb0dc69f4056d05c8a29f0b0a2c39ecb0c","Actual performance and narrow later optional formation have bounded positive witnesses; compare same actual act with no notice versus qualified receipt/present experiential difference. Unperformed candidate remains distinct."),
      ("CO-B:B-CO-R075","6f583ecd0716baa3bc2a3fa7c385b0abd9e1664f06b680f38edec6fe0dd7d333","D04 corrected minimum does not require later operation. Current route qualifies cue evidence; actual notice/current significance without compulsory later formation remains unestablished by this witness. Preserve broader embodied and unsayable/mistaken-cause scope."),
      ("NEIGHBOR-A:NEI-A-R052","2d42afd80ffe6e58a1f507ec235943c93e63bea8c11520fe5d3d8af64a8901a5","Differentiate own actual experiential receipt, visitor access/noticing, independent outward acknowledgement and qualified later actor response; finite visitor exposure not private noticing. Existing R35 witness is bounded. No compulsory acknowledgement or durable change."),
      ("NEIGHBOR-B:NB-R062","eca24299831b47d60032904bc8c95191d3b556eb2b0b1f03a1110cac6b997f9e","Preserve independent self-receipt/acknowledgement alternatives and fallible later explanation; do not infer automatic self-knowledge or compulsory later change. Exact visitor response and actor receipt source path needs separate complete examination."),
    ]
    relids=[x[0] for x in relations]
    for i,v,residual in spec:
        require(g.head.get(i)==v,"ACTUAL_SPEC_VERSION_CHANGED:"+i)
        g.add("CORRESPONDENCE:R87:B05:"+i,"comparison",{"scope":"B05 independent proposed source synthesis, A exact R87 code/log requalification at bounded expressive slice. Existing competent G4/HOME receiving remains held.","adequacy":"PARTIAL_BOUNDED_NOT_FULLY_ADJUDICATED","remaining_transformation":residual,"positive":"Actual lexical writer/access, own vocal evidence and optional later formation; NEIGHBOR finite exposure and independent beat; named sourcefree execution at exact R87.","actual_consequence":"Controlled same-expression WAIT versus SPEAK after cold reopening; finite actual lexical exposure; rollback on forged/malformed receipt. Not live provider/human evidence.","next_owner":"Existing CO/NEIGHBOR runtime owners and competent G4/HOME receivers","falsifier":"Matched actual performance with independently varied notice and present significance, including actual reception with lawful no formation; separate access/actual acknowledgement/receipt and later account."},"SOURCE_QUALIFIED_PROPOSED_PARTIAL_CORRESPONDENCE",[b05ref,{"projected_version":v}]+[{"projected_version":g.head[j]} for j in relids],"required_actual_correspondence",[(i,"specified_requirement",True)]+[(j,"actual_relation_witness",True) for j in relids])
    # The transformation is a source-qualified existing B05 residual, not a new task master.
    cmpids=["CORRESPONDENCE:R87:B05:"+x[0] for x in spec]
    g.add("TRANSFORMATION:R87:B05:qualify_receipt_independent_of_formation","transformation",{"required_state":"Actual performed expression can be personally received or not; actual present significance without compulsory durably changed action; observer receipt and outward acknowledgement independently qualified; later self-account is a new fallible act.","remaining":"Demonstrate or extend the existing access/experience/development and visitor contribution owners to distinguish actual notice from cue eligibility. Test matched act/nonnotice/notice-without-formation; trace actual independent acknowledgement and later fallible explanation consumers. No bolt-on engine, no inferred universal absence.","adequacy":"PROPOSED_BOUNDED_REMAINING_TRANSFORMATION","owner":"Competent existing CO/NEIGHBOR implementation and G4/HOME owners","receiving":"NOT_COMPETENTLY_RECEIVED"},"B05_PROPOSED_CONSTRUCTION_RESIDUAL",[b05ref]+[{"projected_version":g.head[j]} for j in cmpids],"derived_remaining_transformation",[(j,"correspondence_basis",True) for j in cmpids]+[(j,"actual_owner_surface",True) for j in (runtime,selfrec,contrib,surface)])
    from neighbor_mine_actual_b06 import extend_b06
    b06=extend_b06(bundle,g,lock,anchor,defs)
    from neighbor_mine_actual_b07 import extend_b07
    b07=extend_b07(bundle,g,lock,anchor,defs)
    from neighbor_mine_actual_wage import extend_wage
    wage=extend_wage(bundle,g,lock,anchor,defs)
    from neighbor_mine_actual_reproduction import extend_reproduction
    reproduction=extend_reproduction(bundle,g,lock,anchor,defs)
    from neighbor_mine_actual_other import extend_other
    other=extend_other(bundle,g,lock,anchor,defs)
    from neighbor_mine_actual_routine import extend_routine
    routine=extend_routine(bundle,g,lock,anchor,defs) if (bundle/"routine_spec_pins.json").exists() else {"relations":0,"comparisons":0,"constituent_comparisons":0,"required_relations":0,"transformations":0}
    from neighbor_mine_b13_receive import extend_b13
    b13=extend_b13(bundle,g,lock,anchor,defs) if (bundle/"b13_receive_lock.json").exists() else {"relations":0,"comparisons":0,"constituent_comparisons":0,"required_relations":0,"transformations":0}
    from neighbor_mine_actual_visitor import extend_visitor
    visitor=extend_visitor(bundle,g,lock,anchor,defs) if (bundle/"visitor_spec_pins.json").exists() else {"relations":0,"comparisons":0,"constituent_comparisons":0,"required_relations":0,"transformations":0}
    from neighbor_mine_actual_generative import extend_generative
    generative=extend_generative(bundle,g,lock,anchor,defs) if (bundle/"generative_spec_pins.json").exists() else {"relations":0,"comparisons":0,"constituent_comparisons":0,"required_relations":0,"transformations":0}
    return {"generative":generative,"visitor":visitor,"b13":b13,"routine":routine,"other":other,"reproduction":reproduction,"wage":wage,"b07":b07,"b06":b06,"cut":lock["cut"],"scope":lock["scope"],"source_files":len(lock["files"]),"implementation_modules":sum(x["role"]=="IMPLEMENTATION_PYTHON" for x in lock["files"]),"declared_symbols":len(defs),"static_call_sites":n_calls,"actual_relation_witnesses":len(relations)+b06["relations"]+b07["relations"]+wage["relations"]+reproduction["relations"]+other["relations"]+routine["relations"]+b13["relations"]+visitor["relations"]+generative["relations"],"specified_parent_comparisons":len(spec)+b06["comparisons"]+b07["comparisons"]+wage["comparisons"]+reproduction["comparisons"]+other["comparisons"]+routine["comparisons"]+b13["comparisons"]+visitor["comparisons"]+generative["comparisons"],"specified_constituent_comparisons":b07["constituent_comparisons"]+wage["constituent_comparisons"]+reproduction["constituent_comparisons"]+other["constituent_comparisons"]+routine["constituent_comparisons"]+b13["constituent_comparisons"]+visitor["constituent_comparisons"]+generative["constituent_comparisons"],"required_relation_objects":b07["required_relations"]+wage["required_relations"]+reproduction["required_relations"]+other["required_relations"]+routine["required_relations"]+b13["required_relations"]+visitor["required_relations"]+generative["required_relations"],"actual_state_objects":b07["states"],"derived_proposed_transformations":1+b06["transformations"]+b07["transformations"]+wage["transformations"]+reproduction["transformations"]+other["transformations"]+routine["transformations"]+b13["transformations"]+visitor["transformations"]+generative["transformations"],"execution":lock["execution"],"qualification":"All declared Python surface parsed and source locked, reachability and adequacy NOT assessed for most definitions. No exhaustive contemporary estate, no historical denominator or protected adoption."}
def view(c,focus=None,limit=5,offset=0,lane=None,include_shared_context=False):
    from neighbor_mine_org import current,participant_bindings
    require(1<=limit<=30 and offset>=0,"ACTUAL_QUERY_BOUND")
    kinds=("actual_function","actual_async_function","actual_class","actual_module")
    where="o.kind IN (?,?,?,?)";args=list(kinds)
    if lane:where+=" AND o.id LIKE ?";args+=["ACTUAL:SEAM/"+("NEIGHBORMULCH/" if lane=="NEIGHBOR" else "ORACLE/UM_SOROK_ORGANISM_R3/")+"%"]
    def hasgrade(grade):
        return "EXISTS(SELECT 1 FROM org_participant p JOIN org_head h ON h.version=p.version JOIN org_version v ON v.version=h.version WHERE p.endpoint_id=o.id AND v.object_id LIKE 'ACTUAL-REL:R87:%' AND v.grade='"+grade+"')"
    executed=hasgrade("ACTUAL_SOURCE_INSPECTED_NAMED_SOURCEFREE_WITNESS");boundary=hasgrade("ACTUAL_SOURCE_INSPECTED_ROUTE_BOUNDARY");adverse=hasgrade("ACTUAL_SOURCE_INSPECTED_LOCAL_SOURCEFREE_ADVERSE");localpositive=hasgrade("ACTUAL_SOURCE_INSPECTED_LOCAL_SOURCEFREE_WITNESS")
    def tally(extra=""):return c.execute("SELECT count(*) FROM org_object o WHERE "+where+extra,args).fetchone()[0]
    count=tally();named=tally(" AND "+executed);only=tally(" AND "+boundary+" AND NOT "+executed);both=tally(" AND "+boundary+" AND "+executed);neither=tally(" AND NOT "+executed+" AND NOT "+boundary)
    require(named+only+neither==count,"ACTUAL_COVERAGE_PARTITION")
    adverse_count=tally(" AND "+adverse);adverse_only=tally(" AND "+adverse+" AND NOT "+executed+" AND NOT "+boundary);localpositive_count=tally(" AND "+localpositive);localpositive_only=tally(" AND "+localpositive+" AND NOT "+executed+" AND NOT "+boundary+" AND NOT "+adverse);neither_any=neither-adverse_only-localpositive_only
    require(named+only+adverse_only+localpositive_only+neither_any==count,"ACTUAL_ALL_EVIDENCE_PARTITION")
    rows=c.execute("SELECT o.id FROM org_object o WHERE "+where+" AND NOT "+executed+" AND NOT "+boundary+" ORDER BY o.id LIMIT ? OFFSET ?",args+[limit,offset]).fetchall()
    specwhere="";sa=[]
    if lane:specwhere=" AND id LIKE ?";sa=[lane+"-%"]
    spec_count=c.execute("SELECT count(*) FROM org_object WHERE kind='source_requirement'"+specwhere,sa).fetchone()[0]
    leaf_count=c.execute("SELECT count(*) FROM org_object WHERE kind='source_constituent'"+specwhere,sa).fetchone()[0]
    def compared(role):
        sql="SELECT count(DISTINCT p.endpoint_id) FROM org_participant p JOIN org_head h ON h.version=p.version JOIN org_version v ON v.version=h.version WHERE p.role=? AND v.relation_type='required_actual_correspondence'";aa=[role]
        if lane:sql+=" AND p.endpoint_id LIKE ?";aa+=sa
        return c.execute(sql,aa).fetchone()[0]
    rr=[x[0] for x in c.execute("SELECT id FROM org_object WHERE kind='transformation' AND id LIKE 'TRANSFORMATION:R87:%' ORDER BY id")]
    focused=[]; direct_comps=set(); direct_tf=set()
    if focus:
        def incoming(i,pattern):return {x[0] for x in c.execute("SELECT DISTINCT v.object_id FROM org_participant p JOIN org_head h ON h.version=p.version JOIN org_version v ON v.version=h.version WHERE p.endpoint_id=? AND v.object_id LIKE ?",(i,pattern))}
        def endpoints(i,role):return {x[0] for x in c.execute("SELECT p.endpoint_id FROM org_head h JOIN org_participant p ON p.version=h.version WHERE h.object_id=? AND p.role=? AND p.endpoint_id IS NOT NULL",(i,role))}
        relations=incoming(focus,"ACTUAL-REL:R87:%")
        if focus.startswith("ACTUAL-REL:R87:"):relations.add(focus)
        comps=incoming(focus,"CORRESPONDENCE:R87:%")
        if focus.startswith("CORRESPONDENCE:R87:"):comps.add(focus)
        direct_comps=set(comps)
        # An actual state may bind a source function rather than duplicate its identity.
        for x in incoming(focus,"ACTUAL-STATE:R87:%"):relations|=incoming(x,"ACTUAL-REL:R87:%")
        for x in relations:comps|=incoming(x,"CORRESPONDENCE:R87:%")
        for x in comps:relations|=endpoints(x,"actual_relation_witness")|endpoints(x,"adjacent_non_equivalent_source_boundary")
        tf=incoming(focus,"TRANSFORMATION:R87:%")
        if focus.startswith("TRANSFORMATION:R87:"):tf.add(focus)
        direct_tf=set(tf)
        for x in direct_comps:direct_tf|=incoming(x,"TRANSFORMATION:R87:%")
        for x in comps|relations:tf|=incoming(x,"TRANSFORMATION:R87:%")
        rr=[x for x in rr if x in tf]
        for i in (sorted(relations)+sorted(comps))[offset:offset+limit]:
            v=current(c,i,True)
            # Compact exact pins: full source versions independently inspectable.
            v["participant_bindings"]=[{"role":x["role"],"asserted_id":(x["asserted_endpoint"] or {}).get("id"),"asserted_version":(x["asserted_endpoint"] or {}).get("version"),"current_version":(x["current_endpoint"] or {}).get("version"),"disposition":x["disposition"]} for x in participant_bindings(c,v["version"])]
            focused.append(v)
    result={"scope":"PINNED_R87_DECLARED_PYTHON_SURFACE_NOT_COMPLETE_REALIZATION","actual_source_objects":count,
            "objects_participating_in_inspected_relation_witness":named,"objects_without_this_slice_witness":count-named,
            "named_sourcefree_witness_participants":named,"source_boundary_only_participants":only,"named_and_boundary_participants":both,
            "participants_in_either_relation_grade":named+only,"objects_without_either_relation_grade":neither,
            "local_positive_witness_participants":localpositive_count,"local_positive_only_participants":localpositive_only,"local_adverse_participants":adverse_count,"local_adverse_only_participants":adverse_only,"objects_without_any_relation_grade":neither_any,
            "unassessed_sample":[x[0] for x in rows],"specified_parent_count":spec_count,"parents_with_this_proposed_correspondence":compared("specified_requirement"),
            "specified_constituent_count":leaf_count,"constituents_with_this_proposed_correspondence":compared("specified_constituent"),
            "actual_state_objects":c.execute("SELECT count(*) FROM org_object WHERE kind='actual_state'").fetchone()[0],
            "required_relation_objects":c.execute("SELECT count(*) FROM org_object WHERE kind='required_relation'").fetchone()[0],
            "transformation_total":len(rr),"transformation_collection_lane":"GLOBAL_UNFILTERED" if lane else "ALL_LANES","transformation_scope":"GLOBAL" if not focus else "FOCUSED_DIRECT_OR_ADJACENT","qualified_transformations":[dict(current(c,x,True),retrieval_qualification=("DIRECT_FOCUS_OR_CORRESPONDENCE_BASIS" if x in direct_tf else "ADJACENT_SHARED_WITNESS_NOT_DIRECT_REQUIREMENT" if focus else "GLOBAL_UNFOCUSED")) for x in rr[offset:offset+limit]],"focused_relations_and_correspondence":focused,
            "qualification":"No relation in this tranche is neither absence nor lack of implementation. Named sourcefree witness, source-only boundary and scoped local sourcefree adverse distinct. Legacy either-grade counts exclude adverse-only objects; all-evidence count separately exposed. Constituent comparisons not closed conditions. Actual candidate not protected."}
    if include_shared_context:
        from neighbor_mine_shared_context import shared_context
        result["shared_construction_context"]=shared_context(c,focus,limit,offset) if focus else None
    return result
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("bundle",type=Path);a.add_argument("checkout",type=Path);a.add_argument("review",type=Path);a.add_argument("lock",type=Path);a.add_argument("--b06-review",required=True,type=Path);a.add_argument("--b07-review",required=True,type=Path);p=a.parse_args();prepare(p.bundle.resolve(),p.checkout.resolve(),p.review.resolve(),p.lock.resolve(),p.b06_review.resolve(),p.b07_review.resolve())
