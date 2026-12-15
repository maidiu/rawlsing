"""Same current native food/ordinary trial qualification, one-call indexes."""
import unittest,itertools
from copy import deepcopy
from um_sorok_organism.types import stable_id
from modern_generation_port_r28 import (text,FOOD_SOURCE_ALTERNATIVES,FOOD_SOURCE_VALUES,
    current_food_source_options,current_ordinary_course_trials)

def previous_food(packet,actor,rows):
    """Match a native material refinement, not a new appetitive or stock model.
    Refined rows are in the actual planning roster, whereas situated
    candidate_actions retains the underlying project course.
    """
    from um_sorok_organism.types import stable_id
    a=packet.get("accessible",{});s=packet.get("situated",{})
    clock=a.get("world_clock")
    if (packet.get("actor",{}).get("id")!=actor or a.get("actor")!=actor
            or s.get("actor")!=actor or type(clock) is not int or s.get("clock")!=clock):return []
    def alternatives(options):
        return [q for o in options if type(o) is dict for q in o.get("practical_alternatives",[]) if type(q) is dict]
    flat=packet.get("practical_options",[])
    nested=alternatives(packet.get("options",[]));base=alternatives(s.get("candidate_actions",[]))
    out=[]
    for q in rows:
        spec=FOOD_SOURCE_ALTERNATIVES.get(q.get("operation"))
        if spec is None:continue
        field,grounds,prefix=spec;source=q.get(field);ref=q.get("source_base_option_ref")
        if (source not in FOOD_SOURCE_VALUES or q.get("grounds_status")!=grounds
                or q.get("actor")!=actor or q.get("as_of_clock")!=clock or not text(ref,512)):continue
        originals=[x for x in base if x.get("option_id")==ref]
        if len(originals)!=1:continue
        original=originals[0]
        if (original.get("actor")!=actor or original.get("as_of_clock")!=clock
                or original.get("operation")!=q["operation"]
                or original.get("project_id")!=q.get("project_id")
                or original.get("world_request")!=q.get("world_request")
                or original.get("grounds_status")!=q.get("source_base_grounds_status")):continue
        request=q.get("world_request",{});target=request.get("addressed_party_ref")
        basis={"base":ref,"actor":actor,"clock":clock,"source":source}
        if q["operation"]=="EAT":
            if packet.get("requesting_actor") is not None or target is not None or request.get("material_object_ref") is not None:continue
        else:
            if not text(target,512) or target==actor or (packet.get("requesting_actor") not in (None,target)):continue
            if not any(c.get("kind")=="coactor_present" and c.get("source_actor")==target for c in a.get("cues",[]) if type(c) is dict):continue
            basis["recipient"]=target
        ident=q.get("option_id")
        if ident!=stable_id(prefix,basis):continue
        if all([x for x in roster if type(x) is dict and x.get("option_id")==ident]==[q] for roster in (flat,nested)):out.append(q)
    return out


def previous_trial(packet,actor,rows):
    """Qualify one currently issued unaddressed ordinary-course trial.

    A future policy can name its hypothesized difference, not invent the end
    or trial identity. Native world-backed standing and the actual trial
    admission remain the owner of those identities and their effects.
    """
    from um_sorok_organism.types import stable_id
    a=packet.get("accessible",{});s=packet.get("situated",{});clock=a.get("world_clock")
    if (packet.get("actor",{}).get("id")!=actor or a.get("actor")!=actor or s.get("actor")!=actor
            or type(clock) is not int or s.get("clock")!=clock or packet.get("requesting_actor") is not None):return []
    flat=packet.get("possible_end_trials",[])
    nested=[t for o in packet.get("options",[]) if type(o) is dict for t in o.get("possible_end_trials",[]) if type(t) is dict]
    out=[]
    for q in rows:
        if (type(q) is not dict or q.get("actor")!=actor or q.get("as_of_clock")!=clock
                or q.get("operation") not in ("PRACTICE","SING") or not text(q.get("ordinary_course_basis_ref"),512)
                or not text(q.get("possible_end_ref"),512) or not text(q.get("origin_event"),512)
                or not text(q.get("origin_experience_ref"),512) or q.get("functional_bridge_ref") is not None
                or q.get("actor_project_ref") is not None or q.get("source_qualified_addressee_ref") is not None
                or q.get("source_material_object_ref") is not None or q.get("not_acquired_durable_motive") is not True):continue
        ident=stable_id("end_trial",{"actor":actor,"clock":clock,"possible_end":q["possible_end_ref"],
                                   "operation":q["operation"],"functional_bridge":None})
        if q.get("trial_id")!=ident:continue
        if all([x for x in roster if type(x) is dict and x.get("trial_id")==ident]==[q] for roster in (flat,nested)):out.append(q)
    return out



class CountedList(list):
    def __init__(self,rows):
        super().__init__(rows);self.reads=0
    def __iter__(self):
        for row in super().__iter__():
            self.reads+=1
            yield row

def packet():
    return {"actor":{"id":"a"},"accessible":{"actor":"a","world_clock":9,"cues":[]},
        "situated":{"actor":"a","clock":9,"candidate_actions":[]},"options":[],
        "practical_options":[],"possible_end_trials":[]}

def food_fixture(n,operation):
    p=packet();base=[];rows=[]
    for i in range(n):
        field,ground,prefix=FOOD_SOURCE_ALTERNATIVES[operation]
        ref="base-"+str(i);target=None if operation=="EAT" else "b-"+str(i)
        w={"operation":operation,"addressed_party_ref":target,"material_object_ref":None}
        q={"option_id":ref,"actor":"a","as_of_clock":9,"operation":operation,"project_id":None,
           "world_request":w,"grounds_status":"native-base"}
        b={"base":ref,"actor":"a","clock":9,"source":"SHARED_SITE_FOOD"}
        if target is not None:
            b["recipient"]=target;p["accessible"]["cues"].append({"kind":"coactor_present","source_actor":target})
        row={**q,"option_id":stable_id(prefix,b),"grounds_status":ground,field:"SHARED_SITE_FOOD",
             "source_base_option_ref":ref,"source_base_grounds_status":"native-base"}
        base.append(q);rows.append(row)
    p["situated"]["candidate_actions"]=[{"action":operation,"practical_alternatives":deepcopy(base)}]
    p["options"]=[{"action":operation,"practical_alternatives":deepcopy(rows)}]
    p["practical_options"]=deepcopy(rows)
    return p,rows

def trial_fixture(n):
    p=packet();rows=[]
    for i in range(n):
        end="end-"+str(i);op="SING" if i%2 else "PRACTICE"
        row={"actor":"a","as_of_clock":9,"operation":op,"ordinary_course_basis_ref":"course-"+str(i),
             "possible_end_ref":end,"origin_event":"ev","origin_experience_ref":"exp",
             "not_acquired_durable_motive":True,
             "trial_id":stable_id("end_trial",{"actor":"a","clock":9,"possible_end":end,
                                             "operation":op,"functional_bridge":None})}
        rows.append(row)
    p["possible_end_trials"]=deepcopy(rows)
    p["options"]=[{"action":op,"possible_end_trials":[deepcopy(r) for r in rows if r["operation"]==op]}
                  for op in ("SING","PRACTICE")]
    return p,rows

class MaterialTrialIndexEconomy(unittest.TestCase):
    def test_differential_and_duplicate_refusal(self):
        for size,op in itertools.product((0,1,3,32),("EAT","FEED","TRIAL")):
            p,rows=trial_fixture(size) if op=="TRIAL" else food_fixture(size,op)
            old,new=(previous_trial,current_ordinary_course_trials) if op=="TRIAL" else (previous_food,current_food_source_options)
            for cut in ("valid","duplicate_flat","duplicate_nested","foreign","stale","reverse","duplicate_candidates"):
                q=deepcopy(p);rs=deepcopy(rows)
                key="possible_end_trials" if op=="TRIAL" else "practical_options"
                nested="possible_end_trials" if op=="TRIAL" else "practical_alternatives"
                if rows:
                    if cut=="duplicate_flat":q[key].append(deepcopy(rows[0]))
                    elif cut=="duplicate_nested":
                        row=next(o for o in q["options"] if o[nested]);row[nested].append(deepcopy(row[nested][0]))
                    elif cut=="foreign":rs[0]["actor"]="foreign"
                    elif cut=="stale":rs[0]["as_of_clock"]=8
                    elif cut=="reverse":rs.reverse()
                    elif cut=="duplicate_candidates":rs.append(deepcopy(rs[0]))
                before=deepcopy(q)
                self.assertEqual(new(q,"a",rs),old(q,"a",rs))
                self.assertEqual(q,before)
                if cut=="valid":self.assertEqual(new(q,"a",rs),rs)
    def test_exact_flat_roster_read_economy(self):
        for op in ("EAT","FEED","TRIAL"):
            p,rows=trial_fixture(64) if op=="TRIAL" else food_fixture(64,op)
            old,new=(previous_trial,current_ordinary_course_trials) if op=="TRIAL" else (previous_food,current_food_source_options)
            key="possible_end_trials" if op=="TRIAL" else "practical_options"
            p[key]=CountedList(p[key]);self.assertEqual(old(p,"a",rows),rows);before=p[key].reads
            p[key].reads=0;self.assertEqual(new(p,"a",rows),rows);after=p[key].reads
            self.assertEqual((before,after),(4096,64))
            print("IE_MATERIAL_TRIAL_FLAT_READS",op,before,after,flush=True)
