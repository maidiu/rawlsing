"""Exact differential of JOB121 against the previous codec, not a timing claim."""
import unittest
from unittest.mock import patch
from um_sorok_organism import inference_handoffs as m
from um_sorok_organism.types import canonical,copy

# Frozen predecessor: exact 8251eab codec, functions renamed only.
from um_sorok_organism.inference_handoffs import _issued_option_rows,_situated_reserved,_situated_n,digest
def previous_compile(packet):
    aid,wider=_issued_option_rows(packet);options=packet.get("options")
    if (aid is None or type(options) is not list or not options or _situated_reserved(packet)
            or any(type(r) is not dict or type(r.get("action")) is not str for r in options)
            or len({r["action"] for r in options})!=len(options)):
        return packet,None,0
    by_action={r["action"]:i for i,r in enumerate(wider)}
    rows=[];count=0
    for row in options:
        literal={"literal":copy(row)}
        index=by_action.get(row["action"])
        if index is None:rows.append(literal);continue
        source=wider[index]
        delta={"source_index":index,"action":row["action"],
               "omit":sorted(set(source)-set(row)),
               "replace":{k:copy(v) for k,v in row.items() if k not in source or canonical(v)!=canonical(source[k])}}
        if _situated_n(delta)>=_situated_n(literal):
            rows.append(literal);continue
        rows.append(delta);count+=1
    if not count:return packet,None,0
    descriptor={"actor":aid,"rows":rows,
                "binding":digest({"actor":aid,"source":wider,"options":options})}
    projected=copy(packet);del projected["options"]
    if _situated_n(descriptor)+_situated_n("same_call_issued_options")+2>=_situated_n(options):
        return packet,None,0
    if canonical(previous_expand(projected,descriptor))!=canonical(packet):
        raise ValueError("ISSUED_OPTION_PROJECTION_NOT_REVERSIBLE")
    return projected,descriptor,count


def previous_expand(packet,descriptor):
    aid,wider=_issued_option_rows(packet)
    if (aid is None or "options" in packet or type(descriptor) is not dict
            or set(descriptor)!={"actor","rows","binding"} or descriptor["actor"]!=aid
            or type(descriptor["rows"]) is not list or not descriptor["rows"]):
        raise ValueError("ISSUED_OPTION_PROJECTION_SHAPE")
    options=[];used=0;actions=set()
    for row in descriptor["rows"]:
        if type(row) is not dict:raise ValueError("ISSUED_OPTION_PROJECTION_ROW")
        if set(row)=={"literal"}:
            value=row["literal"]
            if type(value) is not dict or type(value.get("action")) is not str:
                raise ValueError("ISSUED_OPTION_PROJECTION_LITERAL")
            if value["action"] in actions:raise ValueError("ISSUED_OPTION_PROJECTION_BINDING")
            actions.add(value["action"])
            options.append(copy(value));continue
        if set(row)!={"source_index","action","omit","replace"}:
            raise ValueError("ISSUED_OPTION_PROJECTION_DELTA")
        i=row["source_index"];omit=row["omit"];replacement=row["replace"]
        if (type(i) is not int or not 0<=i<len(wider)
                or row["action"]!=wider[i]["action"] or type(omit) is not list
                or any(type(k) is not str for k in omit) or len(set(omit))!=len(omit)
                or type(replacement) is not dict or "action" in replacement or "action" in omit
                or set(omit)&set(replacement) or not set(omit)<=set(wider[i])):
            raise ValueError("ISSUED_OPTION_PROJECTION_SOURCE")
        if row["action"] in actions:raise ValueError("ISSUED_OPTION_PROJECTION_BINDING")
        actions.add(row["action"])
        value=copy(wider[i])
        for k in omit:del value[k]
        value.update(copy(replacement));options.append(value);used+=1
    if (not used or len({r["action"] for r in options})!=len(options)
            or descriptor["binding"]!=digest({"actor":aid,"source":wider,"options":options})):
        raise ValueError("ISSUED_OPTION_PROJECTION_BINDING")
    return {**copy(packet),"options":options}



class IssuedProjectionEconomy(unittest.TestCase):
    def test_exact_predecessor_differential(self):
        import itertools
        for size,order,variant in itertools.product((1,80,4000),(0,1,2),range(8)):
            wider=[{"action":a,"basis":[a*size],"remove":"unused"*size,
                    "relational_coenactments":[{"id":"row","members":[{"ref":"one","history":"x"*size},{"ref":"two","history":"y"*size}]}]}
                   for a in ("SING","WAIT","REST")]
            issued=copy(wider)
            if order==1:issued.reverse()
            if order==2:issued=issued[1:]
            for r in issued:
                if variant&1:r.pop("remove")
                if variant&2:r["basis"]=[False,1.0,1]
                if variant&4:r["relational_coenactments"][0]["members"].reverse()
            packet={"actor":{"id":"a"},"situated":{"candidate_actions":wider},"options":issued}
            before=canonical(packet)
            expected=previous_compile(packet);actual=m.compile_issued_option_projection(packet)
            self.assertEqual(canonical(actual),canonical(expected))
            self.assertEqual(canonical(packet),before)
            if actual[2]:
                self.assertEqual(m.expand_issued_option_projection(actual[0],actual[1]),packet)
                self.assertEqual(m.expand_issued_option_projection(actual[0],actual[1]),previous_expand(expected[0],expected[1]))
                bad=copy(actual[1]);bad["binding"]="0"*64
                with self.assertRaisesRegex(ValueError,"ISSUED_OPTION_PROJECTION_BINDING"):
                    m.expand_issued_option_projection(actual[0],bad)
                actual[0]["situated"]["candidate_actions"][0]["basis"].append("changed")
                self.assertEqual(canonical(packet),before)
    def test_copy_work_and_full_plural_payload(self):
        # Deliberately large obsolete values and full ordered plural witness.
        # This is a controlled proposed plural transport shape, not an R2u
        # native admission or an independent model claim.
        global copy
        wider=[{"action":"SING","basis":["b"*10000],"discard":"d"*30000,
                 "relational_coenactments":[{"id":"w","motif_ref":"one",
                     "additional_recurrent_mediations":[{"motif_ref":"two","current":{"history":"c"*10000}},
                         {"motif_ref":"three","current":{"history":"e"*10000}}]}]}]
        issued=copy(wider);issued[0].pop("discard")
        packet={"actor":{"id":"a"},"situated":{"candidate_actions":wider},"options":issued}
        calls=[]
        # Count only bytes entering the native JSON-copy function. No timing,
        # provider tokens, total memory or expenditure interpretation.
        original=copy
        def count(x):
            calls.append(len(canonical(x).encode("utf-8")));return original(x)
        try:
            copy=count;old=previous_compile(packet);old_bytes=sum(calls);old_calls=len(calls)
        finally:copy=original
        calls.clear()
        with patch.object(m,"copy",count):
            new=m.compile_issued_option_projection(packet);new_bytes=sum(calls);new_calls=len(calls)
        self.assertEqual(canonical(old),canonical(new));self.assertGreater(new[2],0)
        self.assertLess(new_bytes,old_bytes)
        self.assertLess(new_calls,old_calls)
        self.assertEqual(m.expand_issued_option_projection(new[0],new[1]),packet)
        changed=copy(new[0]);changed["situated"]["candidate_actions"][0]["relational_coenactments"][0]["additional_recurrent_mediations"].reverse()
        with self.assertRaisesRegex(ValueError,"ISSUED_OPTION_PROJECTION_BINDING"):
            m.expand_issued_option_projection(changed,new[1])
        print("IE_ISSUED_COPY_BYTES",old_calls,new_calls,old_bytes,new_bytes,flush=True)
