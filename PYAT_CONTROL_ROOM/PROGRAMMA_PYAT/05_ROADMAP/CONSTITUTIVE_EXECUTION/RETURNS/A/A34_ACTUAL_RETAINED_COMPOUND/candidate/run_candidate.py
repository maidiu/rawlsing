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
J42_COMMIT = "f53cb0d2bce52640268c844c398bbd8007d28edc"
INSTALLED_COURTS = (
    "test_B100_QUANTITATIVE_INQUIRY.py",
    "test_B101_QUANTITATIVE_PROOF_REPLAY.py",
    "test_B102_PROOF_WIRE.py",
    "test_B103_RETAINED_QUANTITATIVE_PROOFS.py",
    "test_B104_CALIBRATION_PROVENANCE.py",
    "test_B105_PARTIAL_QUANTITATIVE_LAWS.py",
    "test_B106_PARTIAL_QUANTITATIVE_POLICY.py",
    "test_B110_PARTIAL_ASSESSMENT_RECEIPTS.py",
    "test_B111_DIRECT_ALLOCATION_WITNESSES.py",
    "test_B112_QUANTITATIVE_SCOPE_QUOTIENT.py",
    "test_B113_SCOPE_QUOTIENT_POLICY.py",
    "test_B114_CONSERVATIVE_QUANTITATIVE_BOUNDS.py",
    "test_B115_HYBRID_QUANTITATIVE_COURT.py",
    "test_B117_HYBRID_ASSESSMENT_RECEIPTS.py",
    "test_B118_CERTIFIED_POLICY_CONTINUATION.py",
    "test_B119_CONSERVED_REPLANNING.py",
    "test_B120_RETAINED_HYBRID_RECEPTION.py",
    "test_B121_RETROSPECTIVE_INQUIRY.py",
    "test_B122_CONTINUING_INQUIRY_CHAIN.py",
    "test_B78_COMPOSITION_TRANSFER.py",
    "test_B79_RELATIONAL_TRANSFER.py",
    "test_B80_COMPOSITION_DISCOVERY.py",
    "test_B81_PARTIAL_CONTEXT_TRANSFER.py",
    "test_B82_CONTEXT_INQUIRY.py",
    "test_B83_ATTEMPT_AWARE_POLICY.py",
    "test_B84_ATTEMPT_POLICY_REPLAY.py",
    "test_B85_RETAINED_CONTEXT_TRANSFER.py",
    "test_B86_FROZEN_CONTEXT_LAWS.py",
    "test_B87_CONTEXT_REFINEMENT.py",
    "test_B88_JOINT_CONTEXT_CONCLUSIONS.py",
    "test_B89_REFINEMENT_RIVALS.py",
    "test_B90_REFINEMENT_INQUIRY.py",
    "test_B91_REFINEMENT_POLICY_REPLAY.py",
    "test_B92_FIXED_DENOMINATOR_FEASIBILITY.py",
    "test_B93_REFINEMENT_ASSESSMENT.py",
    "test_B94_RETAINED_REFINEMENT_CYCLE.py",
    "test_B95_PROOF_BEARING_POLICY_REPLAY.py",
    "test_B96_FIXED_ASSESSMENT_RECEIPTS.py",
    "test_B97_RETAINED_PROOF_RECEPTION.py",
    "test_B98_QUANTITATIVE_RIVALS.py",
    "test_B99_FROZEN_QUANTITATIVE_BANDS.py",
    "test_B70_EXCLUSION_CERTIFICATES.py",
    "test_B124_ACTUAL_STUDY_ENTRYPOINTS.py",
    "test_B124_ACTUAL_METHODS_PRODUCT.py",
    "test_B125_SEMANTIC_ORIGINATION.py",
    "test_B126_SEMANTIC_CONTINUATION.py",
    "test_C112_CONDITIONAL_ENTRY.py",
    "test_C113_CONDITIONAL_READ_INTEGRATION.py",
    "test_C114_CORRELATED_READ_INTEGRATION.py",
    "test_B126_SEMANTIC_STUDY_METHOD.py",
    "test_B127_POSITIVE_RETAINED_SCIENCE.py",
    "test_B128_SEMANTIC_BRIDGE.py",
    "test_B129_SEMANTIC_TRANSPORT.py",
    "test_B130_RIVAL_GEOMETRY.py",
    "test_B131_HIGHER_ORDER_DISCOVERY.py",
    "test_B132_RESEARCH_PORTFOLIO.py",
    "test_B133_SEMANTIC_MODEL_PROPOSER.py",
    "test_B134_SEMANTIC_ACQUISITION.py",
    "test_B135_FROZEN_MATERIAL_INQUIRY.py",
    "test_C115_BECOMING_FORMATIONS.py",
    "test_C117_COMPOUND_FORMATION_INQUIRY.py",
    "test_C120_FORMATION_LIFECYCLE.py",
    "test_C121_FORMATION_ACCESS.py",
    "test_C123_FORMATION_RECIPES.py",
    "test_C124_FORWARD_RECIPIENT.py",
    "test_C125_COMPOUND_REASSESSMENT.py",
    "test_C126_RECEIPT_CONDITIONED_RECIPIENT.py",
    "test_C127_ACTUAL_CARRIED_RECIPIENT.py",
    "test_C128_PROFILE_COURSE_RECIPIENT.py",
    "test_C129_FORWARD_PROFILE_STAFFING.py",
    "test_C130_RECIPE_HISTORY.py",
    "test_B136_SEMANTIC_SOLICITATION.py",
    "test_B137_NOMINAL_SCIENTIFIC_CIRCUIT.py",
    "test_C133_TEMPORAL_FORMATION_RECIPIENT.py",
    "test_C134_PROFILE_TEMPORAL_PATH.py",
    "test_C136_CONTINUING_PROFILE_LIFE.py",
    "test_C137_ACTUAL_CONTINUING_PROFILE_LIFE.py",
    "test_B138_HELD_SOLICITATION.py",
    "test_B139_PREDISPATCH_AUTHORIZATION.py",
    "test_C138_CHRONOLOGY.py",
    "test_C139_BRANCH_FOREST.py",
    "test_C140_ACTUAL_BRANCHING_PROFILE_LIFE.py",
    "test_C141_FRONTIER_FORMATION_CONTINUATION.py",
    "test_C143_SCREENED_FORMATION_RECIPIENT.py",
    "test_C145_MATERIAL_CHALLENGE_CONTINUITY.py",
    "test_B141_CONTROLLED_PARTIAL_TRANSFER.py",
    "test_B142_FORMATION_ASSOCIATIONS.py",
    "test_B143_PORTFOLIO_CONTINUITY.py",
    "test_B143_ACTUAL_PORTFOLIO_CONTINUITY.py",
    "test_B144_CONCEPTUAL_ABSTRACTION.py",
    "test_B144_ACTUAL_CONCEPTUAL_REVISION.py",
    "test_B145_CONCEPTUAL_TRANSPORT.py",
    "test_U01_UNIVERSAL_SOURCE_INTERFACE.py",
    "test_U02_UNIVERSAL_INQUIRY_ENGINE.py",
    "test_U03_UNIVERSAL_CONCEPT_FORMATION.py",
    "test_U04_UNIVERSAL_STRUCTURAL_EXPLANATION.py",
    "test_U05_UNIVERSAL_ALIGNMENT.py",
    "test_U06_UNIVERSAL_TRAJECTORY_STRUCTURE.py",
    "test_U07_UNIVERSAL_RELATIONAL_ONTOLOGY_COMPOSITION.py",
    "test_B146_ACTUAL_CONCEPTUAL_ACQUISITION.py",
    "test_B146_CONCEPTUAL_INQUIRY.py",
    "test_B147_FROZEN_CONCEPTS.py",
    "test_B148_CONCEPTUAL_REPLAY.py",
    "test_B149_ACTUAL_HISTORICAL_SCIENCE.py",
    "test_B149_HISTORICAL_SCIENCE.py",
    "test_B150_HISTORICAL_MEANING.py",
    "test_B151_ACTUAL_HISTORICAL_CONTINUATION.py",
    "test_B151_HISTORICAL_CONTINUATION.py",
    "test_B152_HISTORICAL_WIRE.py",
    "test_B153_HISTORICAL_QUESTION.py",
    "test_B154_HISTORICAL_PORTFOLIO.py",
    "test_B155_OBSERVATION_SCIENCE.py",
    "test_B156_OBSERVATION_CONTINUATION.py",
    "test_B157_OBSERVATION_RELATIONS.py",
    "test_B158_OBSERVATION_ACQUISITION.py",
    "test_B159_OBSERVATION_DISCOVERY.py",
    "test_B160_OBSERVATION_PORTFOLIO.py",
    "test_B161_OBSERVATION_TRANSFER.py",
    "test_B162_STRUCTURAL_ABDUCTION.py",
    "test_B163_ACTUAL_STRUCTURAL_EXPERIMENT.py",
    "test_B163_STRUCTURAL_EXPERIMENT.py",
    "test_B164_ACTUAL_STRUCTURAL_RECEIVING.py",
    "test_B164_STRUCTURAL_RECEIVING.py",
    "test_B165_ACTUAL_STRUCTURAL_EXPERIENCE.py",
    "test_B165_STRUCTURAL_EXPERIENCE.py",
    "test_B166_STRUCTURAL_RECONSTRUCTION.py",
    "test_B167_ACTUAL_DISCOVERY_STRUCTURAL_BRIDGE.py",
    "test_B167_DISCOVERY_STRUCTURAL_BRIDGE.py",
    "test_B169_TEMPORAL_MECHANISMS.py",
    "test_B170_TEMPORAL_QUOTIENT.py",
    "test_B171_TEMPORAL_CONTINUATION.py",
    "test_B172_TEMPORAL_ACQUISITION.py",
    "test_B173_EPOCH_MECHANISMS.py",
    "test_B174_EPOCH_CONTINUATION.py",
    "test_B175_CONCEPT_SCIENTIFIC_BRIDGE.py",
    "test_B177_TEMPORAL_INTERVENTIONS.py",
    "test_B178_TEMPORAL_EXPERIMENT_RECEIVING.py",
    "test_B179_ACTUAL_COMMON_STRUCTURAL_BRIDGE.py",
    "test_B179_COMMON_STRUCTURAL_BRIDGE.py",
    "test_B180_COMMON_STRUCTURAL_INTERVENTIONS.py",
    "test_B181_ACTUAL_SHARED_RECEIVING.py",
    "test_B181_SHARED_RECEIVING_KERNEL.py",
    "test_B182_ACTUAL_COMMON_TRAJECTORY_BRIDGE.py",
    "test_B182_COMMON_TRAJECTORY_BRIDGE.py",
    "test_B183_ACTUAL_COMMON_TRAJECTORY_INTERVENTIONS.py",
    "test_B183_COMMON_TRAJECTORY_INTERVENTIONS.py",
    "test_B184_ACTUAL_STRUCTURAL_TRANSPORT.py",
    "test_B184_STRUCTURAL_TRANSPORT.py",
    "test_C155_SCREENED_BRANCHING_LIFE.py",
    "test_C156_ACTUAL_SCREENED_BRANCHING_LIFE.py",
    "test_C157_CONCEPTUAL_FORMATION_CONTEXT.py",
    "test_C158_ACTUAL_CONCEPTUAL_MATERIAL_CONTEXT.py",
    "test_C159_B147_ORDER.py",
    "test_C161_CONCEPT_RESPONSE_BINDING.py",
    "test_C103_CONDITIONAL_COHORT.py",
    "test_C104_JOINT_INQUIRY.py",
    "test_C105_CORRELATED_ACCESS.py",
    "test_C106_ROLE_ACCESS_RELATIONS.py",
    "test_C107_JOINED_ACCESS.py",
    "test_C108_RECONSTRUCTION.py",
    "test_C109_EMPIRICAL_REGENERATION.py",
    "test_C110_JOINT_REGENERATION.py",
    "test_C110_ACTUAL_RETAINED_COURT.py",
    "test_C102_COHORT_DISTRIBUTION.py",
    "test_C102_RETAINED_ACQUISITION.py",
    "test_C101R_JOINT_DISTRIBUTION.py",
    "test_C100_INTERINSTITUTIONAL_PARTICIPATION.py",
    "test_C99_INTERINSTITUTIONAL_REPRODUCTION.py",
    "test_C94_SITUATED_REPRODUCTION.py",
    "test_C65_NATIVE_PRIORITY_BYTES.py",
    "test_C66_NATIVE_IDENTITY.py",
    "test_A62_NATIVE_LINKAGE.py",
    "test_D27_I07_SCOPE_ECONOMY.py",
    "test_A93_PHYSICAL_RDS_PARQUET.py",
    "test_A94_LEXICAL_ALIGNMENT_ADVERSARIES.py",
    "test_actual_retained_compound.py",
    "test_actual_history_recipient.py",
    "test_actual_shared_read.py",
    "test_continuing_reentry.py",
    "test_A81_RETAINED_POLICY.py",
    "test_A85_COMPLETE_RIVAL_OWNER.py",
    "test_A97_LOCAL_SCIENTIFIC_CUSTODY.py",
    "test_B76_RETAINED_RIVAL_RECEPTION.py",
    "test_B77_ADAPTIVE_EXHAUSTION.py",
    "test_D43_ACTUAL_COHORT_CONTINUATION.py",
    "test_D45_CONSEQUENCE_ACQUISITION.py",
    "test_C82_NATIVE_HISTORICAL_RECIPIENT.py",
    "test_C83_NATIVE_RETAINED_CONTINUATION.py",
    "test_C98_NATIVE_SITUATED_RETAINED_FAMILY.py",
    "test_D61_ACTUAL_SITUATED_RECIPIENT.py",
    "test_D66_ACTUAL_ACCESS_REVISION_RECIPIENT.py",
    "test_A72_CANDIDATE_INSTALL_ENTRY.py",
    "test_A75_INSTALLED_DISTRIBUTION.py",
    "rawlsing_next/tests/test_world_conditioned_progressive_service.py",
    "rawlsing_next/tests/test_pre553_asked_eligible_raw_distribution.py",
    "rawlsing_next/tests/test_universal_source_projection.py",
    "test_B186_MECHANISM_QUOTIENT.py",
    "test_B187_ABSTRACTION_REFINEMENT.py",
    "test_B188_WEIGHTED_QUOTIENT_SUPPORT.py",
    "test_B189_ACTUAL_ABSTRACTION.py",
    "test_B190_A120_ACTION_BOUNDARY.py",
    "test_B191_QUOTIENT_INTERVENTIONS.py",
    "test_B193_TYPED_MECHANISM_ORIGINATION.py",
    "test_B194_TYPED_MECHANISM_CONTINUATION.py",
    "test_C164_ACTUAL_OPEN_RELATIONS.py",
    "test_C165_ACTUAL_OPEN_ORIGINATION.py",
    "test_C166_ACTUAL_JOINT_RELATIONS.py",
    "test_C167_ACTUAL_RELATION_CONTEXT.py",
    "test_C172_ACTUAL_NON_SURVEY_MATERIAL_CIRCUIT.py",
    "test_C174_ACTUAL_SITUATED_MATERIAL_RECIPIENT.py",
    "test_C175_ACTUAL_MATERIAL_WORLD_PREVIEW.py",
    "test_C176_ACTUAL_HETEROGENEOUS_FORMATION_CONTEXT.py",
    "test_C177_ACTUAL_HETEROGENEOUS_COMPOUND.py",
    "test_C178_ACTUAL_STRUCTURAL_MATERIAL_COMPARISON.py",
    "test_C180_ACTUAL_CONTEXTUAL_FRONTIER.py",
    "test_C181_ACTUAL_DISTRIBUTIVE_REPRODUCTION.py",
    "test_C182_ACTUAL_COMPARATIVE_REPRODUCTION.py",
    "test_C183_ACTUAL_RETAINED_MATERIAL_PORTFOLIO.py",
    "test_C185_ACTUAL_FINITE_MATERIAL_COMPARISON.py",
    "test_C188_ACTUAL_MATERIAL_TRAJECTORY_COMPARISON.py",
    "test_C189_ACTUAL_MATERIAL_CONDITIONED_WORLD_PREVIEW.py",
    "test_C190_ACTUAL_ENDOGENOUS_TEMPORAL_MATERIAL_COMPARISON.py",
    "test_C191_ACTUAL_EVIDENCE_MATERIAL_TRAJECTORY_COMPARISON.py",
    "test_C192_ACTUAL_RELATIONAL_LINEAGE_TRAJECTORIES.py",
    "test_C193_ACTUAL_TEMPORAL_FORMATION_CONTEXT.py",
    "test_C195_ACTUAL_COMPARATIVE_MATERIAL_TRAJECTORIES.py",
    "test_C196_ACTUAL_RETAINED_ADDITIVE_CONTRAST.py",
    "test_C197_ACTUAL_COMPARATIVE_FORMATION_CONTEXT.py",
    "test_C198_ACTUAL_COLLECTIVE_REPRODUCTION_POWER.py",
    "test_C199_ACTUAL_SELECTIVE_COLLECTIVE_POWER.py",
    "test_C200_ACTUAL_COLLECTIVE_FORMATION_CONTEXT.py",
    "test_C201_ACTUAL_COMPOUND_FORMATION_CONTEXT.py",
    "test_C202_ACTUAL_HISTORICAL_POWER_TRANSFORMATION.py",
    "test_C203_ACTUAL_POWER_TRANSFORMATION_CONTEXT.py",
    "test_SOROK_OWNER_DEPENDENCY.py",
    "test_NATIVE_RETAINED_MASTRA_ADAPTER.py",
    "test_ORIGINAL_COUNTRY_OPERATOR_BRIDGE.py",
    "test_RECORDED_RESPONSE_PLAN.py"
)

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

def clean_env():
    env = dict(os.environ)
    for name in ("PYTHONPATH", "PYTHONHOME", "C81_BASELINE_DIR", "D29_PREIMAGE",
                 "A77_C95_BASELINE", "PYTEST_ADDOPTS", "PYTEST_PLUGINS"):
        env.pop(name, None)
    env["PYTHONNOUSERSITE"] = "1"
    return env

def git_fixture_repo(root):
    """Repository containing the exact historical J42 commit, if available."""
    for candidate in (os.environ.get("PYAT_R42_GIT_REPO"), str(root), str(ROOT)):
        if not candidate:
            continue
        try:
            top = subprocess.run(
                ["git", "-C", candidate, "rev-parse", "--show-toplevel"],
                capture_output=True, text=True, check=True, timeout=60,
            ).stdout.strip()
            if not top:
                continue
            present = subprocess.run(
                ["git", "-C", top, "cat-file", "-e", J42_COMMIT + "^{commit}"],
                capture_output=True, text=True, timeout=60,
            )
            if present.returncode == 0:
                return top
        except (OSError, subprocess.SubprocessError):
            continue
    return None

def stage_installed_courts(root, neutral):
    """Copy only exact test/fixture files; production imports resolve installed."""
    manifest = json.loads((root / "CEI_EFFECTIVE_SOURCE.json").read_text())["files"]
    copied = []
    for name in manifest:
        relative = Path(name)
        allowed = (
            name in ("conftest.py", "pytest.ini")
            or (len(relative.parts) == 1 and name.startswith("test_") and name.endswith(".py"))
            or name.startswith("court_baselines/")
            or name.startswith("rawlsing_next/tests/")
        )
        if not allowed:
            continue
        destination = neutral / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes((root / name).read_bytes())
        copied.append(name)
    if "conftest.py" not in copied or "pytest.ini" not in copied:
        raise ValueError("installed court fixtures missing")
    # No production Python module may exist in the neutral staging directory.
    installed_sources = set(manifest)
    for path in neutral.rglob("*.py"):
        relative = path.relative_to(neutral).as_posix()
        if relative in installed_sources and not (
            (path.name.startswith("test_") and path.parent == neutral)
            or relative.startswith("rawlsing_next/tests/")
            or relative.startswith("court_baselines/")
            or relative == "conftest.py"
        ):
            raise ValueError("production source leaked into neutral court: " + relative)
    return copied

def installed_courts(root, python, temp, env):
    neutral = temp / "neutral"
    neutral.mkdir()
    copied = stage_installed_courts(Path(root), neutral)
    print("Neutral installed court staged test/fixture files:", len(copied), flush=True)
    driver = (
        "import importlib.metadata as md, pathlib, sys, pytest\n"
        "root = pathlib.Path.cwd().resolve()\n"
        "rc = pytest.main(['-q', '-rs', '-p', 'no:cacheprovider', *sys.argv[1:]])\n"
        "dist = md.distribution('rawlsing-pyat-cei-candidate')\n"
        "install_root = pathlib.Path(dist.locate_file('')).resolve()\n"
        "required = ('C102_COHORT_DISTRIBUTION', 'C101R_JOINT_DISTRIBUTION',\n"
        "            'mastra.inquiry', 'mastra.field', 'mastra.participation',\n"
        "            'native_priority_readers', 'run_candidate',\n"
        "            'B122_CONTINUING_INQUIRY_CHAIN', 'B120_RETAINED_HYBRID_RECEPTION',\n"
        "            'B121_RETROSPECTIVE_INQUIRY', 'B102_PROOF_WIRE',\n"
        "            'rawlsing_next.pre553_empirical_objects',\n"
        "            'rawlsing_next.sourcefree_world.nonparent')\n"
        "for name in required:\n"
        "    mod = sys.modules.get(name)\n"
        "    assert mod is not None, 'required installed module not loaded: ' + name\n"
        "    path = pathlib.Path(mod.__file__).resolve()\n"
        "    assert install_root in path.parents, (name, str(path), str(install_root))\n"
        "    print('INSTALLED', name, path)\n"
        "for name, mod in list(sys.modules.items()):\n"
        "    value = getattr(mod, '__file__', None)\n"
        "    if not value:\n"
        "        continue\n"
        "    path = pathlib.Path(value).resolve()\n"
        "    if root in path.parents:\n"
        "        rel = path.relative_to(root).as_posix()\n"
        "        assert (rel == 'conftest.py' or rel.startswith('court_baselines/')\n"
        "                or rel.startswith('rawlsing_next/tests/')\n"
        "                or (rel.startswith('test_') and '/' not in rel)), (\n"
        "                    'candidate source import from neutral: ' + name + ' -> ' + rel)\n"
        "print('NEUTRAL_INSTALLED_COURT_RC', rc)\n"
        "raise SystemExit(rc)\n"
    )
    run([python, "-c", driver, *INSTALLED_COURTS], neutral, env)

def official(root, run_courts, neutral_courts=False):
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
        env = clean_env()
        fixture_repo = git_fixture_repo(root)
        if fixture_repo:
            env["PYAT_R42_GIT_REPO"] = fixture_repo
        run([python, "-m", "pip", "install", str(source) + "[court,physical,priority]"], temp, env)
        inventory = ("import runpy,sys,importlib.metadata as m; from pathlib import Path; "
                     "p=Path(sys.argv[1]); ns=runpy.run_path(str(p/'run_candidate.py')); "
                     "print('Exact installed Python files:', ns['verify_distribution'](p, "
                     "m.distribution('rawlsing-pyat-cei-candidate')))")
        run([python, "-I", "-c", inventory, source], temp, env)
        # Fresh working directory; these imports must resolve from the installed candidate.
        smoke = ("import mastra.inquiry, mastra.field, native_priority_readers, "
                 "C70_CONSTITUTIVE_RECIPIENT, C80_COMMON_COHORT_CONTRAST, C86_LINEAGE_DISCOVERY, "
                 "C101R_JOINT_DISTRIBUTION, "
                 "C102_COHORT_DISTRIBUTION, B69_CONCLUSION_FEASIBILITY, run_candidate, "
                 "z3, numpy, pandas, cryptography, pyarrow, pyreadstat, openpyxl, pyreadr, pytest; "
                 "print(z3.get_version_string(), pyarrow.__version__)")
        run([python, "-I", "-c", smoke], temp, env)
        if run_courts:
            run([python, "-m", "pytest", "-q", "-rs"], source, env)
        if neutral_courts:
            installed_courts(root, python, temp, env)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--official-install", action="store_true", help="install with official Python dependencies in an isolated temporary environment")
    parser.add_argument("--court", action="store_true", help="run source courts after official isolated installation")
    parser.add_argument("--installed-court", action="store_true", help="run installed neutral test/fixture courts after official isolated installation")
    args = parser.parse_args()
    if (args.court or args.installed_court) and not args.official_install:
        parser.error("--court and --installed-court require --official-install")
    print("Exact pinned files verified and Python syntax compiled:", verify())
    if args.official_install:
        official(ROOT, args.court, args.installed_court)

if __name__ == "__main__":
    main()
