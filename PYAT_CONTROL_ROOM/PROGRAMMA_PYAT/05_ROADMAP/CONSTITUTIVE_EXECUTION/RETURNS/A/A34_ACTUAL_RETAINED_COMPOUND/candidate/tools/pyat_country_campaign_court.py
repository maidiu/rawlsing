"""Supervise the existing real country campaign court, not a mock benchmark.

Sample aggregate worker-tree RSS and workspace disk (including staging and
uncommitted files) from outside the worker. Sample maxima are lower bounds,
not an absolute process or filesystem high-water guarantee. No original data.
Run with the pinned repository dependencies plus psutil, e.g.
  python -m tools.pyat_country_campaign_court --rows 128,192,256
Use --root on an empty private directory to retain the generated artifacts.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import tempfile
import time

import psutil

LIMIT = 6 * 1024**3
TEST = ("rawlsing_next.tests.test_pre553_country_numeric_economics."
        "CountryNativeEconomics.test_grouped_country_campaign_economics")


def disk_snapshot(root):
    seen = set()
    scratch_seen = set()
    logical = allocated = scratch = scratch_allocated = 0
    for directory, _, files in os.walk(root):
        base = Path(directory)
        relative = base.relative_to(root)
        staging_dir = any(part.startswith((".staging-", ".country-")) or part == "tmp"
                          for part in relative.parts)
        for name in files:
            path = base / name
            try:
                st = path.stat()
            except FileNotFoundError:
                # Atomic publication may move a file during the sample.
                continue
            key = (st.st_dev, st.st_ino)
            if key not in seen:
                seen.add(key)
                logical += st.st_size
                allocated += getattr(st, "st_blocks", 0) * 512
            temporary = (staging_dir or ".tmp-" in name or name.endswith(
                         (".tmp", "-journal", "-wal", "-shm")) or name.startswith(".country-"))
            if temporary and key not in scratch_seen:
                scratch_seen.add(key)
                scratch += st.st_size
                scratch_allocated += getattr(st, "st_blocks", 0) * 512
    return {"workspace_logical_bytes": logical, "workspace_allocated_bytes": allocated,
            "temporary_logical_bytes": scratch, "temporary_allocated_bytes": scratch_allocated}


def sample_tree(pid):
    try:
        root = psutil.Process(pid)
        processes = [root, *root.children(recursive=True)]
    except psutil.NoSuchProcess:
        return 0, 0
    rss = count = 0
    for process in processes:
        try:
            rss += process.memory_info().rss
            count += 1
        except psutil.NoSuchProcess:
            continue
    return rss, count


def kill_tree(proc):
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass



def supervise_native_phase(argv, *, cwd, write_roots, interval=0.5, rss_limit=LIMIT,
                           disk_reserve=8*1024**3):
    """Reuse the incumbent tree sampler and group stop for a real native phase.

    Sampling is a lower bound, not an OS hard quota. Check every involved
    filesystem (including the actual inherited temporary directory); report
    unattributed volume loss separately from the selected workspace. Never
    delete an artifact or redirect the native owner's output.
    """
    import shutil
    if interval <= 0 or rss_limit <= 0 or disk_reserve < 0:
        raise ValueError("INVALID_NATIVE_RESOURCE_LIMIT")
    roots = tuple(sorted({Path(p).resolve() for p in write_roots}, key=str))
    # Every output root is explicitly provided by the authenticated phase plan.
    # Do not walk broad shared parents (e.g. a user's home) just to measure pins.
    def existing(p):
        while not p.exists():
            if p == p.parent:
                raise RuntimeError("NATIVE_RESOURCE_VOLUME_NOT_RESOLVABLE")
            p = p.parent
        return p
    def volumes():
        found = {}
        for p in (*roots, Path(tempfile.gettempdir()).resolve()):
            q = existing(p)
            found.setdefault(q.stat().st_dev, q)
        return {str(dev): shutil.disk_usage(p).free for dev,p in found.items()}
    def workspace():
        # The plan's private output directories are disjoint in normal use.
        # Avoid double counting a directory nested under a selected root.
        selected = [p for p in roots if not any(q != p and p.is_relative_to(q) for q in roots)]
        sums = {}
        for p in selected:
            if p.is_dir():
                snap = disk_snapshot(p)
            elif p.is_file():
                st=p.stat()
                snap={"workspace_logical_bytes":st.st_size,
                      "workspace_allocated_bytes":getattr(st,"st_blocks",0)*512,
                      "temporary_logical_bytes":0,"temporary_allocated_bytes":0}
            else:
                continue
            for key,value in snap.items():
                sums[key]=sums.get(key,0)+value
        return sums
    started=time.monotonic()
    before=resource.getrusage(resource.RUSAGE_CHILDREN)
    free0=volumes()
    minimum=dict(free0)
    initial=workspace()
    peaks=dict(initial)
    samples=0
    peak_rss=0
    stop=None
    code=None
    max_gap=0.0
    last=started
    # Do not launch if a volume is already under the inherited reserve.
    if any(free < disk_reserve for free in free0.values()):
        stop="SAFE_DISK_RESERVE_8GIB"
    else:
        proc=subprocess.Popen(argv,cwd=cwd,start_new_session=True,
                              env=os.environ | {"PYTHONDONTWRITEBYTECODE":"1"})
        try:
            while True:
                now=time.monotonic()
                max_gap=max(max_gap,now-last)
                last=now
                rss,_=sample_tree(proc.pid)
                peak_rss=max(peak_rss,rss)
                current=volumes()
                for dev,free in current.items():
                    minimum[dev]=min(minimum.get(dev,free),free)
                # Sample selected workspace at a coarser cadence; avoid adding
                # a directory walk to the native computation's hot path.
                if samples % max(1,round(5/interval)) == 0 or proc.poll() is not None:
                    for k,v in workspace().items():
                        peaks[k]=max(peaks.get(k,0),v)
                samples+=1
                if rss > rss_limit:
                    stop="PROCESS_TREE_RSS_6GIB"
                elif any(free < disk_reserve for free in current.values()):
                    stop="SAFE_DISK_RESERVE_8GIB"
                if stop:
                    # Inherit OG's orderly stop, with forced group termination
                    # only if necessary. Individually receipted work survives.
                    if proc.poll() is None:
                        try:
                            os.killpg(proc.pid,signal.SIGTERM)
                        except ProcessLookupError:
                            pass
                        try:
                            proc.wait(timeout=45)
                        except subprocess.TimeoutExpired:
                            kill_tree(proc)
                    break
                if proc.poll() is not None:
                    break
                time.sleep(interval)
        except BaseException:
            kill_tree(proc)
            raise
        finally:
            code=proc.wait()
    after=resource.getrusage(resource.RUSAGE_CHILDREN)
    final=workspace()
    for k,v in final.items():
        peaks[k]=max(peaks.get(k,0),v)
    for dev,free in volumes().items():
        minimum[dev]=min(minimum.get(dev,free),free)
        if free < disk_reserve and stop is None:
            stop="SAFE_DISK_RESERVE_8GIB"
    return {"worker_exit":code,"stop_reason":stop,
            "wall_seconds":time.monotonic()-started,
            "child_cpu_user_seconds":after.ru_utime-before.ru_utime,
            "child_cpu_system_seconds":after.ru_stime-before.ru_stime,
            "samples":samples,"requested_interval_seconds":interval,
            "largest_observed_sampling_gap_seconds":max_gap,
            "sampled_peak_worker_tree_rss_bytes":peak_rss,
            "rss_limit_bytes":rss_limit,"disk_reserve_bytes":disk_reserve,
            "initial_volume_free_bytes":free0,"minimum_sampled_volume_free_bytes":minimum,
            "initial_selected_workspace":initial,"sampled_peak_selected_workspace":peaks,
            "final_selected_workspace":final,
            "scope":"SAMPLED_NATIVE_CHILD_TREE_AND_SELECTED_OUTPUT_ROOTS__VOLUME_LOSS_NOT_ATTRIBUTED"}


def supervise(root, rows, interval, *, risk_mode="factored", shared_source=None):
    root = root.resolve()
    if not root.is_dir() or any(root.iterdir()):
        raise ValueError("campaign root must be an existing empty private directory")
    (root / "tmp").mkdir()
    env = dict(os.environ, PYAT_R9_CAMPAIGN_ROOT=str(root),
               PYAT_R9_COUNTRY_ROWS=rows, TMPDIR=str(root / "tmp"),
               PYTHONUNBUFFERED="1",PYAT_R10_REPLAY_RISK=risk_mode)
    if shared_source is not None:
        env["PYAT_R10_SHARED_SOURCE"]=str(shared_source)
    else:
        env.pop("PYAT_R10_SHARED_SOURCE",None)
    started = time.monotonic()
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    proc = subprocess.Popen([sys.executable, "-m", "unittest", TEST, "-v"],
                            env=env, start_new_session=True)
    maxima = {}
    counts = {}
    phase = "startup"
    exceeded = False
    samples = 0
    max_gap = 0.0
    previous = started
    try:
        while True:
            now = time.monotonic()
            max_gap = max(max_gap, now - previous)
            previous = now
            try:
                phase = json.loads((root / "phase.json").read_text())["phase"]
            except (FileNotFoundError, json.JSONDecodeError):
                pass
            rss, live = sample_tree(proc.pid)
            snap = {"aggregate_worker_tree_rss_bytes": rss, "live_processes": live,
                    **disk_snapshot(root)}
            for label in ("all", phase):
                peak = maxima.setdefault(label, {})
                for key, value in snap.items():
                    peak[key] = max(peak.get(key, 0), value)
                counts[label] = counts.get(label, 0) + 1
            samples += 1
            if rss > LIMIT:
                exceeded = True
                kill_tree(proc)
                break
            if proc.poll() is not None:
                break
            time.sleep(interval)
    except BaseException:
        kill_tree(proc)
        raise
    finally:
        proc.wait()
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    report = {"worker_exit": proc.returncode, "wall_seconds": time.monotonic()-started,
              "child_cpu_user_seconds": after.ru_utime-before.ru_utime,
              "child_cpu_system_seconds": after.ru_stime-before.ru_stime,
              "samples": samples, "requested_interval_seconds": interval,
              "largest_observed_sampling_gap_seconds": max_gap,
              "sample_counts_by_phase": counts, "sampled_peak_by_phase": maxima,
              "final_disk": disk_snapshot(root), "rss_limit_bytes": LIMIT,
              "rss_sample_exceeded_limit": exceeded,
              "scope": "SAMPLED_WORKER_AND_DESCENDANTS_RSS__INODE_DEDUP_DISK__NOT_ABSOLUTE_PEAK",
              "rows_requested": rows,"replay_risk_mode":risk_mode,
              "grade": "SOURCEFREE_COUNTRY_CAMPAIGN__NOT_100K_FULL_VERTICAL_OR_ORIGINAL"}
    print("R9_CAMPAIGN_RESOURCE", json.dumps(report, sort_keys=True), flush=True)
    return 1 if exceeded or proc.returncode else 0


def compare_replay_risk(root,rows,interval,*,factored_first=False):
    """Same exact generated SAV, independently executed/certified campaigns.
    Full-preimage output censuses and release identities must match. A
    single sequential pair is not a statistically controlled timing result.
    """
    root=root.resolve()
    if not root.is_dir() or any(root.iterdir()):
        raise ValueError("matched campaign root must be empty")
    source=root/"shared-generated.sav"
    reports={}
    order=("factored","legacy") if factored_first else ("legacy","factored")
    for mode in order:
        dest=root/mode;dest.mkdir()
        started=time.monotonic()
        if supervise(dest,rows,interval,risk_mode=mode,shared_source=source):
            return 1
        reports[mode]=json.loads((dest/"campaign-proof.json").read_text())
        reports[mode]["outer_wall_seconds"]=time.monotonic()-started
    old,new=reports["legacy"],reports["factored"]
    if (old["source_sha256"]!=new["source_sha256"]
            or old["proofs"]!=new["proofs"]
            or old["country_sha256"]!=new["country_sha256"]
            or old["country_files"]["logical_file_bytes"]!=new["country_files"]["logical_file_bytes"]):
        raise AssertionError("matched campaign source/release/output census/physical estate drift")
    # Compare actual CAS payloads outside the worker resource samples.
    # Root manifests intentionally differ, but no evidence blob should.
    import hashlib
    def inventory(mode):
        base=root/mode/"products"/"cas"
        return {str(path.relative_to(base)):hashlib.sha256(path.read_bytes()).hexdigest()
                for path in base.rglob("*") if path.is_file()}
    if inventory("legacy")!=inventory("factored"):
        raise AssertionError("matched campaign retained CAS bytes drift")
    if new["retained_products"]["logical_file_bytes"]>=old["retained_products"]["logical_file_bytes"]:
        raise AssertionError("factored campaign did not reduce retained product bytes")
    print("R10_MATCHED_CAMPAIGN",json.dumps({
        "order":order,"source_sha256":old["source_sha256"],"exact_output_and_release_parity":True,"exact_cas_file_parity":True,
        "legacy":old,"factored":new,
        "grade":"SAME_HOST_SAME_SOURCE_PAIRED_CAMPAIGNS__TIMING_ORDER_UNCONTROLLED__NOT_ORIGINAL"
    },sort_keys=True),flush=True)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", default="128,192,256")
    parser.add_argument("--sample-seconds", type=float, default=.1)
    parser.add_argument("--root", type=Path)
    parser.add_argument("--replay-risk", choices=("legacy","factored"),default="factored")
    parser.add_argument("--compare-replay-risk",action="store_true")
    parser.add_argument("--factored-first",action="store_true")
    args = parser.parse_args()
    if not .02 <= args.sample_seconds <= 1:
        parser.error("sample interval must be within 0.02..1 seconds")
    def run(root):
        if args.compare_replay_risk:
            return compare_replay_risk(root,args.rows,args.sample_seconds,
                                       factored_first=args.factored_first)
        return supervise(root,args.rows,args.sample_seconds,risk_mode=args.replay_risk)
    if args.root is not None:
        return run(args.root)
    with tempfile.TemporaryDirectory(prefix="pyat-country-campaign-") as directory:
        return run(Path(directory))


if __name__ == "__main__":
    raise SystemExit(main())
