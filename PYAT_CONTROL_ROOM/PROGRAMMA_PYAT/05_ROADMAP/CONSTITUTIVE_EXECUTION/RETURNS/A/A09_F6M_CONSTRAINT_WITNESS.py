"""A09 constructional reuse witness. Run with the exact historical F6M two-file
candidate and inherited generated fixtures on PYTHONPATH. No production engine,
source issuer, actual population, selected-world or historical transition claim.
"""
from fractions import Fraction as F
from copy import deepcopy
import json
import fixtures as inherited
from rawlsing_next import pre553_heterogeneous_synthesis as m


def uniform_case(*, complete=False):
    """Conserve inherited fixture identities, target, domain and mapping rules.
    New synthetic counts only: both sources have balanced complete cells.
    In partial variant neither source supplies the target minority stratum.
    """
    target,sources,policy=inherited.fixtures()
    for s in sources:
        if not complete:
            del s['strata']['minority']
        for t in s['strata'].values():
            t['eligible_n']=20;t['excluded_n']=0;t.pop('design_variance',None)
            for c in t['cells']:c.update(n=5,mass=5)
    return target,sources,policy


def run():
    # One admitted modeled target; these fixture mappings are not real grants.
    t,s,p=uniform_case();partial=m.synthesize(t,s,p);c=partial['candidate']
    assert partial['decision']=='PARTIAL_IDENTIFICATION_ONLY'
    assert c['distribution'] is None and F(c['uncovered_target_mass'])==F(1,5)
    assert sum(F(x['probability']) for x in c['covered_subprobability'])==F(4,5)
    assert m.conditional(partial,{},'employment_position')['reason']=='NO_COMPLETE_TARGET_JOINT'
    assert m.conditional(partial,{},'employment_position',use='REAL_USE')['reason']=='UNVERIFIED_OWNER_ADMISSION'
    # Event-bound arithmetic for this particular uniform fixture, not a new
    # general constraint solver or authorization to return point laws.
    event=[x for x in c['covered_subprobability'] if x['categories'][1]=='formal']
    lower=sum(F(x['probability']) for x in event);upper=lower+F(c['uncovered_target_mass'])
    assert (lower,upper)==(F(2,5),F(3,5))
    # All covered source distributions identical: source disagreement is zero.
    # Summing separate cell upper bounds double-counts the SAME unknown mass.
    cell_upper=sum(F(x['upper']) for x in c['uncertainty']['source_disagreement_and_uncovered_bounds'] if x['categories'][1]=='formal')
    assert cell_upper==F(4,5) and cell_upper>upper
    assert all(x['native_summary']==y for x,y in zip(partial['baseline'],s))
    # Acquire the missing stratum in a separate generated fixture: genuine
    # complete model now supports the point, but still no original rights.
    full=m.synthesize(*uniform_case(complete=True));f=full['candidate']
    assert full['decision']=='SYNTHETIC_CANDIDATE' and F(f['uncovered_target_mass'])==0
    point=m.conditional(full,{},'employment_position')
    assert point['state']=='SUPPORTED_MODEL' and F(point['probabilities']['formal'])==F(1,2)
    assert not point['real_use_authorized']
    # No overlap/composition review: preserve source-local evidence only.
    t,s,p=uniform_case();p['overlap_reviews']={};backoff=m.synthesize(t,s,p)
    assert backoff['decision']=='SOURCE_INDEXED_BACKOFF' and backoff['candidate'] is None
    assert len(backoff['baseline'])==2 and backoff['overlap_diagnostics']
    assert all(x['native_summary']==y for x,y in zip(backoff['baseline'],s))
    # Existing historical bound primitive, not a real target/comparator issuer.
    joint=m.complementary_binary_bounds('7/10','3/5')
    assert (F(joint['lower']),F(joint['upper']),F(joint['independence_scenario']))==(F(3,10),F(3,5),F(21,50))
    assert not joint['scenario_is_measured']
    # Hypothetical same closed population only. Repeated cross-sections do not
    # establish this premise. The two directions are coupled by net change .2.
    fwd=m.complementary_binary_bounds('3/5','3/5');rev=m.complementary_binary_bounds('2/5','2/5')
    assert (F(fwd['lower']),F(fwd['upper']))==(F(1,5),F(3,5))
    assert (F(rev['lower']),F(rev['upper']))==(0,F(2,5))
    return dict(partial_bundle_hash=partial['content_hash'],full_bundle_hash=full['content_hash'],backoff_bundle_hash=backoff['content_hash'],covered_mass='4/5',uncovered_mass='1/5',point_refusal='NO_COMPLETE_TARGET_JOINT',event_bounds=[str(lower),str(upper)],naive_sum_cell_upper=str(cell_upper),complete_model_point=point['probabilities']['formal'],backoff=backoff['decision'],joint=joint,closed_population_transition_forward=fwd,closed_population_transition_reverse=rev,scope='HISTORICAL_F6M_DETACHED_GENERATED_WITNESS_ONLY')

if __name__=='__main__':print(json.dumps(run(),indent=2,sort_keys=True))
