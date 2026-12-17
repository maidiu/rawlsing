"""Actual Study.pursue_semantic_science forwards real retained semantic inquiry."""
import json
from dataclasses import replace

import pytest

from mastra.families import Held
from rawlsing_next.pre553_issued_workload import WorkloadAdmissionError
from test_D55_ACTUAL_STUDY_TRANSFER import sources


def packet(signal, states):
    def rival(name, value):
        return dict(name=name, account="Alternative mechanism " + name,
                    grounds=[signal["id"]],
                    unmeasured=["independent institutional relation"],
                    claims=[dict(event=dict(axes=[signal["scope"][0]], cells=[[value]]),
                                 given=dict(axes=[], cells=[[]]),
                                 lo="3/4", hi="1", min_n=1)])
    return dict(reason="Separate rival predictions",
                rivals=[rival("first", states[0]), rival("second", states[1])])


def test_actual_study_semantic_science_method_and_revocation(tmp_path):
    first, _, _ = sources(tmp_path)
    s, p, d = first
    prompts = []

    def proposer(raw):
        x = json.loads(raw)
        prompts.append(x)
        signal = x["configurations"][0]
        axis = signal["scope"][0]
        return json.dumps(packet(signal, x["roles"][axis]["states"]))

    result = s.pursue_semantic_science(proposer, rounds=3, scan_budget=8)
    assert len(result["history"]) == 3
    assert result["stop"] == "ROUND_LIMIT"
    assert sum(row["origin"]["attempted"] for row in result["history"]) == 24
    assert all(row["origin"]["remaining"] > 0 for row in result["history"])
    assert prompts[1]["previous_dispositions"]
    assert all(a["grade"] == "OBSERVED_FULL_CASE_DESCRIPTIVE_ONLY" and a["observed_n"] == 16
               and a["request"] is None for row in result["history"]
               for a in (row["assessment"],))
    assert s.calls == 0
    resolver = s.acquired[0]._resolver
    resolver.record = replace(resolver.record, currentness="REVOKED")
    with pytest.raises((Held, WorkloadAdmissionError)):
        s.pursue_semantic_science(proposer, rounds=1, scan_budget=8)
