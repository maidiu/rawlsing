#!/usr/bin/env python3
"""Comparable same-algorithm re-projections of exact prior immutable releases; not a new history inventory."""
import argparse,json,sys,tempfile,zipfile,time
from pathlib import Path
from neighbor_mine_physical import *

def run(path,digest):
    check(sha(path.read_bytes())==digest,'GROWTH_PREDECESSOR_ZIP_HASH')
    with tempfile.TemporaryDirectory() as t:
        root=Path(t);old=root/'old';old.mkdir();new=root/'compact.sqlite';archive=root/ARCHIVE
        with zipfile.ZipFile(path) as z:
            check(len(set(z.namelist()))==len(z.namelist()) and all((old/x.filename).resolve().is_relative_to(old.resolve()) and not x.is_dir() and not (x.external_attr>>16)&0o170000==0o120000 for x in z.infolist()),'UNSAFE_PREDECESSOR');check(z.testzip() is None,'PREDECESSOR_CRC');z.extractall(old)
        m=json.loads((old/'MANIFEST.json').read_bytes());check(set(m['payloads'])=={p.relative_to(old).as_posix() for p in old.rglob('*') if p.is_file() and p.name!='MANIFEST.json'},'GROWTH_PREDECESSOR_SET')
        for n,d in m['payloads'].items():
            b=(old/n).read_bytes();check(len(b)==d['bytes'] and sha(b)==d['sha256'],'GROWTH_PREDECESSOR_MEMBER')
        db=old/'neighbor_mine.sqlite';meta=create_archive(old,archive,m);report=migrate(db,new,meta);c=connect(db);nc=connect(new)
        # Cross-family exact matches measured in native SQLite text semantics, UTF-8 byte totals separately in receipt.
        overlaps=c.execute('SELECT count(*),sum(length(payload)),sum(length(cast(payload AS blob))) FROM org_version WHERE payload IN (SELECT payload FROM r2_record)').fetchone()
        criteria=c.execute('SELECT count(*) FROM criterion WHERE payload IN (SELECT payload FROM org_version)').fetchone()[0]
        rep=c.execute('SELECT sum(length(payload))-(SELECT sum(length(payload)) FROM (SELECT DISTINCT payload FROM org_version)) FROM org_version').fetchone()[0]
        oldp=profile(c);newp=stats(nc)
        # Detached-only records stay available at exact coordinates, physical body not duplicated in ordinary SQLite.
        bank=nc.execute("SELECT count(*),sum(p.nbytes),sum(p.external is not null),sum(case when p.external is not null then p.nbytes else 0 end) FROM r2_record_nm r JOIN r2_source_nm s ON r.source_id=s.id JOIN nm_payload p ON p.id=r.payload WHERE s.namespace='SOROKUDA'").fetchone()
        result={'package':path.name,'authenticated_zip_sha256':digest,'original_zip_bytes':path.stat().st_size,'original_sqlite_bytes':db.stat().st_size,'compact_sqlite_bytes':new.stat().st_size,'archive_bytes':archive.stat().st_size,'physical_by_table_before':oldp['physical_by_table'],'physical_by_table_after':newp['physical_by_table'],'org_native_exact_matches':overlaps[0],'org_native_exact_match_chars':overlaps[1],'org_native_exact_match_utf8_bytes':overlaps[2],'org_criterion_exact_matches':criteria,'org_repeated_identical_payload_chars':rep,'payload_reference_bytes':sum(v['logical_bytes'] for v in report['payload_classes'].values()),'distinct_payload_bytes':newp['distinct_payload_logical_bytes'],'exact_payload_reused_bytes':sum(v['logical_bytes'] for v in report['payload_classes'].values())-newp['distinct_payload_logical_bytes'],'structural_chunk_reuse_bytes':newp['structural_reused_bytes'],'external_distinct_payloads':newp['external_payloads'],'external_distinct_payload_bytes':newp['external_logical_bytes'],'supporting_bank_rows':bank[0],'supporting_bank_logical_bytes':bank[1],'supporting_bank_external_rows':bank[2],'supporting_bank_external_bytes':bank[3],'org_objects':report['table_counts']['org_object'],'org_versions':report['table_counts']['org_version'],'participants':report['table_counts']['org_participant'],'migration_seconds':report['seconds'],'freelist_after':newp['freelist']};c.close();nc.close();return result
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--package',action='append',nargs=2,required=True,metavar=('ZIP','SHA'));p=a.parse_args();out=[]
    for path,h in p.package:out.append(run(Path(path),h));print(json.dumps({k:v for k,v in out[-1].items() if not k.startswith('physical_by_table')}),file=sys.stderr,flush=True)
    print(json.dumps(out,indent=2))
