"""Run exact converged owner candidate in a disposable detached MASTRA worktree.

Run from a repository with all required objects already fetched. No production
restart, network fetch, actor issuance, workflow dispatch or branch write.
"""
import importlib.util
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile

OWNER = "6fa7bfa24012f7a991f3407c9104c99f61b32bdd"
OVERLAYS = {
    "mastra/participation.py": ("4e5012bfebdec745de650ffc80022f3cdafb25a7","1ff99ccb62b2b2922579bf7ff7482fd52ed8ff4d"),
    "mastra/recipient.py": ("12c2750498640c2b5dada43977c4594f64d716b1","d5a7a8df4680fc8c9d62b94e3b0c08c3c0d63a45"),
}
SUPPORT = {
    "exposure.py": "6fc4f275eeca94f46c053c06f82d72778b27d87c",
    "event_batch.py": "e6ecaf195405ee3154e0469af223880415987c21",
    "history_recipient.py": "858d715301fb91682ba0b81fe8b054e0fd81d82d",
    "c6_provisions.py": "45f78e9407aa9214f8b1a5b2e681978612cfa2a9",
    "joined_entrance.py": "9c7c09d02a950e0766e8e4780cc0a5b20fbb557f",
    "C26_INTERPENETRATION.py": "e43cec82fc9bb589537dbaad40e1a685ca823875",
    "C27_JOINED_HISTORY.py": "0caeb318bc73dd00d8f796b6f5cc993204068e68",
    "C28_JOINED_PARTICIPATION.py": "b5fb44a842937b19629a5421da3249e2b4192b21",
    "C29_HYPOTHESIS_IDENTITY.py": "85cf30d2b2fc87644516d19f36b806f44f289d98",
    "C30_JOINED_READER.py": "5d619cb49fe59eb2b9b70b4b7b4924a7bf9ef31f",
    "C25_CONTRAST_PROFILE.py": "7103e4e3e23d57f537e3049ae709ab4609592b80",
    "historical_transfer.py": "02f6e4867665035187164b76dde512179c53c0f0",
    "mastra_transfer_reader.py": "05bf18f20e26a2ced73b1ea735950864a5585913",
    "refine_many.py": "f49bd60b4b90b717ac41113f6de2219c72dff087",
    "test_joined_entrance.py": "276f9434a5599d0481d9bb574ae1e35a24840a3e",
    "test_actual_history_recipient.py": "4a1527d73e9e288504870a64bf2d7dcd6d0f1b22",
    "test_actual_shared_read.py": "e2f925e1e5b7345eb89cd04c483af9d518073ad8",
    "test_actual_historical_provision.py": "ccf8058215b5760f2e76d2a423e4e64e0f1adf37",
    "test_B23_actual_profile_refinement.py": "42a04e3fe5aeba776895c8c4820d88c94c99a35f",
    "test_B25_actual_directional_components.py": "7ca4db322503da37c590e54c81dfd7b6d21b8642",
    "test_B30_actual_cross_field.py": "34378bf1cb67a3e0e29a32be74410989681b35e8",
    "test_C30_JOINED_READER.py": "3c475e4f35f9030269ffb681f4e51d32ce257b3c",
    "test_retained_joined_entrance.py": "add64605a0d359a4b01985d07532fe09fec4fe01"
}
INHERITED = ["A20_TEMPORAL_JOINT_COURT","B08_ECONOMY_COURT","B11_EVENT_CONSTRAINT_COURT",
             "B14_DECISION_INQUIRY_COURT","B21_PRE_ASTRA_DISCRIMINANTS"]
EXPLICIT = ["test_actual_history_recipient.py","test_actual_shared_read.py",
            "test_actual_historical_provision.py","test_B23_actual_profile_refinement.py",
            "test_B25_actual_directional_components.py","test_B30_actual_cross_field.py",
            "test_C30_JOINED_READER.py","test_retained_joined_entrance.py"]

def git(*args, cwd=None, **kw):
    return subprocess.check_output(["git",*args],cwd=cwd,**kw)

def main():
    root=Path(git("rev-parse","--show-toplevel").decode().strip())
    missing=[x for x in ("pytest","pandas","numpy","pyarrow","z3") if importlib.util.find_spec(x) is None]
    if missing: raise SystemExit("OWNER_RUNTIME_HOLD missing "+",".join(missing))
    required=set(SUPPORT.values())|{x for pair in OVERLAYS.values() for x in pair}
    for oid in sorted(required): git("cat-file","-e",oid+"^{blob}",cwd=root)
    git("cat-file","-e",OWNER+"^{commit}",cwd=root)
    with tempfile.TemporaryDirectory(prefix="cei-owner-") as tmp:
        wt=Path(tmp)/"owner";support=Path(tmp)/"support";support.mkdir()
        git("worktree","add","--detach",str(wt),OWNER,cwd=root)
        try:
            for name,(before,after) in OVERLAYS.items():
                path=wt/name
                actual=git("hash-object",str(path),cwd=wt).decode().strip()
                if actual!=before: raise RuntimeError((name,actual,before))
                path.write_bytes(git("cat-file","blob",after,cwd=root))
                assert git("hash-object",str(path),cwd=wt).decode().strip()==after
            for name,oid in SUPPORT.items():
                (support/name).write_bytes(git("cat-file","blob",oid,cwd=root))
                assert git("hash-object",str(support/name),cwd=root).decode().strip()==oid
            os.chdir(wt)
            runpy.run_path(str(wt/"mastra/check.py"))["prepare"](support)
            env=dict(os.environ,PYTHONPATH=str(support),PYTHONDONTWRITEBYTECODE="1")
            inherited=[str(support/(name+".py")) for name in INHERITED]
            tests=[str(support/name) for name in EXPLICIT]
            print("OWNER_OVERLAY",json.dumps(OVERLAYS,sort_keys=True),flush=True)
            targets=sys.argv[1:] or ["mastra",*inherited,*tests]
            return subprocess.call([sys.executable,"-m","pytest","-p","no:cacheprovider","-q","-s",*targets],
                                   cwd=wt,env=env)
        finally:
            os.chdir(root)
            git("worktree","remove","--force",str(wt),cwd=root)

if __name__=="__main__": raise SystemExit(main())
