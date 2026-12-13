"""Demand-only reserve after all incumbent comparison families have issued."""
from itertools import islice


def complete_distinct_roster(rows, tail, qualified, *, search_limit=64):
    """Conserve an already useful roster exactly, including typed self objects.

    Only when fewer than two distinct occurrences remain, seek up to two new
    qualified origins. Preserve the existing count when it is already >=12;
    the final roster never exceeds the existing 52-row native family ceiling.
    A finite search miss is not evidence of inaccessible historical life.
    """
    origins = {q['memory_event_ref'] for q in rows}
    if len(origins) >= 2:
        return rows
    selected = list(rows)
    cap = min(52, max(12, len(rows)))
    for q in islice(tail, search_limit):
        origin = q['memory_event_ref']
        if origin in origins or not qualified(q):
            continue
        if len(selected) == cap:
            selected.pop()
        selected.append(q)
        origins.add(origin)
        if len(origins) >= 2:
            return selected
    return []
