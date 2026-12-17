from pathlib import Path
import json
import pytest
from run_candidate import verify, blob

def setup(root, content=b'x=1\n'):
    (root/'x.py').write_bytes(content)
    (root/'CEI_EFFECTIVE_SOURCE.json').write_text(json.dumps({'files':{'x.py':blob(content)}}))

def test_verified(tmp_path):
    setup(tmp_path)
    assert verify(tmp_path)==1

def test_modified(tmp_path):
    setup(tmp_path)
    (tmp_path/'x.py').write_text('x=2\n')
    with pytest.raises(ValueError,match='blob mismatch'): verify(tmp_path)

def test_syntax(tmp_path):
    setup(tmp_path,b'x=\n')
    with pytest.raises(SyntaxError): verify(tmp_path)

def test_unpinned(tmp_path):
    setup(tmp_path)
    (tmp_path/'setup.py').write_text('x=1\n')
    with pytest.raises(ValueError,match='unpinned'): verify(tmp_path)

def test_symlink(tmp_path):
    setup(tmp_path)
    (tmp_path/'x.py').unlink()
    (tmp_path/'x.py').symlink_to(tmp_path/'CEI_EFFECTIVE_SOURCE.json')
    with pytest.raises(ValueError,match='unsafe'): verify(tmp_path)

def test_traversal(tmp_path):
    (tmp_path/'CEI_EFFECTIVE_SOURCE.json').write_text(json.dumps({'files':{'../x.py':'x'}}))
    with pytest.raises(ValueError,match='unsafe'): verify(tmp_path)
