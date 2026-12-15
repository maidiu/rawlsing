"""Scoped B06 candidate correspondence against actual contemporary R87.
No independent semantic promotion. All exact source refs and participant versions are guarded."""
from neighbor_mine import require,blob
from neighbor_mine_actual import PKG,CO,source_id
def extend_b06(bundle,g,lock,anchor,defs):
    rr=lock["review_b06"];raw=(bundle/"B06_PREPROJECT_ORDINARY_LIFE_CORRESPONDENCE.md").read_bytes()
    require(blob(raw)==rr["blob"],"B06_SOURCE_BYTES")
    review_lines=raw.decode("utf-8").splitlines()
    review_ref={**rr,"selector":"Precise remaining transformations / reverse code-to-SPEC findings and publication-time changed-cut reconciliation"}
    require(any(review_ref["selector"].split(" and ")[0] in x for x in review_lines),"B06_REVIEW_ANCHOR")
    def sym(f,n):return source_id(PKG+f,n)
    def anc(f,a,b,s):return anchor(PKG+f,a,b,s)
    test=CO+"tests/test_early_ordinary_practice_r66.py"
    execution={"execution":lock["execution"][2]}
    ev_dose=[anchor(test,31,137,"test_matched_life_and_partitioned_dose"),execution]
    ev_end=[anchor(test,1094,1094,"def test_ordinary_acquired_power_can_become_own_end_and_later_project"),execution]
    runtime=sym("runtime.py","ConstitutiveRuntime.step")
    background=sym("runtime.py","ConstitutiveRuntime.background")
    scenario=sym("runtime.py","ConstitutiveRuntime.register_historical_routine_source")
    compose=sym("constitution.py","compose")
    exercise=sym("practical_powers.py","retain_exercised_power")
    routine=sym("routine_sources.py","routine_exercise_receipt")
    register=sym("routine_sources.py","register_admitted_routine")
    readlive=sym("routine_sources.py","acquired_routine_processes")
    interval=sym("continuity_clock.py","qualified_recurrent_interval")
    mixed=sym("continuity_clock.py","continue_mixed_history")
    period=sym("ordinary_life.py","passage")
    dose=sym("mediated_efficacy.py","conserve_compressed_practice")
    motor=sym("mediated_efficacy.py","preproject_motor_readiness")
    mature=sym("organism.py","mature")
    offer=sym("psychic_genesis.py","_ordinary_productive_vocal_contrast")
    possible=sym("psychic_genesis.py","possible_contrast_end")
    admit=sym("psychic_genesis.py","admit_contrast_end")
    dispatch=sym("development.py","_admit_in_place")
    trial=sym("prospective_horizon.py","record_possible_end_trial")
    trial_offer=sym("prospective_horizon.py","project_trial_horizons")
    # Actual path-specific powers and relations. Do not use each relationship as a witness for every parent.
    definitions=[
      ("preproject_exercise","ACTUAL_SOURCE_INSPECTED_NAMED_SOURCEFREE_WITNESS",
        [(compose,"first_exercise_opportunity"),(runtime,"actual_actor_step"),(exercise,"actor_owned_exercise_writer")],
        [anc("constitution.py",661,679,"FIRST_EXERCISE_NOT_ACQUIRED_PURPOSE"),anc("runtime.py",1328,1343,"retain_exercised_power(")]+ev_dose,
        "Rudimentary first bodily exploration can occur without project or installed means. Actual selected SIGNAL/PRACTICE retains actor exercise receipt. Generic first PRACTICE route remains; R66 does not prove earlier aggregate necessary for first PRACTICE."),
      ("explicit_ordinary_dose","ACTUAL_SOURCE_INSPECTED_NAMED_SOURCEFREE_WITNESS",
        [(exercise,"qualified_exercise_basis"),(scenario,"explicit_scenario_source_writer"),(background,"actual_interval_commit"),(period,"ordinary_interval_owner"),(dose,"practice_conservation"),(motor,"readiness_reader"),(mature,"body_state_writer")],
        [anc("runtime.py",1776,1803,"world_only_not_actor_experience"),anc("ordinary_life.py",25,89,"conserve_compressed_practice")]+ev_dose,
        "Actual own exercise is basis for an explicit sourcefree research envelope; registration alone is not experienced history. R66 same age, whole/split later PRACTICE dose preserves motor effect and changes rest; no dose WAIT vs SING after cold reopen. Refuses injected/unlived source and duplicate component window. Not human maturation science or initial SIGNAL-aggregate necessity."),
      ("recurrent_project_admission_boundary","ACTUAL_SOURCE_INSPECTED_ROUTE_BOUNDARY",
        [(runtime,"actual_admission_dispatch"),(routine,"exercise_qualification_gate"),(register,"lived_source_writer"),(readlive,"dynamic_source_reader"),(interval,"qualified_interval"),(mixed,"actual_mixed_history_dispatch"),(background,"ordinary_interval_commit")],
        [anc("routine_sources.py",144,178,"len(refs)!=1"),anc("runtime.py",1584,1594,"register_admitted_routine"),anc("routine_sources.py",395,414,"LIVED_CLASS"),anc("continuity_clock.py",714,738,"live=acquired_routine_processes(world)"),anc("continuity_clock.py",819,836,"runtime.background(end-clock,processes=active)")],
        "Actor-history-admitted recurrent source becomes LIVED_CLASS and is consumed dynamically by mixed-history scheduler. This exact qualification path requires one selected existing project and excludes possible-end trial; project-free exercise does not enter it alone. Distinct lawful explicit SCENARIO_CLASS path exists. No universal absence of other endogenous preproject sources."),
      ("ordinary_vocal_possible_end","ACTUAL_SOURCE_INSPECTED_NAMED_SOURCEFREE_WITNESS",
        [(offer,"historically_grounded_offer"),(possible,"offer_dispatch"),(runtime,"actual_development_proposal_path"),(dispatch,"admission_dispatch"),(admit,"possible_end_writer"),(trial_offer,"trial_option_producer"),(trial,"actual_trial_record")],
        [anc("psychic_genesis.py",324,365,"licensed_end_constructions"),anc("psychic_genesis.py",564,612,"model_interpretation_hypothesis_not_operative_end"),anc("runtime.py",1287,1296,"possible_contrast_end")]+ev_end,
        "Qualified earlier independently responsive vocal ancestry and later own actual exercise provide a possible-end offer. In this route Python supplies one licensed qualitative object, LLM may choose/abstain, interpretation nonoperative. Bounded optional end/trial/project and contextual transfer tested; not general differentiated LLM construction or all desire-before-skill routes."),
    ]
    rel={}
    for key,grade,parts,refs,desc in definitions:
        i="ACTUAL-REL:R87:B06:"+key;rel[key]=i
        require(all(x in defs for x,_ in parts),"B06_ACTUAL_ENDPOINT:"+key)
        g.add(i,"relation",{"operative_form":desc,"actual_cut":lock["cut"],"adequacy":"BOUNDED_SOURCE_AND_TEST_WITNESS_NOT_FULL_HOMESPEC" if grade.endswith("WITNESS") else "SOURCE_INSPECTED_ROUTE_BOUNDARY_NOT_GLOBAL_ABSENCE","execution_grade":"EXACT_SHA_SOURCEFREE_NAMED_COURT_OBSERVED" if grade.endswith("WITNESS") else "EXACT_SOURCE_PATH_INSPECTED_NAMED_DYNAMIC_BOUNDARY_NOT_SEPARATELY_EXECUTED"} ,grade,refs,"actual_developmental_circuit",[(x,role,True) for x,role in parts])
    spec=[
      ("CO-A:CO-A-R12","81bd3095935a7d4f3b0a106c67270c3d3150d31e8a5cce89c41495bf2733451a",["preproject_exercise","explicit_ordinary_dose"],"C01/C02.02/C03 scoped bodily movement and orientation; actual generic first PRACTICE retained. Need matched first-period source quality and independent actual selection, not generic eligibility."),
      ("CO-A:CO-A-R19","17e1e67c80593c2047f167af9c9b0378aaef97c51cdd10377a15b77be00a856f",["ordinary_vocal_possible_end"],"Historically prospectable possible end distinct from act/trial/durable motive. This route has one licensed object; test differentiated operative qualitative construction at fixed objective history; lawful untried/null."),
      ("CO-A:CO-A-R112","96fb107c1cb649ab06dbc07d88db9d7e85412f84c48e5cff8477be4dfb5b4b20",["explicit_ordinary_dose","recurrent_project_admission_boundary"],"C01–05 same elapsed time not same causal order; split/whole dose equivalence positive but no reversed opportunity/readiness, blocked/enabled actual practice contrast or endogenous project-free premise proof."),
      ("CO-B:B-CO-R022","6885b0719adf2764781708c53bedda548f0cf39b689992b60fe57837d056ebf8",["preproject_exercise","explicit_ordinary_dose","ordinary_vocal_possible_end"],"Separate embodied readiness, actual exploration, qualified possible end, trial, generalized means and reflection; no mandatory ladder or competence by eligibility."),
      ("NEIGHBOR-A:NEI-A-R102","4ca6259bf6be2f1da073f868c06083c8df413ae39557cb990c0f08c48cd241af",["preproject_exercise","ordinary_vocal_possible_end"],"C01–04 qualified new possible end after actual lived contrast supported narrowly; desire before skill, unrecognized skill, imitation/pleasure and differentiated operative meanings not exhausted."),
      ("NEIGHBOR-B:NB-R139","e0d1937f21dcd845a4d6436e19471b8036bb712b2852a00ba384114d27c9872e",["ordinary_vocal_possible_end"],"C1/C3/C4 bounded possible end and later actual trial/recruitment, not supplied eligibility alone. Need operative qualitative differentiation and lawful abstention/untried."),
      ("NEIGHBOR-B:NB-R032","894025805a2a24c144ed465ae7e4e87e10b17e2652a055c24faae89eb92646af",["explicit_ordinary_dose","recurrent_project_admission_boundary"],"C1–6 bounded qualified interval material/body effects without microevents; preserve explicit vs actor-history-admitted premise, actual cost and later possibility. Endogenous project-free premise in inspected dynamic path not established; independent detailed life lawful."),
    ]
    comps={}
    for i,v,keys,residual in spec:
        require(g.head.get(i)==v,"B06_SPEC_VERSION_CHANGED:"+i)
        ids=[rel[k] for k in keys];cid="CORRESPONDENCE:R87:B06:"+i;comps[i]=cid
        g.add(cid,"comparison",{"scope":"B06 independent proposed correspondence, exact R87 source anchors and named sourcefree witness; competent receiving held.","adequacy":"PARTIAL_BOUNDED_NOT_FULLY_ADJUDICATED","remaining_transformation":residual,"next_owner":"Existing CO/NEIGHBOR implementation and G4/HOME owners"},"SOURCE_QUALIFIED_PROPOSED_PARTIAL_CORRESPONDENCE",[review_ref,{"projected_version":v}]+[{"projected_version":g.head[j]} for j in ids],"required_actual_correspondence",[(i,"specified_requirement",True)]+[(j,"actual_relation_witness",True) for j in ids])
    transforms=[
      ("project_free_ordinary_source",["CO-A:CO-A-R112","NEIGHBOR-B:NB-R032"],["recurrent_project_admission_boundary","explicit_ordinary_dose"],"Demonstrate or extend actual project-free history to a qualified bounded ordinary premise without requiring an external envelope or forced project, or lawfully remain detailed. Reuse actual source/interval owner. Positive/abstention, false basis, blocked site/time, cold dynamic consumption, actual body/resource cost and later possibility; retain lawful explicit fixture path."),
      ("history_order_and_actual_exercise",["CO-A:CO-A-R12","CO-A:CO-A-R112","CO-B:B-CO-R022"],["preproject_exercise","explicit_ordinary_dose"],"At fixed body readiness and elapsed time distinguish actual first exercise from generic affordance and matched histories with reversed opportunity/readiness or blocked/enabled practice. Do not remove lawful generic first PRACTICE or claim aggregate necessity. Test actual costs and subsequent options without fabricated microevents."),
      ("operative_qualitative_possible_end",["CO-A:CO-A-R19","CO-B:B-CO-R022","NEIGHBOR-A:NEI-A-R102","NEIGHBOR-B:NB-R139"],["ordinary_vocal_possible_end"],"Within existing lawful history guard and semantic admission, demonstrate genuinely differentiated operative possible objects/meanings at fixed objective history, including null and ambiguity, actual later trial/recruitment without compulsory pursuit or false retrospective cause. Preserve exact source restrictions and current bounded licensed reading."),
    ]
    for key,specs,keys,residual in transforms:
        cid=[comps[i] for i in specs];ids=[rel[k] for k in keys]
        g.add("TRANSFORMATION:R87:B06:"+key,"transformation",{"remaining":residual,"adequacy":"PROPOSED_BOUNDED_REMAINING_TRANSFORMATION","owner":"Competent existing CO/NEIGHBOR implementation and G4/HOME owners","receiving":"NOT_COMPETENTLY_RECEIVED"},"B06_PROPOSED_CONSTRUCTION_RESIDUAL",[review_ref]+[{"projected_version":g.head[j]} for j in cid+ids],"derived_remaining_transformation",[(j,"correspondence_basis",True) for j in cid]+[(j,"actual_relation_basis",True) for j in ids])
    return {"relations":len(rel),"comparisons":len(comps),"transformations":len(transforms),"review":rr,"qualification":"Exact R87 scope; source gate not universal absence, actual named sourcefree R66 tests not native/live-provider adequacy."}
