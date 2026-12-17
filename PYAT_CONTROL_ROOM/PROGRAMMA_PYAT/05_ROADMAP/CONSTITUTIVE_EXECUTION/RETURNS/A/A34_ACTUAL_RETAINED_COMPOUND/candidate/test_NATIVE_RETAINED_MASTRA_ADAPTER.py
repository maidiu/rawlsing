"""Generated retained product -> native-to-MASTRA Study/recipient adapter court."""
import pytest
from B08_ECONOMY_FIXTURE import acquire, issue_followup
from mastra.inquiry import Reading
from mastra.families import Held
from rawlsing_next.pre553_empirical_objects import canonical_json, exact_ref
from NATIVE_RETAINED_MASTRA_ADAPTER import (
    NativeRetainedAdapterError, QualifiedAxis, RecruitedScientificStudy,
    recruit_scientific_study, resolve_recipient_owner, serve_qualified_intelligence,
)


def fixture(tmp_path):
    e = acquire(tmp_path, "ALIGNED")
    basis = e["menu"]["entitlement"]["question"].query_ref
    meanings = {"X": "resources", "W": "credentials", "Y": "priority", "Z": "membership",
                "P": "property", "Q": "redistribution", "A": "authority", "B": "obedience"}
    quals = tuple(
        QualifiedAxis(
            name, e["refs"][name],
            Reading(meaning, (name,), "test-1", frozenset([canonical_json("1")]),
                    "" if name in "XW" else "fixture affirmative",
                    frozenset([canonical_json("0")])),
            "qualification:" + name, "generated source semantic warrant",
        )
        for name, meaning in meanings.items()
    )
    return e, basis, quals


def test_recruited_study_and_recipient_preserve_native_product_and_scope(tmp_path):
    e, basis, quals = fixture(tmp_path)
    recruited = recruit_scientific_study(e["cold"], basis, quals, positions=("X", "W"))
    assert type(recruited) is RecruitedScientificStudy
    assert recruited.source_scope == "TEST_ONLY_SOURCEFREE"
    assert recruited.basis_read.observation_scope.ref
    audit = recruited.audit_record()
    assert audit["product_root"] == e["cold"]._question_root()
    assert tuple(row["name"] for row in audit["axes"]) == tuple(e["refs"])
    assert "NO_AGGREGATE_DISPLAY_PREIMAGE" in audit["limits"]
    s = recruited.study
    s.learn(("X", "W", "Y", "Z"))
    s.learn(("X", "W", "P", "Q"))
    trail, _ = s.explore(issuer=lambda axes: issue_followup(e, targets=axes)[0], budget=1)
    finding = trail[0][1]
    owner, query = resolve_recipient_owner(recruited, finding)
    assert owner._question_root() == recruited.product._question_root() or owner in s.acquired
    assert query is not None
    served = serve_qualified_intelligence(
        recruited, finding, method="fixture-transport",
        operation=lambda study, finding: {"rate": str(finding.rate),
                                         "disposition": finding.disposition},
    )
    assert served.finding_receipt_ref == exact_ref(finding.receipt.ref)
    assert served.payload["rate"] in ("0", "1")
    assert "NO_EXPORT_AUTHORITY" in served.limits
    assert served.audit_record()["source_access"] == "DENY"


def test_adapter_refuses_unqualified_axes_and_non_native_basis(tmp_path):
    e, basis, quals = fixture(tmp_path)
    with pytest.raises(NativeRetainedAdapterError):
        recruit_scientific_study(e["cold"], basis, ())
    duplicate = (quals[0], QualifiedAxis(
        quals[0].name, exact_ref(quals[0].ref), quals[0].reading,
        "qualification:duplicate", "duplicate generated",
    ))
    with pytest.raises(NativeRetainedAdapterError):
        recruit_scientific_study(e["cold"], basis, duplicate)
    with pytest.raises(NativeRetainedAdapterError):
        recruit_scientific_study(e["cold"], basis, (QualifiedAxis(
            "missing", exact_ref(e["record"].decision_ref), quals[0].reading,
            "qualification:missing", "missing generated",
        ),))
    with pytest.raises(Exception):
        recruit_scientific_study(e["cold"], exact_ref(e["record"].decision_ref), quals)
    with pytest.raises((NativeRetainedAdapterError, ValueError)):
        QualifiedAxis(
            "X", e["refs"]["X"], Reading("", ("X",), "", frozenset(), "", frozenset()),
            "qualification:bad", "bad generated",
        )
