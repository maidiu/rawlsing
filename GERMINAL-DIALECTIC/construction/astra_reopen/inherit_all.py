import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERIFIER_PATH = HERE.parent / 'astra_departure' / 'verify.py'
EXPECTED_DIGEST = (
    '9c8d6aeef16b5aaf35858f317712e6675dd03c4febf4dc3cfb11b2e057887923'
)

PRELUDE = (
    'import sys; sys.path[:0] = %r; '
    'import nucleus; sys.path.remove(%r); '
    'import departure, return_kernel; '
    'departure.Participant = return_kernel.Participant = '
    'nucleus.Participant'
) % ([str(HERE), str(VERIFIER_PATH.parent)], str(HERE))

spec = importlib.util.spec_from_file_location(
    'astra_departure_verify_nucleus', VERIFIER_PATH)
if spec is None or spec.loader is None:
    raise ValueError('departure verifier unavailable')
verifier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verifier)
verifier.PRELUDE = PRELUDE


def run():
    verifier.PRELUDE = PRELUDE
    predecessor = verifier.load_predecessor()
    original = predecessor.run_child

    def wrapped(lines):
        return original([PRELUDE, *lines])

    predecessor.run_child = wrapped

    inherited_result = predecessor.inherited()
    prior = predecessor.prior_arm()
    contrasts = predecessor.contrasts()
    contrast_replays = predecessor.replay_pairs(contrasts)
    verifier.need(contrast_replays > 0, 'contrast replays')

    prior_result = dict(inherited=inherited_result, prior=prior,
                        contrasts=contrasts,
                        contrast_replays=contrast_replays)
    verifier.need(verifier.sha(prior_result) == verifier.BANKED_PRIOR,
                  'banked prior result mismatch')

    r102 = verifier.substituted_r102()
    verifier.need(r102 == predecessor.EXPECTED_R102,
                  'substituted R102 mismatch')

    claims = verifier.claims_once()
    verifier.validate_claims(claims)

    result = dict(inherited=inherited_result, prior=prior,
                  contrasts=contrasts,
                  contrast_replays=contrast_replays,
                  r102=r102, claims=claims)
    digest = verifier.sha(result)
    if digest != EXPECTED_DIGEST:
        raise ValueError('inherited result digest mismatch')
    return digest
