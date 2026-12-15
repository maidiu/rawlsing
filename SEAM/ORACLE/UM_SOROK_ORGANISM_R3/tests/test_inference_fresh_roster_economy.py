"""Exact local roster-read economy, not new selection psychology."""
import unittest
from copy import deepcopy
from modern_generation_port_r28 import fresh_own_courses,text

# The immediate predecessor's actual logic, retained as a differential oracle.
def old_fresh_own_courses(packet,actor,rows,*,project_required=False):
    """Existing native flat/nested/situated agreement, shared by typed guards."""
    if packet.get("requesting_actor") is not None or packet.get("actor",{}).get("id")!=actor:return []
    access=packet.get("accessible",{});situated=packet.get("situated",{})
    clock=access.get("world_clock");location=access.get("location")
    if (type(clock) is not int or access.get("actor")!=actor or situated.get("actor")!=actor
            or situated.get("clock")!=clock or not text(location,512)):return []
    flat=packet.get("practical_options",[]);currents=situated.get("currents",[])
    if not isinstance(flat,list) or not isinstance(currents,list):return []
    def exact_row(roster,q):
        found=[a for o in roster if isinstance(o,dict) for a in o.get("practical_alternatives",[])
               if isinstance(a,dict) and a.get("option_id")==q["option_id"]]
        return len(found)==1 and found[0]==q
    out=[]
    for q in rows:
        if (q.get("actor")!=actor or q.get("as_of_clock")!=clock or (project_required and not text(q.get("project_id"),512))
                or not text(q.get("option_id"),512) or not text(q.get("operation"),80)):continue
        same=[a for a in flat if isinstance(a,dict) and a.get("option_id")==q["option_id"]]
        if (len(same)!=1 or same[0]!=q or not exact_row(packet.get("options",[]),q)
                or not exact_row(situated.get("candidate_actions",[]),q)):continue
        out.append(q)
    return out



class CountedRow(dict):
    reads=0
    def get(self,key,*a):
        if key=="option_id":type(self).reads+=1
        return super().get(key,*a)

def specimen(n=256):
    flat=[{"actor":"a","as_of_clock":4,"option_id":"q"+str(i),"operation":"MOVE",
           "project_id":"p" if i%2 else None,"basis":{"a":[i]}} for i in range(n)]
    def rows():return [{"action":"MOVE","practical_alternatives":[CountedRow(deepcopy(q)) for q in flat]}]
    return {"actor":{"id":"a"},"accessible":{"actor":"a","world_clock":4,"location":"home"},
            "situated":{"actor":"a","clock":4,"currents":[],"candidate_actions":rows()},
            "options":rows(),"practical_options":[CountedRow(deepcopy(q)) for q in flat]}

class FreshRosterEconomy(unittest.TestCase):
    def test_many_exact_rows_and_actual_lookup_count(self):
        p=specimen();candidates=[dict(q) for q in p["practical_options"][::4]]
        CountedRow.reads=0
        old=old_fresh_own_courses(p,"a",candidates);baseline=CountedRow.reads
        CountedRow.reads=0
        new=fresh_own_courses(p,"a",candidates);actual=CountedRow.reads
        self.assertEqual(new,old);self.assertEqual(len(new),64)
        self.assertEqual(baseline,3*256*64);self.assertEqual(actual,3*256)
        print("IE_FRESH_ROSTER_READS",baseline,actual,flush=True)
    def test_differential_duplicate_cut_mutation_and_small_rosters(self):
        base=specimen(16)
        for cut in ("none","flat_duplicate","nested_duplicate","situated_duplicate","foreign","clock","request",
                    "mismatched_flat","mismatched_nested","mismatched_situated","malformed_id","project"):
            p=deepcopy(base);candidates=[dict(q) for q in p["practical_options"]]
            f=p["practical_options"];n=p["options"][0]["practical_alternatives"]
            s=p["situated"]["candidate_actions"][0]["practical_alternatives"]
            if cut=="flat_duplicate":f.append(deepcopy(f[0]))
            elif cut=="nested_duplicate":n.append(deepcopy(n[0]))
            elif cut=="situated_duplicate":s.append(deepcopy(s[0]))
            elif cut=="foreign":p["accessible"]["actor"]="b"
            elif cut=="clock":p["situated"]["clock"]=5
            elif cut=="request":p["requesting_actor"]="b"
            elif cut=="mismatched_flat":f[0]["basis"]={"a":[-1]}
            elif cut=="mismatched_nested":n[0]["basis"]={"a":[-1]}
            elif cut=="mismatched_situated":s[0]["basis"]={"a":[-1]}
            elif cut=="malformed_id":n.append({"option_id":["q0"]})
            for rows in ([],candidates[:1],candidates[:1]*3,candidates,candidates[::-1]+candidates[:2]):
                self.assertEqual(fresh_own_courses(p,"a",rows,project_required=cut=="project"),
                    old_fresh_own_courses(p,"a",rows,project_required=cut=="project"),(cut,len(rows)))
        p=specimen(4);rows=[dict(q) for q in p["practical_options"]]
        self.assertEqual(fresh_own_courses(p,"a",rows),rows)
        p["options"][0]["practical_alternatives"].pop(0)
        self.assertEqual(fresh_own_courses(p,"a",rows),rows[1:])

    def test_runtime_issued_pair_scope_reuses_linear_reader(self):
        p=specimen(256);candidates=[dict(q) for q in p["practical_options"][::4]]
        CountedRow.reads=0
        self.assertEqual(fresh_own_courses(p,"a",candidates,runtime_issued_only=True),candidates)
        self.assertEqual(CountedRow.reads,2*256)
        p["situated"]["candidate_actions"]=[]
        self.assertEqual(fresh_own_courses(p,"a",candidates),[])
        self.assertEqual(fresh_own_courses(p,"a",candidates,runtime_issued_only=True),candidates)
        p["options"][0]["practical_alternatives"].append(deepcopy(candidates[0]))
        self.assertEqual(fresh_own_courses(p,"a",candidates,runtime_issued_only=True),candidates[1:])
        p["practical_options"]=[q for q in p["practical_options"] if q["option_id"]!=candidates[1]["option_id"]]
        self.assertEqual(fresh_own_courses(p,"a",candidates,runtime_issued_only=True),candidates[2:])
