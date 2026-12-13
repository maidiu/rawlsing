"""HB LIII component tests: bounded relation-object reserve, upstream mocked.

This does not establish actual actor memory accessibility or a joined runtime
course. Existing native issuers, relation standing and private comparison are
still the authorities for those facts.
"""
from copy import deepcopy
from unittest import TestCase
from unittest.mock import patch
from um_sorok_organism import reflective_regulation as rr


class HBRelationReserve(TestCase):
    def setUp(self):
        self.actor={'id':'a','body':{'language':.9,'regulation':.8,'rest':.8},
                    'memories':[{'id':f'm{i}','origin':[f'e{i}'],'status':'ACTOR_ACCESSIBLE'} for i in range(20)],
                    'links':[{'id':f'l{i}','origin':[f'e{i}'],'historically_reconstitutive_edge':True} for i in range(20)]}
        self.actor['memories'][0]['received_event_memory']={'sign':'s'}
        self.variants=[{'relation_object':{'relation_ref':f'l{i}'}} for i in range(12,20)]
        self.blocked=set();self.bad=set();self.invalid=set();self.calls=[]
        def iterator(a,clock,loc,ops,*,body,comparison,_ordinary_memory_refs):
            self.calls.append((_ordinary_memory_refs,comparison))
            for m in reversed(a['memories']):
                if m['id'] in _ordinary_memory_refs and m['id'] not in self.blocked:
                    yield {'actor':a['id'],'location':loc,'memory_ref':m['id'],'memory_event_ref':m['origin'][0],
                           'affect_ref':None,'rehearsal_id':'old','received_event_memory':m.get('received_event_memory')}
        def obj(a,m,ref):
            return None if ref in self.bad else {'relation_ref':ref,'origin':m['origin'][0]}
        def witness(a,aid,opt):
            return opt['relation_object']['relation_ref'] not in self.invalid
        for key,fn in (('_iter_private_rehearsals',iterator),('_historical_relation_object',obj),
                       ('_comparison_source_witness',witness)):
            p=patch.object(rr,key,side_effect=fn);p.start();self.addCleanup(p.stop)

    def offer(self,actor=None,variants=None,ops=None,body=None):
        return rr._older_relation_comparison_options(self.actor if actor is None else actor,100,'Z',
            ['WAIT','REST'] if ops is None else ops,self.variants if variants is None else variants,body=body)

    @staticmethod
    def refs(rows):
        return [q['relation_object']['relation_ref'] for q in rows]

    def test_old_distinct_alternatives_inside_existing_budget(self):
        before=deepcopy(self.actor);out=self.offer()
        self.assertEqual(self.refs(out),['l0','l1'])
        self.assertEqual(out[0]['received_event_memory'],{'sign':'s'})
        self.assertEqual(out[0]['location'],'Z')
        self.assertEqual(self.actor,before)
        self.assertEqual(self.calls[-1],({f'm{i}' for i in range(12)},True))
        self.assertEqual(len(self.variants[:8-len(out)]+out),8)
        self.assertEqual(self.offer(),out)
        self.assertTrue(all(q['rehearsal_id']!='old' for q in out))

    def test_capacity_and_source_cuts(self):
        self.assertEqual(self.offer(ops=[]),[])
        self.assertEqual(self.offer(body={'language':0,'regulation':.8,'rest':.8}),[])
        for collection,key in ((self.blocked,'m0'),(self.bad,'l0'),(self.invalid,'l0')):
            collection.add(key)
            self.assertEqual(self.refs(self.offer()),['l1','l2'])
            collection.clear()
            self.assertEqual(self.refs(self.offer()),['l0','l1'])
        for cut in ('status','edge','origin','memory'):
            a=deepcopy(self.actor)
            if cut=='status':a['memories'][0]['status']='DORMANT'
            if cut=='edge':a['links'][0]['historically_reconstitutive_edge']=False
            if cut=='origin':a['links'][0]['origin']=['e0','e1']
            if cut=='memory':a['memories'].pop(0)
            self.assertEqual(self.refs(self.offer(actor=a)),['l1','l2'])

    def test_no_duplicate_identity_and_no_generic_dependency(self):
        all_refs=[{'relation_object':{'relation_ref':f'l{i}'}} for i in range(20)]
        self.assertEqual(self.offer(variants=all_refs),[])
        self.assertEqual(self.refs(self.offer(variants=[])),['l0','l1'])
        a=deepcopy(self.actor)
        a['memories'].append({'id':'m0-second','origin':['e0'],'status':'ACTOR_ACCESSIBLE'})
        self.assertEqual(len(set(self.refs(self.offer(actor=a)))),2)
