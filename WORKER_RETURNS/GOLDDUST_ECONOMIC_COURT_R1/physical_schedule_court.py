"""Isolated generated-source scheduling court, NOT a production dispatcher.
Uses exact incumbent decoder/writer/reader and resource supervisor. No original
survey path, authority grant, repin, or production default is accepted here.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import struct
import subprocess
import sys
import time

from rawlsing_next.pre553_country_numeric_carrier import (
    CountryReader, CountryReceipt, build_country_set, _encode_cell, _CODEC,
)
from rawlsing_next.pre553_physical_decoder import decode_sav
from rawlsing_next.pre553_r5_codec import canonical_json
from tools.pyat_country_campaign_court import supervise_native_phase

MIB = 1024**2
RESERVE = 8 * 1024**3
LIMIT = 6 * 1024**3
ROWS_PER_COUNTRY = 64
COUNTRIES = 66
WIDTH = 613
POLICIES = (64, 256, 512)
BASE = "eded4c7d038b1474e7c8994ecfa70aa043b038a8"

def require(ok, message):
    if not ok:
        raise RuntimeError(message)

def save(path, doc):
    with path.open("x") as f:
        json.dump(doc, f, sort_keys=True, indent=2)
        f.write("\n")

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def fixture(path):
    import numpy as np
    import pandas as pd
    import pyreadstat
    n = COUNTRIES * ROWS_PER_COUNTRY
    row = np.arange(n, dtype=np.int64)
    countries = row % COUNTRIES + 1
    vals = {"country": countries.astype(float)}
    for i in range(1, WIDTH):
        # Mix cardinalities, missingness and exact typed source metadata.
        # Interleaved countries exercise simultaneous writers, not sorted runs.
        if i <= 128:
            x = row.astype(float) * 0.125 + i * 0.003
        else:
            x = ((row // COUNTRIES + i * countries) % (2 + i % 17)).astype(float)
        if i % 23 == 0:
            x[(row + i) % 19 == 0] = np.nan
        vals[f"v{i}"] = x
    vals["v129"][(row % 29) == 0] = -9.0
    pyreadstat.write_sav(pd.DataFrame(vals), str(path),
        variable_value_labels={"v129": {-9.0:"Not stated", 0.0:"No", 1.0:"Yes"}},
        missing_ranges={"v129":[{"lo":-9.0,"hi":-9.0}]})

def physical_layout(path):
    with sqlite3.connect(path.resolve().as_uri()+"?mode=ro", uri=True) as db:
        blocks = db.execute("SELECT count(*) FROM blocks").fetchone()[0]
        lanes, dictionary, codes = db.execute(
            "SELECT count(*),coalesce(sum(length(dict)),0),coalesce(sum(length(codes)),0) FROM lanes"
        ).fetchone()
    return {"blocks":blocks,"lanes":lanes,"dictionary_bytes":dictionary,"code_bytes":codes,
            "file_bytes":path.stat().st_size}

def worker(source, root, mib):
    require(root.is_dir() and not any(root.iterdir()), "EMPTY_FRESH_ROOT_REQUIRED")
    before = digest(source)
    st = source.stat()
    def current():
        now=source.stat()
        return (now.st_ino,now.st_size,now.st_mtime_ns)==(st.st_ino,st.st_size,st.st_mtime_ns)
    receipts=[]; events=[]
    def progress(state):
        # Preserve real scheduler events, not assumed scan counts.
        if state["phase"] in ("CENSUS","SOURCE_SCAN","BUILT","REUSED"):
            events.append(state)
    started=time.monotonic()
    with decode_sav(source) as inc:
        require(inc.source_sha256==before and inc.row_count==ROWS_PER_COUNTRY*COUNTRIES
                and len(inc.variables)==WIDTH, "GENERATED_GEOMETRY_MISMATCH")
        for path,receipt in build_country_set(inc,country_variable="country",root=root,
                require_current=current,max_open_countries=64,pending_bytes=mib*MIB,
                min_free_bytes=RESERVE,on_progress=progress):
            receipts.append({"path":path.name,"receipt":asdict(receipt)})
        require(inc.verify_source_identity()==before,"SOURCE_CHANGED")
    elapsed=time.monotonic()-started
    require(digest(source)==before and current(),"SOURCE_CHANGED")
    require(len(receipts)==COUNTRIES and sum(x["receipt"]["country_rows"] for x in receipts)==ROWS_PER_COUNTRY*COUNTRIES,
            "EXACT_ROSTER_REQUIRED")
    layouts=[physical_layout(root/x["path"]) for x in receipts]
    scans=[x["countries"] for x in events if x["phase"]=="SOURCE_SCAN"]
    require(scans==[64,2],"SCHEDULER_SCAN_GEOMETRY_DRIFT")
    save(root/"build.json",{"source_sha256":before,"pending_mib":mib,
        "group_scans":scans,"rows":COUNTRIES*ROWS_PER_COUNTRY,"fields":WIDTH,
        "build_seconds":elapsed,"layout":{k:sum(d[k] for d in layouts) for k in layouts[0]},
        "receipts":receipts,"events":events})
    print("SCHEDULE_BUILD",mib,elapsed,scans,flush=True)

def add_cell(h, cell):
    payload=_encode_cell(cell).encode('utf-8')
    # Exact row/slot identity as well as the incumbent typed raw/state token.
    h.update(struct.pack(">QQQ",cell.row_ordinal,cell.variable_ordinal,len(payload)))
    h.update(payload)

def oracle(source):
    # One independent decoder pass. No materialized cell grid.
    states={}; counts={}; row_key=None
    with decode_sav(source) as inc:
        for c in inc.iter_cells():
            if c.variable_name=="country":
                row_key=canonical_json(_CODEC.encode(c.raw_value))
                if row_key not in states:
                    states[row_key]=hashlib.sha256();counts[row_key]=0
            require(row_key is not None,"COUNTRY_FIRST_SLOT_REQUIRED")
            add_cell(states[row_key],c);counts[row_key]+=1
        inc.verify_source_identity()
    require(len(states)==COUNTRIES and set(counts.values())=={ROWS_PER_COUNTRY*WIDTH},"ORACLE_CENSUS")
    return {k:{"cells":counts[k],"sha256":h.hexdigest()} for k,h in states.items()}

def verify(root):
    build=json.loads((root/"build.json").read_text())
    census={}; rows=set()
    for item in build["receipts"]:
        r=CountryReceipt(**item["receipt"]);p=root/item["path"]
        require(digest(p)==r.sha256 and p.stat().st_size==r.bytes,"CARRIER_RECEIPT_MISMATCH")
        require(r.country_key not in census and r.source_sha256==build["source_sha256"],"COUNTRY_IDENTITY_MISMATCH")
        h=hashlib.sha256();n=0
        with CountryReader(p,r,require_current=lambda:True) as reader:
            rr=tuple(reader.row_ordinals())
            require(len(rr)==r.country_rows and not rows.intersection(rr),"ROW_ROSTER_OVERLAP")
            rows.update(rr)
            for cell in reader.iter_cells():
                add_cell(h,cell);n+=1
            reader.verify_full()
        require(n==r.country_rows*WIDTH,"CELL_CENSUS")
        census[r.country_key]={"cells":n,"sha256":h.hexdigest()}
    require(rows==set(range(1,COUNTRIES*ROWS_PER_COUNTRY+1)),"ROW_ROSTER_INCOMPLETE")
    save(root/"replay.json",census)

def main(root):
    require(root.is_dir() and not any(root.iterdir()),"EMPTY_PRIVATE_COURT_ROOT_REQUIRED")
    source=root/"generated.sav";fixture(source)
    reference=oracle(source)
    save(root/"oracle.json",reference)
    results=[]
    for mib in POLICIES:
        dst=root/f"pending-{mib}";dst.mkdir(mode=0o700)
        r=supervise_native_phase([sys.executable,"-B",str(Path(__file__).resolve()),"worker",str(source),str(dst),str(mib)],
            cwd=Path.cwd(),write_roots=[dst],rss_limit=LIMIT,disk_reserve=RESERVE)
        save(root/f"resources-{mib}.json",r)
        require(r["worker_exit"]==0 and r["stop_reason"] is None,"BUILD_RESOURCE_OR_EXECUTION_FAILURE")
        v=supervise_native_phase([sys.executable,"-B",str(Path(__file__).resolve()),"verify",str(dst)],
            cwd=Path.cwd(),write_roots=[dst],rss_limit=LIMIT,disk_reserve=RESERVE)
        save(root/f"verify-resources-{mib}.json",v)
        require(v["worker_exit"]==0 and v["stop_reason"] is None,"REPLAY_RESOURCE_OR_EXECUTION_FAILURE")
        require(json.loads((dst/"replay.json").read_text())==reference,"NATIVE_TYPED_CELL_PARITY_FAILURE")
        doc=json.loads((dst/"build.json").read_text())
        results.append({"pending_mib":mib,"group_scans":doc["group_scans"],"layout":doc["layout"],
            "build_seconds":doc["build_seconds"],"wall_seconds":r["wall_seconds"],
            "cpu_user_seconds":r["child_cpu_user_seconds"],"cpu_system_seconds":r["child_cpu_system_seconds"],
            "sampled_peak_rss_bytes":r["sampled_peak_worker_tree_rss_bytes"],
            "sampled_peak_workspace":r["sampled_peak_selected_workspace"],
            "replay_wall_seconds":v["wall_seconds"],"exact_typed_cell_parity":True})
    report={"grade":"GENERATED_SAV_ONLY__NOT_ORIGINAL_OR_PRODUCTION_SELECTION","base":BASE,
        "source_sha256":digest(source),"physical_cells":ROWS_PER_COUNTRY*COUNTRIES*WIDTH,
        "order":POLICIES,"results":results}
    save(root/"result.json",report)
    print(json.dumps(report,indent=2),flush=True)

if __name__=="__main__":
    os.umask(0o077)
    mode=sys.argv[1]
    if mode=="worker":
        require(int(sys.argv[4]) in POLICIES,"UNSELECTED_DIAGNOSTIC_POLICY")
        worker(Path(sys.argv[2]),Path(sys.argv[3]),int(sys.argv[4]))
    elif mode=="verify":
        verify(Path(sys.argv[2]))
    elif mode=="run":
        main(Path(sys.argv[2]))
    else:
        raise SystemExit("run|worker|verify")
