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
