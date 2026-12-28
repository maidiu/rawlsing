import pytest

from rawlsing_next import _pre553_country_preparation as prep
from rawlsing_next._pre553_country_preparation import CountryPreparationPin, _abi, _pin_abi_valid
from rawlsing_next.pre553_source_mapping_metadata import (
    _historical_1476_response_state_from_label,
    _historical_1476_semantic_state_from_exact_label,
    _response_state_from_label,
    _semantic_state_from_exact_label,
)

EXPECTED_1476_RT05_TO_RT07_ABI = "2f8a1130d62bb0c0567952a17778b60d9fa6ee1e936166faef1cf232b66aaa05"
EXPECTED_1527_CONVERGED_ABI = "1080e78b4b2faca91b75c5d1e465ffc358ea42c713e6cf807fb169c6df626432"


def test_rt07_preserves_rt05_rt06_owner_abi_invariance():
    # Three-way #1476/#1532 [R] x #1527+RVB-05 [C] ABI crosswalk verification (Astra C1 / D5):
    assert _abi() == EXPECTED_1527_CONVERGED_ABI
    projected_1476_rt07_abi = _abi(
        _override_self_sha256=prep._RT05_PREPARATION_FILE_SHA256,
        _project_1476_peers=True,
    )
    assert projected_1476_rt07_abi == EXPECTED_1476_RT05_TO_RT07_ABI
    sample_rt07_pin = CountryPreparationPin(
        artifact_sha256="a" * 64,
        artifact_bytes=165 * 1024**2,
        facade_key="fk",
        release_identity="ri",
        owner_abi=EXPECTED_1476_RT05_TO_RT07_ABI,
        routing_proof="b" * 64,
    )
    assert _pin_abi_valid(sample_rt07_pin) is True


def test_rt07_historical_accepted_objects_precedence_guard():
    assert _historical_1476_response_state_from_label("Missing; Not available") == "NOT_ASKED"
    assert (
        _historical_1476_semantic_state_from_exact_label(
            "Missing; Not available", declared_missing=True
        )[0]
        == "NOT_ASKED"
    )
    assert _historical_1476_response_state_from_label("No answer; Refused") == "MISSING"
    assert (
        _historical_1476_semantic_state_from_exact_label(
            "No answer; Refused", declared_missing=True
        )[0]
        == "MISSING"
    )
    # Continuing active_records rules remain intact under RT03/RT04/RT07
    assert _response_state_from_label("Missing; Not available") == "MISSING"
    assert _response_state_from_label("No answer; Refused") == "REFUSAL"


@pytest.mark.parametrize(
    "label",
    [
        "9. declined to answer",
        "99. declined to answer",
        "99999. declined to answer.",
        "Decline to answer",
        "decline to answer",
        "Decline to answer [INTERVIEWER: DO NOT READ]",
        "Declined to respond",
        "decline to respond",
    ],
)
def test_rt07_declined_to_answer_promotes_to_refusal(label: str):
    assert _response_state_from_label(label) == "REFUSAL"
    assert _semantic_state_from_exact_label(label, declared_missing=False)[0] == "REFUSAL"
    assert _semantic_state_from_exact_label(label, declared_missing=True)[0] == "REFUSAL"


@pytest.mark.parametrize(
    "label",
    [
        "Decline",
        "Is decline",
        "Is in decline",
        "Decline a lot",
        "Slightly decline",
        "Declined a little",
        "Declined a lot",
        "3 = Is in decline",
    ],
)
def test_rt07_substantive_decline_labels_do_not_false_positive(label: str):
    assert _response_state_from_label(label) == "SUBSTANTIVE_RESPONSE"
