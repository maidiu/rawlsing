"""Recruit scoped structural comparison into the existing C170 proposal path.

No new mechanism solver or material history engine. B163/C178 own comparison;
C170 owns new edits; C173 owns continuation. A contradiction motivates inquiry,
not a compulsory transformation, actual event or authority.
"""
from dataclasses import dataclass
import json
from C115_BECOMING_FORMATIONS import require, episode_id
from C178_STRUCTURAL_MATERIAL_COMPARISON import Comparison, compare


@dataclass(frozen=True)
class StructuralContext:
    parent_id: str
    field_scope: tuple
    record: object
    planned: object
    comparison: Comparison
    warrant: str
    examples: int=4


def context(parent,field,fabric,history,structural,*,admitted):
    from C193_TEMPORAL_FORMATION_CONTEXT import TemporalContext, context as temporal_context
    if type(structural) is TemporalContext:
        return temporal_context(parent,field,fabric,history,structural,admitted=admitted)
    from C197_COMPARATIVE_FORMATION_CONTEXT import ComparativeContext, context as comparative_context
    if type(structural) is ComparativeContext:
        return comparative_context(parent,field,fabric,history,structural,admitted=admitted)
    from C200_COLLECTIVE_FORMATION_CONTEXT import PowerContext, context as power_context
    if type(structural) is PowerContext:
        return power_context(parent,field,fabric,history,structural,admitted=admitted)
    from C201_COMPOUND_FORMATION_CONTEXT import CompoundContext, context as compound_context
    if type(structural) is CompoundContext:
        return compound_context(parent,field,fabric,history,structural,admitted=admitted)
    require(type(admitted) is tuple and type(structural) is StructuralContext and structural in admitted
            and structural.parent_id==episode_id(parent) and structural.field_scope==parent.scope==field.scope
            and history is not None and history in admitted and structural.record in admitted
            and structural.planned in admitted and type(structural.comparison) is Comparison
            and structural.comparison in admitted and type(structural.warrant) is str
            and 0<len(structural.warrant.strip())<=3000 and type(structural.examples) is int
            and 1<=structural.examples<=32 and structural.record.snapshot==fabric.snapshot_digest,
            'unadmitted or stale structural material context')
    require(all(b.demand.history==history for b in structural.comparison.bindings),
            'structural comparison does not concern this conditional history')
    report=compare(structural.planned,structural.record,fabric,structural.comparison,
                   scientific_admitted=admitted,admitted=admitted)
    matches=tuple(c for c in report['cases'] if c['episode']==structural.parent_id)
    require(len(matches)==1 and matches[0]['history'][0]==parent,
            'structural comparison lacks exact terminal episode')
    case=matches[0]
    e=structural.examples
    cells=[]
    bindings={(b.experiment,b.probe):b for b in structural.comparison.bindings}
    for i,j,value,status in case['cells']:
        experiment=structural.planned.design.experiments[i]
        probe=experiment.probes[j]
        b=bindings[experiment.key,probe]
        cells.append(dict(experiment=experiment.key,setting=experiment.setting,probe=probe,
            bearer=b.demand.bearer,activities=b.demand.activities,withdrawn=b.demand.withdrawn,
            mapping_warrant=b.warrant,modeled_value=value,material_status=status))
    rivals=[]
    for name,status,n,m,rows in case['rivals']:
        rivals.append(dict(name=name,status=status,predicted_vector_count=n,matching_vector_count=m,
                           matching_examples=rows[:e],matching_omitted=max(0,len(rows)-e)))
    return dict(grade='STRUCTURAL_MODEL_COMPARISON_CONTEXT_NOT_CAUSAL_IDENTIFICATION',
        record=structural.record.identity,plan=structural.planned.identity,
        evidence_snapshot=structural.record.snapshot,probe_labels=structural.record.probe_labels,
        mechanisms=json.loads(structural.record.packet),comparison_warrant=structural.comparison.warrant,
        context_warrant=structural.warrant,comparison_state=report['state'],
        parent=structural.parent_id,cells=tuple(cells),rivals=tuple(rivals),
        sibling_episodes=tuple(c['episode'] for c in report['cases'] if c['episode']!=structural.parent_id),
        material_challenges=case['history'][1],recipe_challenges=case['history'][2],
        historical_uncertainty=case['history'][3])
