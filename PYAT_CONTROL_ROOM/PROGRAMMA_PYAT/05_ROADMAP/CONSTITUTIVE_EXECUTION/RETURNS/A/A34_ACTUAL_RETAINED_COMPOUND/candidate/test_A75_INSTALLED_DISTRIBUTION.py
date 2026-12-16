"""A75 installed distribution inventory: controlled actual filesystem cases."""
import json
from importlib.metadata import Distribution
from pathlib import Path
import pytest
from run_candidate import blob, verify_distribution


def setup(tmp_path):
    src, site = tmp_path/'src', tmp_path/'site'
    src.mkdir(); site.mkdir()
    code = {'entry.py': b'x=1\n', 'mastra/core.py': b'y=2\n',
            'rawlsing_next/native.py': b'z=3\n'}
    (src/'pyproject.toml').write_text('''[project]
name = "rawlsing-pyat-cei-candidate"
version = "0.0.75"
[tool.setuptools]
py-modules = ["entry"]
[tool.setuptools.packages.find]
where = ["."]
include = ["mastra*", "rawlsing_next*"]
namespaces = true
''')
    (src/'CEI_EFFECTIVE_SOURCE.json').write_text(json.dumps({'files': {n: blob(b) for n,b in code.items()}}))
    for name, data in code.items():
        path=site/name; path.parent.mkdir(parents=True,exist_ok=True); path.write_bytes(data)
    meta=site/'rawlsing_pyat_cei_candidate-0.0.75.dist-info'; meta.mkdir()
    (meta/'METADATA').write_text('Name: rawlsing-pyat-cei-candidate\nVersion: 0.0.75\n')
    (meta/'RECORD').write_text(''.join(n+',,\n' for n in code))
    return src,site,meta,Distribution.at(meta)


def test_exact_inventory(tmp_path):
    src,site,meta,dist=setup(tmp_path)
    assert verify_distribution(src,dist)==3


def test_changed_installed_source(tmp_path):
    src,site,meta,dist=setup(tmp_path)
    (site/'mastra/core.py').write_text('changed = True\n')
    with pytest.raises(ValueError,match='installed source mismatch'):
        verify_distribution(src,dist)


@pytest.mark.parametrize('record', ['entry.py,,\n', 'entry.py,,\nmastra/core.py,,\nrawlsing_next/native.py,,\nz3.py,,\n', 'entry.py,,\nentry.py,,\nmastra/core.py,,\nrawlsing_next/native.py,,\n'])
def test_wrong_inventory(tmp_path, record):
    src,site,meta,dist=setup(tmp_path)
    (meta/'RECORD').write_text(record)
    with pytest.raises(ValueError,match='inventory mismatch'):
        verify_distribution(src,dist)


def test_wrong_version(tmp_path):
    src,site,meta,dist=setup(tmp_path)
    (meta/'METADATA').write_text('Name: rawlsing-pyat-cei-candidate\nVersion: 0.0.74\n')
    with pytest.raises(ValueError,match='version mismatch'):
        verify_distribution(src,dist)


def test_no_historical_baseline_in_installed_inventory(tmp_path):
    src,site,meta,dist=setup(tmp_path)
    f=src/'CEI_EFFECTIVE_SOURCE.json'; j=json.loads(f.read_text())
    j['files']['court_baselines/D29_PREIMAGE.py']=blob(b'old=1\n'); f.write_text(json.dumps(j))
    assert verify_distribution(src,dist)==3
    with (meta/'RECORD').open('a') as record:
        record.write('court_baselines/D29_PREIMAGE.py,,\n')
    with pytest.raises(ValueError,match='inventory mismatch'):
        verify_distribution(src,dist)
