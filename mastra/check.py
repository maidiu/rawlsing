"""Run in the repository with CEI B/common and #1327 fetched (see README)."""
from pathlib import Path
import sys
import subprocess
import tempfile
import os


def git(*args, **kw):
    return subprocess.check_output(["git", *args], **kw)


def prepare(directory):
    for name, oid in {
        "B08_ECONOMY_FIXTURE": "c6102fd442b6547ae8417da6dd9a5b0e72a4b5c0",
        "B08_ECONOMY_COURT": "a235629013cd18ec9f4a3a283e0bf7f70d3c5b13",
        "B10_SELECTED_ROUTING_COURT": "feaf48996aed1cec87fec821db66f605b727932e",
        "B14_DECISION_INQUIRY_COURT": "d503035d744fd914b83ce5bfbf481ca9644eafb8",
        "B11_EVENT_CONSTRAINT_COURT": "c902784d28cbe03e51fa01297d4bd5dbb33cc2a5",
        "B21_PRE_ASTRA_DISCRIMINANTS": "c6fa0cbda4f39609f55846aea60486290d6211ae",
        "native_priority_readers": "97168f879adaea2cffa35ca89ff6eed92ec70a37",
        "relational_context": "12d318b6eea82482b871e65a14aab24d4a3e21cc",
        "authored_world_handoff": "2f1c53e4168037e3ad22f63dccaad14a30561438",
    }.items():
        (directory / (name+".py")).write_bytes(git("cat-file", "blob", oid))
    patch = git("cat-file", "blob", "abc44941781a9afc58a47f2902f0c1b8b8726b20")
    depth = patch.splitlines()[0].split()[2].count(b"/")
    git("apply", "-p"+str(depth), "-", cwd=directory, input=patch)
    for name in ("relational_context", "authored_world_handoff"):
        print(name, git("hash-object", str(directory / (name+".py"))).decode().strip(), flush=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        prepare(path)
        env = dict(os.environ, PYTHONPATH=tmp, PYTHONDONTWRITEBYTECODE="1")
        targets = [str(path/(t+".py")) if t.startswith("B") else t for t in sys.argv[1:]]
        raise SystemExit(subprocess.call([sys.executable,"-m","pytest","-p","no:cacheprovider",
                                          "-q","-s",*(targets or ["mastra"])],env=env))
