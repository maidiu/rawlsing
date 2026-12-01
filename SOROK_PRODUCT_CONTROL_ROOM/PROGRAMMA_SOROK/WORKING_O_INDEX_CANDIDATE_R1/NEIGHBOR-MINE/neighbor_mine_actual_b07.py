"""B07 material power; A source-upward R65 discovery. No new source authority."""
import json
from neighbor_mine import require,blob
from neighbor_mine_actual import PKG,CO,source_id
def extend_b07(bundle,g,lock,anchor,defs):
    rr=lock["review_b07"];raw=(bundle/"B07_INSTITUTIONAL_POWER_CORRESPONDENCE.md").read_bytes()
    require(blob(raw)==rr["blob"],"B07_SOURCE_BYTES")
    require("New construction-facing synthesis and residuals" in raw.decode("utf-8"),"B07_REVIEW_ANCHOR")
    review={**rr,"selector":"Actual relations examined; New construction-facing synthesis and residuals"}
    def sym(f,n):return source_id(PKG+f+".py",n)
    def anc(f,a,b,s):return anchor(PKG+f+".py",a,b,s)
    def test(n,a,b,s):return anchor(CO+"tests/"+n,a,b,s)
    r18="test_reproduced_food_power_r18.py";r24="test_tco_r24_institutional_relation_contrast.py";r65="test_contradictory_life_campaign_r65.py"
    ex18={"execution":lock["execution"][3]};ex65={"execution":lock["execution"][4]}
    e18=[test(r18,105,161,"test_legal_gate_persists_when_enforcement_expires"),test(r18,178,251,"test_collective_rule_change_and_residual_sanction_are_distinct"),ex18]
    e65=[test(r65,147,180,"received_enacted_food_power"),test(r65,256,266,"test_same_power_retained_care_or_abstention"),ex65]
    step=sym("runtime","ConstitutiveRuntime.step");world=sym("world","_resolve_untrusted_core");compose=sym("constitution","compose");dispatch=sym("development","_admit_in_place")
    F="food_power_reproduction";C="care_commitment_genesis";R="relational_metabolism"
    pay=sym(F,"_paid_enforcement");install=sym(F,"install_gate");maintain=sym(F,"maintain_gate");sanction=sym(F,"sanction_gate");effective=sym(F,"effective_enforcement")
    access=sym("food_access_struggle","can_draw_shared_food");provision=sym("material_provisioning","settle_provisioning");feeding=sym("material_provisioning","perform_one_actual_feeding")
    commons=sym(F,"contribute_food_commons");petition=sym("food_access_struggle","contribute_food_petition");transfer=sym(F,"accept_control_transfer");offer=sym(F,"offer_control_transfer");recv=sym(F,"received_enacted_food_power")
    lived=sym(C,"lived_care_authority_encounters");rev=sym(C,"possible_witnessed_care_revisions");admit=sym(C,"admit_care_practice_revision");reopen=sym(C,"possible_care_reopenings");alternatives=sym(C,"practiced_care_alternatives");annotate=sym(C,"annotate_care_contradictions")
    relrev=sym(R,"possible_care_authority_revaluations");qualify=sym(R,"qualify_care_authority_revaluation");metabol=sym(R,"derive_relational_metabolism")
    nonperf=sym("material_dependency_history","conserve_sensed_material_nonperformance");inst=sym("institutional_procedure_learning","possible_lived_institutional_differences");precue=sym("historical_self_organization","pre_cue_pressures")
    states=[
      ("food_right_and_enforcement","Formal CONTROLLED/SHARED_BY_COLLECTIVE_ACTS, controller, finite enforcement and personal sanctions; independently read for permission.",[(install,"writer"),(maintain,"writer"),(sanction,"writer"),(petition,"rule_writer"),(transfer,"controller_writer"),(access,"reader")],[anc("food_access_struggle",127,152,"if not effective_enforcement(board,now)"),anc(F,388,453,"board[\"controller_actor\"]=who")]),
      ("financed_service","Two-sided account debit/credit and enforcement payment receipt; fictional institutional service, no implied human enforcement labor/consent.",[(pay,"writer"),(recv,"qualified_world_receipt_reader")],[anc(F,48,87,"human_enforcer_consent_not_imputed")]),
      ("personal_power_receipt","Actor-owned evidence_paths.received_enacted_food_power, received cue/event and paid service qualification; no payment/subject/motive knowledge.",[(recv,"constructor"),(step,"evidence_writer"),(lived,"care_reader"),(reopen,"adverse_history_reader")],[anc("runtime",1250,1253,"received_enacted_food_power"),anc(C,320,330,"received_enacted_food_power")]),
      ("contextual_care_revision","Practiced care revisions and contextual relation revaluations; original history conserved; later recruitment retained, suspended or reopened.",[(admit,"writer"),(dispatch,"relation_writer"),(alternatives,"practical_reader"),(annotate,"contradiction_reader"),(metabol,"relation_reader")],[anc(C,241,263,"original_practice_not_erased"),anc(C,151,185,"_suspended_at"),anc("development",278,286,"contextual_revaluations")]),
    ]
    sd={}
    for key,desc,parts,refs in states:
        i="ACTUAL-STATE:R87:B07:"+key;sd[key]=i
        require(all(x in defs for x,_ in parts),"B07_STATE_ENDPOINT:"+key)
        g.add(i,"actual_state",{"operative_state":desc,"actual_cut":lock["cut"],"scope":"Actual typed field/writer/reader source evidence, not a fabricated live instance."},"ACTUAL_STATE_SOURCE_INSPECTED",refs,"actual_operational_state",[(x,role,True) for x,role in parts])
    named="ACTUAL_SOURCE_INSPECTED_NAMED_SOURCEFREE_WITNESS";boundary="ACTUAL_SOURCE_INSPECTED_ROUTE_BOUNDARY"
    rels=[
      ("finite_effective_control",named,[(world,"dispatch"),(install,"enclosure"),(pay,"paid_service"),(maintain,"renewal"),(sanction,"selective_sanction"),(effective,"finite_force_reader"),(access,"permission"),(provision,"aggregate_consumer"),(feeding,"detailed_consumer"),(sd["food_right_and_enforcement"],"operative_state"),(sd["financed_service"],"payment_state")],
       [anc("world",772,806,"maintain_gate"),anc("food_access_struggle",127,152,"effective_enforcement"),anc("material_provisioning",170,184,"can_draw_shared_food"),anc("material_provisioning",540,559,"can_draw_shared_food")]+e18,
       "Grant not effective control. Paid finite enforcement, formal rule, individual sanction and actual food opportunity distinct. Detailed and aggregate readers; collective reform can coexist with sanction. Fictional service, not human labor."),
      ("paid_control_transfer",named,[(offer,"offer"),(transfer,"acceptance_and_debit_credit"),(world,"dispatch"),(sd["food_right_and_enforcement"],"changed_state")],
       [anc(F,388,453,"PANTRY_CONTROL_MATERIALLY_TRANSFERRED"),anc("world",788,799,"accept_control_transfer"),test(r18,396,424,"test_live_two_actor_property_transfer_requires_later_inspection_and_payment"),ex18],
       "Inspected prior offer, recipient/time/site/payment guard; controller actually changes, original concession retained, enforcement capacity not ensured."),
      ("counterstock_and_collective_rule",named,[(commons,"counterresource_writer"),(petition,"collective_rule_writer"),(world,"dispatch"),(access,"permission_reader"),(feeding,"feeding_consumer"),(sd["food_right_and_enforcement"],"rule_state")],
       [anc(F,315,347,"def contribute_food_commons"),anc("world",800,810,"contribute_food_petition"),test(r65,193,207,"phase['stage']='donate'"),test(r18,228,251,"test_material_counterstock_survives_institutional_exclusion"),ex18,ex65],
       "Actual private stock debit/commons credit, separate collective rule change and material consequence. R65 actual independently selected contribution and later feeding. Counter-resource need not abolish institution."),
      ("blocked_feeding_to_alternative",named,[(nonperf,"own_failure_receipt"),(step,"receipt_writer"),(compose,"situated_option_consumer"),(commons,"world_consequence")],
       [anc("runtime",1296,1303,"conserve_sensed_material_nonperformance"),anc("constitution",570,592,"material_counterpower_ground"),test(r18,425,449,"test_live_material_frustration_becomes_later_available_commons"),ex18],
       "Own felt nonperformance and actual current resource opportunity ground later alternative. R18 externally requested contribution and inserted food do not establish independent choice; R65 separate witness."),
      ("enacted_power_to_personal_receipt",named,[(sanction,"power_writer"),(recv,"qualified_receipt"),(step,"evidence_writer"),(sd["personal_power_receipt"],"operative_state")],
       [anc(F,512,554,"received_enacted_food_power"),anc("runtime",1250,1253,"received_enacted_food_power")]+e65,
       "Actual financed operation and personally available sign qualify receipt; absent actor excluded, hidden subject/payment not known. Not automatic identification or assent."),
      ("received_power_to_revised_care_and_reentry",named,[(sd["personal_power_receipt"],"basis"),(recv,"receipt_constructor"),(lived,"prior_care_recipient"),(rev,"optional_revision_offer"),(relrev,"contextual_relation_offer"),(step,"development_dispatch"),(admit,"revision_writer"),(qualify,"relation_guard"),(dispatch,"relation_writer"),(sd["contextual_care_revision"],"operative_revision"),(alternatives,"later_practical_reader"),(annotate,"contradiction_reader"),(metabol,"relation_reader"),(compose,"composition"),(reopen,"renewal_reader")],
       [anc(C,294,363,"received_enacted_food_power"),anc(R,564,619,"lived_care_authority_basis"),anc("runtime",1474,1477,"possible_all_care_practice_revisions"),anc("runtime",1553,1556,"possible_care_authority_revaluations"),anc("development",278,286,"contextual_revaluations"),anc("development",467,473,"admit_care_practice_revision"),anc("constitution",760,766,"practiced_care_alternatives"),anc("constitution",800,807,"annotate_care_contradictions")]+e65,
       "A source-upward strengthening of B07: received sanction by actual prior care recipient qualifies optional retain/suspend/revalue; R65 same sanction yields distinct contextual relation and later actual actor-selected CARE vs WAIT after cold reopen, forged rollback and absent no receipt. Later renewed courses reopen without erasure. Not whole learned legitimacy/absent-source authority."),
      ("feeding_materially_reproduces_power",named,[(feeding,"bodily_care"),(step,"independent_dispatch"),(sanction,"later_enforcement"),(access,"third_person_access"),(sd["food_right_and_enforcement"],"rule_and_force"),(pay,"cost")],
       [test(r65,266,325,"test_materially_reproduced_power_can_depend_on_received_feeding"),ex65],
       "Matched feeding/no feeding: actual nourishment enables independently selected sanction under controlled callback threshold; formal sharing unchanged, cash 5 vs 7 and third feeding BLOCKED vs PERFORMED. Not general moral complicity or full reproduction."),
      ("lived_procedure_revaluation",named,[(inst,"historical_contrast"),(step,"proposal"),(dispatch,"admission"),(metabol,"relation_reader"),(compose,"composition")],
       [anc("runtime",1380,1387,"possible_lived_institutional_differences"),anc("development",287,325,"lived_institutional_difference"),anc("constitution",389,390,"derive_relational_metabolism"),test(r24,105,167,"test_same_objective_blockage_can_have_different_psychic_afterlife"),ex18],
       "Prior public efficacy plus later lived obstruction can condition optional revaluation; R24 seeded-history scope and actual later independent institutional action not established by R24 alone."),
      ("absent_source_authority_boundary",boundary,[(precue,"generic_orientation_reader"),(compose,"composition"),(lived,"particular_received_power"),(alternatives,"present_recipient_gate")],
       [anc("constitution",281,283,"pre_cue_pressures"),anc(C,151,185,"not in present"),anc(C,294,348,"WITNESSED_POWER_OF_CARE_RECIPIENT")],
       "Generic precue and recipient-specific care real; inspected practiced-care shortcut requires recipient present. Specific absent-source authority recruitment, role vs causal agent, legitimate genre held, not absent."),
    ]
    rel={}
    for key,grade,parts,refs,desc in rels:
        i="ACTUAL-REL:R87:B07:"+key;rel[key]=i
        require(all(x in g.objects for x,_ in parts),"B07_ACTUAL_ENDPOINT:"+key)
        g.add(i,"relation",{"operative_form":desc,"actual_cut":lock["cut"],"adequacy":"BOUNDED_SOURCE_AND_TEST_WITNESS_NOT_FULL_HOMESPEC" if grade==named else "SOURCE_INSPECTED_ROUTE_BOUNDARY_NOT_GLOBAL_ABSENCE","execution_grade":"EXACT_SHA_SOURCEFREE_NAMED_COURT_OBSERVED" if grade==named else "SOURCE_PATH_INSPECTED_JOINED_REQUIREMENT_HELD"},grade,refs,"actual_institutional_circuit",[(x,role,True) for x,role in parts])
    spec=[
      ("CO-A:CO-A-R20","d8667adc275c01613f5744627675892207d9eb3ab8481aabaaa6663d5362ca84",["received_power_to_revised_care_and_reentry","absent_source_authority_boundary"],"Learned particular care revised by witnessed power; broader absent-source authority/role/attribution held."),
      ("CO-B:B-CO-R033","fa21d9162c18a6a929ae56d9dba03a79ae8d0fef013833d642c3e4c89e85c43b",["finite_effective_control","paid_control_transfer","counterstock_and_collective_rule"],"Actual rule/resource changes independent of receipt. Broader fields and thin/rich authority held."),
      ("CO-B:B-CO-R034","4d272b0021fc89b000b944c05ddda04cdbe162d8b42bfc08789c2ced05a25160",["enacted_power_to_personal_receipt","received_power_to_revised_care_and_reentry","absent_source_authority_boundary"],"Receipt and changed care recruitment not full acquired authority under absent source. Matched actual force and histories, social role and anticipation."),
      ("CO-B:B-CO-R121","e8b175c963e512bfee8073bb4e0ba926675aca8ed84a969a9f2862a661c3bdae",["finite_effective_control","enacted_power_to_personal_receipt","received_power_to_revised_care_and_reentry","feeding_materially_reproduces_power","counterstock_and_collective_rule","lived_procedure_revaluation"],"R65 real joined care-revision/reentry and material-support/sanction subcircuits. Full single joined legitimate genre/identification/Other-model to follower reproduction and subsequent histories held."),
      ("NEIGHBOR-A:NEI-A-R092","7c8232552754b564408523e956b42c9432851d18204351a7ccb00302cd0fa193",["finite_effective_control","counterstock_and_collective_rule","feeding_materially_reproduces_power"],"Actual coexisting sharing and selective exclusion, care enables sanction. Wider same-life enabling/extracting effects held."),
      ("NEIGHBOR-B:NB-R124","27c797e3811f50c7b531e72c67a26d68410bb98020cd83d7c27da728827b1e9b",["finite_effective_control","counterstock_and_collective_rule","feeding_materially_reproduces_power"],"Actual independent access/resource effects; capacity vs opportunity separate, not full institutional adequacy."),
      ("CO-B:B-CO-R026","041c1f5dbe84cba999ec1ed47fca834792659a0c32955e5d823a362eb910b1d8",["paid_control_transfer","finite_effective_control","feeding_materially_reproduces_power"],"Formal control, paid force, body readiness/other support and settlement distinct. Particular human enforcement labor not established."),
      ("NEIGHBOR-B:NB-R118","f13523c2b9e62f968b5b6399666d4a68aa0bf8d68c19becdcd4872666d254462",["feeding_materially_reproduces_power","finite_effective_control","counterstock_and_collective_rule"],"Actual care and cost independent downstream effects. Visitor-specific unseen labor and full burden transfer held."),
    ]
    comps={}
    def comparison(i,v,keys,residual,role,required=None):
        require(g.head.get(i)==v,"B07_SPEC_VERSION_CHANGED:"+i)
        ids=[rel[k] for k in keys];cid="CORRESPONDENCE:R87:B07:"+i;comps[i]=cid
        parts=[(i,role,True)]+[(j,"actual_relation_witness",True) for j in ids]
        if required:parts.append((required,"required_relation",True))
        adequacy="SOURCE_INSPECTED_REQUIRED_RELATION_HELD" if keys==["absent_source_authority_boundary"] else "PARTIAL_BOUNDED_NOT_FULLY_ADJUDICATED"
        g.add(cid,"comparison",{"scope":"Exact R87; B07 independent proposal and A source-upward R65 discovery; no competent semantic receiving.","adequacy":adequacy,"remaining_transformation":residual,"next_owner":"Existing CO/NEIGHBOR implementation and G4/HOME owners"},"SOURCE_QUALIFIED_PROPOSED_PARTIAL_CORRESPONDENCE",[review,{"projected_version":v}]+[{"projected_version":g.head[j]} for j in ids],"required_actual_correspondence",parts)
    for i,v,keys,residual in spec:comparison(i,v,keys,residual,"specified_requirement")
    leaf=[
      ("CO-B:B-CO-R121.01","af5f8d50b58261021136206ba3660ea438879ee589cdd112cb9c5cf3ca178d3c",["finite_effective_control","feeding_materially_reproduces_power"],"Material means condition actual sanction; legitimate genre breadth held."),
      ("CO-B:B-CO-R121.02","9e1924e43cae668f5b0a595ecafc097847fc04bd62e2a9958894330b24a3e5fa",["enacted_power_to_personal_receipt","received_power_to_revised_care_and_reentry"],"Received sanction by prior care recipient changes situated historical relation; identification/Other-model breadth held."),
      ("CO-B:B-CO-R121.03","0d7bfbf8e99acceccf1307180b647650937854564d6091a380486325e4349e7a",["received_power_to_revised_care_and_reentry","lived_procedure_revaluation"],"Optional contextual partition and later CARE/WAIT; not all care/obedience/harm."),
      ("CO-B:B-CO-R121.04","776c7b10c7fab4c2f65064cd3f008fecd2c22868beeb7ea5a4dfe4e8a808b7c5",["feeding_materially_reproduces_power","counterstock_and_collective_rule","received_power_to_revised_care_and_reentry"],"Selected support enables later sanction; commons feeding/reopening actual. Not proof same acquired legitimacy caused support or full subsequent loop."),
      ("CO-B:B-CO-R033.01","dc9d41461f2f502acffeafa52979fb9f2c0153c5bdf7ba30e3d6c60617dec476",["finite_effective_control","paid_control_transfer","counterstock_and_collective_rule"],"Actual contribution and transfer modify world; full field breadth held."),
      ("CO-B:B-CO-R033.02","6fc674f74e83aa7a43d20c87d130296d4de0ce5b30f563f3f2a8fa38cbf746e6",["finite_effective_control","counterstock_and_collective_rule"],"Objective rule/access independent of interpretation."),
      ("CO-B:B-CO-R034.02","53e2756c5d486e5564ef2d5d8dccb8d48ebe0290b99ae4b1475adb72827a6987",["absent_source_authority_boundary"],"Specific absent-source anticipation held; generic precue and present-care reader not this witness."),
      ("CO-A:CO-A-R20.C02","7fd98ed9dc324f9cfe0ef96802c909f668fce9885a70f4823de8f7443caf3f9f",["absent_source_authority_boundary"],"Matched absent/present authority and actual causal agent/role separate; no absence claim."),
      ("CO-B:B-CO-R026.04","f1e30d5d6442829e8e54bcdba726090041a6d3bf0afa605f680e73b6a7cef7e0",["finite_effective_control","paid_control_transfer"],"Formal right and effective enforcement/settlement nonidentical."),
      ("NEIGHBOR-A:NEI-A-R092.C01","76010a42e55ffc76b033f94b927c4109b4fde4ef97add63acd3786d0a17864b7",["finite_effective_control","feeding_materially_reproduces_power"],"Care enables sanction, sharing coexists with exclusion; broader same-life effects held."),
      ("NEIGHBOR-A:NEI-A-R092.C02","4ecf5fc94e9523334cc0a7e1bbbcd745d9e48a81b24dc7bbc2a286abe18fea7d",["finite_effective_control","blocked_feeding_to_alternative"],"Capacity/opportunity separated by access; broader transport/rent/care constraints held."),
      ("NEIGHBOR-B:NB-R124.C1","b70b8a0c889fde1231fb1f39bcb8efead50aae81a86e2e35203dd968751afbf5",["finite_effective_control","feeding_materially_reproduces_power"],"Actual opposed effects, not composite evaluation; full scope held."),
      ("NEIGHBOR-B:NB-R124.C3","f014fc39f1d56ecfe6cd1b8b24a00a9a64ff12053dd6798c16e7158596b31452",["finite_effective_control","enacted_power_to_personal_receipt"],"Objective access independent of knowledge; personal receipt not necessary for force."),
      ("NEIGHBOR-B:NB-R118.C1","93129042716ca56d798c345ea957d6833a828d16ce95b3fcc3b61453e58dc0bb",["feeding_materially_reproduces_power","finite_effective_control"],"Actual nutrition and payment; human enforcement labor and broader burden distribution held."),
    ]
    requireds=[]
    for i,v,keys,residual in leaf:
        required=None
        if i.startswith("CO-B:B-CO-R121."):
            require(g.head.get(i)==v,"B07_NATIVE_RELATION_VERSION")
            required="REQUIRED-REL:R87:B07:"+i;requireds.append(required)
            native=next(x for x in g.versions if x[0]==v);q=json.loads(native[5])
            g.add(required,"required_relation",{"native_constituent":i,"native_statement":q.get("statement"),"qualification":"Independent required causal relation from exact effective constituent; no additional demand."},"DERIVED_EXACT_EFFECTIVE_REQUIRED_RELATION",[{"projected_version":v}],"specified_causal_relation",[("CO-B:B-CO-R121","specified_parent",True),(i,"specified_native_constituent",True)])
        comparison(i,v,keys,residual,"specified_constituent",required)
    ts=[
      ("authority_absent_origin",["CO-A:CO-A-R20","CO-B:B-CO-R034","CO-A:CO-A-R20.C02","CO-B:B-CO-R034.02"],["absent_source_authority_boundary","received_power_to_revised_care_and_reentry"],"Trace actual learned authority/role and absent-source recruitment at matched actual force/history; distinguish actual causal agent, personal legitimacy, anticipation and independent later response. Reuse existing owners."),
      ("join_legitimacy_to_objective_reproduction",["CO-B:B-CO-R121","CO-B:B-CO-R121.01","CO-B:B-CO-R121.02","CO-B:B-CO-R121.03","CO-B:B-CO-R121.04"],["received_power_to_revised_care_and_reentry","feeding_materially_reproduces_power","counterstock_and_collective_rule"],"R65 closes narrow care revision and material support subcircuits. Demonstrate same qualified legitimacy/Other-model history actually conditions later independently selected reproduction/contestation, objective and subsequent psychic effect; vary antecedent, preserve victim event and no-change. Do not repeat R65 or equate care with assent."),
      ("independent_antagonistic_effects",["CO-B:B-CO-R033","NEIGHBOR-A:NEI-A-R092","NEIGHBOR-B:NB-R124","CO-B:B-CO-R026.04","NEIGHBOR-A:NEI-A-R092.C01","NEIGHBOR-B:NB-R124.C1"],["finite_effective_control","paid_control_transfer","feeding_materially_reproduces_power"],"Conserve formal rule vs practical force, costs/beneficiaries/temporal boundaries; establish precise same-life enabling/constraining effects where required, no forced duality or subjective cancellation."),
      ("human_labor_under_financed_service",["CO-B:B-CO-R026","NEIGHBOR-B:NB-R118","NEIGHBOR-B:NB-R118.C1"],["finite_effective_control","feeding_materially_reproduces_power"],"Fictional paid service not particular human labor/consent. Determine where independently continuing labor/authority and hidden burden allocation underwrite this service, through existing owners. No universal absence or mandated new architecture."),
    ]
    for key,ss,keys,residual in ts:
        cid=[comps[i] for i in ss];ids=[rel[k] for k in keys]
        g.add("TRANSFORMATION:R87:B07:"+key,"transformation",{"remaining":residual,"adequacy":"PROPOSED_BOUNDED_REMAINING_TRANSFORMATION","owner":"Competent existing CO/NEIGHBOR implementation and G4/HOME owners","receiving":"NOT_COMPETENTLY_RECEIVED"},"B07_PROPOSED_CONSTRUCTION_RESIDUAL",[review]+[{"projected_version":g.head[j]} for j in cid+ids],"derived_remaining_transformation",[(j,"correspondence_basis",True) for j in cid]+[(j,"actual_relation_basis",True) for j in ids])
    return {"relations":len(rel),"comparisons":len(spec),"constituent_comparisons":len(leaf),"required_relations":len(requireds),"states":len(sd),"transformations":len(ts),"review":rr,"qualification":"B07 independent proposal and A R65 discovery; no complete institutional loop or live-provider/science proof."}
