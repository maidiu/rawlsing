#!/usr/bin/env python3
"""Selected native package transport over the incumbent immutable replay chain.
No new mutable estate; fail closed rather than upload the valid-but-stale base.
"""
import argparse, hashlib, json, os, re, shutil, sqlite3, subprocess, sys, tempfile, zipfile, zlib
from pathlib import Path, PurePosixPath
ROOT = Path(__file__).resolve().parent
FIELDS = ("package_sha256", "manifest_sha256", "db_sha256", "bytes", "payloads")
PREFIX = "SOROK_PRODUCT_CONTROL_ROOM/PROGRAMMA_SOROK/WORKING_O_INDEX_CANDIDATE_R1/NEIGHBOR-MINE/PORTABLE/"

def need(ok, why):
    if not ok:
        raise RuntimeError(why)

def sha(data): return hashlib.sha256(data).hexdigest()
def blob(data): return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
def file_sha(path):
    with path.open("rb") as f: return hashlib.file_digest(f, "sha256").hexdigest()

def safe(name):
    p = PurePosixPath(name)
    need(name and not p.is_absolute() and ".." not in p.parts and "\\" not in name and p.as_posix() == name and not name.endswith("/"), "UNSAFE_PATH " + name)
    return p

def names(z):
    ns = z.namelist()
    need(len(ns) == len(set(ns)), "DUPLICATE_ZIP_MEMBER")
    for n in ns: safe(n)
    need(z.testzip() is None, "ZIP_CRC")
    return set(ns)

def selected_status(s, raw):
    need(s["schema"] == "NEIGHBOR_MINE_SELECTED_REPLAY_R1", "SELECTION_SCHEMA")
    need(blob(raw) == s["common_status_blob"], "STATUS_BLOB")
    c = json.loads(raw)["candidate_package"]
    actual = {"package_sha256":c["sha256"], **{k:c[k] for k in FIELDS[1:]}}
    need(all(actual[k] == s[k] for k in FIELDS), "SELECTED_STATUS_TUPLE_MISMATCH")
    t = c["github_transport"]
    n, b = s["chain"][-1]
    need(t["carrier_commit"] == s["carrier_data_commit"] and t["index_path"] == PREFIX+n+"/REPLAY.json" and t["index_blob"] == b and t["package_sha256"] == s["package_sha256"], "SELECTED_STATUS_REPLAY_MISMATCH")

def output_tuple(j):
    if "successor_package_sha256" in j:
        return dict(package_sha256=j["successor_package_sha256"],manifest_sha256=j["successor_manifest_sha256"],db_sha256=j["successor_db_sha256"],bytes=j["bytes"],payloads=j["payloads"])
    o=j["output"]
    return dict(package_sha256=o.get("archive_sha256",o.get("sha256")), **{k:o[k] for k in FIELDS[1:]})

def input_sha(j):
    return j["base_package_sha256"] if "base_package_sha256" in j else j["predecessor"]["archive_sha256"]

def chain(root,s,base):
    seen=set(); prev=base["files"][0]["sha256"]; previous=None; result=[]
    for name,pin in s["chain"]:
        need(re.fullmatch(r"(?:H01_RESIDUAL|NAHAG)_R[0-9]+",name) and name not in seen,"CHAIN_NAME");seen.add(name)
        raw=(root/name/"REPLAY.json").read_bytes();need(blob(raw)==pin,"REPLAY_INDEX_BLOB "+name);j=json.loads(raw)
        need(input_sha(j)==prev,"CHAIN_PREDECESSOR_HASH "+name)
        if previous is not None:
            p=j.get("base_replay_index") or j.get("predecessor",{}).get("index_path")
            need(p and (p==previous+"/REPLAY.json" or p==PREFIX+previous+"/REPLAY.json"),"CHAIN_PREDECESSOR_PATH "+name)
        else:
            need(j["base_package_index_blob"]==s["base_index_blob"],"BASE_INDEX_PIN")
        o=output_tuple(j);prev=o["package_sha256"];previous=name;result.append((name,j,o))
    need(result and all(result[-1][2][k]==s[k] for k in FIELDS),"STALE_SELECTED_OUTPUT")
    return result

def authenticate(path,expected,extract=None,deep=True):
    need(path.stat().st_size==expected["bytes"] and file_sha(path)==expected["package_sha256"],"PACKAGE_IDENTITY "+path.name)
    with zipfile.ZipFile(path) as z:
        ns=names(z);raw=z.read("MANIFEST.json");need(sha(raw)==expected["manifest_sha256"],"PACKAGE_MANIFEST")
        m=json.loads(raw);ps=m["payloads"];need(len(ps)==expected["payloads"] and ns==set(ps)|{"MANIFEST.json"},"PACKAGE_MEMBER_SET")
        need(sha(z.read("neighbor_mine.sqlite"))==expected["db_sha256"],"PACKAGE_DB")
        if deep:
            for n,p in ps.items():
                b=z.read(n);need(len(b)==p["bytes"] and sha(b)==p["sha256"],"PACKAGE_PAYLOAD "+n)
        if extract is not None:
            extract.mkdir();z.extractall(extract)
    return m

def detached(source,expected,manifest):
    need(file_sha(source)==expected,"DETACHED_ARCHIVE_IDENTITY")
    with zipfile.ZipFile(source) as z:
        ns=names(z);p=json.loads(z.read("INDEX.json"))["paths"]
        need(p==manifest["physical_economy"]["archive_paths"],"DETACHED_PATH_CORRESPONDENCE")
        need(ns=={"INDEX.json"}|{"blobs/"+v["sha256"] for v in p.values()},"DETACHED_MEMBER_SET")
        for v in p.values():
            b=z.read("blobs/"+v["sha256"]);need(len(b)==v["bytes"] and sha(b)==v["sha256"],"DETACHED_PAYLOAD")
    return len(p)

def input_archive(root,name,spec,out):
    parts=spec.get("parts") or [spec];need(parts,"EMPTY_INPUT_PARTS")
    with out.open("wb") as w:
        for p in parts:
            n=p["path"];safe(n)
            if n.startswith(PREFIX):
                n=n[len(PREFIX):];need(n.startswith(name+"/"),"INPUT_WRONG_ROUND");path=root/n
            else:
                need("/" not in n,"INPUT_RELATIVE_SCOPE");path=root/name/n
            b=path.read_bytes();need(len(b)==p["bytes"] and blob(b)==p["git_blob"] and ("sha256" not in p or sha(b)==p["sha256"]),"INPUT_PART_IDENTITY "+n);w.write(b)
    need(out.stat().st_size==spec["bytes"] and file_sha(out)==spec["sha256"],"INPUT_ARCHIVE_IDENTITY "+name)

def run(cmd,cwd):
    subprocess.run([sys.executable,"-B",*map(str,cmd)],cwd=cwd,check=True)

def replay_step(root,name,j,prev,previous_tuple,dst,selection):
    with tempfile.TemporaryDirectory(prefix=name+"-",dir=dst.parent) as td:
        d=Path(td);b=d/"B";e=d/"E";x=d/"input.zip";authenticate(prev,previous_tuple,b)
        n=int(name.split("_R")[-1])
        if name.startswith("H01_RESIDUAL_"):
            if n==1:
                for fname,pin in selection["r1_inputs"].items():
                    raw=(root/name/fname).read_bytes();need(blob(raw)==pin,"R1_INPUT_PIN");(b/fname).write_bytes(raw)
            else:
                input_archive(root,name,j["replay_inputs"],x)
                with zipfile.ZipFile(x) as z:names(z);z.extractall(b)
            run([f"apply_h01_residual_r{n}.py",".",dst],b)
        else:
            input_archive(root,name,j["input"],x);e.mkdir()
            with zipfile.ZipFile(x) as z:names(z);z.extractall(e)
            if n==2:
                for f in ("apply_nahag_r2.py","finalize_nahag_r2.py","neighbor_mine_composition.py"):shutil.copyfile(e/f,b/f)
                run([b/"apply_nahag_r2.py",b,e/"NAHAG_R2_20261207.zip",b/"H01_R14_EVIDENCE/H48_M1_return.zip"],b)
                run([b/"finalize_nahag_r2.py",b,e/"NEIGHBOR_MINE_BG20_RECEIVING_20261207.zip",e/"NAHAG_R2_20261207.zip",dst],b)
            elif n in (36,37,38,39,40,41,42,43,44,45):
                # These inputs contain tested exact receiving deltas, not regenerated proposals.
                script=f"apply_nahag_r2_r{n}_prepared.py"
                preview=f"R{n}_COMBINED_PREVIEW.zip"
                need(set(p.name for p in e.iterdir())=={script,preview},f"R{n}_INPUT_MEMBER_SET")
                run([e/script,b,e/preview,dst],b)
            else:
                script=f"apply_nahag_r2_r{n}.py";shutil.copyfile(e/script,b/script)
                if 25<=n<=29:(e/script).unlink()
                run([b/script,b,e/"inputs" if n==21 else e,dst],b)

def verify_final(package,source,selection,work):
    manifest=authenticate(package,selection,work)
    count=detached(source,selection["detached_sha256"],manifest)
    with sqlite3.connect((work/"neighbor_mine.sqlite").resolve().as_uri()+"?mode=ro",uri=True) as c:
        need(c.execute("PRAGMA integrity_check").fetchall()==[("ok",)] and not c.execute("PRAGMA foreign_key_check").fetchall(),"DB_INTEGRITY")
    return count

def main():
    p=argparse.ArgumentParser();p.add_argument("out",type=Path);p.add_argument("--status",type=Path,required=True);p.add_argument("--carrier-head",required=True);a=p.parse_args();out=a.out.resolve();need(not out.exists(),"OUTPUT_EXISTS");s=json.loads((ROOT/"SELECTED_REPLAY.json").read_bytes());selected_status(s,a.status.read_bytes())
    env=dict(python=sys.version.split()[0],sqlite=sqlite3.sqlite_version,zlib=zlib.ZLIB_RUNTIME_VERSION);need(env==s["runtime"],"BYTE_EXACT_RUNTIME_MISMATCH "+repr(env));need(re.fullmatch(r"[0-9a-f]{40}",a.carrier_head),"CARRIER_HEAD")
    base_raw=(ROOT/"PACKAGE.json").read_bytes();need(blob(base_raw)==s["base_index_blob"],"BASE_INDEX_BLOB");base=json.loads(base_raw);steps=chain(ROOT,s,base)
    # Stage only authenticated final output. No artifact upload sees the predecessor.
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="selected-replay-",dir=out.parent) as td:
        d=Path(td);baseout=d/"base";run([ROOT/"materialize.py",baseout],ROOT);cur,src=base["files"];prev=baseout/cur["filename"];source=baseout/src["filename"];previous_tuple=dict(package_sha256=cur["sha256"],**{k:cur[k] for k in FIELDS[1:]});receipt=[]
        for name,j,o in steps:
            nxt=d/(name+".zip");replay_step(ROOT,name,j,prev,previous_tuple,nxt,s);authenticate(nxt,o);receipt.append(dict(round=name,**o));prev.unlink();prev=nxt;previous_tuple=o
        final=d/"final";final.mkdir();package=final/"NEIGHBOR_MINE_SELECTED.zip";shutil.move(prev,package);det=final/src["filename"];shutil.copyfile(source,det);work=d/"selected-bundle";count=verify_final(package,det,s,work)
        q=[work/"neighbor_mine.py","frontier",work,"--organization","--actual","--shared-context","--org-focus","REL:R87:B76:constructional_reentry","--org-limit","4","--limit","1","--expected-package-manifest-sha256",s["manifest_sha256"],"--max-chars","500000"]
        with (final/"native_frontier_receipt.json").open("wb") as f:subprocess.run([sys.executable,"-B",*map(str,q)],check=True,stdout=f)
        need(file_sha(work/"neighbor_mine.sqlite")==s["db_sha256"],"QUERY_MUTATED_DB")
        (final/"selected_transport_receipt.json").write_text(json.dumps(dict(common_commit=s["common_commit"],common_status_blob=s["common_status_blob"],carrier_head=a.carrier_head,carrier_data_commit=s["carrier_data_commit"],selected_index=s["chain"][-1],result={k:s[k] for k in FIELDS},detached_sha256=s["detached_sha256"],detached_paths=count,runtime=env,steps=receipt,qualification="EXACT_SELECTED_HISTORICAL_TUPLE_NOT_ASSERTION_OF_LATER_COMMON_CURRENTNESS"),indent=2)+"\n")
        shutil.move(final,out)
    print("SELECTED_TRANSPORT_OK",s["package_sha256"],len(steps))

if __name__=="__main__":main()
