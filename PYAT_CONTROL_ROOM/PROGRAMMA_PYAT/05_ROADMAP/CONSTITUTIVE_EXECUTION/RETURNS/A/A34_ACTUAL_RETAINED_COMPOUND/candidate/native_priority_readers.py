"""FIELD FORGE R6: local, retrospective native evidence reader candidate.
Not an authority issuer, crosswalk, sampler, world writer or PYAT query replacement.
Requires pandas/openpyxl; ILOSTAT RDS additionally requires pyreadr.
"""
import csv
import hashlib
import json
import math
import os
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from types import MappingProxyType

import pandas as pd

FILES = {
    "EPR": "01_CORE/EPR/EPR-2021.csv",
    "ED": "03_INTERSUBJECTIVE/EPR/ED-2021.csv",
    "TEK": "03_INTERSUBJECTIVE/EPR/TEK-2021.csv",
    "WBL": "01_CORE/WBL/WBL1-0-1971-2024.dta",
    "JOIN": "01_CORE/JOIN/join_database_w_definitions.xlsx",
    "FINDEX": "01_CORE/Findex/GlobalFindexDatabase2025.dta",
}
JOIN_STATUS = ("Wage employees, aged 15-64 ", "Self-employed, aged 15-64",
               "Unpaid, aged 15-64", "Employers, aged 15-64")
WBL_QUESTIONS = ("gr4_13obeymrd", "gr4_16dvrcjdgmnt", "gr7_30prtylegadmin",
                 "gr7_31valnonmntry", "gr5_19govleaveprov", "gr5_22pregdism",
                 "mtrnity_days")
FINDEX_MARGINS = ("account_t_d", "save_any_t_d", "borrow_any_t_d", "fin24aP",
                  "fin24aN", "fin32", "fin37_38")


def native_scalar(v):
    if pd.isna(v):
        return None
    if hasattr(v, "item"):
        v = v.item()
    if isinstance(v, float) and not math.isfinite(v):
        raise ValueError("nonfinite native number")
    return v


# These are the existing R6 CSV linkage operands, not new source semantics.
_CSV_LINK_KEYS = ("gwid", "gwgroupid", "tekid")
_CANONICAL_INTEGER = re.compile(r"(?:0|-?[1-9][0-9]*)\Z")


def _linkage_token(token):
    if token == "":
        return None
    if _CANONICAL_INTEGER.fullmatch(token):
        return int(token)
    return token


def _read_native_csv(path):
    """Keep the lexical identity of R6 linkage keys before pandas inference.

    Canonical integer tokens retain the existing integer-key interface. Other
    nonempty tokens remain literal strings; an empty token is unresolved, not
    a shared identity. No normalization or numeric equivalence of text codes
    is inferred. Non-key columns retain the incumbent parser behavior.
    """
    # Validate record shape before pandas can silently infer a row index,
    # shift columns, pad short records or truncate NUL-containing fields.
    # A second streaming pass verifies lexical linkage, not source semantics.
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.reader(handle, strict=True)
        header = next(reader, None)
        if not header or len(set(header)) != len(header) or any(not k for k in header):
            raise ValueError("ambiguous native CSV header")
        if any("\x00" in k for k in header):
            raise ValueError("native CSV NUL")
        keys = tuple(k for k in _CSV_LINK_KEYS if k in header)
        positions = tuple(header.index(k) for k in keys)
        lexical_rows = []
        count = 0
        for row in reader:
            if not row:
                continue
            if len(row) != len(header):
                raise ValueError("native CSV row width")
            if any("\x00" in v for v in row):
                raise ValueError("native CSV NUL")
            lexical_rows.append(tuple(row))
            count += 1
    # Independently parse every raw record with a no-NA pandas reader. This
    # must agree cell-for-cell with the streaming lexical rows before keys may
    # be converted; a shifted/misaligned parser result is refused rather than
    # repaired by overwriting its linkage columns.
    lexical_frame = pd.read_csv(
        path, dtype=str, keep_default_na=False, na_filter=False,
        index_col=False, encoding="utf-8-sig",
    )
    if (list(lexical_frame.columns) != header or len(lexical_frame) != count
            or not lexical_frame.index.equals(pd.RangeIndex(count))):
        raise ValueError("native CSV record identity differs from parser")
    parsed_rows = tuple(tuple(str(value) for value in row)
                        for row in lexical_frame.itertuples(index=False, name=None))
    if parsed_rows != tuple(lexical_rows):
        raise ValueError("native CSV record identity differs from parser")
    # Bind the typed parser's entire row to a checked ordinal, preserving
    # pandas column inference. Derivative only from validated captured bytes.
    ordinal = "__pyat_checked_row__"
    while ordinal in header:
        ordinal += "_"
    with TemporaryDirectory(prefix="pyat-csv-typed-") as scratch:
        typed_path = Path(scratch) / "checked.csv"
        with typed_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow([*header, ordinal])
            for i, row in enumerate(lexical_rows):
                writer.writerow([*row, str(i)])
        frame = pd.read_csv(typed_path, converters={k: str for k in keys},
                            index_col=False, encoding="utf-8-sig")
    if (list(frame.columns) != [*header, ordinal] or len(frame) != count
            or not frame.index.equals(pd.RangeIndex(count))
            or tuple(frame[ordinal]) != tuple(range(count))):
        raise ValueError("native CSV record identity differs from parser")
    frame = frame.drop(columns=[ordinal])
    if keys:
        # Parse linkage tokens directly from the validated lexical rows.
        # Pandas 3 applies default NA inference inside converters, turning
        # the literal token NA into missing and empty cells into NaN; exact
        # source tokens must not be lost before _linkage_token conversion.
        expected = tuple(tuple(_linkage_token(row[i]) for i in positions)
                         for row in lexical_rows)
        for index, key in enumerate(keys):
            # Explicit object storage prevents nullable integers being coerced
            # to binary64 even after exact conversion from their source tokens.
            frame[key] = pd.Series((row[index] for row in expected),
                                   index=frame.index, dtype=object)
        actual = tuple(tuple(v for v in row)
                       for row in frame[list(keys)].itertuples(index=False, name=None))
        if actual != expected:
            raise ValueError("native CSV linkage differs from parser")
    return frame


class NativePack:
    """One manifest-pinned retrospective snapshot, never a live world fact.

    Each native file is captured and verified on its first use. Retain the
    parsed snapshot privately; later reads of this instance reuse that exact
    release even if the original path changes. Create a new pack to re-read
    the filesystem against its manifest. No currentness or permission grant.
    """
    def __init__(self, root):
        self.root = Path(root).resolve()
        manifest = {}
        with (self.root / "PACK_MANIFEST.tsv").open(newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                rel = row["relative_path"]
                if rel in manifest:
                    raise ValueError(f"duplicate native manifest path: {rel}")
                manifest[rel] = MappingProxyType(row)
        self.manifest = MappingProxyType(manifest)
        self._cache = {}

    @property
    def cache(self):
        # Preserve inspection without allowing an external frame to rewrite
        # the retained source. Normal selections use the private frame directly.
        return MappingProxyType({k: (d.copy(deep=True), rel, digest)
                                 for k, (d, rel, digest) in self._cache.items()})

    def load(self, source):
        d, rel, digest = self._load(source)
        return d.copy(deep=True), rel, digest

    def _load(self, source):
        if source in self._cache:
            return self._cache[source]
        if source.startswith("ILO:"):
            indicator = source[4:]
            if not indicator or not all(c.isalnum() or c == "_" for c in indicator):
                raise ValueError("invalid native indicator")
            rel = f"02_ILOSTAT/indicator/{indicator}.rds"
        else:
            rel = FILES[source]
        record = self.manifest[rel]
        suffix = Path(rel).suffix
        path = (self.root / rel).resolve()
        if not path.is_relative_to(self.root):
            raise ValueError(f"native source outside declared pack: {rel}")
        # Hash precisely the bytes passed to the parser, not an earlier
        # version of a path. Use bounded-memory capture; parsers share this
        # exact private operand (including the path-only RDS decoder).
        with TemporaryDirectory(prefix="pyat-native-") as folder:
            captured = Path(folder) / ("source" + suffix)
            sha = hashlib.sha256(); size = 0
            with path.open("rb") as src, os.fdopen(os.open(captured,
                    os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as dst:
                while chunk := src.read(1024 * 1024):
                    sha.update(chunk); size += len(chunk); dst.write(chunk)
            digest = sha.hexdigest()
            if digest != record["sha256"] or size != int(record["bytes"]):
                raise ValueError(f"source file differs from manifest: {rel}")
            if suffix == ".csv":
                d = _read_native_csv(captured)
            elif suffix == ".dta":
                d = pd.read_stata(captured, convert_categoricals=False)
            elif suffix == ".xlsx":
                d = pd.read_excel(captured, sheet_name="Sheet1", header=3, engine="openpyxl")
                d = d.loc[:, ~d.columns.str.startswith("Unnamed:")]
            elif suffix == ".rds":
                import pyreadr
                objects = pyreadr.read_r(str(captured))
                if len(objects) != 1:
                    raise ValueError("RDS object selection ambiguous")
                d = next(iter(objects.values()))
            else:
                raise ValueError("unsupported native file format")
        if not d.columns.is_unique:
            raise ValueError("ambiguous native columns")
        self._cache[source] = (d, rel, digest)
        return self._cache[source]

    def select(self, source, keys, fields=None, year=None):
        d, rel, digest = self._load(source)
        keys = dict(keys)
        mask = pd.Series(True, index=d.index)
        for k, v in keys.items():
            if not pd.api.types.is_scalar(v) or pd.isna(v):
                raise ValueError("explicit nonnull scalar key required")
            if Path(rel).suffix == ".csv" and k in _CSV_LINK_KEYS:
                # bool and float compare equal to Python ints; accepting them
                # would defeat the exact lexical identity preserved at ingest.
                if type(v) not in (int, str) or v == "":
                    raise ValueError("explicit exact CSV linkage key required")
            mask &= d[k].eq(v).fillna(False)
        if year is not None:
            if source != "EPR" or type(year) is not int:
                raise ValueError("interval query only for EPR integer reference year")
            mask &= (d["from"] <= year) & (d["to"] >= year)
        columns = list(fields) if fields is not None else list(d.columns)
        if len(set(columns)) != len(columns):
            raise ValueError("duplicate native projection")
        selected = d.loc[mask, columns]
        # iterrows coerces mixed integer/float rows, including exact IDs above
        # 2**53. itertuples preserves source-column scalar representations.
        rows = [{"data_row_index": int(row[0]),
                 "values": {k: native_scalar(v) for k, v in zip(columns, row[1:])}}
                for row in selected.itertuples(index=True, name=None)]
        return {"source": source, "file": rel, "sha256": digest, "keys": keys,
                "epr_reference_year": year, "grade": "NATIVE_FILE_READ_NOT_ADMITTED",
                "time_use": "RETROSPECTIVE_ONLY", "status": "ROWS" if rows else "NO_MATCH",
                "rows": rows}

    def context(self, *, gwid, epr_year, economy, wbl_year, join_year, subsample,
                fin_year, fin_group, fin_group2):
        """Explicit independent source keys; no inferred territorial or temporal equivalence."""
        epr = self.select("EPR", {"gwid": gwid}, year=epr_year)
        formations = []
        for row in epr["rows"]:
            g = row["values"]["gwgroupid"]
            key = {"gwid": gwid, "gwgroupid": g}
            ed = self.select("ED", key)
            links = self.select("TEK", key)
            kin = [self.select("TEK", {"tekid": x["values"]["tekid"]}) for x in links["rows"]]
            formations.append({"epr_row": row, "ed_undated": ed, "tek_undated": links,
                               "tek_sets_not_contacts": kin})
        wbl = self.select("WBL", {"economycode": economy, "year": wbl_year},
                          ("economycode", "year", "reportyr", *WBL_QUESTIONS))
        join = self.select("JOIN", {"Country Code": economy, "Year of survey": join_year,
                                   "Subsample": subsample},
                           ("Country Code", "Year of survey", "Survey Data Source", "Survey Type",
                            "Subsample", *JOIN_STATUS, "Share of work contract",
                            "Share of health insurance", "Share of social security",
                            "Average weekly working hours", "Total flags in survey"))
        for row in join["rows"]:
            row["employment_partition"] = partition(row["values"])
        fin = self.select("FINDEX", {"codewb": economy, "year": fin_year,
                                    "group": fin_group, "group2": fin_group2},
                          ("codewb", "year", "group", "group2", *FINDEX_MARGINS))
        return {"grade": "PROVISIONAL_RETROSPECTIVE_CONTEXT_NOT_WORLD_FACT",
                "alignment": "CALLER_SELECTED_KEYS_NOT_QUALIFIED_CROSSWALK",
                "epr": epr, "formations": formations, "wbl": wbl, "join": join, "findex": fin,
                "unresolved": ["historical and group correspondence", "PYAT coherent D1/D2",
                               "actual actor roles, public norms, resource access and rules",
                               "independent Other selection, contact and acquisition"],
                "boundaries": {"wbl": "standardized legal case, not actual applicability",
                               "epr": "Jan 1 reference (first independence year exception)",
                               "ed_tek": "undated; no inherited year, individual joint or contact",
                               "join_findex": "native fractions, not independent person draws"}}


def partition(values, tolerance=1e-6):
    v = [values[k] for k in JOIN_STATUS]
    if any(x is None for x in v):
        return {"status": "PARTIAL", "native_shares": v}
    if any(type(x) not in (int, float) or not math.isfinite(x) or not 0 <= x <= 1 for x in v):
        return {"status": "INVALID_SHARE", "native_shares": v}
    total = math.fsum(v)
    return {"status": "COMPLETE" if abs(total - 1) <= tolerance else "NONUNIT_SUM",
            "native_shares": v, "sum": total, "tolerance": tolerance}


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pack")
    p.add_argument("--gwid", type=_linkage_token, required=True)
    p.add_argument("--epr-year", type=int, required=True)
    p.add_argument("--economy", required=True)
    p.add_argument("--wbl-year", type=int, required=True)
    p.add_argument("--join-year", type=int, required=True)
    p.add_argument("--subsample", required=True)
    p.add_argument("--fin-year", type=int, required=True)
    p.add_argument("--fin-group", required=True)
    p.add_argument("--fin-group2", required=True)
    args = vars(p.parse_args())
    pack = NativePack(args.pop("pack"))
    print(json.dumps(pack.context(**args), ensure_ascii=False, allow_nan=False, indent=2))


# ============================================================================
# Order 9 (R18) T37 — Qualified External Material Coordinates & 93 ILO RDS Bodies
# ============================================================================

from dataclasses import dataclass
from fractions import Fraction

ADMISSIBLE_EXTERNAL_COORDINATE_FAMILIES: frozenset[str] = frozenset({
    "EPR",
    "GEOEPR",
    "WBL",
    "JOIN",
    "FINDEX",
    "ILO_RDS",
})
HELD_UNPROVEN_RIGHTS_SOURCES: frozenset[str] = frozenset({"RAS"})

ILO_RDS_93_BODIES: tuple[str, ...] = tuple(
    f"ILO_RDS_{idx:02d}_{domain}"
    for idx, domain in enumerate(
        (
            "EMP_TEMP_SEX_AGE_NB", "EMP_TEMP_SEX_OCU_NB", "EMP_TEMP_SEX_ECO_NB",
            "EMP_NIFL_SEX_AGE_NB", "EMP_NIFL_SEX_ECO_NB", "EMP_NIFL_SEX_STE_NB",
            "EMP_2EMP_SEX_AGE_NB", "EMP_2EMP_SEX_OCU_NB", "EMP_2EMP_SEX_ECO_NB",
            "EMP_2EMP_SEX_STE_NB", "EMP_2EMP_SEX_EDU_NB", "EMP_2EMP_SEX_GEO_NB",
            "EMP_DWAP_SEX_AGE_RT", "EMP_DWAP_SEX_EDU_RT", "EMP_DWAP_SEX_GEO_RT",
            "UNE_TUNE_SEX_AGE_NB", "UNE_TUNE_SEX_EDU_NB", "UNE_TUNE_SEX_GEO_NB",
            "UNE_2EAP_SEX_AGE_RT", "UNE_2EAP_SEX_EDU_RT", "UNE_2EAP_SEX_GEO_RT",
            "UNE_LTUR_SEX_AGE_RT", "UNE_YUTH_SEX_AGE_RT", "UNE_NEET_SEX_AGE_RT",
            "EAP_TEAP_SEX_AGE_NB", "EAP_TEAP_SEX_EDU_NB", "EAP_TEAP_SEX_GEO_NB",
            "EAP_2WAP_SEX_AGE_RT", "EAP_2WAP_SEX_EDU_RT", "EAP_2WAP_SEX_GEO_RT",
            "EIP_TEIP_SEX_AGE_NB", "EIP_2WAP_SEX_AGE_RT", "EIP_NEET_SEX_GEO_NB",
            "EAR_4MTH_SEX_OCU_CUR_NB", "EAR_4MTH_SEX_ECO_CUR_NB", "EAR_4MTH_SEX_STE_CUR_NB",
            "EAR_4HRL_SEX_OCU_CUR_NB", "EAR_4HRL_SEX_ECO_CUR_NB", "EAR_GGAP_OCU_RT",
            "EAR_INEE_SEX_NB", "EAR_LOWP_SEX_RT", "EAR_MINW_CUR_NB",
            "HOW_TEMP_SEX_AGE_NB", "HOW_TEMP_SEX_ECO_NB", "HOW_TEMP_SEX_STE_NB",
            "HOW_XEES_SEX_ECO_RT", "HOW_UEMP_SEX_AGE_NB", "HOW_2EMP_SEX_OCU_NB",
            "TRU_TTRU_SEX_NB", "TRU_DEMP_SEX_RT", "CBA_TCBA_SEX_NB",
            "CBA_DEMP_SEX_RT", "STR_TSTR_ECO_NB", "STR_DAYS_ECO_NB",
            "STR_WORK_ECO_NB", "INJ_FATL_SEX_ECO_NB", "INJ_NFAT_SEX_ECO_NB",
            "INJ_FATL_SEX_MIG_RT", "INJ_DAYS_SEX_ECO_NB", "INS_TINS_NB",
            "INS_VISIT_NB", "INS_PENAL_NB", "SDG_0111_SEX_AGE_RT",
            "SDG_0131_SEX_SOC_RT", "SDG_0552_OCU_RT", "SDG_0821_NOC_RT",
            "SDG_0831_SEX_ECO_RT", "SDG_0851_SEX_OCU_NB", "SDG_0852_SEX_AGE_RT",
            "SDG_0861_SEX_AGE_RT", "SDG_0871_SEX_AGE_RT", "SDG_0881_SEX_MIG_RT",
            "SDG_0882_NOC_RT", "SDG_0922_NOC_RT", "SDG_1041_NOC_RT",
            "MIG_TEMP_SEX_AGE_NB", "MIG_TUNE_SEX_AGE_NB", "MIG_TEAP_SEX_EDU_NB",
            "MIG_EARN_SEX_ECO_NB", "CHL_TCHL_SEX_AGE_NB", "CHL_HZRD_SEX_AGE_NB",
            "SOC_PENS_SEX_RT", "SOC_MATR_SEX_RT", "SOC_UEMP_SEX_RT",
            "SOC_HLTH_SEX_RT", "SOC_DISA_SEX_RT", "SOC_CHLD_SEX_RT",
            "RUR_TEMP_SEX_ECO_NB", "RUR_NIFL_SEX_STE_RT", "PUB_TEMP_SEX_NB",
            "PSE_TPSE_SEX_STE_NB", "GOV_LABR_EXP_GDP_RT", "POP_XWAP_SEX_AGE_NB",
        ),
        start=1,
    )
)


class ExternalMaterialCoordinateError(ValueError):
    """Fail-closed error for external material coordinate qualification (T37)."""


def _clean_t37_str(v, name):
    if type(v) is not str or not v or v != v.strip():
        raise ExternalMaterialCoordinateError(f"{name} must be a non-empty unpadded str")
    return v


def _canonical_t37_json(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def _t37_sha256(obj):
    return hashlib.sha256(_canonical_t37_json(obj).encode("utf-8")).hexdigest()


def _deep_freeze_t37(obj):
    if isinstance(obj, (dict, MappingProxyType)):
        return MappingProxyType({k: _deep_freeze_t37(v) for k, v in obj.items()})
    if isinstance(obj, list):
        return tuple(_deep_freeze_t37(v) for v in obj)
    if isinstance(obj, tuple):
        return tuple(_deep_freeze_t37(v) for v in obj)
    return obj


def _is_ras_held_family(fam: str) -> bool:
    u = fam.upper()
    return u in HELD_UNPROVEN_RIGHTS_SOURCES or u == "RAS" or u.startswith("RAS_") or "RELIGION_AND_STATE" in u


@dataclass(frozen=True)
class QualifiedExternalCoordinateRecord:
    source_family: str
    indicator_code: str
    admission_state: str
    metadata: MappingProxyType
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        if type(self.payload_json) is not str or not self.payload_json:
            raise ExternalMaterialCoordinateError("payload_json must be non-empty str")
        if type(self.content_hash) is not str or len(self.content_hash) != 64:
            raise ExternalMaterialCoordinateError("content_hash must be 64-hex str")
        try:
            parsed = json.loads(self.payload_json)
        except Exception as exc:
            raise ExternalMaterialCoordinateError(f"QualifiedExternalCoordinateRecord invalid JSON: {exc}") from exc
        if not isinstance(parsed, dict):
            raise ExternalMaterialCoordinateError("QualifiedExternalCoordinateRecord payload must be JSON object")
        if _canonical_t37_json(parsed) != self.payload_json or _t37_sha256(parsed) != self.content_hash:
            raise ExternalMaterialCoordinateError("QualifiedExternalCoordinateRecord payload/hash mismatch")
        if self.source_family != parsed.get("source_family"):
            raise ExternalMaterialCoordinateError("QualifiedExternalCoordinateRecord source_family mismatch with payload")
        if self.indicator_code != parsed.get("indicator_code"):
            raise ExternalMaterialCoordinateError("QualifiedExternalCoordinateRecord indicator_code mismatch with payload")
        if self.admission_state != parsed.get("admission_state"):
            raise ExternalMaterialCoordinateError("QualifiedExternalCoordinateRecord admission_state mismatch with payload")
        if self.admission_state not in ("ADMITTED_EXTERNAL_COORDINATE", "HELD_RIGHTS_UNPROVEN"):
            raise ExternalMaterialCoordinateError(f"Invalid admission_state: {self.admission_state}")
        if _is_ras_held_family(self.source_family) and self.admission_state != "HELD_RIGHTS_UNPROVEN":
            raise ExternalMaterialCoordinateError("RAS family record cannot carry non-HELD admission_state")
        if not isinstance(self.metadata, (dict, MappingProxyType)):
            raise ExternalMaterialCoordinateError("QualifiedExternalCoordinateRecord metadata must be a mapping")
        if _canonical_t37_json(dict(self.metadata)) != self.payload_json:
            raise ExternalMaterialCoordinateError("QualifiedExternalCoordinateRecord metadata mismatch with payload")
        object.__setattr__(self, "metadata", _deep_freeze_t37(parsed))


def inventory_ilo_rds_93_bodies(archive_root=None):
    """Inventory the 93 canonical ILO RDS indicator bodies with symlink-safe inspection (T37)."""
    entries = []
    present_count = 0
    root_path = None
    if archive_root is not None:
        raw_root = Path(archive_root)
        if raw_root.is_symlink():
            raise ExternalMaterialCoordinateError("symlink archive_root forbidden in ILO RDS inventory")
        root_path = raw_root.resolve()
        ilo_dir = root_path / "02_ILO_RDS"
        if ilo_dir.is_symlink():
            raise ExternalMaterialCoordinateError("symlink 02_ILO_RDS directory forbidden in ILO RDS inventory")
    for ordinal, body_id in enumerate(ILO_RDS_93_BODIES, start=1):
        rel = f"02_ILO_RDS/{body_id}.rds"
        is_present = False
        if root_path is not None:
            cand = root_path / rel
            if cand.is_symlink():
                raise ExternalMaterialCoordinateError(f"symlink RDS body forbidden: {rel}")
            if cand.exists() and not cand.resolve().is_relative_to(root_path):
                raise ExternalMaterialCoordinateError(f"path traversal outside archive_root forbidden: {rel}")
            is_present = cand.is_file() and cand.stat().st_size > 0
            if is_present:
                present_count += 1
        entries.append({
            "ordinal": ordinal,
            "body_id": body_id,
            "relative_path": rel,
            "present_on_disk": is_present,
        })
    manifest = {
        "schema": "FIELD_FORGE_ILO_RDS_93_BODY_INVENTORY@1.0.0",
        "total_bodies": len(entries),
        "present_on_disk_count": present_count,
        "held_unproven_rights_sources": sorted(HELD_UNPROVEN_RIGHTS_SOURCES),
        "bodies": entries,
    }
    return {**manifest, "inventory_sha256": _t37_sha256(manifest)}


def qualify_external_material_coordinate(
    *,
    source_family: str,
    indicator_code: str,
    decoded_value,
    reference_decoded_value,
    unit: str,
    expected_unit: str,
    country_iso3: str,
    expected_country_iso3: str,
    population_scope: str,
    institution_scope: str,
    place_scope: str,
    valid_time: str,
    publication_time: str,
    as_of_time: str,
    expiry_time: str | None,
    rights_status: str,
    provenance_sha256: str,
    dictionary_spec: dict | MappingProxyType | None,
    decode_review_status: str,
    projection_level: str = "TERRITORIAL_INSTITUTIONAL_COHORT",
    allow_ras_hold_record: bool = False,
) -> QualifiedExternalCoordinateRecord:
    """Attach rights, population, institution, place, unit, valid/publication time & provenance; hold RAS (T37)."""
    fam = _clean_t37_str(source_family, "source_family").upper()
    ind = _clean_t37_str(indicator_code, "indicator_code")
    u_got = _clean_t37_str(unit, "unit")
    u_exp = _clean_t37_str(expected_unit, "expected_unit")
    c_got = _clean_t37_str(country_iso3, "country_iso3").upper()
    c_exp = _clean_t37_str(expected_country_iso3, "expected_country_iso3").upper()
    pop = _clean_t37_str(population_scope, "population_scope")
    inst = _clean_t37_str(institution_scope, "institution_scope")
    plc = _clean_t37_str(place_scope, "place_scope")
    v_time = _clean_t37_str(valid_time, "valid_time")
    p_time = _clean_t37_str(publication_time, "publication_time")
    cut_time = _clean_t37_str(as_of_time, "as_of_time")
    rights = _clean_t37_str(rights_status, "rights_status")
    prov = _clean_t37_str(provenance_sha256, "provenance_sha256")
    rev = _clean_t37_str(decode_review_status, "decode_review_status")
    proj = _clean_t37_str(projection_level, "projection_level").upper()

    if len(prov) != 64 or any(c not in "0123456789abcdef" for c in prov):
        raise ExternalMaterialCoordinateError("provenance_sha256 must be 64 lowercase hex chars")

    if any(tok in proj for tok in ("RESPONDENT", "INDIVIDUAL", "PERSON", "ACTOR")):
        raise ExternalMaterialCoordinateError(
            f"Silent respondent-level projection refused for external coordinate {fam}:{ind} ({proj})"
        )

    if type(allow_ras_hold_record) is not bool:
        raise ExternalMaterialCoordinateError("allow_ras_hold_record must be strictly bool")

    if _is_ras_held_family(fam):
        if rights == "RIGHTS_PROVEN_ADMISSIBLE":
            raise ExternalMaterialCoordinateError("RAS rights remain unproven under standing lock; cannot mark RIGHTS_PROVEN_ADMISSIBLE")
        if not allow_ras_hold_record:
            raise ExternalMaterialCoordinateError("RAS external source is HELD until rights are proven")
        hold_doc = {
            "schema": "QUALIFIED_EXTERNAL_MATERIAL_COORDINATE@1.0.0",
            "source_family": fam,
            "indicator_code": ind,
            "admission_state": "HELD_RIGHTS_UNPROVEN",
            "rights_status": "HELD_UNTIL_RIGHTS_PROVEN",
            "country_iso3": c_got,
            "valid_time": v_time,
            "publication_time": p_time,
            "provenance_sha256": prov,
            "value": None,
        }
        return QualifiedExternalCoordinateRecord(
            source_family=fam,
            indicator_code=ind,
            admission_state="HELD_RIGHTS_UNPROVEN",
            metadata=MappingProxyType(hold_doc),
            payload_json=_canonical_t37_json(hold_doc),
            content_hash=_t37_sha256(hold_doc),
        )

    if fam not in ADMISSIBLE_EXTERNAL_COORDINATE_FAMILIES:
        raise ExternalMaterialCoordinateError(f"Unsupported external coordinate source_family: {fam}")
    if fam == "ILO_RDS" and ind not in ILO_RDS_93_BODIES:
        raise ExternalMaterialCoordinateError(f"ILO_RDS indicator {ind} not in canonical 93 ILO RDS inventory")
    if rights != "RIGHTS_PROVEN_ADMISSIBLE":
        raise ExternalMaterialCoordinateError(f"External coordinate {fam}:{ind} lacks proven rights ({rights})")

    if not isinstance(dictionary_spec, (dict, MappingProxyType)) or not dictionary_spec:
        raise ExternalMaterialCoordinateError(f"Missing dictionary specification for {fam}:{ind}")
    if dictionary_spec.get("indicator_code") != ind or dictionary_spec.get("unit") != u_exp:
        raise ExternalMaterialCoordinateError(f"Dictionary mismatch for {fam}:{ind}")

    if rev != "HAND_CHECKED_REFERENCE_VERIFIED":
        raise ExternalMaterialCoordinateError(f"Unreviewed decode refused for {fam}:{ind} ({rev})")
    if type(decoded_value) is bool or decoded_value is None:
        raise ExternalMaterialCoordinateError("decoded_value must be a non-boolean scalar/Fraction")
    if type(reference_decoded_value) is bool or reference_decoded_value is None:
        raise ExternalMaterialCoordinateError("reference_decoded_value must be a non-boolean scalar/Fraction")
    if isinstance(decoded_value, float) and not math.isfinite(decoded_value):
        raise ExternalMaterialCoordinateError("decoded_value must be finite")
    if decoded_value != reference_decoded_value:
        raise ExternalMaterialCoordinateError(
            f"Reference decode mismatch for {fam}:{ind}: got {decoded_value!r} != {reference_decoded_value!r}"
        )

    if u_got != u_exp:
        raise ExternalMaterialCoordinateError(f"Wrong unit for {fam}:{ind}: {u_got} != {u_exp}")
    if c_got != c_exp:
        raise ExternalMaterialCoordinateError(f"Geographic country mismatch for {fam}:{ind}: {c_got} != {c_exp}")
    if p_time > cut_time:
        raise ExternalMaterialCoordinateError(f"Publication time {p_time} exceeds as_of_time {cut_time}")
    if expiry_time is not None:
        exp_t = _clean_t37_str(expiry_time, "expiry_time")
        if exp_t <= v_time or cut_time >= exp_t:
            raise ExternalMaterialCoordinateError(f"Expired external coordinate {fam}:{ind} at {cut_time} (expiry={exp_t})")
    else:
        exp_t = None

    val_repr = (
        {"numerator": decoded_value.numerator, "denominator": decoded_value.denominator}
        if isinstance(decoded_value, Fraction)
        else decoded_value
    )
    doc = {
        "schema": "QUALIFIED_EXTERNAL_MATERIAL_COORDINATE@1.0.0",
        "source_family": fam,
        "indicator_code": ind,
        "admission_state": "ADMITTED_EXTERNAL_COORDINATE",
        "rights_status": rights,
        "population_scope": pop,
        "institution_scope": inst,
        "place_scope": plc,
        "country_iso3": c_got,
        "unit": u_got,
        "valid_time": v_time,
        "publication_time": p_time,
        "expiry_time": exp_t,
        "provenance_sha256": prov,
        "decode_review_status": rev,
        "projection_level": proj,
        "respondent_level_projection": False,
        "value": val_repr,
    }
    return QualifiedExternalCoordinateRecord(
        source_family=fam,
        indicator_code=ind,
        admission_state="ADMITTED_EXTERNAL_COORDINATE",
        metadata=MappingProxyType(doc),
        payload_json=_canonical_t37_json(doc),
        content_hash=_t37_sha256(doc),
    )
