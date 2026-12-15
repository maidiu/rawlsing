"""Provisional recurrence evidence, not an acquired personality organizer."""
from collections import Counter, defaultdict
from copy import deepcopy
import json


def _key(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def _text(x):
    return type(x) is str and bool(x.strip())


def _valid(row, actor, clock):
    if type(row) is not dict or row.get('actor') != actor:
        return False
    if not all(_text(row.get(k)) for k in ('event_ref', 'experience_ref', 'episode_ref', 'episode_digest', 'location', 'operation')):
        return False
    if type(row.get('clock')) is not int or not 0 <= row['clock'] <= clock:
        return False
    company = row.get('perceived_company')
    if type(company) is not list or not all(_text(q) and q != actor for q in company) or company != sorted(set(company)):
        return False
    sources = row.get('sources')
    if type(sources) is not list or not 1 <= len(sources) <= 2:
        return False
    if any(type(s) is not dict or s.get('family') not in ('PRESSURE', 'COACTIVATION')
           or not _text(s.get('receipt_ref')) or not _text(s.get('receipt_digest'))
           or type(s.get('configuration')) is not list or not s['configuration']
           for s in sources):
        return False
    return len({s['family'] for s in sources}) == len(sources)


def configuration(row):
    # Receipt identity and changing head digest remain in evidence, not in the
    # comparison key. The producer supplies exact source-lineage/state tuples.
    return sorted([{'family': s['family'], 'configuration': deepcopy(s['configuration'])}
                   for s in row['sources']], key=lambda s: s['family'])


def recurrent_context(rows, actor, current_event, clock, *, min_span=8):
    """One bounded local comparison, using already qualified receipt rows.

    Not causal or complete history; no recurrence threshold is a human law.
    A different qualified configuration is a contrast, not proof of inhibition
    or absence of an unrecorded form. No missing-receipt negative is created.
    """
    if not _text(actor) or not _text(current_event) or type(clock) is not int or type(min_span) is not int or min_span < 1:
        return []
    raw = [r for r in rows if type(r) is dict and r.get('actor') == actor]
    event_counts = Counter(r.get('event_ref') for r in raw if _text(r.get('event_ref')))
    episode_counts = Counter(r.get('episode_ref') for r in raw if _text(r.get('episode_ref')))
    clock_counts = Counter(r.get('clock') for r in raw if type(r.get('clock')) is int)
    valid = [r for r in raw if _valid(r, actor, clock)
             and event_counts[r['event_ref']] == episode_counts[r['episode_ref']] == clock_counts[r['clock']] == 1]
    current = next((r for r in valid if r['event_ref'] == current_event and r['clock'] == clock), None)
    if current is None:
        return []
    scope = (current['location'], current['operation'], current['perceived_company'])
    local = sorted([r for r in valid if (r['location'], r['operation'], r['perceived_company']) == scope],
                   key=lambda r: r['clock'])
    prior = [r for r in local if r['clock'] < clock]
    groups = defaultdict(list)
    for row in prior:
        groups[_key(configuration(row))].append(row)
    current_key = _key(configuration(current))
    candidates = [(k, group) for k, group in groups.items() if len(group) >= 3
                  and group[-1]['clock'] - group[0]['clock'] >= min_span]
    # Recent support, not highest count, determines bounded exposure. A
    # currently matching pattern is not preferred over a real contrast.
    candidates.sort(key=lambda item: (-item[1][-1]['clock'], item[0]))
    out = []
    for key, group in candidates[:2]:
        # Keep earliest and latest support, plus up to two recent interior
        # events; do not manufacture a comprehensive frequency estimate.
        selected = [group[0], *group[max(1, len(group)-3):]]
        contrast = [r for r in prior if _key(configuration(r)) != key][-2:]
        out.append({'actor': actor, 'as_of_clock': clock,
                    'location': scope[0], 'operation': scope[1], 'perceived_company': deepcopy(scope[2]),
                    'recurring_configuration': configuration(group[0]),
                    'prior_support': deepcopy(selected), 'prior_qualified_contrasts': deepcopy(contrast),
                    'current_receipt': deepcopy(current), 'current_matches': current_key == key,
                    'sampled_prior_support_count': len(group),
                    'not_causal_or_exhaustive': True,
                    'proposal_context_only_no_new_current_or_type': True})
    return out


def recurrence_across_perceived_company(rows, actor, current_event, clock, *, min_span=8):
    """Compare one exact organization in two actually received company fields.

    Each field requires two prior qualified occurrences, plus a current match.
    No disappearance or equivalence of people, no cross-site generalization,
    no inference from missing events. Each support retains its own company.
    """
    if not _text(actor) or not _text(current_event) or type(clock) is not int or type(min_span) is not int or min_span < 1:
        return []
    raw = [r for r in rows if type(r) is dict and r.get('actor') == actor]
    event_counts = Counter(r.get('event_ref') for r in raw if _text(r.get('event_ref')))
    episode_counts = Counter(r.get('episode_ref') for r in raw if _text(r.get('episode_ref')))
    clock_counts = Counter(r.get('clock') for r in raw if type(r.get('clock')) is int)
    valid = [r for r in raw if _valid(r, actor, clock)
             and event_counts[r['event_ref']] == episode_counts[r['episode_ref']] == clock_counts[r['clock']] == 1]
    current = next((r for r in valid if r['event_ref'] == current_event and r['clock'] == clock), None)
    if current is None:
        return []
    scope = (current['location'], current['operation'])
    key = _key(configuration(current))
    prior = sorted([r for r in valid if r['clock'] < clock and (r['location'], r['operation']) == scope],
                   key=lambda r: r['clock'])
    matching = defaultdict(list)
    for row in prior:
        if _key(configuration(row)) == key:
            matching[tuple(row['perceived_company'])].append(row)
    here = tuple(current['perceived_company'])
    if len(matching.get(here, [])) < 2:
        return []
    other_fields = sorted((k for k,v in matching.items() if k != here and len(v) >= 2),
                          key=lambda k: (-matching[k][-1]['clock'], k))
    for other in other_fields:
        groups = (matching[here], matching[other])
        selected = sorted([r for group in groups for r in (group[0], group[-1])],
                          key=lambda r: r['clock'])
        if selected[-1]['clock'] - selected[0]['clock'] < min_span:
            continue
        contrast = [r for r in prior if tuple(r['perceived_company']) in (here,other)
                    and _key(configuration(r)) != key][-2:]
        return [{'actor': actor, 'as_of_clock': clock, 'location': scope[0], 'operation': scope[1],
                 'perceived_company': list(here),
                 'company_variation': {'company_fields': [list(here), list(other)],
                    'sampled_matching_counts': [len(g) for g in groups],
                    'not_interchangeability_or_generalized_social_meaning': True},
                 'recurring_configuration': configuration(current), 'prior_support': deepcopy(selected),
                 'prior_qualified_contrasts': deepcopy(contrast), 'current_receipt': deepcopy(current),
                 'current_matches': True, 'sampled_prior_support_count': sum(map(len, groups)),
                 'not_causal_or_exhaustive': True, 'proposal_context_only_no_new_current_or_type': True}]
    return []


def attach_recurrence_context(packet, hypotheses, *, raw_cap=128000):
    """Optional enrichment must never push an existing request over its cap."""
    old = packet.get('historical_psychodynamic_context')
    if not hypotheses or type(old) is not dict or 'qualified_local_recurrence_hypotheses' in old:
        return packet
    candidate = {**packet, 'historical_psychodynamic_context': {
        **old, 'qualified_local_recurrence_hypotheses': hypotheses}}
    return candidate if len(_key(candidate).encode('utf-8')) <= raw_cap else packet
