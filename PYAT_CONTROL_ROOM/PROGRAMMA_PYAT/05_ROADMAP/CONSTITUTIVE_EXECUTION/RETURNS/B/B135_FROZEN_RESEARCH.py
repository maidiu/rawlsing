"""Reopen incumbent scientific rivals for a distinct material inquiry.

No new empirical owner, no material inference from attitudes. History is a
caller-supplied, integrity-checked lineage, not authenticated evidence. Live
Study re-admission and adjudication remain necessary.
"""
import json
from mastra.families import Held
from B125_SEMANTIC_ORIGINATION import read_cut, encode
from B126_SEMANTIC_CONTINUATION import _validate_history, _reopen


def reopen(study, history, *, expected_cut):
    if type(history) not in (tuple,list) or not 1 <= len(history) <= 128:
        raise Held('bounded existing scientific lineage required')
    parent = _validate_history(history)
    cut = read_cut(study)
    if cut['cut'] != expected_cut:
        raise Held('changed scientific grounds for material continuation')
    rivals, signals = _reopen(study, history[-1], cut)
    if not 2 <= len(rivals) <= 8 or not 1 <= len(signals) <= 32:
        raise Held('plural active scientific rivals and bounded original grounds required')
    if read_cut(study)['cut'] != expected_cut:
        raise Held('changed scientific grounds during reopening')
    origin = dict(kind='FROZEN_CONTINUING_RESEARCH',cut=expected_cut,
                  record_id=parent,signals=signals)
    compiled = dict(reason='Reopened operational rivals from continuing scientific inquiry',
                    rivals=rivals)
    # Detach ordinary wire values from the caller's mutable history.
    return json.loads(encode(origin)), json.loads(encode(compiled))
