#!/usr/bin/env python3
import argparse
import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ARCHIVES_PATH = ROOT / "archives.json"
OUTPUT_PATH = ROOT / "source.json"

NUMBERS = tuple(str(n) for n in range(79, 86))
RECORD_IDS = (
    "PRAC-SEWING-CHILD",
    "EV-HIST-FIRST-PAID-SEWING",
    "OBJ-SEWING-MACHINE",
    "LIV-SEWING",
    "OTHER-SALWA",
    "OTHER-RIMA",
    "CARE-RIMA",
    "PSYREL-M-SALWA",
    "PSYREL-M-RIMA",
    "FORM-SCHOOL-SHAME",
)
EVENT_IDS = (
    "E010305",
    "E010344",
    "E010347",
    "E010349",
    "E010351",
    "E010410",
    "E010411",
    "E010444",
    "E010902",
)


def unique(items, key):
    result = {entry[key]: entry for entry in items}
    if len(result) != len(items):
        raise ValueError(f'duplicate {key}')
    return result


def project(directory):
    archives = json.loads(ARCHIVES_PATH.read_bytes())
    if set(archives) != set(NUMBERS):
        raise ValueError('archive series')
    members = {}
    for n in NUMBERS:
        entry = archives[n]
        name = entry['zip']
        if Path(name).name != name:
            raise ValueError(name)
        path = directory / name
        with path.open('rb') as stream:
            if (path.stat().st_size != entry['bytes']
                    or hashlib.file_digest(stream, 'sha256').hexdigest() != entry['sha256']):
                raise ValueError(name)
            with zipfile.ZipFile(stream) as z:
                if z.testzip() or len(z.namelist()) != len(set(z.namelist())):
                    raise ValueError(name)
                names = [f'README{n}.md', f'RESULTS{n}.json']
                if n in ('79', '80'):
                    names.append(f'CONSTITUTION{n}.json')
                if n == '81':
                    events = unique(json.loads(z.read('RESULTS81.json'))['events'], 'id')
                if n == '85':
                    names.extend(['EXTENSION85.json', 'M1_1988.json'])
                    ext = json.loads(z.read('EXTENSION85.json'))
                    records = unique(json.loads(z.read('M1_1988.json'))['records'], 'id')
                members[n] = {k: hashlib.sha256(z.read(k)).hexdigest() for k in names}
    facts = {}
    for rid in RECORD_IDS:
        fields = unique(records[rid]['facts'], 'field')
        facts[rid] = {k: f['value'] for k, f in fields.items()}
    return dict(machine=ext['resources']['machine'], terms=ext['settlements'],
                members=members, records=facts, events={k: events[k] for k in EVENT_IDS})


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('directory', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    payload = (json.dumps(project(args.directory), sort_keys=True, indent=2) + '\n').encode()
    if args.write:
        OUTPUT_PATH.write_bytes(payload)
    elif OUTPUT_PATH.read_bytes() != payload:
        raise ValueError('changed source projection')
    print(hashlib.sha256(payload).hexdigest())
