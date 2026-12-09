"""Join the two R38 branches only where the common H153 parent is identical."""
import pathlib,shutil,subprocess,json,hashlib,sys
p=pathlib.Path(sys.argv[1]);base=p/'h153A';second=p/'h153B';l=p/'born';r=p/'recursion';d=p/'joint'
git=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest();read=lambda x:x.read_bytes() if x.is_file() else None
files=lambda x:{f.relative_to(x) for f in x.rglob('*') if f.is_file() and '__pycache__' not in f.parts}
assert files(base)==files(second) and all(read(base/n)==read(second/n) for n in files(base)),'H153 distinct parent'
if d.exists():raise ValueError('DESTINATION_EXISTS')
shutil.copytree(base,d);manifest={}
for n in sorted(files(l)|files(r)):
 a,b,c=[read(x/n) for x in (base,l,r)]
 if b==c==a:continue
 if b==c:v=b;method='IDENTICAL'
 elif b==a:v=c;method='RECURSION_ONLY'
 elif c==a:v=b;method='BORN_ONLY'
 else:
  assert all(x is not None for x in (a,b,c)),n
  if n.name=='ordinary_course_formation.py' and c.startswith(a) and c[len(a):].strip().startswith(b'def cultural_ordinary_project_world_available('):
   # Both append at EOF; retain born's complete earlier refactor and append the independent culture-owner helper.
   v=b+c[len(a):];method='BORN_FULL_PLUS_EXACT_RECURSION_APPEND'
  else:
   proc=subprocess.run(['git','merge-file','-p',str(l/n),str(base/n),str(r/n)],capture_output=True);assert proc.returncode==0,(n,proc.stderr);v=proc.stdout;method='THREE_WAY_CLEAN'
 assert v is not None,n
 f=d/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(v);manifest[str(n)]={'parent':git(a) if a else None,'born':git(b) if b else None,'recursion':git(c) if c else None,'result':git(v),'method':method}
(p/'joint_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps(manifest,indent=2))
