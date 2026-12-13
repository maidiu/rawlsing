// CIC physical transport only. Logical schema and evidence authority are unchanged.
// Portable core: same source runs in Node and connector-side V8. No filesystem or network.
const ENTRY = "CONSTITUTIVE_IMPLEMENTATION_COVERAGE_R1.json";
const PARTS = "CIC_PARTITIONS";
const FORMAT = "SOROK_CIC_PHYSICAL_PARTITIONS_V1";
const LOGICAL = "SOROK_O_INDEX_CONSTITUTIVE_IMPLEMENTATION_COVERAGE_R1";
const SECTIONS = ["obligations", "paragraph_routes", "refinement_rounds"];
function fail(ok, code) { if (!ok) throw new Error(code); }

function isObject(x) { return x !== null && typeof x === "object" && !Array.isArray(x); }

function serialize(x) { return JSON.stringify(x) + "\n"; }

function clone(x) { return JSON.parse(JSON.stringify(x)); }

function keysEqual(a,b) { return JSON.stringify(a) === JSON.stringify(b); }

function own(o,k) { return Object.prototype.hasOwnProperty.call(o,k); }

function utf8(s) {
  fail(typeof s==="string","CIC_TEXT_REQUIRED");
  const out=new Uint8Array(s.length*3); let n=0;
  for(let i=0;i<s.length;i++){
    let c=s.charCodeAt(i);
    if(c>=0xd800&&c<=0xdbff&&i+1<s.length&&s.charCodeAt(i+1)>=0xdc00&&s.charCodeAt(i+1)<=0xdfff){
      c=0x10000+((c-0xd800)<<10)+(s.charCodeAt(++i)-0xdc00);
    }else if(c>=0xd800&&c<=0xdfff)c=0xfffd;
    if(c<128)out[n++]=c;
    else if(c<2048){out[n++]=192|(c>>>6);out[n++]=128|(c&63);}
    else if(c<65536){out[n++]=224|(c>>>12);out[n++]=128|((c>>>6)&63);out[n++]=128|(c&63);}
    else{out[n++]=240|(c>>>18);out[n++]=128|((c>>>12)&63);out[n++]=128|((c>>>6)&63);out[n++]=128|(c&63);}
  }
  return out.subarray(0,n);
}

function gitBlob(text) {
  // Git object identity, not a new claim of trust or authority.
  const body=utf8(text), prefix=utf8("blob "+body.length+"\0");
  const n=prefix.length+body.length;
  fail(n<0x20000000,"CIC_BLOB_TOO_LARGE");
  const data=new Uint8Array(Math.ceil((n+9)/64)*64);
  data.set(prefix);data.set(body,prefix.length);data[n]=128;
  const dv=new DataView(data.buffer);dv.setUint32(data.length-4,n*8,false);
  let h0=0x67452301,h1=0xefcdab89,h2=0x98badcfe,h3=0x10325476,h4=0xc3d2e1f0;
  const w=new Int32Array(80),rol=(x,b)=>(x<<b)|(x>>>(32-b));
  for(let p=0;p<data.length;p+=64){
    for(let i=0;i<16;i++)w[i]=dv.getInt32(p+4*i,false);
    for(let i=16;i<80;i++)w[i]=rol(w[i-3]^w[i-8]^w[i-14]^w[i-16],1);
    let a=h0,b=h1,c=h2,d=h3,e=h4;
    for(let i=0;i<80;i++){
      const f=i<20?((b&c)|(~b&d)):i<40?(b^c^d):i<60?((b&c)|(b&d)|(c&d)):(b^c^d);
      const k=i<20?0x5a827999:i<40?0x6ed9eba1:i<60?0x8f1bbcdc:0xca62c1d6;
      const t=(rol(a,5)+f+e+k+w[i])|0;e=d;d=c;c=rol(b,30);b=a;a=t;
    }
    h0=(h0+a)|0;h1=(h1+b)|0;h2=(h2+c)|0;h3=(h3+d)|0;h4=(h4+e)|0;
  }
  return {blob:[h0,h1,h2,h3,h4].map(x=>(x>>>0).toString(16).padStart(8,"0")).join(""),bytes:body.length};
}

function checkLogical(c) {
  fail(isObject(c)&&c.schema===LOGICAL,"CIC_LOGICAL_SCHEMA");
  fail(Array.isArray(c.obligations)&&Array.isArray(c.refinement_rounds)&&isObject(c.paragraph_routes),"CIC_LOGICAL_SECTIONS");
  return c;
}

function idOK(id){return typeof id==="string"&&/^[A-Za-z0-9][A-Za-z0-9_.-]*$/.test(id);}

function pathFor(kind,id) {
  if(kind==="metadata"||kind==="paragraph_routes"){fail(id===undefined,"CIC_SINGLETON_ID");return PARTS+"/"+kind+".json";}
  fail((kind==="obligations"||kind==="refinement_rounds")&&idOK(id),"CIC_PARTITION_ID");
  return PARTS+"/"+kind+"/"+id+".json";
}

function descriptor(kind,value,ordinal) {
  const list=kind==="obligations"||kind==="refinement_rounds";
  fail(isObject(value),"CIC_PARTITION_OBJECT");
  const path=pathFor(kind,list?value.id:undefined),content=serialize(value);
  const d=list?{id:value.id,ordinal,path,...gitBlob(content)}:{path,...gitBlob(content)};
  return {d,content};
}

function snapshotId(m) {
  return gitBlob(serialize({schema:m.schema,logical_schema:m.logical_schema,top_level_order:m.top_level_order,metadata:m.metadata,paragraph_routes:m.paragraph_routes,obligations:m.obligations,refinement_rounds:m.refinement_rounds})).blob;
}

function checkManifest(m) {
  fail(isObject(m)&&m.schema===FORMAT&&m.logical_schema===LOGICAL,"CIC_PHYSICAL_SCHEMA");
  fail(keysEqual(Object.keys(m).sort(),["schema","logical_schema","top_level_order","metadata","paragraph_routes","obligations","refinement_rounds","snapshot","migration_baseline"].sort()),"CIC_MANIFEST_FIELDS");
  const order=m.top_level_order;
  fail(Array.isArray(order)&&order.every(x=>typeof x==="string")&&new Set(order).size===order.length&&["schema",...SECTIONS].every(k=>order.includes(k)),"CIC_TOP_LEVEL_ORDER");
  const seen=new Set();
  function checkD(d,kind,index){
    fail(isObject(d),"CIC_DESCRIPTOR");
    const list=index!==undefined;
    fail(keysEqual(Object.keys(d).sort(),(list?["id","ordinal","path","blob","bytes"]:["path","blob","bytes"]).sort()),"CIC_DESCRIPTOR_FIELDS");
    fail(d.path===pathFor(kind,list?d.id:undefined),"CIC_PARTITION_PATH");
    fail(!seen.has(d.path),"CIC_DUPLICATE_PARTITION");seen.add(d.path);
    if(list)fail(d.ordinal===index,"CIC_PARTITION_ORDER");
    fail(typeof d.blob==="string"&&/^[0-9a-f]{40}$/.test(d.blob)&&Number.isSafeInteger(d.bytes)&&d.bytes>0,"CIC_PARTITION_LOCATOR");
  }
  checkD(m.metadata,"metadata");checkD(m.paragraph_routes,"paragraph_routes");
  for(const k of ["obligations","refinement_rounds"]){
    fail(Array.isArray(m[k]),"CIC_PARTITION_LIST");m[k].forEach((d,i)=>checkD(d,k,i));
  }
  const b=m.migration_baseline;
  fail(isObject(b)&&keysEqual(Object.keys(b).sort(),["commit","blob","bytes","path","partition_snapshot"].sort())&&b.path===ENTRY&&/^[0-9a-f]{40}$/.test(b.commit)&&/^[0-9a-f]{40}$/.test(b.blob)&&Number.isSafeInteger(b.bytes)&&b.bytes>0&&/^[0-9a-f]{40}$/.test(b.partition_snapshot),"CIC_BASELINE_LOCATOR");
  fail(m.snapshot===snapshotId(m),"CIC_MANIFEST_INTEGRITY");
  return m;
}

function allDescriptors(m){return [m.metadata,m.paragraph_routes,...m.obligations,...m.refinement_rounds];}

function buildPartitionedCic(originalText,baselineCommit){
  const c=checkLogical(JSON.parse(originalText)),files=Object.create(null);
  const m={schema:FORMAT,logical_schema:c.schema,top_level_order:Object.keys(c),metadata:null,paragraph_routes:null,obligations:[],refinement_rounds:[]};
  function add(kind,v,i){
    const {d,content}=descriptor(kind,v,i);fail(!own(files,d.path),"CIC_DUPLICATE_PARTITION");files[d.path]=content;return d;
  }
  const metadata=Object.fromEntries(Object.entries(c).filter(([k])=>!SECTIONS.includes(k)));
  m.metadata=add("metadata",metadata);m.paragraph_routes=add("paragraph_routes",c.paragraph_routes);
  for(const k of ["obligations","refinement_rounds"])m[k]=c[k].map((v,i)=>add(k,v,i));
  m.snapshot=snapshotId(m);
  m.migration_baseline={commit:baselineCommit,...gitBlob(originalText),path:ENTRY,partition_snapshot:m.snapshot};
  checkManifest(m);files[ENTRY]=serialize(m);
  return {manifest:m,files};
}

async function loadCic(entryText,readPartition,physicalPaths){
  const m=JSON.parse(entryText);
  if(m.schema===LOGICAL){
    if(physicalPaths!==undefined)fail(physicalPaths.length===0,"CIC_MONOLITH_PARTITION_CONFLICT");
    return checkLogical(m);
  }
  checkManifest(m);
  fail(entryText===serialize(m),"CIC_NONCANONICAL_MANIFEST");
  const expected=allDescriptors(m).map(d=>d.path);
  if(physicalPaths!==undefined){
    fail(Array.isArray(physicalPaths)&&new Set(physicalPaths).size===physicalPaths.length,"CIC_DUPLICATE_PHYSICAL_PATH");
    const paths=new Set(physicalPaths);
    fail(expected.every(p=>paths.has(p)),"CIC_MISSING_PARTITION");
    fail(paths.size===expected.length,"CIC_UNLISTED_PARTITION");
  }
  fail(typeof readPartition==="function","CIC_PARTITION_READER_REQUIRED");
  async function read(d){
    let text;try{text=await readPartition(d.path);}catch(e){throw new Error("CIC_MISSING_PARTITION:"+d.path,{cause:e});}
    fail(typeof text==="string","CIC_MISSING_PARTITION:"+d.path);
    const actual=gitBlob(text);
    fail(actual.bytes===d.bytes&&actual.blob===d.blob,"CIC_PARTITION_INTEGRITY:"+d.path);
    const v=JSON.parse(text);
    fail(isObject(v)&&serialize(v)===text,"CIC_NONCANONICAL_PARTITION:"+d.path);
    if(own(d,"id"))fail(v.id===d.id,"CIC_PARTITION_IDENTITY:"+d.path);
    return v;
  }
  const metadata=await read(m.metadata),routes=await read(m.paragraph_routes);
  fail(metadata.schema===m.logical_schema&&keysEqual(Object.keys(metadata),m.top_level_order.filter(k=>!SECTIONS.includes(k))),"CIC_METADATA_COMPATIBILITY");
  const values={obligations:[],paragraph_routes:routes,refinement_rounds:[]};
  for(const k of ["obligations","refinement_rounds"])for(const d of m[k])values[k].push(await read(d));
  const c=Object.fromEntries(m.top_level_order.map(k=>[k,SECTIONS.includes(k)?values[k]:metadata[k]]));
  return checkLogical(c);
}

function planCicEdit(manifest,{expected_snapshot,replacements=[],append_rounds=[]}){
  checkManifest(manifest);fail(expected_snapshot===manifest.snapshot,"CIC_STALE_MANIFEST");
  const m=clone(manifest),files=Object.create(null),seen=new Set();
  for(const e of replacements){
    const list=e.kind==="obligations"||e.kind==="refinement_rounds";
    fail(list||e.kind==="metadata"||e.kind==="paragraph_routes","CIC_EDIT_KIND");
    const i=list?m[e.kind].findIndex(d=>d.id===e.id):undefined;
    fail(!list||i>=0,"CIC_UNKNOWN_EDIT_ID");
    const old=list?m[e.kind][i]:m[e.kind];
    fail(old.blob===e.expected_blob,"CIC_STALE_PARTITION");
    fail(!seen.has(old.path),"CIC_DUPLICATE_EDIT");seen.add(old.path);
    const {d,content}=descriptor(e.kind,e.value,i);
    fail(d.path===old.path,"CIC_EDIT_IDENTITY");
    if(e.kind==="metadata")fail(e.value.schema===m.logical_schema&&keysEqual(Object.keys(e.value),m.top_level_order.filter(k=>!SECTIONS.includes(k))),"CIC_METADATA_COMPATIBILITY");
    if(d.blob!==old.blob){files[d.path]=content;if(list)m[e.kind][i]=d;else m[e.kind]=d;}
  }
  for(const round of append_rounds){
    const {d,content}=descriptor("refinement_rounds",round,m.refinement_rounds.length);
    fail(!m.refinement_rounds.some(x=>x.id===d.id),"CIC_DUPLICATE_PARTITION");
    m.refinement_rounds.push(d);files[d.path]=content;
  }
  m.snapshot=snapshotId(m);checkManifest(m);files[ENTRY]=serialize(m);
  return {manifest:m,files};
}

export { ENTRY, PARTS, FORMAT, LOGICAL, serialize, gitBlob, snapshotId, checkManifest, allDescriptors, buildPartitionedCic, loadCic, planCicEdit };
