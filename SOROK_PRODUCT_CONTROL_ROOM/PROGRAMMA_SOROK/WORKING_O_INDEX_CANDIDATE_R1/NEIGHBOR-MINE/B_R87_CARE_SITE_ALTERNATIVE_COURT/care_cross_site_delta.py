"""Reproduce bounded B experimental alternative from exact detached C file.
Not owner adoption; apply only on a disposable authenticated source copy.
"""
import hashlib,sys
from pathlib import Path
p=Path(sys.argv[1])/'um_sorok_organism'/'care_commitment_genesis.py'
s=p.read_text()
assert hashlib.sha1(('blob '+str(len(s.encode()))+'\0').encode()+s.encode()).hexdigest()=='8521369748edcd45ad2606ce1278cc38d04021f2'
# Reuse existing source-history reader rather than a second parallel qualifier.
start=s.index("        refs=row.get('source_contribution_refs',[])",s.index('def possible_care_practice_revisions'))
end=s.index('        out.append',start)
s=s[:start]+"""        refs=row.get('source_contribution_refs',[])
        source=_qualified_care_sources(actor,row)
        if not source or source[-1]['clock']>=received['clock']:continue
"""+s[end:]
s=s.replace('def _qualified_care_sources(actor,row,site):','def _qualified_care_sources(actor,row):')
s=s.replace('"""Historical care sources survive later contradictory significance."""','"""Standing historical sources do not require the later encounter site.\n\n    The actual received encounter and site-local revision remain separately\n    qualified by the caller; historical contribution locations are conserved.\n    """')
old="and x.get('location')==site and x.get('selection_source')==CHOSEN"
assert s.count(old)==1
s=s.replace(old,"and type(x.get('location')) is str and bool(x['location'])\n          and x.get('selection_source')==CHOSEN")
assert s.count('_qualified_care_sources(actor,row,site)')==2
s=s.replace('_qualified_care_sources(actor,row,site)','_qualified_care_sources(actor,row)')
p.write_text(s)
print(hashlib.sha256(s.encode()).hexdigest())
