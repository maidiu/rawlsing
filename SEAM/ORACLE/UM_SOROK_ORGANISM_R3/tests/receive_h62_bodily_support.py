"""Detached reception of the existing H60/H61 M1 hooks on exact H62 M2.

Only adapt the five owner-authored insertions to the earlier native cut.
Do not patch the repository or authorize this composite as owner source.
"""
from pathlib import Path
import ast
import subprocess
import sys

EXPECTED = {
    'constitution.py': 'a335159ecccaf5991a4ea0c14e8049ba8b5c83bd',
    'runtime.py': '6e758b098bd2902d49f780fae37ab64a51c8313f',
    'bodily_vulnerability.py': '5649497cf994623c35ba40a0916cf660ac158c64',
    'world.py': 'ce252378c3f8705f28364fcb1f44d7d1f0aa2cb4',
    'organism.py': 'f99f581a128ede32e2ac44929d1fd62f9827fba1',
}

def received_path_source(dependency_root):
    dep=dependency_root/'um_sorok_organism'/'artifact_activity.py'
    dep_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=dependency_root,text=True).strip()
    dep_blob=subprocess.check_output(['git','hash-object',str(dep)],cwd=dependency_root,text=True).strip()
    if dep_head!='a0a916c9053ea3547c0d5cf7d0439daf8f1b0d56' or dep_blob!='2f8750d6a85c5496533df28dcd8c381679cab27f':
        raise ValueError('DETACHED_RECEIVED_PATH_DEPENDENCY_DRIFT')
    original=dep.read_text()
    helper,=[node for node in ast.parse(original).body if isinstance(node,ast.FunctionDef) and node.name=='_received_path']
    return ast.get_source_segment(original,helper)


def receive(root,dependency_root):
    if subprocess.check_output(['git','rev-parse','HEAD'], cwd=root, text=True).strip() != '9afc500d6abca9e12d7244965bf683c50141fce4':
        raise ValueError('H62_RECEIVING_HEAD_DRIFT')
    native = root / 'um_sorok_organism'
    for name, expected in EXPECTED.items():
        actual = subprocess.check_output(['git','hash-object',str(native/name)], cwd=root,text=True).strip()
        if actual != expected:
            raise ValueError('H62_RECEIVING_BLOB_DRIFT:'+name)
    def insert(source, anchor, addition):
        if source.count(anchor) != 1:
            raise ValueError('H62_RECEIVING_AMBIGUOUS_ANCHOR:'+anchor)
        return source.replace(anchor, addition+anchor, 1)
    c = (native/'constitution.py').read_text()
    q = (native/'runtime.py').read_text()
    c = insert(c, "    return AccessibleEncounter(actor['id'],world['clock'],location,cues,sorted(set(env)),receipts,counted)\n",
        "    from .bodily_vulnerability import support_access\n"
        "    supports=support_access(world,actor,location,cues)\n"
        "    cues.extend(supports);receipts.extend(c['id'] for c in supports)\n"
        "    if supports:env.append('USE_BODILY_SUPPORT')\n")
    c = insert(c, "    for a,q in actions.items():\n",
        "    from .bodily_vulnerability import present_support_alternatives\n"
        "    if present_support_alternatives(constitution,access):\n"
        "        actions.setdefault('USE_BODILY_SUPPORT',{'action':'USE_BODILY_SUPPORT','score':.045,\n"
        "            'basis':['PRESENT_MATERIAL_BODILY_SUPPORT'],\n"
        "            'opportunity':'MATERIAL_BODILY_MEANS_NOT_ASSUMED_PURPOSE'})\n"
        "    else:actions.pop('USE_BODILY_SUPPORT',None)\n")
    c = insert(c, "        # A learned relation of distributed practical power can add a real\n",
        "        if option['action']=='USE_BODILY_SUPPORT':\n"
        "            option['practical_alternatives']=present_support_alternatives(constitution,attention['focus_access'])\n")
    q = insert(q, "            # An unintended material consequence can become a later trial\n",
        "            if action=='USE_BODILY_SUPPORT' and (option_id is None or selected_alternative is None\n"
        "                    or selected_alternative.get('grounds_status')!='ACTOR_LOCAL_PRESENT_BODILY_SUPPORT'):\n"
        "                raise ValueError('BODILY_SUPPORT_EXACT_ACTOR_OPTION_REQUIRED')\n")
    q = insert(q, "        if target is not None and principal.target not in (None,target):\n",
        "        if requested_action is None and principal.action=='USE_BODILY_SUPPORT' and (target is not None or object_ref is not None):\n"
        "            raise ValueError('BODILY_SUPPORT_CANNOT_BE_EXTERNALLY_REBOUND')\n")
    # H62 predates artifact_activity; H61 already imports its exact
    # actor receipt qualifier. Receive only that existing pure helper from
    # independently selected C56; do not import unrelated loan operations.
    received=received_path_source(dependency_root)
    body=(native/'bodily_vulnerability.py').read_text()
    anchor="def _personally_lived_dependent_course(world,actor,child,site,authority):\n"
    body=insert(body,anchor,received+"\n\n")
    imp="    from .artifact_activity import _received_path\n"
    if body.count(imp)!=1:raise ValueError('H62_RECEIVED_PATH_IMPORT_DRIFT')
    body=body.replace(imp,"",1)
    # Validate every translation before writing any.
    compile(c,'constitution.py','exec')
    compile(q,'runtime.py','exec')
    compile(body,'bodily_vulnerability.py','exec')
    for name,source in [('constitution.py',c),('runtime.py',q),('bodily_vulnerability.py',body)]:
        path = native/name
        path.write_text(source)
        print(name,subprocess.check_output(['git','hash-object',str(path)],cwd=root,text=True).strip())

def receive_title(root,dependency_root):
    """Translate only the existing receipt qualifier onto detached H49."""
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()
    if head!='f3736f8c0155443484e5476f14790fea17c49063':
        raise ValueError('H49_RECEIVING_HEAD_DRIFT')
    path=root/'um_sorok_organism'/'material_succession.py'
    blob=subprocess.check_output(['git','hash-object',str(path)],cwd=root,text=True).strip()
    if blob!='bc141f5e4e41c0095da61bb25d19d4fbfbeb5362':
        raise ValueError('H49_RECEIVING_BLOB_DRIFT')
    original=path.read_text()
    anchor='def projected_title_opportunities(actor,world,access):\n'
    imp='    from .artifact_activity import _received_path\n'
    if original.count(anchor)!=1 or original.count(imp)!=1:
        raise ValueError('H49_RECEIVING_ANCHOR_DRIFT')
    source=original.replace(anchor,received_path_source(dependency_root)+'\n\n'+anchor,1).replace(imp,'',1)
    compile(source,str(path),'exec')
    path.write_text(source)
    print(path.name,subprocess.check_output(['git','hash-object',str(path)],cwd=root,text=True).strip())

if __name__ == '__main__':
    roots=Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve()
    if len(sys.argv)==3:receive(*roots)
    elif len(sys.argv)==4 and sys.argv[3]=='H49':receive_title(*roots)
    else:raise ValueError('DETACHED_RECEIVING_SCOPE')
