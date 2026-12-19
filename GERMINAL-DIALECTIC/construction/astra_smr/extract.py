#!/usr/bin/env python3
import contextlib
import hashlib
import json
import sys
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


def fail(message):
    print("error: " + message, file=sys.stderr)
    raise SystemExit(1)


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def parse_args(argv):
    write = False
    positional = []
    for arg in argv:
        if arg == "--write":
            if write:
                fail("duplicate --write")
            write = True
        elif arg.startswith("-"):
            fail("unknown option: " + arg)
        else:
            positional.append(arg)
    if len(positional) != 1:
        fail("usage: python3 -B extract.py DIRECTORY [--write]")
    return Path(positional[0]), write


def load_archives():
    try:
        archives = json.loads(ARCHIVES_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        fail("cannot read archives.json: " + str(exc))
    if not isinstance(archives, dict) or set(archives) != set(NUMBERS):
        fail("archives.json must contain exactly 79 through 85")
    for number in NUMBERS:
        entry = archives[number]
        if not isinstance(entry, dict):
            fail("invalid archive entry " + number)
        name = entry.get("zip")
        digest = entry.get("sha256")
        if not isinstance(name, str) or not name or Path(name).name != name:
            fail("invalid zip name for " + number)
        if not isinstance(digest, str) or len(digest) != 64:
            fail("invalid sha256 for " + number)
    return archives


def verify_and_open(directory, archives):
    if not directory.is_dir():
        fail("directory not found: " + str(directory))
    stack = contextlib.ExitStack()
    zips = {}
    try:
        for number in NUMBERS:
            entry = archives[number]
            path = directory / entry["zip"]
            if not path.is_file():
                fail("missing zip: " + entry["zip"])
            actual = sha256_file(path)
            if actual != entry["sha256"]:
                fail(
                    "sha256 mismatch for "
                    + entry["zip"]
                    + ": expected "
                    + entry["sha256"]
                    + " got "
                    + actual
                )
            expected_bytes = entry.get("bytes")
            if type(expected_bytes) is int and path.stat().st_size != expected_bytes:
                fail("size mismatch for " + entry["zip"])
            try:
                archive = stack.enter_context(zipfile.ZipFile(path))
                bad = archive.testzip()
            except (OSError, zipfile.BadZipFile) as exc:
                stack.close()
                fail("cannot test " + entry["zip"] + ": " + str(exc))
            if bad is not None:
                stack.close()
                fail("zip CRC failure in " + entry["zip"] + ": " + str(bad))
            zips[number] = archive
    except BaseException:
        stack.close()
        raise
    return stack, zips


def member_bytes(zips, archives, number, filename):
    archive = zips[number]
    if archive.namelist().count(filename) != 1:
        fail("member missing or duplicated: " + filename + " in " + archives[number]["zip"])
    try:
        return archive.read(filename)
    except (OSError, zipfile.BadZipFile, RuntimeError) as exc:
        fail("cannot read " + filename + ": " + str(exc))


def member_json(zips, archives, number, filename):
    data = member_bytes(zips, archives, number, filename)
    try:
        return json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        fail("invalid JSON in " + filename + ": " + str(exc))


def index_records(m1):
    raw = m1.get("records") if isinstance(m1, dict) else None
    by_id = {}
    if isinstance(raw, list):
        for item in raw:
            if isinstance(item, dict) and isinstance(item.get("id"), str):
                rid = item["id"]
                if rid in RECORD_IDS:
                    if rid in by_id:
                        fail("duplicate record id: " + rid)
                    by_id[rid] = item
    elif isinstance(raw, dict):
        for rid, item in raw.items():
            if rid in RECORD_IDS:
                if not isinstance(item, dict):
                    fail("invalid record: " + rid)
                by_id[rid] = item
    else:
        fail("invalid M1_1988.json records")
    return by_id


def build_source(zips, archives):
    ext = member_json(zips, archives, "85", "EXTENSION85.json")
    if not isinstance(ext, dict):
        fail("invalid EXTENSION85.json")
    resources = ext.get("resources")
    if not isinstance(resources, dict):
        fail("invalid EXTENSION85.json resources")
    machine = resources.get("machine")
    if type(machine) is not int:
        fail("EXTENSION85.json resources.machine is not an integer")
    terms = ext.get("settlements")
    if not isinstance(terms, dict):
        fail("EXTENSION85.json settlements is not a dict")

    m1 = member_json(zips, archives, "85", "M1_1988.json")
    indexed = index_records(m1)
    records = {}
    for rid in RECORD_IDS:
        record = indexed.get(rid)
        if record is None:
            fail("missing record: " + rid)
        facts = record.get("facts")
        if not isinstance(facts, list):
            fail("invalid facts for record: " + rid)
        fields = {}
        for fact in facts:
            if not isinstance(fact, dict) or "field" not in fact or "value" not in fact:
                fail("invalid fact for record: " + rid)
            field = fact["field"]
            if not isinstance(field, str):
                fail("invalid fact field for record: " + rid)
            if field in fields:
                fail("duplicate fact field for record: " + rid)
            fields[field] = fact["value"]
        records[rid] = fields

    results81 = member_json(zips, archives, "81", "RESULTS81.json")
    raw_events = results81.get("events") if isinstance(results81, dict) else None
    if not isinstance(raw_events, list):
        fail("invalid RESULTS81.json events")
    event_index = {}
    for event in raw_events:
        if isinstance(event, dict) and event.get("id") in EVENT_IDS:
            eid = event["id"]
            if eid in event_index:
                fail("duplicate event id: " + eid)
            event_index[eid] = event
    events = {}
    for eid in EVENT_IDS:
        if eid not in event_index:
            fail("missing event: " + eid)
        events[eid] = event_index[eid]

    members = {}
    for number in NUMBERS:
        names = ["RESULTS" + number + ".json", "README" + number + ".md"]
        if number == "85":
            names.extend(["EXTENSION85.json", "M1_1988.json"])
        if number == "80":
            names.append("CONSTITUTION80.json")
        if number == "79":
            names.append("CONSTITUTION79.json")
        members[number] = {
            name: sha256_bytes(member_bytes(zips, archives, number, name))
            for name in names
        }

    return {
        "machine": machine,
        "terms": terms,
        "records": records,
        "events": events,
        "members": members,
    }


def main():
    directory, write = parse_args(sys.argv[1:])
    archives = load_archives()
    stack, zips = verify_and_open(directory, archives)
    try:
        source = build_source(zips, archives)
    finally:
        stack.close()
    text = json.dumps(source, sort_keys=True, indent=2) + "\n"
    payload = text.encode("utf-8")
    digest = sha256_bytes(payload)
    if write:
        try:
            with open(OUTPUT_PATH, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(text)
        except OSError as exc:
            fail("cannot write source.json: " + str(exc))
        print("source.json " + digest + " written")
    else:
        if not OUTPUT_PATH.is_file():
            fail("source.json missing; run with --write")
        try:
            existing = OUTPUT_PATH.read_bytes()
        except OSError as exc:
            fail("cannot read source.json: " + str(exc))
        if existing != payload:
            fail(
                "source.json mismatch: expected "
                + digest
                + " got "
                + sha256_bytes(existing)
            )
        print("source.json " + digest + " ok")


if __name__ == "__main__":
    main()
