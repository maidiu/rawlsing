"""Temporary generated approval and metadata staging court. No native data reads.
Never emits the resulting config as a production artifact; temporary files removed.
"""
import copy, importlib.util, json, os, subprocess, sys, tempfile, time
from pathlib import Path
import family_repair as r
rt=Path(sys.argv[1]);kit=Path(sys.argv[2]);carriers=Path(sys.argv[3]);r.runtime(rt)
f=r.read_inputs(kit);proposal,ex,candidates,old,parent=r.make_proposal(f)
refs={k:{'kind':'TEST_ONLY','object_id':'urn:test:family-repair:'+k,'content_hash':r.sha(('TEST_ONLY:'+k).encode())} for k in ('adjudicator_ref','adjudication_authority_ref','findings_ref','seal_attestation_ref')}
start=time.perf_counter();d,p,ck,bf=r.compile_successor(f,proposal,ex,candidates,old,parent,refs,test_only=True)
# Single-row constructor test with wholly generated key witnesses and row ordinals.
proj=r.project_court(d,generated_row_count=1);a=proj.cache_identity;b=proj.cache_identity;r.need(a==b and len(proj.respondents)==1 and len(proj.slot_owner_sets)==42,'PROJECTION_IDENTITY_REPLAY');dt=time.perf_counter()-start
with tempfile.TemporaryDirectory(prefix='WVS7_TEST_ONLY_') as temp:
    root=Path(temp);approval=root/'TEST_ONLY.json';approval.write_text('{"status":"TEST_ONLY_NOT_OWNER_APPROVAL"}')
    out=root/'kit';pins=r.build_kit(kit,f,d,p,ck,bf,approval,out)
    s=importlib.util.spec_from_file_location('host_r2_test',out/'host.py');h=importlib.util.module_from_spec(s);s.loader.exec_module(h)
    profile,plan,ph,pl=h.stage_inputs(root/'staged',carriers)
    from tools.pyat_src04_original_preparation import inspect_bound_inputs,load_bound_profile,verify_bound_effective_od
    res=inspect_bound_inputs(str(root/'staged'/'profile.json'),ph,str(root/'staged'/'prepare-plan.json'),pl)
    profile,cfg,pairs=load_bound_profile(root/'staged'/'profile.json',ph)
    od=verify_bound_effective_od(profile,cfg)
    r.need(len(pairs)==66 and len(plan['partitions'])==66,'EXACT_ROSTER');r.need(h.CONFIG==pins['configuration_sha256'] and h.CANON==pins['canonical'],'NEW_PINS')
    r.need(r.digest(out/'inherited'/'WVS7_R13_CONSOLIDATED_PREPARATION_R1.zip')==r.CONSOLIDATED,'PARENT_ARCHIVE_LOST')
    m=h.load_template();r.need(m.CONFIG==h.CONFIG and m.CANON==h.CANON,'PROVIDER_CONFIG_PIN_DRIFT')
    # Verify actual launcher in distinct process, no respondent bodies read.
    a1=subprocess.run([sys.executable,str(rt/'GOLDDUST'),'--check-inputs','--profile-file',str(root/'staged'/'profile.json'),'--profile-sha256',ph,'--partition-plan',str(root/'staged'/'prepare-plan.json'),'--partition-plan-sha256',pl],cwd=rt,check=True,text=True,capture_output=True)
    print(a1.stdout)
    # No test-only selected configuration/pin or fake approval exported.
    result={'scope':'TEMPORARY_TEST_ONLY_REPAIR_AND_REAL_METADATA_LOADER__NO_NATIVE_AUTHORITY_OR_OUTPUT','synthetic_projection_rows':1,'dual_sets':42,'projection_identity_repeat_equal':True,'constructor_and_identity_seconds':dt,'all_66_plan_entries_loaded':True,'old_consolidated_archive_unchanged':True,'provider_config_and_canonical_pins_match':True,'actual_root_metadata_exit':a1.returncode,'effective_od_field_count':od['fields']}
print(json.dumps(result,indent=2));Path(sys.argv[4]).write_text(json.dumps(result,indent=2)+'\n')
