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
                            cwd=resolver_root, stdout=subprocess.PIPE, check=False)
    try:
        document = json.loads(result.stdout)
    except (ValueError, TypeError) as exc:
        raise Hold("G4_RESOLVER_DID_NOT_RETURN_A_PLAN") from exc
    require(isinstance(document, dict), "G4_RESOLVER_PLAN_NOT_OBJECT")
    if result.returncode != 0 and not document.get("holds"):
        raise Hold("G4_RESOLVER_REFUSED_WITHOUT_DISPATCH_PLAN")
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
    require(phases in (["prepare"], ["reopen"], ["prepare", "reopen"],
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


def dispatch(plan, runtime):
    head = git(runtime, "rev-parse", "HEAD").decode().strip()
    invocations = validated_invocations(plan, runtime, head)
    # Do not execute a dirty operator checkout. The native runner checks its
    # own exact HEAD again, including independently current provider decisions.
    require(not git(runtime, "status", "--porcelain", "--untracked-files=all").strip(),
            "GOLDDUST_RUNTIME_WORKTREE_DIRTY")
    executed = []
    for phase, argv in invocations:
        result = subprocess.run(argv, cwd=runtime, check=False)
        if result.returncode:
            return {"product": "GOLDDUST", "status": "HELD_NATIVE_PHASE_REFUSED",
                    "source_id": plan["source_id"], "completed_phases": executed,
                    "refused_phase": phase, "returncode": result.returncode}, 2
        executed.append(phase)
    return {"product": "GOLDDUST", "source_id": plan["source_id"],
            "status": ("OWNER_SELECTED_COLD_REOPEN_EXECUTED" if "reopen" in executed
                       else "OWNER_SELECTED_PREPARE_EXECUTED__COLD_REOPEN_NOT_RUN"),
            "completed_phases": executed, "production_certified": False}, 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="GOLDDUST",
        description="One source-to-retained-C11 product, using incumbent G4 selections.")
    parser.add_argument("source", nargs="?", help="Existing G4 survey alias or SRC01..SRC35")
    parser.add_argument("--all", action="store_true", help="All35 readiness snapshot")
    parser.add_argument("--status", action="store_true", help="Report readiness, do not execute")
    parser.add_argument("--g4-root", type=Path, default=os.environ.get("GOLDDUST_G4_ROOT"))
    parser.add_argument("--resolver-root", type=Path, default=os.environ.get("GOLDDUST_RESOLVER_ROOT"))
    parser.add_argument("--local-root", type=Path, default=Path.home())
    args = parser.parse_args(argv)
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
            plan = resolve(resolver, g4, RUNTIME, local,
                           ["--source", args.source, "--mode", "prepare"])
            if args.status:
                result = {"product": "GOLDDUST", "source_id": plan.get("source_id"),
                          "status": plan.get("status"), "holds": plan.get("holds", []),
                          "invocation_ready": plan.get("invocation_ready") is True,
                          "production_certified": False}
                code = 0 if result["invocation_ready"] and not result["holds"] else 2
            else:
                require(not plan.get("holds"), ";".join(plan.get("holds", [])))
                result, code = dispatch(plan, RUNTIME)
    except (Hold, OSError, subprocess.CalledProcessError, KeyError, ValueError, TypeError, RuntimeError) as exc:
        result, code = {"product": "GOLDDUST", "status": "HQ_CURRENTNESS_HOLD",
                        "holds": [str(exc)], "production_certified": False}, 2
    print(json.dumps(result, sort_keys=True), flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
