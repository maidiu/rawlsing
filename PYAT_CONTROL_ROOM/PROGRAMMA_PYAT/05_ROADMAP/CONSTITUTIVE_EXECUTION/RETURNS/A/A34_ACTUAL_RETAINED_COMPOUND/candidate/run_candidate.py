"""Verify exact candidate source, compile, or run official isolated install/courts.

No alternate solver or source issuer. No protected writes. Installation is explicit.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import venv

ROOT = Path(__file__).resolve().parent

def blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

def verify(root=ROOT):
    root = Path(root).resolve()
    manifest = json.loads((root / "CEI_EFFECTIVE_SOURCE.json").read_text())
    files = manifest["files"]
    if not files:
        raise ValueError("empty candidate")
    for name, expected in sorted(files.items()):
        relative = Path(name)
        path = root / relative
        if relative.is_absolute() or ".." in relative.parts or path.is_symlink() or not path.resolve().is_relative_to(root):
            raise ValueError("unsafe candidate path: " + name)
        data = path.read_bytes()
        if blob(data) != expected:
            raise ValueError("candidate blob mismatch: " + name)
        if path.suffix == ".py":
            compile(data, name, "exec")
    # Untracked Python or package metadata can alter source test or build semantics.
    unexpected = [str(p.relative_to(root)) for p in root.rglob("*")
                  if p.is_file() and (p.suffix == ".py" or p.name in ("pyproject.toml", "setup.cfg", "setup.py"))
                  and str(p.relative_to(root)) not in files]
    if unexpected:
        raise ValueError("unpinned source: " + repr(sorted(unexpected)))
    return len(files)

def verify_distribution(root, distribution):
    """Check every installed Python source against the exact candidate inventory.

    The package discovery shape is deliberately explicit. A change to packaging
    must be reconciled here rather than silently weakening the inventory.
    """
    import tomllib
    root = Path(root).resolve()
    config = tomllib.loads((root / "pyproject.toml").read_text())
    settings = config["tool"]["setuptools"]
    discovery = settings["packages"]["find"]
    if discovery != {"where": ["."], "include": ["mastra*", "rawlsing_next*"], "namespaces": True}:
        raise ValueError("unsupported package discovery shape")
    if distribution.version != config["project"]["version"]:
        raise ValueError("installed version mismatch")
    files = json.loads((root / "CEI_EFFECTIVE_SOURCE.json").read_text())["files"]
    expected = {name + ".py" for name in settings["py-modules"]}
    expected.update(name for name in files if name.endswith(".py") and
                    name.startswith(("mastra/", "rawlsing_next/")))
    if not expected or expected - files.keys():
        raise ValueError("package source absent from manifest")
    # Distribution.files may omit RECORD entries whose paths do not exist.
    # Read the installed wheel's recorded inventory without that filtering.
    import csv
    import io
    from pathlib import PurePosixPath
    record = distribution.read_text("RECORD")
    if record is None:
        raise ValueError("installed distribution has no RECORD inventory")
    rows = list(csv.reader(io.StringIO(record)))
    if any(len(row) != 3 for row in rows):
        raise ValueError("malformed installed RECORD")
    installed = [row[0] for row in rows if PurePosixPath(row[0]).suffix == ".py"]
    if len(installed) != len(set(installed)) or set(installed) != expected:
        raise ValueError("installed Python inventory mismatch: missing=" +
                         repr(sorted(expected - set(installed))) + " extra=" +
                         repr(sorted(set(installed) - expected)))
    install_root = Path(distribution.locate_file("")).resolve()
    for name in sorted(expected):
        path = Path(distribution.locate_file(name))
        if path.is_symlink() or not path.resolve().is_relative_to(install_root):
            raise ValueError("unsafe installed path: " + name)
        if blob(path.read_bytes()) != files[name]:
            raise ValueError("installed source mismatch: " + name)
    return len(expected)


def run(cmd, cwd, env):
    print("+", " ".join(map(str, cmd)), flush=True)
    subprocess.run(list(map(str, cmd)), cwd=cwd, env=env, check=True)

def official(root, run_courts):
    with tempfile.TemporaryDirectory(prefix="pyat-cei-") as temp:
        temp = Path(temp)
        # Build a fresh copy of exactly pinned bytes so setuptools cannot use a stale build tree.
        import shutil
        source = temp / "source"
        source.mkdir()
        manifest = json.loads((root / "CEI_EFFECTIVE_SOURCE.json").read_text())
        for name in [*manifest["files"], "CEI_EFFECTIVE_SOURCE.json", "README.md"]:
            dst = source / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / name, dst)
        verify(source)
        venv.EnvBuilder(with_pip=True).create(temp / "venv")
        python = temp / "venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        env = dict(os.environ)
        for name in ("PYTHONPATH", "PYTHONHOME", "C81_BASELINE_DIR", "D29_PREIMAGE", "PYTEST_ADDOPTS", "PYTEST_PLUGINS"):
            env.pop(name, None)
        env["PYTHONNOUSERSITE"] = "1"
        run([python, "-m", "pip", "install", str(source) + "[court,physical,priority]"], temp, env)
        inventory = ("import runpy,sys,importlib.metadata as m; from pathlib import Path; "
                     "p=Path(sys.argv[1]); ns=runpy.run_path(str(p/'run_candidate.py')); "
                     "print('Exact installed Python files:', ns['verify_distribution'](p, "
                     "m.distribution('rawlsing-pyat-cei-candidate')))")
        run([python, "-I", "-c", inventory, source], temp, env)
        # Fresh working directory; these imports must resolve from the installed candidate.
        smoke = "import mastra.inquiry, C70_CONSTITUTIVE_RECIPIENT, C80_COMMON_COHORT_CONTRAST, C86_LINEAGE_DISCOVERY, B69_CONCLUSION_FEASIBILITY, z3, pyarrow; print(z3.get_version_string(), pyarrow.__version__)"
        run([python, "-I", "-c", smoke], temp, env)
        if run_courts:
            run([python, "-m", "pytest", "-q", "-rs"], source, env)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--official-install", action="store_true", help="install with official Python dependencies in an isolated temporary environment")
    parser.add_argument("--court", action="store_true", help="run source courts after official isolated installation")
    args = parser.parse_args()
    if args.court and not args.official_install:
        parser.error("--court requires --official-install")
    print("Exact pinned files verified and Python syntax compiled:", verify())
    if args.official_install:
        official(ROOT, args.court)

if __name__ == "__main__":
    main()
