"""R23: actual expressive afterlife -> visitor exposure -> continuing actor.

Read-only specialist instrumentation of the existing R35 owner course.
No model-facing packet is constructed from the private MII witness.
No new expression grammar, narrator, world or actor policy.
"""
import argparse
from collections import Counter
from pathlib import Path
import subprocess
import sys
from time import perf_counter_ns
from unittest.mock import patch

from um_sorok_organism.inference_lab import (
    WorkloadCapture, verify_workload, compare_frozen, save_report, _local_read, size)
from um_sorok_organism.types import canonical, copy, digest
from inference_lab_cli import fixture_arms

REPO=Path(__file__).resolve().parents[3]
NEIGHBOR="SEAM/NEIGHBORMULCH"
R3="SEAM/ORACLE/UM_SOROK_ORGANISM_R3"
PINS={
    NEIGHBOR+"/tests/test_neighbor_expressive_reentry_r35.py":"f45fa64c4a2780ceb8ef09a54e72a281b0c57ea5",
    NEIGHBOR+"/neighbor_runtime.py":"a38244acd9282fcd960f9aab1437a502d8593ada",
    R3+"/um_sorok_organism/runtime.py":"e31cc5caf60a926aacfe683c697e5fcd1d0f5cea",
    R3+"/um_sorok_organism/semantics.py":"3dd67a27b1cc02df68808f32318a9ace7c583fb5",
    "WORKER_RETURNS/SOROK-P6-ONE-LIVING-HOUSE-R1/mii.py":"5d0a816a6fe298beb7eac23baed0129ca72669c0",
}
# Retain the immutable original R23 court. Explicit successor source
# profiles qualify only these exact owner cuts, never arbitrary local drift.
JOINED_PINS={**PINS,
    NEIGHBOR+"/neighbor_runtime.py":"f2b0e088e1ad84acef8f043e78b51ac9ed6e0bd4",
    R3+"/um_sorok_organism/runtime.py":"b74415db636af8a898600d13077f82d55be8a0ca",
}
COUNTER_PINS={**JOINED_PINS,
    NEIGHBOR+"/neighbor_runtime.py":"cf9063ca7ab501f1ccb9adf38063f873e201ed89",
    R3+"/um_sorok_organism/runtime.py":"c0cd223f45b9a5dcfee698588a6387eb689a6710",
}
PURCHASE_PINS={**COUNTER_PINS,
    R3+"/um_sorok_organism/runtime.py":"114df1f8e559b35b017370d3561a4df5204366a6",
}
ENSEMBLE_PINS={**PURCHASE_PINS,
    R3+"/um_sorok_organism/runtime.py":"38dd0ed3e4bf0f09e0be92d9585edcbd1a03df82",
}
PLURAL_PINS={**ENSEMBLE_PINS,
    R3+"/um_sorok_organism/runtime.py":"6ec92140cd386e92d20f277628f773fc2c5e5c91",
}
PLURAL_OPT_IN_PINS={**PLURAL_PINS,
    R3+"/um_sorok_organism/runtime.py":"6e758b098bd2902d49f780fae37ab64a51c8313f",
}
# H06 true joined M1/M2 candidate ddf25fd3f51209ce8de62fa22370704b4f94b4d1.
# Candidate-local requalification only; the whole-tree execution and receiving
# evidence are separate from this five-file guard.
H06_JOINED_PINS={**PINS,
    NEIGHBOR+"/neighbor_runtime.py":"22f1bc3a379b65a22d6c0534d32895560c1cae34",
    R3+"/um_sorok_organism/runtime.py":"07f5118fa068eb6b75b3e24eed495ae6e5d2bf57",
}
# H16 true joined M1 / M2 H17 candidate c8dce962c6789a6f499d578d3b303d74bccd6047.
# Qualification is limited to this complete owner profile, not every future
# joined tree. H06 remains independently usable at its historical cut.
H16_JOINED_PINS={**PINS,
    NEIGHBOR+"/neighbor_runtime.py":"a88686de45d369fb834bec566b5fc18c0d7e38dd",
    R3+"/um_sorok_organism/runtime.py":"d2b29e090310e8855e6379817dbda74de30f367e",
}
# C03 fixed H22/H23 + IE R4a + C02 candidate; actual court required.
C03_JOINED_PINS={**H16_JOINED_PINS,
    R3+"/um_sorok_organism/runtime.py":"06d09cd06f938b0f87a47ced45dc155c590e98d8",
}
# C07 exact H26 M1/M2 + R8a candidate; this is a candidate-local
# explicit complete tuple, subject to original four-arm execution and receiving.
C07_JOINED_PINS={**C03_JOINED_PINS,
    R3+"/um_sorok_organism/runtime.py":"04a62a5d1d1431ed2ff85d8c9301a92b972c21fe",
}
# C09 exact H27 joined candidate; execution and receiving remain separate.
C09_JOINED_PINS={**C07_JOINED_PINS,
    R3+"/um_sorok_organism/runtime.py":"2098e058292901614bdd5394a0e1259bd8ca1c62",
}
# C13 exact joined candidate, execution and receiving distinct.
C13_JOINED_PINS={**C09_JOINED_PINS,
    R3+"/um_sorok_organism/runtime.py":"69ff2986cca775a1519d6df7bfba8eede14c036f",
}
# C15: same C13 runtime, exact H32 M2 polycentric neighbor owner.
C15_JOINED_PINS={**C13_JOINED_PINS,
    NEIGHBOR+"/neighbor_runtime.py":"9990b5e40c0484100f7ade8f3925dc7fa6643da5",
}
# C16: exact H34 M1 and H34 M2 joined candidate.
C16_JOINED_PINS={**C15_JOINED_PINS,
    NEIGHBOR+"/neighbor_runtime.py":"87c0f2d59e5f24e1d1d14895a4f50517fd06fb31",
    R3+"/um_sorok_organism/runtime.py":"e9cd5f48dfe8c7679aef0da33dd1e5a684a49d7d",
}
# C17: H36 M2 exact material-world and NEIGHBOR owner joined with R16a.
C17_JOINED_PINS={**C16_JOINED_PINS,
    NEIGHBOR+"/neighbor_runtime.py":"e381e526f27c9a2882e089f653da91074088dd93",
}
# C18/C19: exact H46/H47 owner tuple, candidate-local only. Original four-arm
# execution and mixed/unknown refusals remain mandatory; not independent receiving.
C19_JOINED_PINS={**C17_JOINED_PINS,
    NEIGHBOR+"/neighbor_runtime.py":"8342cda59cdd16666fd14083de80110f2f087b2a",
    R3+"/um_sorok_organism/runtime.py":"4b0b4e1cd5ef7e0219fc09f0aa9f191e28c6efee",
}
# C20 candidate: exact H48 M1 / H49 M2 tuple; original court required.
C20_JOINED_PINS={**C19_JOINED_PINS,
    NEIGHBOR+"/neighbor_runtime.py":"8d5d13ed97574467233f7cb2549c14c45711de67",
    R3+"/um_sorok_organism/runtime.py":"74a959a9f526bc340fb037ea164bbbabf9cd7be3",
}
# C24 native H49 title consumer: exact candidate tuple, not owner adoption.
C24_JOINED_PINS={**C20_JOINED_PINS,
    R3+"/um_sorok_organism/runtime.py":"f577d5a7aa093d02567fc6d9ff32b46fc041ce14",
}
# C26 candidate-local recovery choice, with explicit fallback abstention.
C26_JOINED_PINS={**C24_JOINED_PINS,
    R3+"/um_sorok_organism/runtime.py":"0a75d3dc14bef5b6538b1e1cbd56f11671a61475",
    R3+"/um_sorok_organism/semantics.py":"f2cb919681fa196a7a4c7a5cd7a6390fb07e0df1",
}
# C28 ordinary occasion project binding; prior historical cuts remain exact.
C28_JOINED_PINS={**C26_JOINED_PINS,
    R3+"/um_sorok_organism/runtime.py":"4910d4e64c0e87f8bb3e255a5dc9745c738984d1",
    R3+"/um_sorok_organism/semantics.py":"dc1a28db999db23c7147bad78cce67342ee83f86",
}
C30_JOINED_PINS={**C28_JOINED_PINS,
    R3+"/um_sorok_organism/runtime.py":"4f926f24977aa7518ff21a62e742c6c60d423cdb",
}
C32_JOINED_PINS={**C30_JOINED_PINS,
    R3+"/um_sorok_organism/runtime.py":"39c6c17a86a6be0bd6c70733e964d351a6066de7",
}
C35_JOINED_PINS={**C32_JOINED_PINS,
    R3+"/um_sorok_organism/runtime.py":"d703112f4bebe6ebcf3ace65e55a1c8683acf94b",
    R3+"/um_sorok_organism/semantics.py":"64c0638186bcb7af31aec6cdc036dc52cc8ae2f7",
    NEIGHBOR+"/neighbor_runtime.py":"64c0dff11d985ee5e0cf5a6e374d984dbc23a2a9",
}
C38_JOINED_PINS={**C35_JOINED_PINS,
    R3+"/um_sorok_organism/runtime.py":"480a934fe71278edd06454d4c7beb5a643b0ae82",
}
C41_JOINED_PINS={**C38_JOINED_PINS,
    R3+"/um_sorok_organism/runtime.py":"9c8d0a5cf4fda4ed1acaa0174f825ad44ff9e33a",
}
C42_JOINED_PINS={**C41_JOINED_PINS,
    R3+"/um_sorok_organism/runtime.py":"8a20b138cbbf97f3106eed79f957d351b5a775c7",
}
C44_JOINED_PINS={**C42_JOINED_PINS,
    R3+"/um_sorok_organism/runtime.py":"5c9653d35e30c7f0d3c66017df1f006ed7aed48b",
}
C48_JOINED_PINS={**C44_JOINED_PINS,
    R3+"/um_sorok_organism/runtime.py":"dc32004a07849c5792679f66391e843306cc60ad",
    R3+"/um_sorok_organism/semantics.py":"c75833d6128454f75d7b84f6ac1f52528f4a7bb7",
}
# C53/C54: complete observed joined runtime tuple. Exact candidate-local
# profile for the inherited four-arm execution, not general qualification.
C54_JOINED_PINS={**C48_JOINED_PINS,
    R3+"/um_sorok_organism/runtime.py":"6ef645e7f662aa61766e8ba9196192fc2c676846",
}
# C54 consolidated H72-H77 and IE37-39 same-stack candidate.
C54_CONSOLIDATED_PINS={**C54_JOINED_PINS,
    R3+"/um_sorok_organism/runtime.py":"52e8169577cb1b0ffe8ac5294268b8fa831bbae7",
}
C54_CARE_RESPONSE_PINS={**C54_CONSOLIDATED_PINS,
    R3+"/um_sorok_organism/runtime.py":"387b3155670d267d3971e895b89ae2cad5fbf4ac",
}
C56_PROSPECTIVE_CARE_PINS={**C54_CARE_RESPONSE_PINS,
    R3+"/um_sorok_organism/runtime.py":"99a0e1dec9dbb2fb765e26f5432d52a767590582",
}
C62_COACTIVATION_COENACTMENT_PINS={**C56_PROSPECTIVE_CARE_PINS,
    R3+"/um_sorok_organism/runtime.py":"f80e135e55fba1498ec71a38f87c3e2952f92833",
    R3+"/um_sorok_organism/semantics.py":"7dc6999d3a1829a5b94b67af89b219ed38b430e7",
}
C64_JOINT_AFTERLIFE_PINS={**C62_COACTIVATION_COENACTMENT_PINS,
    R3+"/um_sorok_organism/runtime.py":"88568ba7a3bbaff5178a1029caf424ae2a5274cb",
}
C66_OPEN_MATERIAL_PINS={**C64_JOINT_AFTERLIFE_PINS,
    R3+"/um_sorok_organism/runtime.py":"282002c2d1899b1f0fac47f6736be57bd0eb88b6",
}
C67_OPEN_SOCIAL_PINS={**C66_OPEN_MATERIAL_PINS,
    R3+"/um_sorok_organism/runtime.py":"4230a16e9ae7e59c42f09cc23345a139c6785c2b",
}
C68_BIRTH_CARE_PINS={**C67_OPEN_SOCIAL_PINS,
    R3+"/um_sorok_organism/runtime.py":"5b8a52d069c4f6fe80a6567c9f1b1fa4ddb901e5",
}
C69_RECURSIVE_MATERIAL_PINS={**C68_BIRTH_CARE_PINS,
    R3+"/um_sorok_organism/runtime.py":"762dcc1f66a572006dc0884fbdcbbdf39ae61381",
}
C71_RECEIVED_EVENT_PINS={**C69_RECURSIVE_MATERIAL_PINS,
    R3+"/um_sorok_organism/runtime.py":"f01d704506bf17e3d8aaae114a51d4355552137e",
}
C72_ORIGINARY_CONTEXT_PINS={**C71_RECEIVED_EVENT_PINS,
    R3+"/um_sorok_organism/runtime.py":"50085a5b916e7e4845aa1af8666e5a130c8809b0",
}
C73_SELECTED_MATERIAL_PINS={**C72_ORIGINARY_CONTEXT_PINS,
    R3+"/um_sorok_organism/runtime.py":"f3b7fd327133c3db03323f02ed7c11c6404ab6cb",
}
C77_ORDINARY_TAKEUP_PINS={**C73_SELECTED_MATERIAL_PINS,
    R3+"/um_sorok_organism/runtime.py":"65c16a7116080e0da564768ced685dc439e6d495",
}
C80_MATERIAL_CARE_PINS={**C77_ORDINARY_TAKEUP_PINS,
    NEIGHBOR+"/neighbor_runtime.py":"07a9729d08a38d1ea098d07d84e1e28a9e08318e",
    R3+"/um_sorok_organism/runtime.py":"d353646cdf2c5fed480bdf16ffe8b011b0540f92",
}
C81_EXERCISED_CARE_PINS={**C80_MATERIAL_CARE_PINS,
    R3+"/um_sorok_organism/runtime.py":"933e0ca0b8273d20a00bdecd9c75542cd1a2241c",
}
C82_RESTORATIVE_CARE_PINS={**C81_EXERCISED_CARE_PINS,
    R3+"/um_sorok_organism/runtime.py":"91e001f1e6649bf03c39cf691653c6895cfb3673",
}
C83_MATERIAL_VARIATION_PINS={**C82_RESTORATIVE_CARE_PINS,
    R3+"/um_sorok_organism/runtime.py":"7ed83b1df71ca503ef0ea1a502bc42ff2cde36c0",
}
C86_VOCAL_LIVELIHOOD_PINS={**C83_MATERIAL_VARIATION_PINS,
    R3+"/um_sorok_organism/runtime.py":"be0545d0486c2564157c7d8556590a9d5bc31bb2"}

C87_REMUNERATED_CULTURAL_PINS={**C86_VOCAL_LIVELIHOOD_PINS,
    R3+"/um_sorok_organism/runtime.py":"c420aa0f392daf6a443193bf68378eb805d367b4"}

# Exact successor tuples, typed retrospective expression ABI; pending
# actual original four-arm execution at each exact source cut.
C_R23_A193_PINS={**PINS,
    NEIGHBOR+"/neighbor_runtime.py":"07a9729d08a38d1ea098d07d84e1e28a9e08318e",
    R3+"/um_sorok_organism/runtime.py":"9678a8c2cde34cb4a880715641e3db3b1f668a1e",
    R3+"/um_sorok_organism/semantics.py":"7dc6999d3a1829a5b94b67af89b219ed38b430e7"}
C_R23_C6B7_PINS={**C_R23_A193_PINS,
    R3+"/um_sorok_organism/runtime.py":"45e0251dc76e546a2e13f9d17b44cc49a3434fb6"}

# Exact current CONVERGENCE cut 0972f8d4c8020d0f28ae6adf4d9cf6a5d47756d8; no automatic acceptance.
C_R23_0972_PINS={**C_R23_C6B7_PINS,
    R3+"/um_sorok_organism/runtime.py":"d74829d60b376b50fc1846d061b2d7fa526068a5"}

# Exact joined source 7f58e084, proposed only until four-arm execution.
C_R23_7F58_PINS={**C_R23_C6B7_PINS,
    R3+"/um_sorok_organism/runtime.py":"640d1e75225f475218520205181b196bf38e7476"}

# Exact current continuing-life world-only entrypoints; pending four-arm court.
C_R23_6791_PINS={**C_R23_7F58_PINS,
    R3+"/um_sorok_organism/runtime.py":"69be07260c087c13e421190bcd20624617e48a25"}

# Exact HA XXXIX receiving runtime, pending original four-arm execution.
C_R23_HA39_PINS={**C_R23_6791_PINS,
    R3+"/um_sorok_organism/runtime.py":"12ea341256f2510258e565ac8d8d0fe9bf8de388"}

# Exact H359 material-to-contextual-meaning candidate, pending four-arm receipt.
M2_H359_PINS={**C_R23_HA39_PINS,
    R3+"/um_sorok_organism/runtime.py":"88cb73d3b95114faf0021b9b14da34868f381d04"}

# Exact H381 prospective circulation interruption runtime, pending actual R23 receipt.
M2_H381_PINS={**M2_H359_PINS,
    R3+"/um_sorok_organism/runtime.py":"55686e958dd0604ad3fbb2ff7a05c30c0b6b5a1b"}

# Exact H395 actual stock public-result and contextual formation runtime.
M2_H395_PINS={**M2_H381_PINS,
    R3+"/um_sorok_organism/runtime.py":"1b4423455bfa369017055edd8523b01e7b19319e"}

# Retain exact separate H401 and composed H395 + food source tuples.
M2_H401_PINS={**M2_H381_PINS,
    R3+"/um_sorok_organism/runtime.py":"1ae89658439c1a274d2a67702adfd657dabf7e4e"}
C_R23_H396_FOOD_PINS={**M2_H395_PINS,
    R3+"/um_sorok_organism/runtime.py":"29b7d025d87efb60b68cacba22404174f2fd8acd"}

# Exact M1 material and private-self receiving successor.
C_R23_M1_PRIVATE_PINS={**C_R23_H396_FOOD_PINS,
    R3+"/um_sorok_organism/runtime.py":"295488efb5f465a51a38c8da5a8c4d431c0a12be"}

# Exact HB concurrent private carrier and bounded recurrence context successor.
C_R23_HB_CARRIER_PINS={**C_R23_M1_PRIVATE_PINS,
    R3+"/um_sorok_organism/runtime.py":"8517196cb42ed1e5ec50954273cf9fd223b81294"}

# Each immutable source tuple is declared in exactly one expression ABI.
# A new typed profile no longer needs a second independently updated list.
LEGACY_EXPRESSION_PROFILES=(
    PINS,
    JOINED_PINS,
    COUNTER_PINS,
    PURCHASE_PINS,
    ENSEMBLE_PINS,
    PLURAL_PINS,
    PLURAL_OPT_IN_PINS,
    H06_JOINED_PINS,
    H16_JOINED_PINS,
    C03_JOINED_PINS,
    C07_JOINED_PINS,
    C09_JOINED_PINS,
    C13_JOINED_PINS,
    C15_JOINED_PINS,
    C16_JOINED_PINS,
    C17_JOINED_PINS,
    C19_JOINED_PINS,
    C20_JOINED_PINS,
    C24_JOINED_PINS,
    C26_JOINED_PINS,
    C28_JOINED_PINS,
    C30_JOINED_PINS,
    C32_JOINED_PINS,
    C35_JOINED_PINS,
    C38_JOINED_PINS,
    C41_JOINED_PINS,
    C42_JOINED_PINS,
    C44_JOINED_PINS,
    C48_JOINED_PINS,
    C54_JOINED_PINS,
    C54_CONSOLIDATED_PINS,
    C54_CARE_RESPONSE_PINS,
    C56_PROSPECTIVE_CARE_PINS,
    C62_COACTIVATION_COENACTMENT_PINS,
    C64_JOINT_AFTERLIFE_PINS,
    C66_OPEN_MATERIAL_PINS,
    C67_OPEN_SOCIAL_PINS,
    C68_BIRTH_CARE_PINS,
    C69_RECURSIVE_MATERIAL_PINS,
)
TYPED_RETROSPECTIVE_PROFILES=(
    C71_RECEIVED_EVENT_PINS,
    C72_ORIGINARY_CONTEXT_PINS,
    C73_SELECTED_MATERIAL_PINS,
    C77_ORDINARY_TAKEUP_PINS,
    C80_MATERIAL_CARE_PINS,
    C81_EXERCISED_CARE_PINS,
    C82_RESTORATIVE_CARE_PINS,
    C83_MATERIAL_VARIATION_PINS,
    C86_VOCAL_LIVELIHOOD_PINS,
    C87_REMUNERATED_CULTURAL_PINS,
    C_R23_A193_PINS,
    C_R23_C6B7_PINS,
    C_R23_0972_PINS,
    C_R23_7F58_PINS,
    C_R23_6791_PINS,
    C_R23_HA39_PINS,
    M2_H359_PINS,
    M2_H381_PINS,
    M2_H395_PINS,
    M2_H401_PINS,
    C_R23_H396_FOOD_PINS,
    C_R23_M1_PRIVATE_PINS,
    C_R23_HB_CARRIER_PINS,
)
SOURCE_PROFILES=LEGACY_EXPRESSION_PROFILES+TYPED_RETROSPECTIVE_PROFILES
ARMS={"acquired":{},"unheard":{"visitor_hears":False},
      "unacquired":{"learn":False},"unaddressed":{"acknowledge":False}}

def source_pins():
    actual={path:subprocess.check_output(
        ["git","-C",str(REPO),"hash-object",str(REPO/path)],text=True).strip()
        for path in PINS}
    if actual not in SOURCE_PROFILES:
        # Whole-profile comparison: mixtures of individually recognized blobs
        # are not an authorized successor source profile.
        raise ValueError("R23_INHERITED_SOURCE_DRIFT:"+str(actual))
    return copy(actual)

def _fixture():
    tests=REPO/NEIGHBOR/"tests"
    if str(tests) not in sys.path:sys.path.insert(0,str(tests))
    import test_neighbor_expressive_reentry_r35 as owner
    return owner

def _state(rt):
    return digest({"world":rt.ledger.world(),"actors":rt.ledger.actors()})

class _Call:
    def __init__(self,fn):self.fn=fn
    def propose(self,task,packet):return self.fn(task,packet)

def capture_surface(head,arm="acquired"):
    pins=source_pins();owner=_fixture()
    if arm not in ARMS:raise ValueError("R23_ARM")
    cap=WorkloadCapture(source_head=head,fixture="R35_SURFACE_"+arm,
        sourcefree_fixture_attested=True)
    calls=Counter();steps=[];surfaces=[]
    original_proposal=owner.ValidatingSemanticService.proposal
    original_step=owner.ConstitutiveRuntime.step
    original_surface=owner.NeighborEncounter.private_surface
    original_mii=owner.mii.surface
    def proposal(service,task,packet):
        calls[task]+=1
        if task!="expression":return original_proposal(service,task,packet)
        return cap.invoke(_Call(lambda t,p:original_proposal(service,t,p)),task,packet)
    def step(rt,*args,**kwargs):
        start=len(cap.rows)
        result=original_step(rt,*args,**kwargs)
        if len(cap.rows)!=start+1:raise ValueError("R23_EXPRESSION_PER_STEP")
        event=rt.ledger.latest_event()
        if (event["id"]!=result["receipt"] or event["kind"]!="ACTOR_LIFE_TRANSITION"):
            raise ValueError("R23_EVENT_BINDING")
        steps.append({"seq":start,"event":copy(event),"result":copy(result)})
        return result
    def surface(neighbor,profile,*args,**kwargs):
        rt=neighbor.runtime;before=_state(rt);event=copy(rt.ledger.latest_event())
        inputs=[];n=sum(calls.values());p0=len(profile["exposures"])
        def mii_surface(*a,**kw):
            start=perf_counter_ns()
            value=original_mii(*a,**kw)
            inputs.append({"args":copy(list(a)),"kwargs":copy(kw),"value":copy(value),
                           "elapsed_ns":perf_counter_ns()-start})
            return value
        start=perf_counter_ns()
        with patch.object(owner.mii,"surface",new=mii_surface):
            view=original_surface(neighbor,profile,*args,**kwargs)
        duration=perf_counter_ns()-start
        if before!=_state(rt) or rt.ledger.latest_event()!=event:
            raise ValueError("R23_SURFACE_WROTE_OWNER")
        if len(inputs)!=1 or sum(calls.values())!=n:
            raise ValueError("R23_SURFACE_BOUNDARY")
        if not rt.verify()["valid"]:raise ValueError("R23_CHAIN_INVALID")
        surfaces.append({"event":event,"state_sha256":before,"view":copy(view),
            "mii_local_trace":inputs[0],"exposure_count_before":p0,
            "exposure_count_after":len(profile["exposures"]),
            "semantic_calls":sum(calls.values())-n,"elapsed_ns":duration})
        return view
    with patch.object(owner.ValidatingSemanticService,"proposal",new=proposal),\
         patch.object(owner.ConstitutiveRuntime,"step",new=step),\
         patch.object(owner.NeighborEncounter,"private_surface",new=surface):
        outcome=owner.ExpressiveReentryR35().course(**ARMS[arm])
    witness={"schema":"R23_LOCAL_SURFACE_WITNESS_V1","source_head":head,
        "source_pins":pins,"arm":arm,"steps":steps,"surfaces":surfaces,
        "course_outcome":outcome,"task_counts":dict(calls)}
    document=cap.document(owner_state_sha256=digest(witness))
    return document,witness,verify_surface(document,witness,source_head=head)

def verify_surface(document,witness,*,source_head):
    p=verify_workload(document,source_head=source_head)
    arm=witness.get("arm")
    if (arm not in ARMS or p["fixture"]!="R35_SURFACE_"+arm
            or p["owner_state_sha256"]!=digest(witness)
            or witness.get("source_head")!=source_head
            or witness.get("source_pins") not in SOURCE_PROFILES
            or witness.get("schema")!="R23_LOCAL_SURFACE_WITNESS_V1"):
        raise ValueError("R23_WITNESS_BINDING")
    rows=p["rows"];steps=witness["steps"];surfaces=witness["surfaces"]
    if (len(steps)!=len(rows) or len(surfaces)!=1
            or witness["task_counts"].get("expression")!=len(rows)):
        raise ValueError("R23_CAPTURE_COVERAGE")
    # Preserve historical packet contracts at their exact pins. The live-generation
    # retrospective owner uses a typed phase and explicitly fallible surface;
    # do not accept lexical or private realization as public retrospective evidence.
    typed_retrospective=witness.get("source_pins") in TYPED_RETROSPECTIVE_PROFILES
    for i,(row,step) in enumerate(zip(rows,steps)):
        packet=row["packet"];result=step["result"];event=step["event"]
        if (step["seq"]!=i or row["task"]!="expression"
                or set(packet)!=({"actor_id","actual","actor_accessible","restriction",
                    "expression_phase","surface_is_fallible_not_operative_history_or_new_world_act"}
                    if typed_retrospective else {"actor_id","actual","actor_accessible","restriction"})
                or (typed_retrospective and (packet["expression_phase"]!="RETROSPECTIVE_ACTOR_SURFACE"
                    or packet["surface_is_fallible_not_operative_history_or_new_world_act"] is not True))
                or packet["restriction"]!="NO_INNER_PSYCHIC_OMNISCIENCE"
                or packet["actor_id"]!=event["actor_id"]
                or result["receipt"]!=event["id"] or result["clock"]!=event["clock"]
                or result["actor"]!=packet["actor_id"]
                or packet["actual"]["action"]!=result["attempt"]
                or packet["actual"]["status"]!=result["status"]
                or row["proposal"].get("surface")!=result["public_tip"]):
            raise ValueError("R23_EXPRESSION_EVENT_MISMATCH")
    surface=surfaces[0];view=surface["view"];trace=surface["mii_local_trace"]
    matched=[s for s in steps if s["event"]==surface["event"]]
    if len(matched)!=1 or matched[0]["result"]["attempt"]!="SPEAK":
        raise ValueError("R23_SURFACE_EVENT_MISMATCH")
    if (surface["semantic_calls"]!=0 or trace["value"]["mandatory"]!=view["mandatory"]
            or trace["value"]["optional"]!=view["optional"]):
        raise ValueError("R23_MII_PRESENTATION_MISMATCH")
    signs=[s for s in view["mandatory"] if s["kind"]=="CO_PUBLIC_OCCURRENCE"
           and s.get("modality")=="auditory"]
    out=witness["course_outcome"]
    if bool(signs)!=out["heard"] or len(signs)>1:
        raise ValueError("R23_AUDITORY_ACCESS_MISMATCH")
    if signs:
        sign=signs[0]
        if (sign["source_event_ref"]!=surface["event"]["id"]
                or sign["speaker_identity"]!="NOT_ESTABLISHED"
                or sign["lexical_content"]!="NOT_CAPTURED_OR_RECONSTRUCTED"
                or sign["text"]!=("Speech with brief pauses." if out["cadence"]=="HALTING"
                                 else "Speech sounds nearby.")):
            raise ValueError("R23_TYPED_SIGN_MISMATCH")
    if "private unease" in canonical(view):
        raise ValueError("R23_HIDDEN_FORM_DISCLOSURE")
    # Use the existing exact F/E adapter only for the actual actor packet.
    # MII is a deterministic owner reader, not a model workload.
    seq=matched[0]["seq"]
    comparison=compare_frozen(document,fixture_arms(document),sequence_ids=[seq])
    if any(x["outcome"]!="PROPOSAL_RETURNED" or not x["equals_recorded_proposal"]
           for x in comparison["observations"]):
        raise ValueError("R23_EXPRESSION_REPLAY")
    return {"schema":"R23_ACTUAL_SURFACE_INTAKE_V1","source_head":source_head,
        "arm":arm,"workload_sha256":document["sha256"],"witness_sha256":p["owner_state_sha256"],
        "task_counts":witness["task_counts"],"expression_calls":len(rows),
        "expression_packet_bytes":sum(size(r["packet"]) for r in rows),
        "target_expression_seq":seq,"target_expression_packet_bytes":size(rows[seq]["packet"]),
        "target_expression_proposal_bytes":size(rows[seq]["proposal"]),
        "F_E_wire_bytes":{x["arm"]:x["metric"]["request_bytes"] for x in comparison["observations"]},
        "target_typed_auditory_sign_count":len(signs),
        "visitor_view_bytes":size(view),"mii_local_input_bytes":size(trace["kwargs"]),
        "mii_surface_ns":trace["elapsed_ns"],"visitor_total_surface_ns":surface["elapsed_ns"],
        "visitor_surface_semantic_calls":0,"course_outcome":out,
        "scope":"HERMETIC_EXISTING_OWNER_COURSE_NOT_TYPED_SPEECH_GENERATION",
        "provider_tokens":None,"network_calls":0}

def main(argv=None):
    from inference_lab_cli import checkout_head
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arm",choices=list(ARMS),default="acquired")
    for name in ("workload","witness","report"):parser.add_argument("--"+name,required=True)
    parser.add_argument("--verify",action="store_true")
    a=parser.parse_args(argv);head=checkout_head();source_pins()
    if a.verify:
        report=verify_surface(_local_read(a.workload),_local_read(a.witness),source_head=head)
    else:
        paths=[Path(x).resolve() for x in (a.workload,a.witness,a.report)]
        if len(set(paths))!=3 or any(x.exists() for x in paths):
            raise ValueError("R23_FRESH_DISTINCT_OUTPUTS_REQUIRED")
        doc,witness,report=capture_surface(head,a.arm)
        save_report(a.workload,doc);save_report(a.witness,witness)
    save_report(a.report,report);print(canonical(report))

if __name__=="__main__":main()
