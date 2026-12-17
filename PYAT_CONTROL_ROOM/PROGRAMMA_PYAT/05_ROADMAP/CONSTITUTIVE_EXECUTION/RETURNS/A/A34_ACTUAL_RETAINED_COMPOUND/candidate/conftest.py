"""Candidate-only pytest fixtures. Historical baselines are not runtime owners."""
from pathlib import Path
from hashlib import sha1
import os
import sys

_ROOT = Path(__file__).resolve().parent
_BASELINES = {
    "court_baselines/A77_C95_BASELINE_C93.py": "6f0421beff9046858a8e74e0a98b549e759295b3",
    "court_baselines/D29_PREIMAGE.py": "87a030bf075d1ebd250d916021df4e1ed0557053",
    "court_baselines/D37_BASELINE_C67.py": "2a2749db8ceccc2c6f1f6d1db2c94169958d0a41",
    "court_baselines/D37_BASELINE_C69.py": "759d88fb7345f4d74bdca7db5a14b0f10f63ebc0",
    "court_baselines/D39_BASELINE_C73.py": "2c628105fb523d3096f64bcd7eb1585c4a042488",
    "court_baselines/D42_BASELINE_C80.py": "0aa38a60452a0da852ec8df6bc347d084d1fda59",
    "court_baselines/D49_BASELINE_C83.py": "6fc99f9049926bbcf3ea32fa975feda31dc26aba",
    "court_baselines/c81/C67_MATERIAL_DISCOVERY.py": "2a2749db8ceccc2c6f1f6d1db2c94169958d0a41",
    "court_baselines/c81/C69_CONTROL_CONSTITUTION.py": "5e95e592912826d272d58762dc25f2eafbab30e1",
    "court_baselines/c81/C72_HISTORICAL_FORMATION.py": "fd93aad850ce85d6aacacc57e26f20c97b043883",
    "court_baselines/c81/C74_INTERPENETRATION.py": "37a87da42389f682493a866c62605d8edccbc227"
}
for _relative, _expected in _BASELINES.items():
    _data = (_ROOT / _relative).read_bytes()
    _actual = sha1(b"blob " + str(len(_data)).encode() + b"\0" + _data).hexdigest()
    if _actual != _expected:
        raise RuntimeError("changed historical court baseline: " + _relative)
# Append, not prepend: never shadow a current owner with a historical module.
sys.path.append(str(_ROOT / "court_baselines"))
os.environ.setdefault("C81_BASELINE_DIR", str(_ROOT / "court_baselines" / "c81"))

os.environ.setdefault("D29_PREIMAGE", str(_ROOT / "court_baselines" / "D29_PREIMAGE.py"))

os.environ.setdefault("A77_C95_BASELINE", str(_ROOT / "court_baselines" / "A77_C95_BASELINE_C93.py"))

try:
    from SOROK_OWNER_DEPENDENCY import bind_sorok_owner
    bind_sorok_owner()
except ModuleNotFoundError as _exc:
    if _exc.name != "SOROK_OWNER_DEPENDENCY":
        raise
