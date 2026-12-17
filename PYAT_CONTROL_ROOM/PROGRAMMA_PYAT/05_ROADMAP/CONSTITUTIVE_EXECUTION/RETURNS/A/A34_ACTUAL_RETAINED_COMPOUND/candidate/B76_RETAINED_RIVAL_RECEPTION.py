"""Receive originated scientific rivals through the incumbent Study reader.

Complete retained panels have exactly one signature allocation. No completion
search, hypothetical offer, issuer or sampling-independence claim is needed.
"""
from fractions import Fraction as F
from B69_CONCLUSION_FEASIBILITY import prepare
from B71_JOINT_INQUIRY import _rivals
from B74_DISCOVERY_TO_INQUIRY import rivals


def decide_complete(frozen,frame,rows,axes,mapping,claims,*,eligible_n,signature_cap=65536):
    axes=tuple(axes); rows=tuple(rows)
    mapped=tuple(axes.index(b) for b,_ in mapping.values())
    if any(n and any(row[i] is None for i in mapped) for row,n in rows):
        raise ValueError('complete mapped observation required')
    rs=_rivals(claims,len(frozen.hypotheses))
    p,meta=prepare(frozen,frame,rows,axes,mapping,eligible_n=eligible_n,signature_cap=signature_cap)
    if p is None: return dict(status='HELD',reason=meta['hold'])
    if any(len(ss)!=1 for ss,_ in p.groups): raise ValueError('non-singleton completion')
    counts=[]
    for i,h in enumerate(p.hypotheses):
        n=sum(ss[0][2*i]*c for ss,c in p.groups)
        y=sum(ss[0][2*i+1]*c for ss,c in p.groups)
        if n:
            r=F(y,n); residual=(r-h.q)*h.direction
            loss=h.p*h.p-h.q*h.q-2*(h.p-h.q)*r
            d='REPLICATE' if residual>0 else 'REVERSE' if residual<0 else 'ZERO'
            w='FULL' if loss<0 else 'PROPER' if loss>0 else 'TIE'
        else: d=w='UNDEFINED'
        counts.append((n,y,d,w))
    verdicts=[]
    for r in rs:
        failed=tuple((i,d,w) for i,d,w in r.claims if (d is not None and counts[i][2]!=d) or (w is not None and counts[i][3]!=w))
        verdicts.append((r.name,'IMPOSSIBLE' if failed else 'NECESSARY',failed))
    return dict(status='DECIDED',training_frame=frozen.frame,training_digest=frozen.digest,target_frame=frame,
                eligible_n=eligible_n,groups=p.groups,counts=tuple(counts),classification=tuple(verdicts),
                grade='COMPLETE_COUNT_FRAME_NOT_CAUSAL_OR_INDEPENDENT_SAMPLING_AUTHORITY')


def verify_complete(receipt,*args,**kwargs):
    """Reconstruct unique allocation from supplied exact counts; not an issuer."""
    try:
        return receipt['status']=='DECIDED' and receipt==decide_complete(*args,**kwargs)
    except (KeyError,TypeError,ValueError,IndexError): return False


def investigate_retained(source,panel,frame,targets,features,blocks,domains,*,comparisons,
                         discovery_options,rival_options=None,target_budget=32,signature_cap=65536):
    """Extend A77 Study's actual batched reader, without creating a new owner.

    Only complete retained targets. Partial-data measurement policy remains
    modeled in B73; this function cannot dispatch or read an outside source.
    """
    from mastra.inquiry import Study
    from mastra.families import Held
    if type(source) is not Study: raise Held('incumbent Study required')
    if type(comparisons) is not tuple or not comparisons or any(type(c) is not tuple or len(c)!=4 for c in comparisons):
        raise ValueError('exact retained comparison requests required')
    panel=tuple(panel); source_read=source._scientific_panel(panel)
    results=source.compare_frozen_minority_many(panel,frame,targets,features,blocks,domains,
                    comparisons=comparisons,target_budget=target_budget,**discovery_options)
    frozen=results[0]['frozen']; grammar=rivals(frozen,**(rival_options or {}))
    reads=[]; out=[]
    for (s,p,f,m),result in zip(comparisons,results,strict=True):
        pin,rows=s._scientific_panel(tuple(p))
        if result['source_pin']!=source_read[0] or result['target_pin']!=pin or result['frozen']!=frozen:
            raise Held('changed scientific comparison evidence')
        decision=(decide_complete(frozen,f,rows,p,m,grammar['rivals'],eligible_n=sum(n for _,n in rows),signature_cap=signature_cap)
                  if grammar['status']=='GENERATED' else None)
        out.append(dict(owner_comparison=result,decision=decision)); reads.append((s,tuple(p),pin,rows))
    if source._scientific_panel(panel)!=source_read or any(s._scientific_panel(p)!=(pin,rows) for s,p,pin,rows in reads):
        raise Held('changed scientific evidence during rival reception')
    return dict(frozen=frozen,rival_grammar=grammar,comparisons=tuple(out),grade='RETAINED_OWNER_COMPLETE_RIVAL_RECEPTION_NOT_NATIVE_ISSUANCE')
