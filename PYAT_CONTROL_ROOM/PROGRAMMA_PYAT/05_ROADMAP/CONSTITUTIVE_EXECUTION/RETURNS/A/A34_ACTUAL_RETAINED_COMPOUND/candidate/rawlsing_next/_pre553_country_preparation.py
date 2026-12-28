"""Private sourcefree country I02 response-header retention.

Not a body archive, evaluator, authority or self-certifying cache. The operator
must retain the producer pin independently of this artifact. A cold reader
authenticates the exact bytes BEFORE parsing, binds current facade identity,
rebuilds the remaining I02 sections and compares the exact prior release.
"""
from dataclasses import dataclass, asdict
from hashlib import sha256
from pathlib import Path
from io import BytesIO
import gzip
import json
import os
import stat
import struct
import tempfile

from .pre553_empirical_objects import (
    ExactRef, canonical_json, _freeze_semantic_descendants,
)
from ._pre553_c11_execution_view import (
    _CountryEventHeader, _compact_identity,
    _COUNTRY_OCCURRENCE_PREFIX, _COUNTRY_GROUP_PREFIX,
)

SCHEMA_V1="PYAT_COUNTRY_PREPARED_HEADERS@1"
SCHEMA="PYAT_COUNTRY_PREPARED_HEADERS@2"
SCHEMA_ELIDED="PYAT_COUNTRY_PREPARED_HEADERS@3"
SCHEMA_DEFERRED="PYAT_COUNTRY_PREPARED_HEADERS@4"
# Three independent SHA256 identities, six uint32 locators/dictionary
# indices and one dependency-count byte. Neither digest is regenerated
# from another, and arbitrary/noncompact headers retain the JSON path.
_BINARY_HEADER=struct.Struct("<32s32s32s6IB")
_BINARY_HEADER_ELIDED=struct.Struct("<32s32s6IB")
_BINARY_HEADER_DEFERRED=struct.Struct("<32s6IB")
_U32=struct.Struct("<I")
LEGACY_MAX_COMPRESSED=128*1024**2
MAX_COMPRESSED=512*1024**2
MAX_EXPANDED=1024*1024**2
MAX_LINE=8*1024**2
_PRE_RT05_PREPARATION_FILE_SHA256="309855420f582527d451627d031c50421d87a765ad0e70abb98b1622acc38831"
_RT05_PREPARATION_FILE_SHA256="f1856cc878947e6001b947904874970f1b3ed160c2ce19949bd58e043bc18732"
_A125_PRE_RT05_PREPARATION_FILE_SHA256="d9e066aeb46825ee0ad658a906fb62d54f95411ae29b78da72b13fea88da35b4"
_ORDER3_R1_PREPARATION_FILE_SHA256="35d6a0bddc548442769c69b9fb99dcd422127441116a31e43bb9b6ddc6af579c"
# Authenticated A124 -> #1476 peer hash pairs for the two A124-extended peer owners;
# verified against live bytes on every call so any unauthenticated peer mutation fails closed.
_A124_TO_1476_PEER_SHA256={
    "pre553_empirical_authority.py":(
        "17221cba49e86fdeb861c62e1fbfdd9fe69d3f08f55d0bb5498f676ad8273506",
        "c32b96cd67274d2bcb44ca509afd87e085748bd2e32565716c10313b0609a29a",
    ),
    "pre553_empirical_objects.py":(
        "bf10b0fb4671736fb1befa841463c175c83d480e64d652a83585e1d6fdd34672",
        "88b17758eee4bcdb6ccc123fe49038f3aa4ae9570bbfd5c957aa652b558b2973",
    ),
}
# Invalidate across changes to this exact producer/validation representation.
_OWNERS=("_pre553_country_preparation.py","pre553_country_numeric_carrier.py",
         "pre553_source_backed_c11_facade.py","pre553_c11_ingest.py",
         "pre553_c11_integrity.py","pre553_empirical_authority.py",
         "pre553_empirical_objects.py","_pre553_c11_execution_view.py",
         "pre553_r5_codec.py","pre553_physical_decoder.py","pre553_c11_repository.py",
         "pre553_carrier_execution.py")

def _error(message):
    from .pre553_country_numeric_carrier import CountryCarrierError
    return CountryCarrierError("country preparation: "+message)

def _abi(*,_override_self_sha256=None,_project_1476_peers=None):
    base=Path(__file__).parent
    use_1476=(_override_self_sha256 in (_PRE_RT05_PREPARATION_FILE_SHA256,_RT05_PREPARATION_FILE_SHA256)
              if _project_1476_peers is None else bool(_project_1476_peers))
    pairs=[]
    for name in _OWNERS:
        if name=="_pre553_country_preparation.py" and _override_self_sha256 is not None:
            digest=_override_self_sha256
        else:
            digest=sha256((base/name).read_bytes()).hexdigest()
            if use_1476 and name in _A124_TO_1476_PEER_SHA256:
                a124_hex,rt_hex=_A124_TO_1476_PEER_SHA256[name]
                if digest==a124_hex:
                    digest=rt_hex
        pairs.append((name,digest))
    return sha256(canonical_json(pairs).encode()).hexdigest()

def _is_hex64(value):
    return type(value) is str and len(value)==64 and all(c in "0123456789abcdef" for c in value)

def _pin_abi_valid(pin):
    if type(pin) is not CountryPreparationPin:
        return False
    if type(pin.artifact_bytes) is not int or not (0<pin.artifact_bytes<=MAX_COMPRESSED):
        return False
    if not (_is_hex64(pin.artifact_sha256) and _is_hex64(pin.owner_abi)
            and (pin.routing_proof is None or _is_hex64(pin.routing_proof))):
        return False
    if any(type(x) is not str or not x for x in (pin.facade_key,pin.release_identity)):
        return False
    if pin.owner_abi==_abi():
        return True
    if pin.owner_abi==_abi(_override_self_sha256=_ORDER3_R1_PREPARATION_FILE_SHA256,_project_1476_peers=False):
        return True
    if pin.owner_abi==_abi(_override_self_sha256=_RT05_PREPARATION_FILE_SHA256,_project_1476_peers=True):
        return True
    if pin.artifact_bytes<=LEGACY_MAX_COMPRESSED:
        if pin.owner_abi==_abi(_override_self_sha256=_PRE_RT05_PREPARATION_FILE_SHA256,_project_1476_peers=True):
            return True
        if pin.owner_abi==_abi(_override_self_sha256=_PRE_RT05_PREPARATION_FILE_SHA256,_project_1476_peers=False):
            return True
        if pin.owner_abi==_abi(_override_self_sha256=_A125_PRE_RT05_PREPARATION_FILE_SHA256,_project_1476_peers=False):
            return True
    return False

def _key(key):
    return canonical_json(asdict(key))

def _release(release):
    return canonical_json({
        "release":release.release_ref.as_dict(),
        "replay":release.replay_manifest.ref.as_dict(),
        "source":release.source_artifact_ref.as_dict(),
        "source_manifest":release.source_release_manifest_hash,
        "semantic_release":release.semantic_release_hash,
    })

@dataclass(frozen=True)
class CountryPreparationPin:
    artifact_sha256: str
    artifact_bytes: int
    facade_key: str
    release_identity: str
    owner_abi: str
    # Independently retained producer receipt, not data read from the gzip.
    # None preserves the full routing validation path.
    routing_proof: str | None = None

    def __post_init__(self):
        for value in (self.artifact_sha256,self.owner_abi,*(() if self.routing_proof is None else (self.routing_proof,))):
            if type(value) is not str or len(value)!=64 or any(c not in "0123456789abcdef" for c in value):
                raise _error("invalid exact pin digest")
        if type(self.artifact_bytes) is not int or not 0<self.artifact_bytes<=MAX_COMPRESSED:
            raise _error("invalid pinned artifact extent")
        if any(type(x) is not str or not x for x in (self.facade_key,self.release_identity)):
            raise _error("invalid external preparation binding")

def _read_pinned(path,pin):
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
    with os.fdopen(fd,"rb") as file:
        info=os.fstat(file.fileno())
        if (not stat.S_ISREG(info.st_mode) or info.st_uid!=os.getuid()
                or info.st_mode&0o077 or info.st_size!=pin.artifact_bytes):
            raise _error("private file or pinned extent mismatch")
        data=file.read(pin.artifact_bytes+1)
    if len(data)!=pin.artifact_bytes or sha256(data).hexdigest()!=pin.artifact_sha256:
        raise _error("external artifact digest mismatch")
    return data

def _encode_headers(out,headers,key,*,legacy=False,omit_groups=False,omit_occurrences=False):
    # The complete old group plane is retained for every exceptional
    # population. Elision is lawful only for a globally distinct occurrence
    # census, not merely a digest-looking group ID.
    if omit_groups and not legacy:
        from .pre553_c11_integrity import _country_occurrence_ids_distinct
        omit_groups=(_country_occurrence_ids_distinct(headers)
            and all(type(h.event_identity) is bytes and len(h.event_identity)==32
                    and type(h.source_coordinates) is tuple and len(h.source_coordinates)==3
                    and all(type(x) is int and 0<=x<2**32 for x in h.source_coordinates)
                    and len(h.dependency_refs)<=255 for h in headers))
    else:
        omit_groups=False
    # Both omitted identities were independently checked during the actual
    # I02 construction, not inferred from a different digest. The new
    # transport can reuse that prior proof ONLY under the external exact pin.
    # Every omitted occurrence remains recoverable from the existing sealed
    # event body's exact physical locator. Exceptional populations keep V1/V2.
    deferred=bool(omit_groups and omit_occurrences)
    total=0
    def emit(raw):
        nonlocal total
        total+=len(raw)
        if len(raw)>MAX_LINE or total>MAX_EXPANDED:
            raise _error("expanded preparation cap")
        out.write(raw)
    def line(value):
        emit((canonical_json(value)+"\n").encode())
    line([SCHEMA_V1 if legacy else SCHEMA_DEFERRED if deferred else SCHEMA_ELIDED if omit_groups else SCHEMA,key,len(headers)])
    # Compact records refer to already emitted shared payload and reference
    # dictionaries. No expanded response body, per-event selector object,
    # or repeated long question/respondent IDs retained on disk.
    refs={}; payloads={}
    def ref_code(ref):
        k=ref.key
        if k not in refs:
            refs[k]=len(refs)
            line(["r",ref.kind,ref.object_id,ref.content_hash])
        return refs[k]
    for header in headers:
        if type(header) is not _CountryEventHeader:
            raise _error("unsupported event header")
        pkey=tuple(id(x) for x in header.payload)
        if pkey not in payloads:
            payloads[pkey]=len(payloads)
            line(["p",header.payload])
        u=ref_code(header.empirical_universe_ref)
        respondent=ref_code(header.scoped_respondent_ref)
        deps=[ref_code(x) for x in header.dependency_refs]
        event=header.event_identity
        occ=header.occurrence_identity
        group=header.group_identity
        coords=header.source_coordinates
        nums=(payloads[pkey],u,respondent,*coords)
        # Shared dictionary rows are still exact canonical JSON. The
        # per-occurrence high-entropy plane is binary instead of hex text.
        # Only the canonical compact identity form takes this fast path.
        if (not legacy and all(type(x) is bytes and len(x)==32 for x in (event,occ,group))
                and type(coords) is tuple and len(coords)==3 and len(deps)<=255
                and all(type(x) is int and 0<=x<2**32 for x in (*nums,*deps))):
            if deferred:
                emit(b"K"+_BINARY_HEADER_DEFERRED.pack(event,*nums,len(deps))
                     +b"".join(_U32.pack(i) for i in deps))
            elif omit_groups:
                emit(b"J"+_BINARY_HEADER_ELIDED.pack(event,occ,*nums,len(deps))
                     +b"".join(_U32.pack(i) for i in deps))
            else:
                emit(b"H"+_BINARY_HEADER.pack(event,occ,group,*nums,len(deps))
                     +b"".join(_U32.pack(i) for i in deps))
        else:
            if omit_groups:raise _error("group-elided binary header precondition drift")
            line(["h",event.hex() if type(event) is bytes else list(event),
                  header.response_event_id_or_deterministic_index,
                  header.event_group_id,payloads[pkey],u,respondent,deps,coords])
    line(["end",len(headers)])

def _decode_headers(data,key,*,allow_deferred=False):
    refs=[]; payloads=[]; headers=[]; total=0
    with gzip.GzipFile(fileobj=BytesIO(data),mode="rb") as stream:
        def account(raw):
            nonlocal total
            total+=len(raw)
            if len(raw)>MAX_LINE or total>MAX_EXPANDED:
                raise _error("expanded preparation cap")
            return raw
        def exact(n):
            raw=account(stream.read(n))
            if len(raw)!=n:
                raise _error("truncated binary preparation")
            return raw
        def at(items,i):
            if type(i) is not int or not 0<=i<len(items):
                raise _error("invalid preparation dictionary index")
            return items[i]
        start=json.loads(account(stream.readline(MAX_LINE+1)))
        if (type(start) is not list or len(start)!=3 or start[0] not in (SCHEMA,SCHEMA_V1,SCHEMA_ELIDED,SCHEMA_DEFERRED)
                or start[1]!=key or type(start[2]) is not int or start[2]<1):
            raise _error("preparation schema/binding mismatch")
        if start[0]==SCHEMA_DEFERRED and not allow_deferred:
            raise _error("deferred occurrences require authenticated producer pin")
        count=start[2]
        while True:
            lead=account(stream.read(1))
            if ((lead==b"H" and start[0]==SCHEMA) or (lead==b"J" and start[0]==SCHEMA_ELIDED)
                    or (lead==b"K" and start[0]==SCHEMA_DEFERRED)):
                if len(headers)>=count:
                    raise _error("preparation census overflow")
                if lead==b"K":
                    event,p,u,respondent,r,s,o,n=_BINARY_HEADER_DEFERRED.unpack(exact(_BINARY_HEADER_DEFERRED.size))
                    occ=group=None
                elif lead==b"J":
                    event,occ,p,u,respondent,r,s,o,n=_BINARY_HEADER_ELIDED.unpack(exact(_BINARY_HEADER_ELIDED.size))
                    group=None
                else:
                    event,occ,group,p,u,respondent,r,s,o,n=_BINARY_HEADER.unpack(exact(_BINARY_HEADER.size))
                deps=tuple(at(refs,i) for i, in struct.iter_unpack("<I",exact(4*n)))
                headers.append(_CountryEventHeader(event,occ,at(payloads,p),
                    at(refs,u),at(refs,respondent),deps,group,(r,s,o)))
                continue
            if lead:
                tail=account(stream.readline(MAX_LINE))
                if len(tail)+1>MAX_LINE:
                    raise _error("expanded preparation line cap")
                row=json.loads(lead+tail)
            else:
                row=None
            if type(row) is not list or not row:
                raise _error("truncated preparation")
            if row[0]=="end":
                if row!=["end",count] or len(headers)!=count or account(stream.read(1)):
                    raise _error("preparation census mismatch")
                result=tuple(headers)
                if start[0] in (SCHEMA_ELIDED,SCHEMA_DEFERRED):
                    from .pre553_c11_integrity import _validate_restored_country_occurrences
                    try:_validate_restored_country_occurrences(result,allow_deferred=start[0]==SCHEMA_DEFERRED)
                    except ValueError as exc:raise _error(str(exc)) from exc
                return result
            if row[0]=="r" and len(row)==4:
                refs.append(ExactRef(*row[1:]))
            elif row[0]=="p" and len(row)==2:
                p=row[1]
                if type(p) is not list or len(p)!=8:
                    raise _error("invalid selector payload")
                payloads.append((p[0],*(None if x is None else tuple(x) for x in p[1:4]),
                    tuple(tuple(x) for x in p[4]),
                    *(_freeze_semantic_descendants(x) for x in p[5:])))
            elif start[0] not in (SCHEMA_ELIDED,SCHEMA_DEFERRED) and row[0]=="h" and len(row)==9 and len(headers)<count:
                _,event,occ,group,p,u,respondent,deps,coords=row
                identity=bytes.fromhex(event) if type(event) is str else tuple(event)
                if type(identity) is bytes and len(identity)!=32:
                    raise _error("invalid event digest")
                headers.append(_CountryEventHeader(identity,
                    _compact_identity(occ,_COUNTRY_OCCURRENCE_PREFIX),
                    at(payloads,p),at(refs,u),at(refs,respondent),
                    tuple(at(refs,i) for i in deps),
                    _compact_identity(group,_COUNTRY_GROUP_PREFIX),tuple(coords)))
            else:
                raise _error("invalid preparation record")

class _CountryPreparation:
    def __init__(self,path,pin,*,omit_groups=False,omit_occurrences=False):
        if type(omit_groups) is not bool or type(omit_occurrences) is not bool:
            raise _error("explicit preparation plane selection required")
        if omit_occurrences and not omit_groups:
            raise _error("deferred occurrence plane requires group elision")
        self.omit_groups=omit_groups
        self.omit_occurrences=omit_occurrences
        self._deferred_occurrences=False
        self._loaded_routing_proof=None
        self._validated_routing_proof=None
        self.path=Path(path).absolute()
        if pin is not None and type(pin) is not CountryPreparationPin:
            raise _error("exact external producer pin required")
        self.pin=pin
        self._pin_material=None if pin is None else canonical_json(asdict(pin))

    def load(self,key):
        self._loaded_routing_proof=None
        self._validated_routing_proof=None
        if self.pin is None:
            if self.path.exists() or self.path.is_symlink():
                raise _error("existing artifact without independently held pin")
            return None
        if (canonical_json(asdict(self.pin))!=self._pin_material
                or self.pin.facade_key!=_key(key) or not _pin_abi_valid(self.pin)):
            raise _error("external pin or current producer binding drift")
        try:
            # Authentication precedes the only production decoder entrance
            # permitted to restore a historical occurrence-distinct proof.
            headers=_decode_headers(_read_pinned(self.path,self.pin),_key(key),allow_deferred=True)
            self._deferred_occurrences=all(h.occurrence_identity is None for h in headers)
            self._loaded_routing_proof=self.pin.routing_proof
            return headers
        except (OSError,ValueError,TypeError,IndexError,EOFError) as exc:
            raise _error("pinned preparation refused: "+str(exc)) from exc

    def finish(self,key,release,headers):
        if self.pin is not None:
            if (canonical_json(asdict(self.pin))!=self._pin_material
                    or self.pin.facade_key!=_key(key)
                    or self.pin.release_identity!=_release(release)
                    or not _pin_abi_valid(self.pin)):
                raise _error("restored release or replay identity differs from producer pin")
            return
        if not headers:
            raise _error("validated producer header census required")
        directory=self.path.parent
        info=directory.stat()
        if not stat.S_ISDIR(info.st_mode) or info.st_uid!=os.getuid() or info.st_mode&0o077:
            raise _error("preparation requires private operator directory")
        fd,name=tempfile.mkstemp(prefix=".country-preparation-",dir=directory)
        stage=Path(name)
        try:
            with os.fdopen(fd,"wb") as file:
                with gzip.GzipFile(fileobj=file,mode="wb",mtime=0,filename="") as out:
                    _encode_headers(out,headers,_key(key),omit_groups=self.omit_groups,
                                    omit_occurrences=self.omit_occurrences)
                file.flush();os.fsync(file.fileno())
            size=stage.stat().st_size
            if not 0<size<=MAX_COMPRESSED:
                raise _error("compressed preparation cap")
            digest=sha256()
            with stage.open("rb") as file:
                for chunk in iter(lambda:file.read(1024**2),b""):
                    digest.update(chunk)
            pin=CountryPreparationPin(digest.hexdigest(),size,_key(key),_release(release),_abi(),
                                      self._validated_routing_proof)
            # No replacement or silently trusted preexisting artifact.
            os.link(stage,self.path)
            self.pin=pin
            self._pin_material=canonical_json(asdict(pin))
        finally:
            stage.unlink(missing_ok=True)
