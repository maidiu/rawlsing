"""GOLDDUST: use the existing G4 source-to-C11 selection, never a second registry.

This entrance does not grant permissions, choose a provisional candidate, mint
pins, rebuild a carrier by default, or invent absent owner dispatch plans.
The incumbent native runner remains responsible for authentication and custody.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

RESOLVER = "WORKER_RETURNS/ANVIL_ALL35_C11_INPUTS_20261118/resolve_config.py"
SEAMS = "PYAT_CONTROL_ROOM/PROGRAMMA_PYAT/05_ROADMAP/CURRENT_SEAM_STATES.jsonl"
RUNNER = "tools.pyat_src04_original_preparation"
RUNTIME = Path(__file__).resolve().parents[1]


class Hold(RuntimeError):
    pass


def require(condition, reason):
    if not condition:
        raise Hold(reason)


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.PIPE)


def g4_state(root):
    rows = [json.loads(line) for line in git(root, "show", "HEAD:" + SEAMS).splitlines() if line.strip()]
    matches = [r["operational_currentness_r1"] for r in rows if r["edge_id"] == "S-C11"]
    require(len(matches) == 1 and matches[0].get("operation", "source-to-C11") == "source-to-C11",
            "G4_SOURCE_TO_C11_SEAM_NOT_UNIQUE")
    return matches[0]


def resolve(resolver_root, g4_root, runtime, local_root, args):
    path = resolver_root / RESOLVER
    require(path.is_file() and not path.is_symlink(), "G4_EXISTING_RESOLVER_NOT_INSTALLED")
    # Execute the checked-out incumbent resolver; do not accept an edited local
    # copy or an arbitrary executable supplied by a per-wave config.
    require(path.read_bytes() == git(resolver_root, "show", "HEAD:" + RESOLVER),
            "G4_RESOLVER_CHECKOUT_DIRTY")
    result = subprocess.run([sys.executable, str(path), "--operation", "source-to-C11",
                             "--g4-root", str(g4_root), "--runtime-root", str(runtime),
                             "--local-root", str(local_root), *args],
                            cwd=resolver_root, stdout=subprocess.PIPE, check=False,
                            env=os.environ | {"PYTHONDONTWRITEBYTECODE":"1"})
    try:
        document = json.loads(result.stdout)
    except (ValueError, TypeError) as exc:
        raise Hold("G4_RESOLVER_DID_NOT_RETURN_A_PLAN") from exc
    require(isinstance(document, dict), "G4_RESOLVER_PLAN_NOT_OBJECT")
    if result.returncode != 0:
        require(bool(document.get("holds")) and document.get("invocation_ready") is not True,
                "G4_RESOLVER_REFUSED_WITHOUT_DISPATCH_PLAN")
    return document


def fleet_status(index, state, *, g4_head, resolver_head, runtime_head):
    """Selection presence at an exact G4 cut, NOT a new inventory or live grant."""
    require(index.get("status") == "INDEX_PINS_RESOLVED", "G4_METADATA_INDEX_NOT_RESOLVED")
    rows = index.get("rows", [])
    ids = [r["source_id"] for r in rows]
    require(ids == [f"SRC{i:02d}" for i in range(1, 36)], "G4_ALL35_INDEX_NOT_EXACT")
    selections = state.get("operational_selection", {})
    specific = state.get("source_specific", {})
    result = []
    for sid in ids:
        selected = selections.get(sid + ":prepare")
        holds = list(specific.get(sid, {}).get("holds_by_mode", {}).get("prepare", []))
        if not selected:
            holds.insert(0, "OWNER_SELECTED_OPERATIONAL_CLOSURE_NOT_ESTABLISHED")
        result.append({"source_id": sid, "metadata_indexed": True,
                       "prepare_selection_present": bool(selected),
                       "status": "REQUIRES_LIVE_OWNER_CHECK" if selected else "NOT_SELECTED_AT_G4_CUT",
                       "holds_at_cut": holds})
    return {"product": "GOLDDUST", "scope": "G4_SNAPSHOT_SELECTION_PRESENCE_NOT_LIVE_AUTHORIZATION",
            "g4_head": g4_head, "resolver_head": resolver_head, "runtime_head": runtime_head,
            "indexed_waves": len(result),
            "prepare_selections_present": sum(r["prepare_selection_present"] for r in result),
            "waves": result}


def validated_invocations(plan, runtime, head):
    """Only dispatch exact, owner-gated common runner phases for whole waves.

    G4's invocation-ready status is a routing decision, NOT source authority.
    Independent currentness and retention checks remain in each native phase.
    """
    require(plan.get("invocation_ready") is True and plan.get("invocation_available") is True
            and not plan.get("holds"), "G4_OWNER_DISPATCH_NOT_READY")
    require(plan.get("selection_class") == "PROVISIONAL_OWNER_DISPATCH"
            and plan.get("native_authority") == "INCUMBENT_OWNER_GATE_REQUIRED",
            "G4_INCUMBENT_OWNER_DISPATCH_REQUIRED")
    selection = plan.get("operational_selection") or {}
    closure = selection.get("closure") or {}
    require(closure.get("implementation_sha") == head
            and closure.get("entrypoint") == "tools/pyat_src04_original_preparation.py"
            and closure.get("source_class") == "ORIGINAL_SOURCE"
            and closure.get("operation") == "source-to-C11"
            and bool(selection.get("owner_receipt")), "G4_EXACT_COMMON_RUNTIME_SELECTION_REQUIRED")
    sid = plan.get("source_id")
    require(isinstance(sid, str) and sid.startswith("SRC"), "G4_SOURCE_ID_REQUIRED")
    steps = plan.get("invocation_plan")
    require(isinstance(steps, list) and bool(steps), "G4_COMMON_INVOCATION_PLAN_REQUIRED")
    phases = [step.get("phase") for step in steps]
    require(phases in (["build-physical"], ["prepare"], ["reopen"], ["prepare", "reopen"],
                       ["build-physical", "prepare"], ["build-physical", "prepare", "reopen"]),
            "GOLDDUST_COMMON_PREPARE_REOPEN_PHASES_REQUIRED")
    invocations = []
    for step in steps:
        argv = step.get("argv")
        phase = step["phase"]
        require(isinstance(argv, list) and all(isinstance(a, str) and bool(a) for a in argv)
                and len(argv) >= 6 and argv[0] in ("python", "python3", sys.executable)
                and argv[1:4] == ["-m", RUNNER, phase]
                and Path(step.get("cwd", "/")).resolve() == runtime.resolve(),
                "G4_COMMON_INVOCATION_NOT_BOUND_TO_RUNTIME")
        # The owner supplies a pinned phase plan, not a free-form shell command.
        def flag(name):
            require(argv.count(name) == 1, "G4_EXACT_FLAG_REQUIRED:" + name)
            i = argv.index(name)
            require(i + 1 < len(argv) and not argv[i + 1].startswith("--"),
                    "G4_FLAG_VALUE_REQUIRED:" + name)
            return argv[i + 1]
        require(flag("--expected-head") == head, "G4_INVOCATION_HEAD_MISMATCH")
        flag("--construction-provider")
        flag("--construction-provider-sha256")
        if phase == "build-physical":
            path, pin = flag("--physical-plan"), flag("--physical-plan-sha256")
        else:
            path, pin = flag("--profile-file"), flag("--profile-sha256")
            flag("--partition-plan")
            flag("--partition-plan-sha256")
            require(argv.count("--require-whole-wave") == 1 and "--partition-key" not in argv,
                    "GOLDDUST_WHOLE_WAVE_PLAN_REQUIRED")
        # Check the existing profile/physical plan identity. The runner repeats
        # authentication at use. This is metadata only, never a respondent scan.
        from tools.pyat_src04_original_preparation import checked_json
        require(Path(path).is_absolute(), "G4_ABSOLUTE_BOUND_INPUT_REQUIRED")
        bound = checked_json(Path(path), pin)
        require(bound.get("source_id") == sid, "G4_INVOCATION_SOURCE_MISMATCH")
        invocations.append((phase, argv))
    return invocations



PHASED_PROTOCOL = "GOLDDUST_PHASED_OWNER_DISPATCH@1"


def phase_inputs(plan, runtime, head, expected_phase):
    """Read independently pinned metadata only. Never mint a producer pin.

    The existing native runner still authenticates every input and all source/
    retention decisions at use. This is a cross-phase continuity check, not
    a new source or scientific authority.
    """
    invocations = validated_invocations(plan, runtime, head)
    require(len(invocations) == 1 and invocations[0][0] == expected_phase,
            "GOLDDUST_EXPECTED_SINGLE_NEXT_PHASE")
    phase, argv = invocations[0]
    # Pin every input and reject extra/ambiguous flags. The common runner owns
    # their semantics; the operator may not expand its invocation surface.
    options = {"--expected-head", "--construction-provider", "--construction-provider-sha256"}
    if phase == "build-physical":
        options |= {"--physical-plan", "--physical-plan-sha256"}
    else:
        options |= {"--profile-file", "--profile-sha256", "--partition-plan", "--partition-plan-sha256"}
    values = {}
    pos = 4
    whole = False
    while pos < len(argv):
        flag = argv[pos]
        if flag == "--require-whole-wave" and phase != "build-physical" and not whole:
            whole = True
            pos += 1
            continue
        require(flag in options and flag not in values and pos + 1 < len(argv)
                and not argv[pos+1].startswith("--"), "GOLDDUST_UNEXPECTED_PHASE_ARGUMENT")
        values[flag] = argv[pos+1]
        pos += 2
    require(set(values) == options and (whole == (phase != "build-physical")),
            "GOLDDUST_INCOMPLETE_PHASE_ARGUMENTS")
    from tools.pyat_src04_original_preparation import checked_json, digest
    provider = Path(values["--construction-provider"])
    require(provider.is_absolute() and digest(provider) == values["--construction-provider-sha256"],
            "GOLDDUST_PHASE_PROVIDER_PIN_MISMATCH")
    closure = plan["operational_selection"]["closure"]
    providers = closure.get("phase_providers", {})
    require(providers.get(phase) == {"path": str(provider), "sha256": values["--construction-provider-sha256"]},
            "GOLDDUST_PHASE_PROVIDER_NOT_SELECTED")
    def pinned(flag):
        path = Path(values[flag])
        require(path.is_absolute(), "GOLDDUST_ABSOLUTE_PHASE_INPUT_REQUIRED")
        pin_flag = "--profile-sha256" if flag == "--profile-file" else flag+"-sha256"
        return checked_json(path, values[pin_flag])
    bound = pinned("--physical-plan" if phase == "build-physical" else "--profile-file")
    identity_fields = ("source_id", "qualified_config_file_sha256", "qualified_config_canonical_sha256",
                       "partition_variable", "carrier_directory")
    identity = {key: bound[key] for key in identity_fields}
    require(identity == closure.get("bound_identity"), "GOLDDUST_PHASE_BOUND_IDENTITY_DRIFT")
    if phase == "build-physical":
        require(bound.get("schema") == "GOLDDUST_BOUND_PHYSICAL_INPUTS@1",
                "GOLDDUST_PHYSICAL_PLAN_SCHEMA_MISMATCH")
        return argv, {"index_path": str(Path(bound["receipt_directory"]) / "country_receipts.json"),
                      "write_roots": [bound["carrier_directory"],bound["receipt_directory"]],
                      "phase_inputs":{"physical_plan":values["--physical-plan"],"physical_plan_sha256":values["--physical-plan-sha256"]}}
    require(bound.get("schema") == "GOLDDUST_BOUND_SOURCE_INPUTS@1", "GOLDDUST_PROFILE_SCHEMA_MISMATCH")
    partition = pinned("--partition-plan")
    require(partition.get("schema") == "GOLDDUST_BOUND_PARTITION_PLAN@1"
            and partition.get("phase") == phase
            and partition.get("profile_sha256") == values["--profile-sha256"],
            "GOLDDUST_PARTITION_PLAN_BINDING_MISMATCH")
    entries = partition.get("partitions")
    require(isinstance(entries, list) and bool(entries), "GOLDDUST_PARTITION_PLAN_EMPTY")
    custody = {}
    held_pins = {}
    for entry in entries:
        key = entry["partition_key"]
        require(key not in custody, "GOLDDUST_DUPLICATE_PARTITION")
        custody[key] = (entry["private_output"], entry["pin_file"])
        if phase == "reopen":
            held_pins[key] = (entry["pin_sha256"], entry["save_receipt_sha256"])
    return argv, {"index_path": bound["receipt_index_path"], "index_sha256": bound["receipt_index_sha256"],
                  "profile_sha256": values["--profile-sha256"], "custody": custody, "held_pins": held_pins,
                  "write_roots": [path for out,pin in custody.values() for path in (out,pin)],
                  "phase_inputs":{k[2:].replace("-","_"):values[k] for k in ("--profile-file","--profile-sha256","--partition-plan","--partition-plan-sha256")}}


def run_native_phase(argv, runtime, material):
    # The original economic court already owns tree sampling and group stop.
    # Missing host tooling is an explicit pre-execution hold, not a bypass.
    try:
        from tools.pyat_country_campaign_court import supervise_native_phase
    except ImportError as exc:
        raise Hold("GOLDDUST_NATIVE_RESOURCE_SUPERVISOR_UNAVAILABLE") from exc
    return supervise_native_phase([sys.executable, *argv[1:]],cwd=runtime,
                                  write_roots=material["write_roots"])



def receive_selected_phase(selection,phase,material,observed,runtime):
    """Call the independently selected receipt custodian, not the native producer."""
    closure=selection["closure"]
    if closure.get("automatic_receipt_intake") is not True:
        return
    provider=closure.get("owner_phase_provider")
    require(isinstance(provider,dict) and provider in closure["phase_providers"].values(),
            "GOLDDUST_AUTOMATIC_RECEIPT_CUSTODIAN_NOT_SELECTED")
    program = """
import json,sys
from pathlib import Path
from tools.pyat_src04_original_preparation import load_provider
packet=json.load(sys.stdin)
p=packet["selection"]["closure"]["owner_phase_provider"]
provider=load_provider(Path(p["path"]),p["sha256"],entrypoint="receive_golddust_phase")
result=provider.receive_golddust_phase(selection=packet["selection"],phase=packet["phase"],
                                      inputs=packet["inputs"],observed=packet["observed"])
print(json.dumps(result,sort_keys=True,allow_nan=False))
"""
    packet={"selection":selection,"phase":phase,"inputs":material["phase_inputs"],"observed":observed}
    result=subprocess.run([sys.executable,"-c",program],cwd=runtime,check=False,text=True,
                          input=json.dumps(packet),stdout=subprocess.PIPE,
                          env=os.environ | {"PYTHONDONTWRITEBYTECODE":"1"},timeout=60)
    require(result.returncode==0,"GOLDDUST_INDEPENDENT_RECEIPT_INTAKE_REFUSED")
    response=json.loads(result.stdout)
    require(response=={"received":len(observed),"phase":phase,"holds":[]},
            "GOLDDUST_INDEPENDENT_RECEIPT_INTAKE_INCOMPLETE")
    print(json.dumps({"product":"GOLDDUST","owner_receipt_intake":response},sort_keys=True),flush=True)


def dispatch_phased(plan, runtime, *, resolve_next):
    """Execute only a contiguous owner-selected sequence, re-resolving between phases.

    The resolver/custodian, not this operator, must return independently held
    successor pins. Never create a plan from producer stdout or a local hash.
    """
    head = git(runtime, "rev-parse", "HEAD").decode().strip()
    selection = plan.get("operational_selection") or {}
    closure = selection.get("closure") or {}
    phases = closure.get("phases")
    require(phases in (["build-physical", "prepare", "reopen"],
                       ["prepare", "reopen"], ["reopen"]),
            "GOLDDUST_COMPLETE_PHASE_SEQUENCE_REQUIRED")
    require(closure.get("execution_protocol") == PHASED_PROTOCOL,
            "GOLDDUST_PHASED_PROTOCOL_NOT_SELECTED")
    # Deep copy immutable selection to prevent mutable caller/callback aliasing.
    selected = json.loads(json.dumps(selection))
    sid = plan.get("source_id")
    # The independently current owner may return a later phase on a fresh
    # invocation (e.g. after an interruption while waiting for custody).
    # The native phase authenticates its prior artifacts; never claim we ran
    # the earlier phases, nor skip any phase within this invocation.
    initial = validated_invocations(plan, runtime, head)
    require(len(initial) == 1 and initial[0][0] in phases,
            "GOLDDUST_EXPECTED_SINGLE_NEXT_PHASE")
    start = phases.index(initial[0][0])
    prior_phases = phases[:start]
    phases = phases[start:]
    completed = []
    previous = None
    observed_index_sha = None
    observed_pins = None
    from tools.pyat_src04_original_preparation import digest
    for phase in phases:
        try:
            require(plan.get("operational_selection") == selected and plan.get("source_id") == sid,
                    "GOLDDUST_OWNER_SELECTION_DRIFT")
            require(git(runtime, "rev-parse", "HEAD").decode().strip() == head
                    and not git(runtime, "status", "--porcelain", "--untracked-files=all").strip(),
                    "GOLDDUST_RUNTIME_HEAD_OR_WORKTREE_DRIFT")
            argv, material = phase_inputs(plan, runtime, head, phase)
            if previous is not None:
                require(previous["index_path"] == material["index_path"],
                        "GOLDDUST_PHYSICAL_HANDOFF_DRIFT")
                if observed_index_sha is not None:
                    require(material.get("index_sha256") == observed_index_sha,
                            "GOLDDUST_PHYSICAL_HANDOFF_RECEIPT_DRIFT")
                if "profile_sha256" in previous:
                    require(all(previous[k] == material[k] for k in
                                ("index_sha256", "profile_sha256", "custody")),
                            "GOLDDUST_PREPARE_REOPEN_CUSTODY_DRIFT")
                    require(material["held_pins"] == observed_pins,
                            "GOLDDUST_PREPARE_REOPEN_RECEIPT_DRIFT")
            # Same interpreter that authenticated the operator, not PATH's python.
            result = run_native_phase(argv, runtime, material)
            print(json.dumps({"product":"GOLDDUST","resource_phase":phase,**result},sort_keys=True),flush=True)
            require(result["stop_reason"] is None,
                    "GOLDDUST_NATIVE_RESOURCE_STOP:" + str(result["stop_reason"]))
            require(result["worker_exit"] == 0, "GOLDDUST_NATIVE_PHASE_REFUSED:" + str(result["worker_exit"]))
            # Observations constrain subsequent owner-issued pins; they are
            # never written as authority or used to generate successor plans.
            observed={}
            if phase == "build-physical":
                observed_index_sha = digest(Path(material["index_path"]))
                observed[material["index_path"]]=observed_index_sha
            else:
                for key,(out,pin) in material["custody"].items():
                    observed[pin]=digest(Path(pin))
                    receipt=str(Path(out)/"prepare.receipt.json")
                    observed[receipt]=digest(Path(receipt))
                    if phase=="reopen":
                        reopen=str(Path(out)/"reopen.receipt.json")
                        # For an external/manual custodian preserve the old
                        # test-only reentry and native receipt checks. Automatic
                        # intake observes the final receipt as well.
                        if closure.get("automatic_receipt_intake") is True:
                            observed[reopen]=digest(Path(reopen))
                if phase=="prepare":
                    observed_pins={key:(observed[pin],observed[str(Path(out)/"prepare.receipt.json")])
                                   for key,(out,pin) in material["custody"].items()}
            previous = material
            completed.append(phase)
            receive_selected_phase(selected,phase,material,observed,runtime)
        except (Hold, OSError, subprocess.SubprocessError, KeyError, ValueError, TypeError, RuntimeError) as exc:
            return {"product": "GOLDDUST", "source_id": sid, "status": "HELD_PHASE_CONTINUATION",
                    "completed_phases": completed, "prior_phases_not_executed_here": prior_phases,
                    "refused_phase": phase,
                    "holds": [str(exc)], "production_certified": False}, 2
        if phase != phases[-1]:
            try:
                plan = resolve_next()
                require(isinstance(plan, dict) and not plan.get("holds"),
                        "GOLDDUST_INDEPENDENT_SUCCESSOR_PLAN_NOT_READY:" +
                        ";".join(plan.get("holds", []) if isinstance(plan, dict) else []))
            except (Hold, OSError, subprocess.SubprocessError, KeyError, ValueError, TypeError, RuntimeError) as exc:
                return {"product": "GOLDDUST", "source_id": sid, "status": "HELD_PHASE_CONTINUATION",
                        "completed_phases": completed, "prior_phases_not_executed_here": prior_phases,
                        "awaiting_phase": phases[len(completed)],
                        "holds": [str(exc)], "production_certified": False}, 2
    return {"product": "GOLDDUST", "source_id": sid, "status": "OWNER_SELECTED_COLD_REOPEN_EXECUTED",
            "completed_phases": completed, "prior_phases_not_executed_here": prior_phases,
            "production_certified": False}, 0


def dispatch(plan, runtime, *, resolve_next=None):
    if (plan.get("operational_selection") or {}).get("closure", {}).get("execution_protocol") == PHASED_PROTOCOL:
        require(callable(resolve_next), "GOLDDUST_CURRENT_RESOLVER_REQUIRED")
        return dispatch_phased(plan, runtime, resolve_next=resolve_next)
    # Historical diagnostic entrypoints remain available directly. A static
    # plan bypasses the exact phase-provider and continuity checks; it is not
    # a valid selection for the one-command product.
    raise Hold("GOLDDUST_PHASED_PROTOCOL_REQUIRED")

def main(argv=None):
    parser = argparse.ArgumentParser(prog="GOLDDUST",
        description="One source-to-retained-C11 product, using incumbent G4 selections.")
    parser.add_argument("source", nargs="?", help="Existing G4 survey alias or SRC01..SRC35")
    parser.add_argument("--all", action="store_true", help="All35 readiness snapshot")
    parser.add_argument("--status", action="store_true", help="Report readiness, do not execute")
    parser.add_argument("--check-inputs", action="store_true", help="Preparation-only check of exact bound profile and plan; no authority or data read")
    parser.add_argument("--profile-file", type=Path)
    parser.add_argument("--profile-sha256")
    parser.add_argument("--partition-plan", type=Path)
    parser.add_argument("--partition-plan-sha256")
    parser.add_argument("--phase", choices=("prepare","reopen"), default="prepare")
    parser.add_argument("--g4-root", type=Path, default=os.environ.get("GOLDDUST_G4_ROOT"))
    parser.add_argument("--resolver-root", type=Path, default=os.environ.get("GOLDDUST_RESOLVER_ROOT"))
    parser.add_argument("--local-root", type=Path, default=Path.home())
    args = parser.parse_args(argv)
    if args.check_inputs:
        if args.source or args.all or args.status or not all((args.profile_file,args.profile_sha256,args.partition_plan,args.partition_plan_sha256)):
            parser.error("--check-inputs needs exact profile/plan files and pins, without a wave or fleet dispatch")
        try:
            from tools.pyat_src04_original_preparation import inspect_bound_inputs
            result=inspect_bound_inputs(args.profile_file,args.profile_sha256,args.partition_plan,
                                        args.partition_plan_sha256,phase=args.phase)
            print(json.dumps(result,sort_keys=True),flush=True)
            return 0
        except (OSError,KeyError,ValueError,TypeError,RuntimeError) as exc:
            print(json.dumps({"product":"GOLDDUST","status":"BOUND_INPUT_METADATA_HELD",
                              "holds":[str(exc)],"production_certified":False},sort_keys=True),flush=True)
            return 2
    if any((args.profile_file,args.profile_sha256,args.partition_plan,args.partition_plan_sha256)):
        parser.error("explicit input flags only belong to --check-inputs")
    if args.all == bool(args.source):
        parser.error("choose one source or --all")
    if args.all and not args.status:
        parser.error("fleet execution must be selected by the existing owner; use --all --status")
    try:
        require(args.g4_root is not None, "INSTALL_EXISTING_G4_ROOT_ONCE")
        g4 = args.g4_root.expanduser().resolve()
        resolver = (args.resolver_root or g4).expanduser().resolve()
        local = args.local_root.expanduser().resolve()
        if args.all:
            index = resolve(resolver, g4, RUNTIME, local, ["--all", "--mode", "metadata"])
            result = fleet_status(index, g4_state(g4),
                g4_head=git(g4, "rev-parse", "HEAD").decode().strip(),
                resolver_head=git(resolver, "rev-parse", "HEAD").decode().strip(),
                runtime_head=git(RUNTIME, "rev-parse", "HEAD").decode().strip())
            code = 0
        else:
            def resolve_current():
                return resolve(resolver, g4, RUNTIME, local,
                               ["--source", args.source, "--mode", "prepare"])
            plan = resolve_current()
            if args.status:
                holds = list(plan.get("holds", []))
                protocol = (plan.get("operational_selection") or {}).get("closure", {}).get("execution_protocol")
                if plan.get("invocation_ready") is True and protocol != PHASED_PROTOCOL:
                    holds.append("GOLDDUST_PHASED_PROTOCOL_REQUIRED")
                ready = plan.get("invocation_ready") is True and not holds
                result = {"product": "GOLDDUST", "source_id": plan.get("source_id"),
                          "status": plan.get("status") if not holds else "HQ_CURRENTNESS_HOLD",
                          "holds": holds, "invocation_ready": ready,
                          "production_certified": False}
                code = 0 if ready else 2
            else:
                require(not plan.get("holds"), ";".join(plan.get("holds", [])))
                result, code = dispatch(plan, RUNTIME, resolve_next=resolve_current)
    except (Hold, OSError, subprocess.SubprocessError, KeyError, ValueError, TypeError, RuntimeError) as exc:
        result, code = {"product": "GOLDDUST", "status": "HQ_CURRENTNESS_HOLD",
                        "holds": [str(exc)], "production_certified": False}, 2
    print(json.dumps(result, sort_keys=True), flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
