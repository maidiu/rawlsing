"""H139: execute shared-owner proposals on a disposable exact source copy.

This is author-side joined evidence, NOT adoption of runtime/storage/parent
owners and not independent receiving. No network, no protected write and no
workflow change. The existing inherited regression invokes these tests.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib,os,shutil,subprocess,sys,unittest

ROOT=Path(__file__).resolve().parents[4]
ORG=Path('SEAM/ORACLE/UM_SOROK_ORGANISM_R3')
DET=Path('SEAM/NEIGHBORMULCH/tests')
PINNED={
    'attention_field.py':'45530ccd743d51dfdc93c6b53f8cdaed9f4e15cb',
    'material_investments.py':'c658cdd894ea861c866fdb34545ab43290715aa2',
    'runtime.py':'6e758b098bd2902d49f780fae37ab64a51c8313f',
    'storage.py':'1edb71a9a01e39ebe8a2017aba78ad63a31510dc',
    'parents.py':'3a4827e09586023c79affd17c4d51e7afa27ce3c',
    'development.py':'58d1f944a4c788af3c8ac2e733f517f13127936c',
    'constitution.py':'a335159ecccaf5991a4ea0c14e8049ba8b5c83bd',
    'prospective_horizon.py':'2e216e3b19e051e64c89c26eef00cfc5c7479c84',
}
PATCHES={
    'h235_detached_existing_secondary_sign_consumer.patch':'2fd26393e57dff7a6e41a3d0423e68c57560ae4d',
    'h196_detached_integrated_course_sound.patch':'046fbe1ab8be7419c5ccae7b4b28f2d96bb9c624',
    'h190_detached_world_qualified_sound.patch':'4655672855860a7fddd32833dc34c20943ec2e0c',
    'h188_detached_compensated_project_revaluation.patch':'3a95e6303b94614ad8b8e505f4a08ff0085b3882',
    'h180_detached_compensated_project_choice.patch':'e71b63e614c124ec096b6733362981303aaf4d85',
    'h178_detached_sound_standing.patch':'d5e28372b39391830e528b1e0019ba42ee976546',
    'h177_detached_ambient_orientation_consumer.patch':'b131da927ff6af0adab67dc5b47e7e0f22f6e34c',
    'h173_detached_acoustic_discrimination.patch':'eb646baa8342fd29308669b93839fee91ce4f485',
    'h172_detached_human_material_focal.patch':'03e4bf8f0493d662c3da06b8b74e26f7a99136b8',
    'h170_detached_actor_selected_marking.patch':'b51bf89d1cb4047bec2df95c39f4b1bbd0965212',
    'h168_detached_material_variation_investment.patch':'841122130c3bff8967361e852375cd097f1fe4f3',
    'h163_detached_actor_selected_material_play.patch':'af0bcec6e6f28f49cde99541defb6a5051b6062e',
    'h160_detached_world_qualified_care.patch':'a69b52d750b7605c6989c389b3d6804e810cb1d4',
    'h150_detached_ordinary_course_takeup.patch':'afd13c9cce839c0381a80e50faf087e951d884e3',
    'h137_detached_originary_entry_m2.patch':'1f4170232821d92285fc16beea1d798ae788df93',
    'h141_detached_m2_ordinary_course_formation.patch':'361feb442cfc3fb598a907cd6081a5d6f45eb1a7',
    'h115_detached_birth_bridge.patch':'1865f704adaead6f934ee4893c4e801272baee63',
    'h120_detached_gestational_ledger.patch':'c4a2fb15dec8b4a5d4c870b108bddeb468392ad7',
    'h125_detached_birth_care_authority.patch':'372b4aaee0cf71f84964b8a8f4a55e3f2418a29c',
    'h127_detached_external_notice_boundary_m2.patch':'9ccecf2ec33d1c1bacd963e11955cdc3a6c2a6ab',
    'h136_detached_neutral_response.patch':'0f6b240389594ad4333979eabdf50e2707b44512',
    'h138_detached_originary_parent_context.patch':'2b8d6c83c102d661ff6e60e1742f8be71a737978',
}

def blob(path):
    b=path.read_bytes()
    return hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()

class DetachedM2Consumers(unittest.TestCase):
    def run_join(self,patches,modules,*,neighbor=False):
        self.assertIsNotNone(shutil.which('git'),'git required for exact detached owner patch application')
        for f,sha in PINNED.items():self.assertEqual(blob(ROOT/ORG/'um_sorok_organism'/f),sha,f)
        for f in patches:self.assertEqual(blob(ROOT/DET/f),PATCHES[f],f)
        with TemporaryDirectory() as d:
            scratch=Path(d)/'joined'
            for sub in ('um_sorok_organism','tests'):
                shutil.copytree(ROOT/ORG/sub,scratch/ORG/sub,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
            (scratch/DET).mkdir(parents=True)
            for m in modules:
                if m.startswith('h'):
                    shutil.copy2(ROOT/DET/(m.split('.')[0]+'.py'),scratch/DET)
            extra=[]
            if neighbor:
                files={
                    DET/'test_h36_m2_ordinary_material_life.py':'1923730b4dc5bb6ac56c79576121f8472c9b201e',
                    DET/'test_h34_m2_quiet_company.py':'860a2ff8a39f302bceec82e5a92b69495917023f',
                    DET.parent/'neighbor_runtime.py':'07a9729d08a38d1ea098d07d84e1e28a9e08318e',
                    Path('WORKER_RETURNS/SOROK-P6-ONE-LIVING-HOUSE-R1/mii.py'):'5d0a816a6fe298beb7eac23baed0129ca72669c0',
                    Path('WORKER_RETURNS/SOROK-P6-ONE-LIVING-HOUSE-R1/attention.py'):'d7cbdd1b0d9df2e2995c6a11bd55aa790692f93a'}
                for f,sha in files.items():
                    self.assertEqual(blob(ROOT/f),sha)
                    (scratch/f).parent.mkdir(parents=True,exist_ok=True)
                    shutil.copy2(ROOT/f,scratch/f)
                extra=[DET.parent,Path('WORKER_RETURNS/SOROK-P6-ONE-LIVING-HOUSE-R1')]
            env=os.environ.copy()
            env['PYTHONPATH']=os.pathsep.join(str(scratch/q) for q in (ORG,ORG/'tests',DET,*extra))
            env['PYTHONDONTWRITEBYTECODE']='1'
            # All hunks must apply at exact source standing. Do not silently
            # skip, fuzz an anchor, or replace an owner with a historical file.
            for f in patches:
                for check in (True,False):
                    cmd=['git','apply']+(['--check'] if check else [])+[str(ROOT/DET/f)]
                    x=subprocess.run(cmd,cwd=scratch,env=env,text=True,capture_output=True,timeout=30)
                    self.assertEqual(x.returncode,0,f+' '+x.stderr[-3000:])
            receipt={f:blob(scratch/ORG/'um_sorok_organism'/f) for f in PINNED}
            for flags in ([],['-O']):
                cmd=[sys.executable,*flags,'-m','unittest','-v',*modules]
                x=subprocess.run(cmd,cwd=scratch/ORG,env=env,text=True,capture_output=True,timeout=180)
                print('H139_DETACHED_JOIN',{'patches':patches,'joined_blobs':receipt,
                    'optimized':bool(flags),'returncode':x.returncode},flush=True)
                print((x.stdout+x.stderr)[-16000:],flush=True)
                self.assertEqual(x.returncode,0,(x.stdout+x.stderr)[-16000:])
            for f,sha in PINNED.items():self.assertEqual(blob(ROOT/ORG/'um_sorok_organism'/f),sha)

    def test_actual_birth_body_and_independent_care_authority(self):
        self.run_join(['h115_detached_birth_bridge.patch','h120_detached_gestational_ledger.patch',
                       'h125_detached_birth_care_authority.patch'],
                       ['h115_detached_m1_gestational_birth','h125_detached_m1_originary_care_ecology'])

    def test_independent_other_and_external_institutional_time(self):
        self.run_join(['h127_detached_external_notice_boundary_m2.patch','h136_detached_neutral_response.patch'],
                       ['h136_detached_neutral_response',
                        'tests.test_h38_m2_institutional_supply.InstitutionalSupply.test_same_clock_work_cannot_consume_later_supply_and_external_cue_settles',
                        'tests.test_h124_contingent_actual_context'])

    def test_actual_material_context_reaches_existing_adult_constructor(self):
        self.run_join(['h138_detached_originary_parent_context.patch'],
                       ['h138_detached_contextual_adult_entrance'])

    def test_ordinary_history_actual_optional_formation_and_later_trial(self):
        self.run_join(['h141_detached_m2_ordinary_course_formation.patch'],
                       ['h133_detached_joined_ordinary_course'])

    def test_cultural_history_actual_optional_formation_and_later_trial(self):
        self.run_join(['h141_detached_m2_ordinary_course_formation.patch'],
                       ['h146_detached_cultural_formation'])

    def test_one_continuing_originary_family_care_culture_formation_course(self):
        self.run_join(['h137_detached_originary_entry_m2.patch','h138_detached_originary_parent_context.patch',
                       'h115_detached_birth_bridge.patch','h120_detached_gestational_ledger.patch',
                       'h125_detached_birth_care_authority.patch','h127_detached_external_notice_boundary_m2.patch',
                       'h136_detached_neutral_response.patch','h141_detached_m2_ordinary_course_formation.patch',
                       'h150_detached_ordinary_course_takeup.patch'],
                       ['h147_detached_continuing_life'])

    def test_actual_ordinary_end_takeup_and_durable_future_recruitment(self):
        self.run_join(['h141_detached_m2_ordinary_course_formation.patch','h150_detached_ordinary_course_takeup.patch'],
                       ['h151_detached_ordinary_takeup'])

    def test_world_qualified_actual_care_genesis(self):
        self.run_join(['h160_detached_world_qualified_care.patch'],
                       ['h160_detached_world_qualified_care'])

    def test_actual_actor_selected_material_play(self):
        self.run_join(['h163_detached_actor_selected_material_play.patch'],
                       ['h163_detached_actor_selected_material_play'])

    def test_continuing_life_through_independently_selected_material_play(self):
        self.run_join(['h137_detached_originary_entry_m2.patch','h138_detached_originary_parent_context.patch',
                       'h115_detached_birth_bridge.patch','h120_detached_gestational_ledger.patch',
                       'h125_detached_birth_care_authority.patch','h127_detached_external_notice_boundary_m2.patch',
                       'h136_detached_neutral_response.patch','h141_detached_m2_ordinary_course_formation.patch',
                       'h150_detached_ordinary_course_takeup.patch','h160_detached_world_qualified_care.patch',
                       'h163_detached_actor_selected_material_play.patch'],
                       ['h164_detached_continuing_life_material_play'])

    def test_own_material_variation_investment_and_later_play(self):
        self.run_join(['h163_detached_actor_selected_material_play.patch','h168_detached_material_variation_investment.patch'],
                       ['h168_detached_material_variation_investment'])

    def test_actual_actor_selected_marking_and_erasure(self):
        self.run_join(['h163_detached_actor_selected_material_play.patch','h170_detached_actor_selected_marking.patch'],
                       ['h170_detached_actor_selected_marking'])

    def test_nourished_child_continuation_with_independent_neutral_response(self):
        self.run_join(['h127_detached_external_notice_boundary_m2.patch','h136_detached_neutral_response.patch'],
                       ['tests.test_h19_m2_nourished_continuation.NourishedContinuation.test_actual_child_history_food_and_nonformation'])

    def test_continuing_life_through_plural_material_investment(self):
        self.run_join(['h137_detached_originary_entry_m2.patch','h138_detached_originary_parent_context.patch',
                       'h115_detached_birth_bridge.patch','h120_detached_gestational_ledger.patch',
                       'h125_detached_birth_care_authority.patch','h127_detached_external_notice_boundary_m2.patch',
                       'h136_detached_neutral_response.patch','h141_detached_m2_ordinary_course_formation.patch',
                       'h150_detached_ordinary_course_takeup.patch','h160_detached_world_qualified_care.patch',
                       'h163_detached_actor_selected_material_play.patch','h168_detached_material_variation_investment.patch'],
                       ['h171_detached_continuing_life_plural_material_investment'])

    def test_actual_human_material_change_selected_reception_and_investment(self):
        self.run_join(['h168_detached_material_variation_investment.patch','h172_detached_human_material_focal.patch'],
                       ['h172_detached_human_material_focal'],neighbor=True)

    def test_actual_acoustic_history_optional_discrimination_and_recruitment(self):
        self.run_join(['h177_detached_ambient_orientation_consumer.patch','h173_detached_acoustic_discrimination.patch','h178_detached_sound_standing.patch'],
                       ['h173_detached_acoustic_discrimination'],neighbor=True)

    def test_unstructured_ordinary_life_optional_end_trial_and_takeup(self):
        self.run_join(['h141_detached_m2_ordinary_course_formation.patch','h150_detached_ordinary_course_takeup.patch'],
                       ['h174_detached_unstructured_ordinary_life'])


    def test_actual_free_formation_compensated_and_uncompensated_choice(self):
        self.run_join(['h141_detached_m2_ordinary_course_formation.patch','h150_detached_ordinary_course_takeup.patch',
                       'h180_detached_compensated_project_choice.patch'],
                       ['h180_detached_compensated_project_choice'])

    def test_actual_compensated_project_personal_revaluation(self):
        self.run_join(['h141_detached_m2_ordinary_course_formation.patch','h150_detached_ordinary_course_takeup.patch',
                       'h180_detached_compensated_project_choice.patch','h188_detached_compensated_project_revaluation.patch'],
                       ['h188_detached_compensated_project_revaluation'])

    def test_actual_state_dependent_acoustic_reconstitution_and_later_activity(self):
        self.run_join(['h177_detached_ambient_orientation_consumer.patch','h190_detached_world_qualified_sound.patch',
                       'h178_detached_sound_standing.patch'],['h190_detached_state_dependent_acoustic_reconstitution'])

    def test_actual_project_specific_contribution_revaluation(self):
        self.run_join(['h141_detached_m2_ordinary_course_formation.patch','h150_detached_ordinary_course_takeup.patch',
                       'h180_detached_compensated_project_choice.patch','h188_detached_compensated_project_revaluation.patch'],
                       ['h193_detached_contribution_specific_revaluation'])

    def test_actual_acoustic_formation_across_lived_places(self):
        self.run_join(['h177_detached_ambient_orientation_consumer.patch','h190_detached_world_qualified_sound.patch',
                       'h178_detached_sound_standing.patch'],['h194_detached_acoustic_across_lived_places'])

    def test_cultural_result_context_and_independent_circulation_h204(self):
        self.run_join(['h127_detached_external_notice_boundary_m2.patch'],
                       ['h204_detached_cultural_boundary',
                        'tests.test_h199_elapsed_cultural_result',
                        'tests.test_h200_independent_trace_history',
                        'tests.test_h203_further_expressive_material'])

    def test_nourished_continuation_with_existing_neutral_other_h205(self):
        self.run_join(['h136_detached_neutral_response.patch'],
                       ['tests.test_h19_m2_nourished_continuation.NourishedContinuation.test_actual_child_history_food_and_nonformation'])

    def test_recovery_and_cultural_life_matched_h198(self):
        self.run_join(['h141_detached_m2_ordinary_course_formation.patch','h150_detached_ordinary_course_takeup.patch',
                       'h180_detached_compensated_project_choice.patch','h188_detached_compensated_project_revaluation.patch',
                       'h196_detached_integrated_course_sound.patch'],['h198_detached_recovery_cultural_life'])


    def test_household_nourishment_existing_secondary_consumer_h235(self):
        self.run_join(['h235_detached_existing_secondary_sign_consumer.patch'],
                       ['h235_detached_household_nourishment_receipt'])

    def test_integrated_acoustic_and_cultural_livelihood_in_one_actor(self):
        self.run_join(['h141_detached_m2_ordinary_course_formation.patch','h150_detached_ordinary_course_takeup.patch',
                       'h180_detached_compensated_project_choice.patch','h188_detached_compensated_project_revaluation.patch',
                       'h196_detached_integrated_course_sound.patch'],['h196_detached_integrated_ordinary_life'])
