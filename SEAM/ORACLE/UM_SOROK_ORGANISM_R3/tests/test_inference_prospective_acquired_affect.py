"""One checkpoint can condition later activity on a formation not yet acquired."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from um_sorok_organism.runtime import ConstitutiveRuntime
from um_sorok_organism.types import digest
from modern_generation_port_r28 import ConditionalPolicy,policy_check,ModernDevelopmentOwner,ModernGeneration,RecursionRefusal,bind_checkpoint_expectation_sources
from um_sorok_organism.live_psychological_llm import ExplicitDevelopmentalCheckpointProvider,ExplicitLiveTurnProvider,expand_live_wire_request
from live_turn_port_r38 import LiveTurnSession
from test_inference_handoffs_r1 import SONNET,DEEP,opts,body,system,reply
from test_inference_course_affect_dependencies import CourseAffectDependencies,policy as course_policy


from test_modern_generation_port_r28 import event,retro,action,policy
from developmental_recursion.contracts import digest as checkpoint_digest


class ProspectiveAcquiredAffect(unittest.TestCase):
    def test_checkpoint_formation_then_cold_live(self):
        results=[]
        for profile in (SONNET,DEEP):
            for admit in (True,False):
                with self.subTest(profile=profile.family,admit=admit),TemporaryDirectory() as tmp:
                    root=Path(tmp);db=root/'life.sqlite'
                    old=CourseAffectDependencies().arm(db,False,through=3)[0]
                    eid=old['expectation_ref'];matches=[{'ref':old['id'],'orientation':'APPROACH'},
                        {'expectation_ref':eid,'orientation':'WITHHOLD'}]
                    conditional=course_policy(matches);policy_check(conditional)
                    rt=ConstitutiveRuntime(str(db));calls=[]
                    def hist(wire):
                        req=body(wire);calls.append(req)
                        self.assertIn('expectation_ref,orientation',system(wire))
                        if req['mode']=='TERMINAL':return reply(profile,{'retrospective':retro(req),'prospective':None})
                        self.assertEqual(req['mode'],'BOOTSTRAP');ctx=req['context'];clock=ctx['clock']
                        rows=[a for e in rt.ledger.actor('a')[1]['expectations'] for a in e.get('affective_organizations',[])]
                        self.assertEqual(rows,[old])
                        appraisal={'offer':'historically_possible_delayed_appraisals','construct':'DELAYED_APPRAISAL',
                            'match':{'expectation_ref':eid},'augment':{'appraisal':'MEANING_UNRESOLVED'}}
                        affect={'offer':'historically_possible_activity_affects','construct':'ACTIVITY_AFFECT',
                            'match':{'expectation_ref':eid,'object_affect_ref':None},
                            'augment':{'affect_name':'unease','personal_sense':'Rest carries another significance.',
                                       'course_orientation':'WITHHOLD'}}
                        policies=[policy([action('REST')],[appraisal]),policy([action('REST')],[affect] if admit else []),conditional]
                        return reply(profile,{'retrospective':None,'prospective':[
                            event(ctx,'affect-'+str(i),clock+i+1,'a',{'a':p}) for i,p in enumerate(policies)]})
                    hp=ExplicitDevelopmentalCheckpointProvider(**opts(profile),sourcefree_checkpoint_attested=True,transport=hist)
                    owner=ModernDevelopmentOwner(rt,'a',root/'owner.sqlite',sourcefree_attested=True)
                    g=ModernGeneration(owner,hp,root/'batch.sqlite',root/'cycle.json')
                    try:
                        batch=g.bootstrap();expected='REST' if admit else 'WAIT'
                        self.assertEqual([r['objective']['attempt'] for r in batch['records']],['REST','REST',expected])
                        self.assertTrue(all(r['consequences']['remote_calls_during_event']==0 for r in batch['records']))
                        self.assertEqual(batch['records'][-1]['consequences']['conditional_routes']['checkpoint_course_affects_'+('matched' if admit else 'unmet')],1)
                        self.assertEqual(owner.checkpoint_receipts()[0]['prospective_expectation_source_count'],1)
                        g.finish();g.terminal_handoff();self.assertTrue(g.engine.verify());self.assertTrue(rt.verify()['valid'])
                        self.assertEqual(len(calls),2)
                    finally:g.close();rt.close()
                    rt=ConstitutiveRuntime(str(db));rt.cue(kind='ordinary_contact',tags=['rest'],description='A sign.',lasting_ticks=4)
                    live_calls=[]
                    def live(wire):
                        req=expand_live_wire_request(body(wire));live_calls.append(req)
                        self.assertIn('expectation_ref,orientation',system(wire));p=req['principal_packet']
                        if admit:
                            # Two syntactically different selectors cannot spend the same affect twice.
                            bad=course_policy([{'ref':old['id'],'orientation':'APPROACH'},
                                               {'expectation_ref':eid,'orientation':'APPROACH'}])
                            self.assertEqual(ConditionalPolicy({'a':bad}).propose('actor_attempt',p)['action'],'WAIT')
                            # Ambiguous actual affect identity cannot be resolved by order.
                            bad=deepcopy(p)
                            for roster in (bad['practical_options'],*[o['practical_alternatives'] for o in bad['options'] if 'practical_alternatives' in o],
                                           *[o['practical_alternatives'] for o in bad['situated']['candidate_actions'] if 'practical_alternatives' in o]):
                                for row in roster:
                                    if row.get('project_id')=='rest' and row['operation']=='REST':
                                        a=deepcopy(next(a for a in row['course_affective_organizations'] if a['course_orientation']=='WITHHOLD'));a['id']='ambiguous';row['course_affective_organizations'].append(a)
                            self.assertEqual(ConditionalPolicy({'a':conditional}).propose('actor_attempt',bad)['action'],'WAIT')
                        return reply(profile,{'policies':{'a':conditional}})
                    lp=ExplicitLiveTurnProvider(**opts(profile),sourcefree_live_attested=True,transport=live)
                    session=LiveTurnSession(rt,lp,root/'live.sqlite',sourcefree_attested=True)
                    try:
                        session.continue_independent();self.assertEqual(rt.ledger.latest_event()['envelope']['payload']['attempt']['action'],expected)
                        self.assertEqual(len(live_calls),1);self.assertEqual(lp.usage_snapshot()['total'],1)
                        self.assertTrue(rt.verify()['valid']);results.append(digest({'actors':rt.ledger.actors(),'world':rt.ledger.world(),'events':rt.ledger.events()}))
                    finally:session.close();rt.close()
        self.assertEqual(results[:2],results[2:]);self.assertNotEqual(*results[:2])

    def test_checkpoint_issue_source_is_native_and_actor_local(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp);db=root/'life.sqlite'
            old=CourseAffectDependencies().arm(db,False,through=3)[0]
            eid=old['expectation_ref']
            rt=ConstitutiveRuntime(str(db))
            owner=ModernDevelopmentOwner(rt,'a',root/'owner.sqlite',sourcefree_attested=True)
            try:
                ctx=owner.context();clock=ctx['clock'];before=owner.snapshot()
                actual=course_policy([{'expectation_ref':eid,'orientation':'WITHHOLD'}])
                req={'mode':'BOOTSTRAP','context':ctx,'previous':None}
                def response(p):
                    return {'retrospective':None,'prospective':[
                        event(ctx,'issue-'+str(i),clock+i+1,'a',{'a':p}) for i in range(3)]}
                self.assertEqual(bind_checkpoint_expectation_sources(req,response(actual),owner),1)
                bad=course_policy([{'expectation_ref':'unissued-future-expectation','orientation':'WITHHOLD'}])
                with self.assertRaisesRegex(RecursionRefusal,'GEN_CHECKPOINT_EXPECTATION_NOT_ISSUED'):
                    bind_checkpoint_expectation_sources(req,response(bad),owner)
                moved=deepcopy(req)
                moved['context']['actor_contexts']['a']['exact_analytic_domain_index']['expectations']['digest']='forged'
                with self.assertRaisesRegex(RecursionRefusal,'GEN_CHECKPOINT_EXPECTATION_DOMAIN_MOVED'):
                    bind_checkpoint_expectation_sources(moved,response(actual),owner)
                foreign=response(actual)
                foreign['prospective'][0]['circumstances']['policies']={'not-a':actual}
                with self.assertRaisesRegex(RecursionRefusal,'GEN_CHECKPOINT_EXPECTATION_ACTOR'):
                    bind_checkpoint_expectation_sources(req,foreign,owner)
                self.assertEqual(owner.snapshot(),before)
                class Provider:
                    def call(self,request):return response(bad)
                g=ModernGeneration(owner,Provider(),root/'batch.sqlite',root/'cycle.json')
                try:
                    with self.assertRaisesRegex(RecursionRefusal,'GEN_CHECKPOINT_EXPECTATION_NOT_ISSUED'):
                        g.provider.call(req)
                    self.assertEqual(owner.checkpoint_receipts()[-1]['outcome'],'RESPONSE_REJECTED')
                    self.assertEqual(owner.snapshot(),before)
                    self.assertTrue(rt.verify()['valid'])
                finally:g.close()
            finally:rt.close()

    def test_selective_read_recruits_existing_expectation_in_next_checkpoint(self):
        # This is a genuinely continued sourcefree native history, not an
        # assertion that the mock model's proposal is sufficient psychology.
        with TemporaryDirectory() as tmp:
            root=Path(tmp);db=root/'life.sqlite'
            old=CourseAffectDependencies().arm(db,False,through=3)[0]
            eid=old['expectation_ref']
            rt=ConstitutiveRuntime(str(db))
            reads=[{'kind':'ACTOR_DOMAIN_SELECT','actor':'a','domain':'expectations',
                    'equals':{'id':eid},'contains':{},'offset':0,'limit':1}]
            calls=[]
            def model(req):
                calls.append(req['mode']);ctx=req['context'];clock=ctx['clock']
                if req['mode']=='TERMINAL':
                    return {'retrospective':retro(req),'prospective':None}
                if req['mode']=='BOOTSTRAP':
                    plan=[event(ctx,'read-first-'+str(i),clock+i+1,'a',
                            {'a':policy([action('REST')],[])}) for i in range(3)]
                    plan[-1]['circumstances']['next_analytic_reads']=reads
                    return {'retrospective':None,'prospective':plan}
                self.assertEqual(req['mode'],'ORDINARY')
                self.assertEqual(len(ctx['selected_exact_analytic_reads']),1)
                source=ctx['selected_exact_analytic_reads'][0]
                self.assertEqual(source['request'],reads[0])
                self.assertTrue(source['analyst_only_not_actor_self_knowledge'])
                selected=source['value']
                self.assertEqual(selected['matched_count'],1)
                self.assertIsNone(selected['next_offset'])
                native=next(e for e in rt.ledger.actor('a')[1]['expectations'] if e['id']==eid)
                self.assertEqual(selected['rows'][0]['value'],native)
                self.assertEqual(selected['rows'][0]['row_digest'],checkpoint_digest(native))
                self.assertTrue(selected['exact_predicate_not_relevance_or_actor_access'])
                # The actual acquired orientation must still be recruited
                # against each new current option; the selected row is no action.
                conditional=course_policy([{'expectation_ref':native['id'],'orientation':'APPROACH'}])
                return {'retrospective':retro(req),'prospective':[
                    event(ctx,'read-next-'+str(i),clock+i+1,'a',{'a':conditional})
                    for i in range(3)]}
            class Provider:
                def call(self,request):return model(request)
            owner=ModernDevelopmentOwner(rt,'a',root/'owner.sqlite',sourcefree_attested=True)
            g=ModernGeneration(owner,Provider(),root/'batch.sqlite',root/'cycle.json')
            try:
                g.bootstrap()
                first=owner.snapshot()
                second=g.advance()
                self.assertEqual(len(second['records']),3)
                self.assertTrue(all(r['consequences']['remote_calls_during_event']==0 for r in second['records']))
                self.assertEqual([r['objective']['attempt'] for r in second['records']],['REST']*3)
                self.assertTrue(all(r['consequences']['conditional_routes']['checkpoint_course_affects_matched']==1 for r in second['records']))
                self.assertEqual(owner.checkpoint_receipts()[1]['prospective_expectation_source_count'],1)
                self.assertNotEqual(owner.snapshot().state_hash,first.state_hash)
                g.finish();g.terminal_handoff()
                self.assertEqual(calls,['BOOTSTRAP','ORDINARY','TERMINAL'])
                self.assertTrue(g.engine.verify());self.assertTrue(rt.verify()['valid'])
            finally:g.close();rt.close()
            rt=ConstitutiveRuntime(str(db))
            try:self.assertTrue(rt.verify()['valid'])
            finally:rt.close()

    def test_particular_higher_order_object_is_not_direct_affect(self):
        """Same own expectation and orientation; different actual relation."""
        for relation in ('higher_order','direct','abstain'):
            with self.subTest(relation=relation),TemporaryDirectory() as tmp:
                root=Path(tmp);db=root/'life.sqlite'
                old=CourseAffectDependencies().arm(db,False,through=3)[0]
                eid=old['expectation_ref'];obj=old['id'];calls=[]
                rt=ConstitutiveRuntime(str(db))
                owner=ModernDevelopmentOwner(rt,'a',root/'owner.sqlite',sourcefree_attested=True)
                higher={'expectation_ref':eid,'orientation':'WITHHOLD','object_affect_ref':obj}
                direct={'expectation_ref':eid,'orientation':'WITHHOLD','object_affect_ref':None}
                rule=course_policy([{'ref':obj,'orientation':'APPROACH'},higher]);policy_check(rule)
                class Provider:
                    def call(self,req):
                        calls.append(req['mode']);ctx=req['context'];clock=ctx['clock']
                        if req['mode']=='TERMINAL':return {'retrospective':retro(req),'prospective':None}
                        appraisal={'offer':'historically_possible_delayed_appraisals','construct':'DELAYED_APPRAISAL',
                                   'match':{'expectation_ref':eid},'augment':{'appraisal':'MEANING_UNRESOLVED'}}
                        affect={'offer':'historically_possible_activity_affects','construct':'ACTIVITY_AFFECT',
                                'match':{'expectation_ref':eid,'object_affect_ref':obj if relation=='higher_order' else None},
                                'augment':{'affect_name':'unease','personal_sense':'Unease has become significant.',
                                           'course_orientation':'WITHHOLD'}}
                        policies=[policy([action('REST')],[appraisal]),
                                  policy([action('REST')],[affect] if relation!='abstain' else []),rule]
                        return {'retrospective':None,'prospective':[
                            event(ctx,'object-'+str(i),clock+i+1,'a',{'a':p}) for i,p in enumerate(policies)]}
                req={'mode':'BOOTSTRAP','context':owner.context(),'previous':None}
                bad=course_policy([dict(higher,object_affect_ref='unissued')]);policy_check(bad)
                before=owner.snapshot()
                with self.assertRaisesRegex(RecursionRefusal,'GEN_CHECKPOINT_AFFECT_OBJECT_NOT_ISSUED'):
                    bind_checkpoint_expectation_sources(req,{'prospective':[event(req['context'],'bad',before.clock+1,'a',{'a':bad})]},owner)
                self.assertEqual(owner.snapshot(),before)
                for invalid in (False,[],{},''):
                    with self.assertRaisesRegex(RecursionRefusal,'GEN_COURSE_AFFECT_MATCH'):
                        policy_check(course_policy([dict(higher,object_affect_ref=invalid)]))
                g=ModernGeneration(owner,Provider(),root/'batch.sqlite',root/'cycle.json')
                try:
                    batch=g.bootstrap();expected='REST' if relation=='higher_order' else 'WAIT'
                    self.assertEqual([r['objective']['attempt'] for r in batch['records']],['REST','REST',expected])
                    self.assertTrue(all(r['consequences']['remote_calls_during_event']==0 for r in batch['records']))
                    affects=[a for e in rt.ledger.actor('a')[1]['expectations'] for a in e.get('affective_organizations',[])]
                    self.assertEqual(len(affects),1 if relation=='abstain' else 2)
                    if relation!='abstain':
                        self.assertEqual(affects[-1]['basis']['object_affect_ref'],obj if relation=='higher_order' else None)
                        self.assertEqual(affects[-1]['depth'],2 if relation=='higher_order' else 1)
                    g.finish();g.terminal_handoff();self.assertEqual(calls,['BOOTSTRAP','TERMINAL'])
                    self.assertTrue(g.engine.verify());self.assertTrue(rt.verify()['valid'])
                finally:g.close();rt.close()
                rt=ConstitutiveRuntime(str(db));rt.cue(kind='ordinary_contact',tags=['rest'],description='A sign.',lasting_ticks=4)
                class Live:
                    def call(self,req):
                        p=req['principal_packet']
                        for match,selected in ((higher,relation=='higher_order'),(direct,relation=='direct')):
                            ans=ConditionalPolicy({'a':course_policy([match])}).propose('actor_attempt',p)
                            self_test.assertEqual('practical_option_id' in ans,selected)
                        return {'policies':{'a':rule}}
                self_test=self;session=LiveTurnSession(rt,Live(),root/'live.sqlite',sourcefree_attested=True)
                try:
                    session.continue_independent()
                    self.assertEqual(rt.ledger.latest_event()['envelope']['payload']['attempt']['action'],expected)
                    self.assertTrue(rt.verify()['valid'])
                finally:session.close();rt.close()

    def test_native_multilingual_checkpoint_read_digest_and_reuse(self):
        from um_sorok_organism.types import adult,blank_world
        from um_sorok_organism.inference_handoffs import (
            compile_checkpoint_context_references,expand_checkpoint_wire_request)
        with TemporaryDirectory() as tmp:
            root=Path(tmp);rt=ConstitutiveRuntime(str(root/'life.db'))
            a=adult('a','A');a['projects']=[{'id':'rest','object':'repos après le travail — راحة',
                        'means':['REST'],'priority':.7,'status':'active'}]
            rt.ledger.initialize(blank_world(),[a]);o=ModernDevelopmentOwner(rt,'a',root/'owner.db',sourcefree_attested=True)
            try:
                before=o.snapshot()
                reads=[{'kind':'ACTOR_DOMAIN','actor':'a','domain':'projects'},
                       {'kind':'ACTOR_DOMAIN_SELECT','actor':'a','domain':'projects',
                        'equals':{'id':'rest'},'contains':{},'offset':0,'limit':1}]
                req={'mode':'BOOTSTRAP','context':o.context(reads),'previous':None}
                value=req['context']['selected_exact_analytic_reads'][0]['value']
                self.assertNotEqual(digest(value),checkpoint_digest(value))
                wire=compile_checkpoint_context_references(req)
                self.assertTrue(wire['checkpoint_context_references'])
                self.assertEqual(expand_checkpoint_wire_request(wire),req)
                self.assertEqual(expand_checkpoint_wire_request(req),req)
                bad=deepcopy(wire);bad['context']['actor_contexts']['a']['projects'][0]['object']='altered'
                with self.assertRaisesRegex(ValueError,'CHECKPOINT_CONTEXT_VALUE_DIGEST'):
                    expand_checkpoint_wire_request(bad)
                bad=deepcopy(req);bad['context']['selected_exact_analytic_reads'][0]['value_digest']=digest(value)
                with self.assertRaisesRegex(ValueError,'CHECKPOINT_CONTEXT_READ_DIGEST'):
                    expand_checkpoint_wire_request(bad)
                self.assertEqual(o.snapshot(),before);self.assertTrue(rt.verify()['valid'])
            finally:o.close();rt.close()

    def test_relational_history_selectors_preserve_whole_owner_rows(self):
        from modern_generation_port_r28 import exact_selected_domain_rows
        from um_sorok_organism.types import adult
        from um_sorok_organism.development import admit
        from um_sorok_organism.relational_metabolism import link_ref
        from test_relational_metabolism_r4_integrated import form, lived, motif

        # Use incumbent native admission, not authored revision records.
        actor=adult('mother','Mother')
        actor['forms']={'care':form('care','CARE',['rebuke']),
                        'authority':form('authority','IMPOSE',['rebuke'])}
        actor['links']=[{'source':'care','target':'authority','relation':'SUPPORTS',
                         'contexts':['home'],'origin':['former-coactivity']}]
        actor['relational_motifs']=[motif()]
        lid=link_ref(actor['links'][0])
        admit(actor,lived(),'objective:changed',[
            {'kind':'REVALUE_RELATION','relation_id':lid,'new_relation':'CONFLICTS_WITH'},
            {'kind':'REORGANIZE_RELATIONAL_MOTIF','motif_id':'moralized-care',
             'status':'DORMANT','cue_terms':['public-exclusion']}])
        before=deepcopy(actor)
        select=lambda domain,eq,has:exact_selected_domain_rows(actor[domain],domain,eq,has,0,8)
        relation=select('links',{'source':'care','target':'authority'},
                        {'relational_history.event':'objective:changed'})
        row,=relation['rows']
        self.assertEqual(row['row_ref'],'id:'+lid)
        self.assertEqual(row['row_digest'],checkpoint_digest(actor['links'][0]))
        self.assertEqual(row['value'],actor['links'][0])
        self.assertEqual(row['value']['relation'],'CONFLICTS_WITH')
        self.assertEqual(row['value']['relational_history'][0]['relation'],'SUPPORTS')
        dormant=select('relational_motifs',{'status':'DORMANT'},
                       {'source_forms':'care','motif_history.event':'objective:changed'})
        row,=dormant['rows']
        self.assertEqual(row['value'],actor['relational_motifs'][0])
        self.assertEqual(row['value']['motif_history'][0]['previous']['status'],'ACTIVE')
        self.assertEqual(select('links',{'relation':'SUPPORTS'},
                                {'relational_history.event':'objective:changed'})['matched_count'],0)
        self.assertEqual(select('relational_motifs',{'status':'ACTIVE'},
                                {'source_forms':'care'})['matched_count'],0)
        self.assertEqual(select('relational_motifs',{},
                                {'motif_history.event':'unissued'})['matched_count'],0)
        self.assertEqual(actor,before)
        # Returned rows cannot mutate the original standing/history.
        row['value']['motif_history'].clear()
        self.assertEqual(actor,before)
        for domain,bad in [('links','relational_history.relation'),
                           ('relational_motifs','motif_history.previous.status')]:
            with self.assertRaises(RecursionRefusal):
                select(domain,{}, {bad:'invented'})
        with self.assertRaises(RecursionRefusal):
            exact_selected_domain_rows(actor['links']*2,'links',{'source':'care'},{},0,1)

    def test_actual_checkpoint_reads_particular_relation_and_motif(self):
        # Explicit fictional seed is not a claim about a respondent.
        # This separate course exercises the actual P2 read consumer.
        seed={'answers':{'Q':'answer'},'fictional_seed':{'acquired_forms':[
            {'kind':'RELATIONAL_INVESTMENT','cues':['rebuke'],'enables':['CARE']},
            {'kind':'MEDIATOR','cues':['rebuke'],'enables':['IMPOSE']}],
            'links':[{'source_index':0,'target_index':1,'relation':'SUPPORTS'}],
            'relational_motifs':[{'source_indices':[0,1],'cue_terms':['rebuke'],
               'effects':[{'kind':'ACTION_CURRENT','action':'IMPOSE','polarity':'APPROACH'}]}]}}
        with TemporaryDirectory() as tmp:
            root=Path(tmp);db=root/'life.sqlite'
            rt=ConstitutiveRuntime(str(db))
            rt.initialize([('a','A',seed),('b','B',seed)])
            before=rt.ledger.actor('a')[1];link=before['links'][0];mid=before['relational_motifs'][0]['id']
            queries=[
                {'kind':'ACTOR_DOMAIN_SELECT','actor':'a','domain':'links',
                 'equals':{'source':link['source'],'target':link['target']},
                 'contains':{},'offset':0,'limit':1},
                {'kind':'ACTOR_DOMAIN_SELECT','actor':'a','domain':'relational_motifs',
                 'equals':{'id':mid,'status':'ACTIVE'},
                 'contains':{'source_forms':link['source']},'offset':0,'limit':1}]
            owner=ModernDevelopmentOwner(rt,'a',root/'owner.sqlite',sourcefree_attested=True)
            calls=[]
            def model(req):
                calls.append(req['mode']);ctx=req['context'];clock=ctx['clock']
                if req['mode']=='TERMINAL':
                    return {'retrospective':retro(req),'prospective':None}
                if req['mode']=='BOOTSTRAP':
                    plan=[event(ctx,'relation-read-'+str(i),clock+i+1,'a',
                         {'a':policy([action('REST')])}) for i in range(3)]
                    plan[-1]['circumstances']['next_analytic_reads']=queries
                    return {'retrospective':None,'prospective':plan}
                found=ctx['selected_exact_analytic_reads']
                self.assertEqual([r['request'] for r in found],queries)
                current=rt.ledger.actor('a')[1]
                for read,domain in zip(found,['links','relational_motifs']):
                    self.assertTrue(read['analyst_only_not_actor_self_knowledge'])
                    self.assertEqual(read['source']['domain_digest'],checkpoint_digest(current[domain]))
                    row,=read['value']['rows']
                    self.assertEqual(row['value'],current[domain][0])
                    self.assertEqual(row['row_digest'],checkpoint_digest(row['value']))
                # A retrieved native relation is a conditional possibility,
                # not a declaration that the relation currently operates.
                linkrow=found[0]['value']['rows'][0]
                rel=linkrow['value']
                guard={'kind':'OPERATIVE_RELATION','relation_ref':linkrow['native_relation_ref'],
                       'relation':rel['relation'],'source_form_ref':rel['source'],'target_form_ref':rel['target']}
                conditional={'actions':[{'action':'REST','option_match':{'project_id':'project:ordinary_life'},
                             'current_match':guard},{'action':'WAIT'}],
                             'formation':{'base':'NONE','rules':[]}}
                policy_check(conditional)
                from modern_generation_port_r28 import bind_checkpoint_relational_sources
                response={'prospective':[event(ctx,'probe',clock+1,'a',{'a':conditional})]}
                self.assertEqual(bind_checkpoint_relational_sources(req,response,owner),1)
                # One standing row serves comparison, revision and renewed
                # recruitment without claiming any future comparison occurred.
                combined=deepcopy(conditional)
                combined['private_comparison']={
                    'primary':{'object_kind':'RELATION','object_match':{
                        k:guard[k] for k in ('relation_ref','source_form_ref','target_form_ref')}},
                    'companion':{'object_kind':'ORDINARY_MEMORY'},
                    'meaning':'The earlier relation may have a different significance.'}
                combined['formation']['rules']=[
                    {'offer':'historically_possible_reconstitutive_relation_revisions',
                     'construct':'RECONSTITUTIVE_RELATION_REVISION',
                     'match':{'basis':{'relation_ref':guard['relation_ref'],
                              'source_form_ref':guard['source_form_ref'],'target_form_ref':guard['target_form_ref'],
                              'previous_relation':rel['relation']}},
                     'augment':{'new_relation':'INHIBITS'}},
                    {'offer':'historically_possible_affective_motifs',
                     'construct':'AFFECTIVE_MOTIF_REVISION','match':{'basis':{'motif_ref':mid}},
                     'augment':{'new_relation':'INHIBITS','new_polarity':'WITHHOLD'}}]
                policy_check(combined)
                proposal={'prospective':[event(ctx,'all-historical-objects',clock+1,'a',{'a':combined})]}
                self.assertEqual(bind_checkpoint_relational_sources(req,proposal,owner),2)
                for target in ('private','revision','motif','endpoint'):
                    bad=deepcopy(combined)
                    if target=='private':bad['private_comparison']['primary']['object_match']['relation_ref']='forged'
                    elif target=='motif':bad['formation']['rules'][1]['match']['basis']['motif_ref']='forged'
                    else:bad['formation']['rules'][0]['match']['basis']['relation_ref' if target=='revision' else 'target_form_ref']='forged'
                    policy_check(bad)
                    with self.assertRaisesRegex(RecursionRefusal,'GEN_CHECKPOINT_RELATIONAL_NOT_ISSUED'):
                        bind_checkpoint_relational_sources(req,{'prospective':[event(ctx,'bad-object',clock+1,'a',{'a':bad})]},owner)
                forged=deepcopy(response);forged['prospective'][0]['circumstances']['policies']['a']['actions'][0]['current_match']['relation_ref']='forged'
                with self.assertRaisesRegex(RecursionRefusal,'GEN_CHECKPOINT_RELATIONAL_NOT_ISSUED'):
                    bind_checkpoint_relational_sources(req,forged,owner)
                return {'retrospective':retro(req),'prospective':[
                    event(ctx,'relation-next-'+str(i),clock+i+1,'a',
                          {'a':conditional}) for i in range(3)]}
            class Provider:
                def call(self,request):return model(request)
            g=ModernGeneration(owner,Provider(),root/'batch.sqlite',root/'cycle.json')
            try:
                g.bootstrap()
                continued=g.advance()['records'];self.assertEqual(len(continued),3)
                self.assertEqual([r['objective']['attempt'] for r in continued],['WAIT']*3)
                self.assertTrue(all(r['consequences']['conditional_routes']['checkpoint_relational_current_unmet']==1 for r in continued))
                g.finish();g.terminal_handoff()
                self.assertEqual(calls,['BOOTSTRAP','ORDINARY','TERMINAL'])
                self.assertTrue(g.engine.verify());self.assertTrue(rt.verify()['valid'])
                alien=deepcopy(queries[1]);alien['actor']='b'
                other,=owner.resolve_analytic_reads([alien])
                self.assertEqual(other['value']['matched_count'],0)
            finally:g.close();rt.close()
            rt=ConstitutiveRuntime(str(db))
            try:self.assertTrue(rt.verify()['valid'])
            finally:rt.close()


    def test_relational_current_guard_real_native_packet(self):
        from um_sorok_organism.types import adult,blank_world
        from um_sorok_organism.semantics import CallbackLLMProvider,ValidatingSemanticService
        from um_sorok_organism.relational_metabolism import link_ref
        from test_relational_metabolism_r4_integrated import form,motif
        for present,active in ((True,True),(True,False),(False,True)):
            with self.subTest(present=present,active=active),TemporaryDirectory() as tmp:
                db=Path(tmp)/'life.sqlite'
                actor=adult('mother','Mother')
                actor['forms']={'care':form('care','CARE',['rebuke']),
                                'authority':form('authority','IMPOSE',['rebuke'])}
                actor['links']=[{'source':'care','target':'authority','relation':'SUPPORTS',
                                 'origin':['fictional-init']}]
                actor['relational_motifs']=[motif()]
                if not active:actor['relational_motifs'][0]['status']='DORMANT'
                actor['projects']=[{'id':'rest','object':'rest','means':['REST'],'priority':0.7,'status':'active'}]
                m={'kind':'OPERATIVE_RELATION','relation_ref':link_ref(actor['links'][0]),
                   'relation':'SUPPORTS','source_form_ref':'care','target_form_ref':'authority'}
                cm={'kind':'ACQUIRED_RELATIONAL_CONFIGURATION','motif_ref':'moralized-care'}
                pol={'actions':[{'action':'REST','option_match':{'project_id':'rest'},
                                 'relational_current_matches':[m,cm]},
                                {'action':'WAIT'}],'formation':{'base':'NONE','rules':[]}}
                policy_check(pol);cp=ConditionalPolicy({'mother':pol})
                checked=[]
                def provider(task,p):
                    if task=='actor_attempt' and p.get('actor',{}).get('id')=='mother':
                        hits=[c for c in p['situated']['currents'] if all(c.get(k)==v for k,v in m.items())]
                        self.assertEqual(len(hits),int(present))
                        if present and active:
                            for mutation in ('duplicate','other','stale','missing_second','duplicate_course'):
                                bad=deepcopy(p)
                                if mutation=='duplicate':bad['situated']['currents'].append(deepcopy(hits[0]))
                                elif mutation=='other':bad['requesting_actor']='another'
                                elif mutation=='stale':bad['accessible']['world_clock']+=1
                                elif mutation=='missing_second':
                                    bad['situated']['currents']=[c for c in bad['situated']['currents'] if c.get('kind')!=cm['kind']]
                                else:
                                    row=next(q for q in bad['practical_options'] if q.get('project_id')=='rest' and q.get('operation')=='REST')
                                    bad['practical_options'].append(deepcopy(row))
                                self.assertEqual(ConditionalPolicy({'mother':pol}).propose(task,bad)['action'],'WAIT')
                                checked.append(True)
                        return cp.propose(task,p)
                    return cp.propose(task,p)
                rt=ConstitutiveRuntime(str(db),semantic=ValidatingSemanticService(CallbackLLMProvider(provider)))
                try:
                    rt.ledger.initialize(blank_world(),[actor])
                    if present:rt.cue(kind='ordinary_contact',tags=['rebuke'],lasting_ticks=4)
                    rt.step('mother')
                    self.assertEqual(rt.ledger.latest_event()['envelope']['payload']['attempt']['action'],
                                     'REST' if present and active else 'WAIT')
                    self.assertTrue(rt.verify()['valid'])
                finally:rt.close()

    def test_checkpoint_shared_verified_cut_preserves_every_actor_projection(self):
        from unittest.mock import patch
        from um_sorok_organism.types import adult,blank_world
        from modern_generation_port_r28 import ANALYTIC_DOMAINS,analytic_domain_metadata
        from developmental_recursion.contracts import canonical
        with TemporaryDirectory() as tmp:
            root=Path(tmp);rt=ConstitutiveRuntime(str(root/'life.db'))
            people=[adult(k,k) for k in ('a','b','c')]
            for a in people:
                a['projects']=[{'id':'rest:'+a['id'],'object':'repos — راحة '+a['id'],
                             'means':['REST'],'priority':.7,'status':'active'}]
            rt.ledger.initialize(blank_world(),people)
            rt.cue(kind='ordinary_contact',tags=['rest'],private_to='a',description='a private sign',lasting_ticks=4)
            o=ModernDevelopmentOwner(rt,'a',root/'owner.db',sourcefree_attested=True)
            reads=[{'kind':'ACTOR_DOMAIN','actor':'a','domain':'projects'},
                   {'kind':'ACTOR_DOMAIN_PAGE','actor':'a','domain':'projects','offset':0,'limit':1},
                   {'kind':'ACTOR_ROW','actor':'a','domain':'projects','row_ref':'id:rest:a'}]
            try:
                before=o.snapshot();raw=rt.ledger.actors()
                with patch.object(rt.ledger,'world',wraps=rt.ledger.world) as w,patch.object(rt.ledger,'actor',wraps=rt.ledger.actor) as a:
                    old_now=o.snapshot();old_people=rt.ledger.actors()
                    old_tips={k:rt.situated(k) for k in old_people}
                    rt.ledger.world(rt.world_id)
                    old_reads=o.resolve_analytic_reads(reads,now=old_now,people=old_people)
                    old_counts=(w.call_count,a.call_count)
                with patch.object(rt.ledger,'world',wraps=rt.ledger.world) as w,patch.object(rt.ledger,'actor',wraps=rt.ledger.actor) as a:
                    ctx=o.context(reads)
                    new_counts=(w.call_count,a.call_count)
                self.assertEqual(new_counts,(old_counts[0]-len(raw),old_counts[1]-len(raw)))
                self.assertEqual(ctx['selected_exact_analytic_reads'],old_reads)
                for aid,person in raw.items():
                    row=ctx['actor_contexts'][aid]
                    self.assertEqual(canonical(row['current_situated']),canonical(old_tips[aid]))
                    for key in ANALYTIC_DOMAINS:
                        if key not in person:continue
                        v=person[key]
                        expected={'count':len(v) if isinstance(v,(list,dict)) else None,
                                  'digest':checkpoint_digest(v),'bytes':len(canonical(v).encode('utf-8'))}
                        self.assertEqual(analytic_domain_metadata(v),expected)
                        self.assertEqual(row['exact_analytic_domain_index'][key],expected)
                self.assertEqual(rt.ledger.actors(),raw);self.assertEqual(o.snapshot(),before)
                self.assertTrue(rt.verify()['valid'])
                print('IE_SHARED_CUT',{'actors':len(raw),'old_world_actor_reads':old_counts,
                                       'new_world_actor_reads':new_counts},flush=True)
            finally:o.close();rt.close()
