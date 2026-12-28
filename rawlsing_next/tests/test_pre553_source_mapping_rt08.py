"""Sourcefree unit tests for RT08 Afrobarometer & Asian Barometer 6-wave guards."""
from rawlsing_next import pre553_source_mapping_metadata as p553
from rawlsing_next._pre553_country_preparation import _abi


def test_rt08_abi_invariant():
    assert _abi() == "2f8a1130d62bb0c0567952a17778b60d9fa6ee1e936166faef1cf232b66aaa05"


def test_rt08_afro_asian_substantive_false_positive_guards():
    substantive_cases = [
        "Agnostic(Do not know if there is a God)",
        "Agnostic (Do not know if there is a God)",
        "I don't know how to get the vaccine",
        "Don't know how taxes will be used",
        "They don't know how money will be used",
        "Ignorance, don't know how to pay or don't understand need to pay",
        "Don't know how to report / ignorance",
        "Don't know much about their political views",
        "Criminal unknown / lack of suspect",
        "Refusal to pay",
        "Issues concerning the decline of birthrate and the increase of the aging population",
    ]
    for label in substantive_cases:
        assert p553._response_state_from_label(label) == "SUBSTANTIVE_RESPONSE", label


def test_rt08_missing_typos_no_response_and_compound_dk_guards():
    assert p553._response_state_from_label("No Response") == "MISSING"
    assert p553._response_state_from_label("No response") == "MISSING"
    assert p553._response_state_from_label("Mising") == "MISSING"
    assert p553._response_state_from_label("Misisng") == "MISSING"
    assert p553._response_state_from_label("Mssing") == "MISSING"
    assert p553._response_state_from_label("Don't know, etc. (incl. missing, no further answer)") == "SOURCE_SPECIFIC_SPECIAL"
    assert p553._response_state_from_label("Don't know,etc. (incl. missing, no further answer)") == "SOURCE_SPECIFIC_SPECIAL"
    assert p553._response_state_from_label("Don't know/Don't understand question") == "SOURCE_SPECIFIC_SPECIAL"
    assert p553._response_state_from_label("Don't know/Don't understand") == "SOURCE_SPECIFIC_SPECIAL"
    # Standard epistemic DK qualifiers remain DK
    assert p553._response_state_from_label("Don't know / Haven't heard enough to say") == "DK"
    assert p553._response_state_from_label("Don't know/Don't Remember") == "DK"


def test_rt08_declared_missing_and_explicit_disposition_specials():
    for lbl in ("None of these", "No substance in answer", "Don't remember", "Can't remember", "No record", "INSUFFICIENT INFO"):
        state, rsn = p553._semantic_state_from_exact_label(lbl, declared_missing=True)
        assert state == "SOURCE_SPECIFIC_SPECIAL", (lbl, state, rsn)

    for lbl in ("Can't choose", "Can`t choose", "Unclassifiable/Can't choose", "Hard to say", "Can't remember", "Nothing/Can't say"):
        state, rsn = p553._semantic_state_from_exact_label(
            lbl, declared_missing=False, disposition="ELICITED_UNCERTAINTY_NOT_USER_MISSING"
        )
        assert state == "SOURCE_SPECIFIC_SPECIAL", (lbl, state, rsn)
        # Without explicit disposition, remains substantive when observed
        assert p553._explicit_literal_state(lbl, None) is None

    for lbl in (
        "Do not understand",
        "Do not understand question",
        "Do not understand the question",
        "Don't understand the question",
        "Don not understand the question",
        "Do not understand question/democracy",
        "Do not understand question /do not understand what \u2018democracy' is",
        "Don't Understand/Indifferent",
        "Can't determine",
        "Can't Determine",
        "Could not determine",
        "No further reply",
        "No further response",
    ):
        state, rsn = p553._semantic_state_from_exact_label(
            lbl, declared_missing=False, disposition="NAMED_CATEGORY_NOT_USER_MISSING"
        )
        assert state == "SOURCE_SPECIFIC_SPECIAL", (lbl, state, rsn)
        assert p553._explicit_literal_state(lbl, None) is None
