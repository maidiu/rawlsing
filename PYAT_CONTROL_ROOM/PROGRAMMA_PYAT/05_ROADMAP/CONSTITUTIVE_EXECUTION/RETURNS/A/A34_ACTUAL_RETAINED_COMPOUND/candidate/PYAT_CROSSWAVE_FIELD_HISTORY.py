"""Cross-wave HARMONIZER & external structural field/history bridge (PK-4 & PK-5).

Connects:
1. External structural readers (native_priority_readers.py: EPR, WBL, JOIN, FINDEX)
   to country-wave RecruitedScientificStudy instances without fabricating actor
   contact or replacing native survey queries (PK-4).
2. HARMONIZER semantic node_id comparability bindings across distinct waves or
   country partitions (e.g., SRC04 ArabBarometer 1 <-> SRC33 WVS 1 <-> SRC36
   ArabBarometer 9) into exact rational (Fraction) P07-compatible endpoint joint
   calibrations driving mastra.history.backfill, B78_COMPOSITION_TRANSFER, and
   C176_HETEROGENEOUS_FORMATION_CONTEXT — with zero CRISJ/MINE3 dependency (PK-5).
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path
import re
from typing import Any, Callable, Mapping, Sequence

from mastra import history as mastra_history
from mastra.families import Event, Held, match
from mastra.predict import cells as mastra_cells
from NATIVE_RETAINED_MASTRA_ADAPTER import QualifiedAxis, RecruitedScientificStudy
from PYAT_OD_HARMONIZER_COMPILER import (
    AxisEffectiveODSpec,
    HarmonizerMembership,
    canonical_harmonizer_survey_key,
    is_valid_discriminating_comparison,
)
from rawlsing_next.pre553_empirical_objects import ExactRef, canonical_json, semantic_hash


class CrossWaveFieldHistoryError(ValueError):
    """Fail-closed error for cross-wave HARMONIZER and structural field composition."""


class Rule8ArticulationHoldError(CrossWaveFieldHistoryError):
    """Raised when a force='possible_bridge' membership is treated as direct without a discriminating comparison."""


class ScalarHegemonyBanError(CrossWaveFieldHistoryError):
    """Raised when any caller attempts to compute or emit a banned scalar hegemony score or barred authority claim."""


BARRED_AUTHORITY_CLAIMS: frozenset[str] = frozenset({
    "FIELD",
    "FIELD_SPECIFIC_CAPITAL",
    "CONVERSION",
    "HEGEMONY",
    "HOMOLOGY",
    "PRESSURE_PATHWAY",
    "STRUCTURAL_MECHANISM",
})

E117_SEVEN_DIMENSIONS: tuple[str, ...] = (
    "prevalence",
    "reach",
    "high_position_alignment",
    "political_institutional_alignment",
    "geography_and_centrality",
    "persistence_and_expansion",
    "countercomplexes",
)

BANNED_SCALAR_HEGEMONY_FIELD_KEYS: frozenset[str] = frozenset({
    "hegemony_index",
    "hegemony_score",
    "scalar_hegemony_score",
    "imperial_pressure_float",
    "subalternity_score",
    "u_emp",
})

WB_PANEL36_AGGREGATE_ISO3_CODES: frozenset[str] = frozenset({
    "AFE", "AFW", "ARB", "CEB", "CSS", "EAP", "EAR", "EAS", "ECA", "ECS",
    "EMU", "EUU", "FCS", "HIC", "HPC", "IBD", "IBT", "IDA", "IDB", "IDX",
    "INX", "LAC", "LCN", "LDC", "LIC", "LMC", "LMY", "LTE", "MEA", "MIC",
    "MNA", "NAC", "OED", "OSS", "PRE", "PSS", "PST", "SAS", "SSA", "SSF",
    "SST", "TEA", "TEC", "TLA", "TMN", "TSA", "TSS", "UMC", "WLD",
})

_ISO3_TO_GSDB_STATE_NAMES: Mapping[str, frozenset[str]] = {
    "AFG": frozenset({"AFGHANISTAN"}),
    "AGO": frozenset({"ANGOLA"}),
    "ALB": frozenset({"ALBANIA"}),
    "ARE": frozenset({"UNITED ARAB EMIRATES"}),
    "ARG": frozenset({"ARGENTINA"}),
    "ARM": frozenset({"ARMENIA"}),
    "ATG": frozenset({"ANTIGUA AND BARBUDA"}),
    "AUS": frozenset({"AUSTRALIA"}),
    "AUT": frozenset({"AUSTRIA"}),
    "AZE": frozenset({"AZERBAIJAN"}),
    "BDI": frozenset({"BURUNDI"}),
    "BEL": frozenset({"BELGIUM"}),
    "BEN": frozenset({"BENIN"}),
    "BFA": frozenset({"BURKINA FASO"}),
    "BGD": frozenset({"BANGLADESH"}),
    "BGR": frozenset({"BULGARIA"}),
    "BHR": frozenset({"BAHRAIN"}),
    "BHS": frozenset({"BAHAMAS"}),
    "BIH": frozenset({"BOSNIA AND HERZEGOVINA"}),
    "BLR": frozenset({"BELARUS"}),
    "BLZ": frozenset({"BELIZE"}),
    "BOL": frozenset({"BOLIVIA"}),
    "BRA": frozenset({"BRAZIL"}),
    "CAF": frozenset({"CENTRAL AFRICAN REPUBLIC"}),
    "CAN": frozenset({"CANADA"}),
    "CHE": frozenset({"SWITZERLAND"}),
    "CHL": frozenset({"CHILE"}),
    "CHN": frozenset({"CHINA"}),
    "CIV": frozenset({"COTE D'IVOIRE"}),
    "CMR": frozenset({"CAMEROON"}),
    "COD": frozenset({"CONGO, DEMOCRATIC REPUBLIC OF THE", "DEMOCRATIC REPUBLIC OF THE CONGO"}),
    "COG": frozenset({"CONGO", "CONGO (BRAZZAVILLE)"}),
    "COL": frozenset({"COLOMBIA"}),
    "COM": frozenset({"COMOROS"}),
    "CRI": frozenset({"COSTA RICA"}),
    "CUB": frozenset({"CUBA"}),
    "CYP": frozenset({"CYPRUS", "CYPRUS (NORTHERN)"}),
    "CZE": frozenset({"CZECH REPUBLIC", "CZECHOSLOVAKIA"}),
    "DEU": frozenset({"GERMANY", "GERMAN DEMOCRATIC REPUBLIC"}),
    "DJI": frozenset({"DJIBOUTI"}),
    "DMA": frozenset({"DOMINICA"}),
    "DNK": frozenset({"DENMARK"}),
    "DOM": frozenset({"DOMINICAN REPUBLIC"}),
    "DZA": frozenset({"ALGERIA"}),
    "ECU": frozenset({"ECUADOR"}),
    "EGY": frozenset({"EGYPT", "EGYPT, ARAB REP."}),
    "ERI": frozenset({"ERITREA"}),
    "ESP": frozenset({"SPAIN"}),
    "EST": frozenset({"ESTONIA"}),
    "ETH": frozenset({"ETHIOPIA (EXCLUDES ERITREA)", "ETHIOPIA"}),
    "FIN": frozenset({"FINLAND"}),
    "FJI": frozenset({"FIJI"}),
    "FRA": frozenset({"FRANCE"}),
    "GAB": frozenset({"GABON"}),
    "GBR": frozenset({"UNITED KINGDOM"}),
    "GEO": frozenset({"GEORGIA"}),
    "GHA": frozenset({"GHANA"}),
    "GIB": frozenset({"GIBRALTAR"}),
    "GIN": frozenset({"GUINEA"}),
    "GMB": frozenset({"GAMBIA", "GAMBIA, THE"}),
    "GNB": frozenset({"GUINEA-BISSAU"}),
    "GNQ": frozenset({"EQUATORIAL GUINEA"}),
    "GRC": frozenset({"GREECE"}),
    "GRD": frozenset({"GRENADA"}),
    "GTM": frozenset({"GUATEMALA"}),
    "GUY": frozenset({"GUYANA"}),
    "HKG": frozenset({"HONG KONG"}),
    "HND": frozenset({"HONDURAS"}),
    "HRV": frozenset({"CROATIA"}),
    "HTI": frozenset({"HAITI"}),
    "HUN": frozenset({"HUNGARY"}),
    "IDN": frozenset({"INDONESIA"}),
    "IND": frozenset({"INDIA"}),
    "IRL": frozenset({"IRELAND"}),
    "IRN": frozenset({"IRAN"}),
    "IRQ": frozenset({"IRAQ"}),
    "ISL": frozenset({"ICELAND"}),
    "ISR": frozenset({"ISRAEL"}),
    "ITA": frozenset({"ITALY"}),
    "JAM": frozenset({"JAMAICA"}),
    "JOR": frozenset({"JORDAN", "TRANSJORDAN"}),
    "JPN": frozenset({"JAPAN"}),
    "KAZ": frozenset({"KAZAKHSTAN"}),
    "KEN": frozenset({"KENYA"}),
    "KGZ": frozenset({"KYRGYZSTAN"}),
    "KHM": frozenset({"CAMBODIA"}),
    "KIR": frozenset({"KIRIBATI"}),
    "KOR": frozenset({"KOREA, SOUTH", "SOUTH KOREA"}),
    "KWT": frozenset({"KUWAIT"}),
    "LAO": frozenset({"LAOS"}),
    "LBN": frozenset({"LEBANON"}),
    "LBR": frozenset({"LIBERIA"}),
    "LBY": frozenset({"LIBYA"}),
    "LIE": frozenset({"LIECHTENSTEIN"}),
    "LKA": frozenset({"SRI LANKA", "CEYLON"}),
    "LSO": frozenset({"LESOTHO"}),
    "LTU": frozenset({"LITHUANIA"}),
    "LUX": frozenset({"LUXEMBOURG"}),
    "LVA": frozenset({"LATVIA"}),
    "MAR": frozenset({"MOROCCO"}),
    "MCO": frozenset({"MONACO"}),
    "MDA": frozenset({"MOLDOVA"}),
    "MDG": frozenset({"MADAGASCAR", "MALAGASY REPUBLIC"}),
    "MDV": frozenset({"MALDIVES"}),
    "MEX": frozenset({"MEXICO"}),
    "MHL": frozenset({"MARSHALL ISLANDS"}),
    "MKD": frozenset({"MACEDONIA", "NORTH MACEDONIA"}),
    "MLI": frozenset({"MALI"}),
    "MLT": frozenset({"MALTA"}),
    "MMR": frozenset({"MYANMAR"}),
    "MNE": frozenset({"MONTENEGRO"}),
    "MOZ": frozenset({"MOZAMBIQUE"}),
    "MRT": frozenset({"MAURITANIA"}),
    "MWI": frozenset({"MALAWI"}),
    "MYS": frozenset({"MALAYSIA", "MALAYA"}),
    "NER": frozenset({"NIGER"}),
    "NGA": frozenset({"NIGERIA"}),
    "NIC": frozenset({"NICARAGUA"}),
    "NLD": frozenset({"NETHERLANDS"}),
    "NOR": frozenset({"NORWAY"}),
    "NPL": frozenset({"NEPAL"}),
    "NRU": frozenset({"NAURU"}),
    "NZL": frozenset({"NEW ZEALAND"}),
    "OMN": frozenset({"OMAN"}),
    "PAK": frozenset({"PAKISTAN"}),
    "PAN": frozenset({"PANAMA"}),
    "PER": frozenset({"PERU"}),
    "PHL": frozenset({"PHILIPPINES"}),
    "PLW": frozenset({"PALAU"}),
    "POL": frozenset({"POLAND"}),
    "PRK": frozenset({"KOREA, NORTH", "NORTH KOREA"}),
    "PRT": frozenset({"PORTUGAL"}),
    "PRY": frozenset({"PARAGUAY"}),
    "PSE": frozenset({"PALESTINE"}),
    "QAT": frozenset({"QATAR"}),
    "ROU": frozenset({"ROMANIA"}),
    "RUS": frozenset({"RUSSIA", "SOVIET UNION"}),
    "RWA": frozenset({"RWANDA"}),
    "SAU": frozenset({"SAUDI ARABIA"}),
    "SDN": frozenset({"SUDAN"}),
    "SEN": frozenset({"SENEGAL"}),
    "SGP": frozenset({"SINGAPORE"}),
    "SLE": frozenset({"SIERRA LEONE"}),
    "SLV": frozenset({"EL SALVADOR"}),
    "SOM": frozenset({"SOMALIA"}),
    "SRB": frozenset({"SERBIA", "YUGOSLAVIA", "FRY"}),
    "SSD": frozenset({"SOUTH SUDAN"}),
    "SUR": frozenset({"SURINAME"}),
    "SVK": frozenset({"SLOVAKIA"}),
    "SVN": frozenset({"SLOVENIA"}),
    "SWE": frozenset({"SWEDEN"}),
    "SYR": frozenset({"SYRIA"}),
    "TCD": frozenset({"CHAD"}),
    "TGO": frozenset({"TOGO"}),
    "THA": frozenset({"THAILAND"}),
    "TJK": frozenset({"TAJIKISTAN"}),
    "TKM": frozenset({"TURKMENISTAN"}),
    "TUN": frozenset({"TUNISIA"}),
    "TUR": frozenset({"TURKEY"}),
    "TWN": frozenset({"TAIWAN"}),
    "TZA": frozenset({"TANZANIA"}),
    "UGA": frozenset({"UGANDA"}),
    "UKR": frozenset({"UKRAINE"}),
    "URY": frozenset({"URUGUAY"}),
    "USA": frozenset({"UNITED STATES"}),
    "UZB": frozenset({"UZBEKISTAN"}),
    "VEN": frozenset({"VENEZUELA"}),
    "VNM": frozenset({"VIETNAM", "NORTH VIETNAM", "SOUTH VIETNAM"}),
    "VUT": frozenset({"VANUATU"}),
    "XKX": frozenset({"KOSOVO"}),
    "YEM": frozenset({"YEMEN"}),
    "ZAF": frozenset({"SOUTH AFRICA"}),
    "ZMB": frozenset({"ZAMBIA"}),
    "ZWE": frozenset({"ZIMBABWE", "RHODESIA"}),
}


def _gsdb_row_matches_iso3(row: Mapping[str, Any], iso3_norm: str) -> bool:
    target_names = _ISO3_TO_GSDB_STATE_NAMES.get(iso3_norm)
    for col in ("sanctioning_state", "sanctioned_state"):
        raw = (row.get(col) or "").strip().upper()
        if not raw:
            continue
        if target_names is not None:
            if raw in target_names:
                return True
            tokens = {t.strip() for t in raw.split(",") if t.strip()}
            if tokens & target_names:
                return True
            for tname in target_names:
                if re.search(rf"(?<![A-Z]){re.escape(tname)}(?![A-Z])", raw):
                    return True
        else:
            tokens = {t.strip() for t in raw.split(",") if t.strip()}
            if iso3_norm in tokens:
                return True
    return False


def _assert_no_banned_scalar_hegemony_fields(obj: Any, context_label: str) -> None:
    if isinstance(obj, Mapping):
        for k, v in obj.items():
            kn = re.sub(r"[\s\-]+", "_", str(k).strip()).lower()
            if kn in BANNED_SCALAR_HEGEMONY_FIELD_KEYS:
                raise ScalarHegemonyBanError(
                    f"SCALAR_SCORE_FIELD_FORBIDDEN_IN_E117_DIMENSION:{context_label}:{k}"
                )
            _assert_no_banned_scalar_hegemony_fields(v, context_label)
    elif isinstance(obj, (list, tuple, set, frozenset)):
        for item in obj:
            _assert_no_banned_scalar_hegemony_fields(item, context_label)


PANEL36_STAPLE_INDICATORS: tuple[str, ...] = (
    "BM.GSR.FCTY.CD",
    "BM.TRF.PWKR.CD.DT",
    "BX.GSR.FCTY.CD",
    "BX.TRF.PWKR.CD.DT",
    "BX.TRF.PWKR.DT.GD.ZS",
    "DT.TDS.DECT.EX.ZS",
    "EG.IMP.CONS.ZS",
    "FI.RES.TOTL.MO",
    "TM.VAL.AGRI.ZS.UN",
    "TM.VAL.FOOD.ZS.UN",
    "TM.VAL.FUEL.ZS.UN",
    "TT.PRI.MRCH.XD.WD",
)

EXTERNAL_STRUCTURAL_ESTATE_36: Mapping[int, Mapping[str, Any]] = {
    1: {"id": 1, "tranche": "R1_CORE", "rel_path": "priority_core_r6/01_CORE/EPR/EPR-2021.csv", "domain": "D4"},
    2: {"id": 2, "tranche": "R1_CORE", "rel_path": "priority_core_r6/01_CORE/Findex/GlobalFindexDatabase2025.dta", "domain": "D2"},
    3: {"id": 3, "tranche": "R1_CORE", "rel_path": "priority_core_r6/01_CORE/JOIN/join_database_w_definitions.xlsx", "domain": "D2"},
    4: {"id": 4, "tranche": "R1_CORE", "rel_path": "priority_core_r6/01_CORE/WBL/WBL1-0-1971-2024.dta", "domain": "D4"},
    5: {"id": 5, "tranche": "R1_CORE", "rel_path": "priority_core_r6/03_INTERSUBJECTIVE/EPR/ED-2021.csv", "domain": "D1"},
    6: {"id": 6, "tranche": "R1_CORE", "rel_path": "priority_core_r6/03_INTERSUBJECTIVE/EPR/TEK-2021.csv", "domain": "D1"},
    7: {"id": 7, "tranche": "R1_MACRO", "rel_path": "hegemony_macro_expansion/EPR_DATASET_FAMILY/2023_beta/core/EPR-2023.csv", "domain": "D4"},
    8: {"id": 8, "tranche": "R1_MACRO", "rel_path": "hegemony_macro_expansion/EPR_DATASET_FAMILY/2023_beta/geoepr/GeoEPR-2023.csv", "domain": "D1"},
    9: {"id": 9, "tranche": "R1_MACRO", "rel_path": "hegemony_macro_expansion/EPR_DATASET_FAMILY/2023_beta/acd2epr/ACD2EPR-2023.csv", "domain": "D4"},
    10: {"id": 10, "tranche": "R1_MACRO", "rel_path": "hegemony_macro_expansion/RELIGION_AND_STATE/data/RAS3_COMPLETE_ARDA.sav", "domain": "D4"},
    11: {"id": 11, "tranche": "R1_MACRO", "rel_path": "hegemony_macro_expansion/extracts/ilostat_labor_regime_1970_2026.csv.gz", "domain": "D2"},
    12: {"id": 12, "tranche": "R1_MACRO", "rel_path": "hegemony_macro_expansion/extracts/vdem_v16_hegemony_1970_2026.csv.gz", "domain": "D4"},
    13: {"id": 13, "tranche": "R1_MACRO", "rel_path": "hegemony_macro_expansion/extracts/wid_macro_concentration_1970_2026.csv.gz", "domain": "D2"},
    14: {"id": 14, "tranche": "R2_IMPERIAL", "rel_path": "imperial_pillars_r2/FARA_All_ForeignPrincipals.csv.zip", "domain": "D7"},
    15: {"id": 15, "tranche": "R2_IMPERIAL", "rel_path": "imperial_pillars_r2/FARA_All_Registrants.csv.zip", "domain": "D7"},
    16: {"id": 16, "tranche": "R2_IMPERIAL", "rel_path": "imperial_pillars_r2/FGZ2023_global_offshore_wealth.xlsx", "domain": "D5"},
    17: {"id": 17, "tranche": "R2_IMPERIAL", "rel_path": "imperial_pillars_r2/icij_offshore_haven_coupling_panel.csv.gz", "domain": "D5"},
    18: {"id": 18, "tranche": "R2_IMPERIAL", "rel_path": "imperial_pillars_r2/opensanctions_country_bloc_panel.csv.gz", "domain": "D3"},
    19: {"id": 19, "tranche": "R2_IMPERIAL", "rel_path": "imperial_pillars_r2/vine_us_military_bases_1776_2021.xlsx", "domain": "D1"},
    20: {"id": 20, "tranche": "R2_IMPERIAL", "rel_path": "imperial_pillars_r2/wb_imperial_finance_debt_aid_arms_1970_2025.csv.gz", "domain": "D3"},
    21: {"id": 21, "tranche": "R2B_DIPLOMATIC", "rel_path": "imperial_pillars_r2/r2b_diplomatic_archival/plusd_cable_metadata_country_year_1966_2010.csv.gz", "domain": "D6"},
    22: {"id": 22, "tranche": "R2B_DIPLOMATIC", "rel_path": "imperial_pillars_r2/r2b_diplomatic_archival/unga_rollcall_voting_agreement_1946_2026.csv.gz", "domain": "D6"},
    23: {"id": 23, "tranche": "R2_GSDB", "rel_path": "imperial_pillars_r2/gsdb_v5_financial/GSDB-FS.csv", "domain": "D3", "guard": "NON_ADDITIVE_CASE_EPISODES"},
    24: {"id": 24, "tranche": "R2_GSDB", "rel_path": "imperial_pillars_r2/gsdb_v5_financial/GSDB-R5.csv", "domain": "D3", "guard": "NON_ADDITIVE_CASE_EPISODES"},
    25: {"id": 25, "tranche": "R2_ATLAS", "rel_path": "imperial_pillars_r2/atlas_offshore/Atlas_Effective_tax_rates_Nov_2024.xlsx", "domain": "D6"},
    26: {"id": 26, "tranche": "R2_ATLAS", "rel_path": "imperial_pillars_r2/atlas_offshore/Atlas_Offshore_Financial_Wealth_Dataset.xlsx", "domain": "D5"},
    27: {"id": 27, "tranche": "R2_ATLAS", "rel_path": "imperial_pillars_r2/atlas_offshore/Atlas_Offshore_Real_Estate.xlsx", "domain": "D5"},
    28: {"id": 28, "tranche": "R2_ATLAS", "rel_path": "imperial_pillars_r2/atlas_offshore/Atlas_Profit_shifting_July_2026.xlsx", "domain": "D6"},
    29: {"id": 29, "tranche": "R3_METABOLIC", "rel_path": "metabolic_circulation_r3/oecd_tiva_value_added_and_embodied_labor_1995_2022.csv.gz", "domain": "D2"},
    30: {"id": 30, "tranche": "R3_METABOLIC", "rel_path": "metabolic_circulation_r3/unsd_gloria_mrio_material_footprint_unequal_exchange_2000_2024.csv.gz", "domain": "D2"},
    31: {"id": 31, "tranche": "R3_METABOLIC", "rel_path": "metabolic_circulation_r3/unsd_ilo_labor_rights_union_repression_food_cliff_panel.csv.gz", "domain": "D4"},
    32: {"id": 32, "tranche": "R3_METABOLIC", "rel_path": "metabolic_circulation_r3/unsd_ilo_unpaid_care_maternal_reproduction_panel.csv.gz", "domain": "D2"},
    33: {"id": 33, "tranche": "R3_METABOLIC", "rel_path": "metabolic_circulation_r3/wb_knomad_bre_knomad_remittances.csv.gz", "domain": "D3", "guard": "KNOMAD_UNIT_MULT_METADATA"},
    34: {"id": 34, "tranche": "R3_METABOLIC", "rel_path": "metabolic_circulation_r3/wb_knomad_mri_knomad_remittances.csv.gz", "domain": "D3", "guard": "KNOMAD_UNIT_MULT_METADATA"},
    35: {"id": 35, "tranche": "R3_METABOLIC", "rel_path": "metabolic_circulation_r3/wb_knomad_mro_knomad_remittances.csv.gz", "domain": "D3", "guard": "KNOMAD_UNIT_MULT_METADATA"},
    36: {"id": 36, "tranche": "R3_METABOLIC", "rel_path": "metabolic_circulation_r3/wb_staple_chokepoints_profit_drain_remittances_1970_2025.csv.gz", "domain": "D3", "guard": "BLOCK_BLANK_ISO3_AGGREGATES"},
}


@dataclass(frozen=True)
class HarmonizedAxisLink:
    role_name: str
    harmonizer_node_id: str
    left_source_id: str
    left_axis_name: str
    right_source_id: str
    right_axis_name: str
    warrant: str


def resolve_harmonizer_axis_links(
    left_specs: Sequence[AxisEffectiveODSpec],
    right_specs: Sequence[AxisEffectiveODSpec],
    *,
    explicit_pairs: Sequence[tuple[str, str, str, str]] = (),
    harmonizer_bundle: Any | None = None,
    allow_possible_bridge_with_discriminator: bool = False,
) -> tuple[HarmonizedAxisLink, ...]:
    """Match left and right wave axes via shared HARMONIZER node_id or explicit caller warrant.

    Enforces 00A R2 Rule #8: `force == 'possible_bridge'` memberships CANNOT auto-link
    across waves as if `force == 'direct'` unless `allow_possible_bridge_with_discriminator=True`
    AND a discriminating `comparisons` entry covers both variables in `harmonizer_bundle`.
    """
    left_by_name = {s.field_name.lower(): s for s in left_specs}
    right_by_name = {s.field_name.lower(): s for s in right_specs}

    comp_index = getattr(harmonizer_bundle, "comparisons_by_var_key", {}) if harmonizer_bundle is not None else {}

    def _has_valid_survey_discriminator(spec: AxisEffectiveODSpec) -> bool:
        canon_key = f"{canonical_harmonizer_survey_key(spec.survey)}:{spec.field_name.strip().lower()}"
        raw_key = f"{spec.survey.strip().lower()}:{spec.field_name.strip().lower()}"
        candidates_c = list(comp_index.get(canon_key, ())) + list(comp_index.get(raw_key, ()))
        return any(is_valid_discriminating_comparison(c) for c in candidates_c)

    if explicit_pairs:
        links = []
        for role_name, l_field, r_field, warrant in explicit_pairs:
            ls = left_by_name.get(l_field.lower())
            rs = right_by_name.get(r_field.lower())
            if ls is None or rs is None or not warrant.strip():
                raise CrossWaveFieldHistoryError(f"invalid explicit harmonized link: {(role_name, l_field, r_field)!r}")
            l_mems = {m.node_id: m for m in ls.harmonizer_memberships if m.force in ("direct", "possible_bridge")}
            r_mems = {m.node_id: m for m in rs.harmonizer_memberships if m.force in ("direct", "possible_bridge")}
            shared_nodes = set(l_mems) & set(r_mems)
            direct_shared = sorted(
                nid for nid in shared_nodes if l_mems[nid].force == "direct" and r_mems[nid].force == "direct"
            )
            if direct_shared:
                node_id = direct_shared[0]
            elif shared_nodes:
                # Shared HARMONIZER node(s) are possible_bridge; enforce Rule #8 discriminator gate
                if not (
                    allow_possible_bridge_with_discriminator
                    and _has_valid_survey_discriminator(ls)
                    and _has_valid_survey_discriminator(rs)
                ):
                    raise Rule8ArticulationHoldError(
                        f"RULE8_POSSIBLE_BRIDGE_REQUIRES_DISCRIMINATOR_COMPARISONS:"
                        f"{ls.survey}:{ls.field_name}<->{rs.survey}:{rs.field_name}@{sorted(shared_nodes)[0]}"
                    )
                node_id = sorted(shared_nodes)[0]
            else:
                node_id = f"explicit:{role_name}"
            links.append(
                HarmonizedAxisLink(
                    role_name=role_name,
                    harmonizer_node_id=node_id,
                    left_source_id=ls.source_id,
                    left_axis_name=ls.field_name,
                    right_source_id=rs.source_id,
                    right_axis_name=rs.field_name,
                    warrant=warrant,
                )
            )
        return tuple(links)

    right_by_node: dict[str, list[AxisEffectiveODSpec]] = {}
    for rs in right_specs:
        for m in rs.harmonizer_memberships:
            if m.node_id:
                right_by_node.setdefault(m.node_id, []).append(rs)

    links = []
    bridge_holds: list[str] = []
    used_right: set[str] = set()
    for ls in left_specs:
        for lm in ls.harmonizer_memberships:
            if lm.force not in ("direct", "possible_bridge"):
                continue
            candidates = [r for r in right_by_node.get(lm.node_id, ()) if r.field_name.lower() not in used_right]
            if len(candidates) == 1:
                rs = candidates[0]
                rm = next((m for m in rs.harmonizer_memberships if m.node_id == lm.node_id), None)
                if lm.force == "possible_bridge" or (rm is not None and rm.force == "possible_bridge"):
                    has_l = _has_valid_survey_discriminator(ls)
                    has_r = _has_valid_survey_discriminator(rs)
                    if not (allow_possible_bridge_with_discriminator and has_l and has_r):
                        bridge_holds.append(f"{ls.survey}:{ls.field_name}<->{rs.survey}:{rs.field_name}@{lm.node_id}")
                        continue
                used_right.add(rs.field_name.lower())
                warrant_mode = (
                    "RULE8_DISCRIMINATED_POSSIBLE_BRIDGE"
                    if (lm.force == "possible_bridge" or (rm is not None and rm.force == "possible_bridge"))
                    else "DIRECT"
                )
                links.append(
                    HarmonizedAxisLink(
                        role_name=lm.node_id,
                        harmonizer_node_id=lm.node_id,
                        left_source_id=ls.source_id,
                        left_axis_name=ls.field_name,
                        right_source_id=rs.source_id,
                        right_axis_name=rs.field_name,
                        warrant=f"HARMONIZER shared node_id={lm.node_id!r} [{warrant_mode}] ({ls.survey}:{ls.field_name} <-> {rs.survey}:{rs.field_name})",
                    )
                )
                break

    if not links and bridge_holds:
        raise Rule8ArticulationHoldError(
            "RULE8_POSSIBLE_BRIDGE_REQUIRES_DISCRIMINATOR_COMPARISONS:" + ",".join(bridge_holds)
        )

    if not links:
        raise CrossWaveFieldHistoryError("no shared HARMONIZER node_id links found; supply HARMONIZER deltas or explicit_pairs")
    return tuple(links)


def _binary_polarity_token(raw_val_json: str, qual: QualifiedAxis) -> str:
    if raw_val_json in qual.reading.positive:
        return "POS"
    if raw_val_json in qual.reading.negative:
        return "NEG"
    return "OTHER_RECORDED"


def _extract_polarized_joint_distribution(
    recruited: RecruitedScientificStudy,
    position_axis: str,
    repertoire_axis: str,
) -> tuple[dict[tuple[str, str], int], int]:
    """Read exact retained native counts and polarize via QualifiedAxis Readings (preserving OTHER_RECORDED such as DK/Refused)."""
    recruited.product._live()
    qual_map = {q.name: q for q in recruited.qualifications}
    if position_axis not in qual_map or repertoire_axis not in qual_map:
        raise CrossWaveFieldHistoryError("position_axis and repertoire_axis must be qualified in RecruitedScientificStudy")

    p_qual = qual_map[position_axis]
    r_qual = qual_map[repertoire_axis]

    proj = recruited.study.project((position_axis, repertoire_axis))
    ans = proj.get("answer") if isinstance(proj, Mapping) else getattr(proj, "answer", None)
    if ans is not None:
        counts: dict[tuple[str, str], int] = {}
        total = 0
        for states, n_val in mastra_cells(ans):
            n = int(n_val)
            if n <= 0:
                continue
            s0 = states[0] if isinstance(states[0], str) else canonical_json(states[0])
            s1 = states[1] if isinstance(states[1], str) else canonical_json(states[1])
            p_tok = _binary_polarity_token(s0, p_qual)
            r_tok = _binary_polarity_token(s1, r_qual)
            counts[(p_tok, r_tok)] = counts.get((p_tok, r_tok), 0) + n
            total += n
        recruited.product._live()
        return counts, total

    # Fallback direct S04 basis marginalization over the retained basis query
    basis_read = recruited.product.read_s04(recruited.basis_query_ref)
    exec_fact = basis_read.first_consumer.execution.facts[0]
    q = recruited.product._workload.catalog.resolve_query_exact(recruited.basis_query_ref)
    tkeys = [
        ExactRef(**c["target_ref"]).key if isinstance(c["target_ref"], Mapping) else c["target_ref"].key
        for c in q.target_arity_and_topology["components"]
    ]
    p_idx = tkeys.index(p_qual.ref.key)
    r_idx = tkeys.index(r_qual.ref.key)
    raw_cells = exec_fact.target_topology["complete_cell_semantic_projection"]
    counts = {}
    total = 0
    for row in raw_cells:
        n = int(row["raw_numerator_support"])
        if n <= 0:
            continue
        cell_v = row["cell"]
        if isinstance(cell_v, Mapping) and "components" in cell_v:
            coords = list(cell_v["components"])
        elif isinstance(cell_v, (list, tuple)):
            coords = list(cell_v)
        else:
            coords = [cell_v]
        p_tok = _binary_polarity_token(canonical_json(coords[p_idx]), p_qual)
        r_tok = _binary_polarity_token(canonical_json(coords[r_idx]), r_qual)
        counts[(p_tok, r_tok)] = counts.get((p_tok, r_tok), 0) + n
        total += n
    recruited.product._live()
    return counts, total


def build_crosswave_p07_comparator(
    left_study: RecruitedScientificStudy,
    right_study: RecruitedScientificStudy,
    *,
    position_link: HarmonizedAxisLink,
    repertoire_link: HarmonizedAxisLink,
    comparison_purpose: str = "PYAT_KLASSIK_HARMONIZED_CROSSWAVE_COMPARISON",
) -> Callable[[], dict[str, Any]]:
    """Construct a live P07-compatible comparator callable for mastra.history.backfill / guarantee.

    Re-verifies live custody/LOCAL_RESULT_SERVE on BOTH retained studies on every
    invocation, computes exact rational joint weights over polarized HARMONIZER
    states (POS, NEG, OTHER_RECORDED — never dropping DK/Refused!), and emits no
    respondent cell counts.
    """
    state_domain = ("POS", "NEG", "OTHER_RECORDED")

    def _compare() -> dict[str, Any]:
        left_study.product._live()
        right_study.product._live()

        l_counts, l_total = _extract_polarized_joint_distribution(
            left_study, position_link.left_axis_name, repertoire_link.left_axis_name
        )
        r_counts, r_total = _extract_polarized_joint_distribution(
            right_study, position_link.right_axis_name, repertoire_link.right_axis_name
        )
        if l_total <= 0 or r_total <= 0:
            return {"state": "HELD_EMPTY_ENDPOINT_SUPPORT", "movement": None}

        positions_out = []
        for pos_tok in state_domain:
            cells_out = []
            for rep_tok in state_domain:
                lf = F(l_counts.get((pos_tok, rep_tok), 0), l_total)
                rf = F(r_counts.get((pos_tok, rep_tok), 0), r_total)
                df = rf - lf
                cells_out.append({
                    "repertoire": rep_tok,
                    "left_joint": {"$exact_fraction": [lf.numerator, lf.denominator]},
                    "right_joint": {"$exact_fraction": [rf.numerator, rf.denominator]},
                    "delta_joint": {"$exact_fraction": [df.numerator, df.denominator]},
                })
            positions_out.append({
                "position": pos_tok,
                "cells": cells_out,
            })

        use_material = {
            "schema": "PYAT_HARMONIZED_CROSSWAVE_P07_USE@1",
            "purpose": comparison_purpose,
            "left_root": left_study.product._question_root(),
            "right_root": right_study.product._question_root(),
            "position_link": {
                "node_id": position_link.harmonizer_node_id,
                "left": f"{position_link.left_source_id}:{position_link.left_axis_name}",
                "right": f"{position_link.right_source_id}:{position_link.right_axis_name}",
                "warrant": position_link.warrant,
            },
            "repertoire_link": {
                "node_id": repertoire_link.harmonizer_node_id,
                "left": f"{repertoire_link.left_source_id}:{repertoire_link.left_axis_name}",
                "right": f"{repertoire_link.right_source_id}:{repertoire_link.right_axis_name}",
                "warrant": repertoire_link.warrant,
            },
        }
        use_hash = semantic_hash(use_material)
        receipt_body = {
            "use_ref": {
                "kind": "HARMONIZED_P07_USE",
                "object_id": f"urn:rawlsing:pyat:harmonized-p07:{use_hash}",
                "content_hash": use_hash,
            },
            "state": "COMPARED_DESCRIPTIVE_ENDPOINTS_NO_LINKAGE",
            "movement": {"positions": positions_out},
        }
        receipt_hash = semantic_hash(receipt_body)
        return {**receipt_body, "receipt_hash": receipt_hash}

    return _compare


def run_crosswave_historical_backfill(
    left_study: RecruitedScientificStudy,
    right_study: RecruitedScientificStudy,
    *,
    position_link: HarmonizedAxisLink,
    repertoire_link: HarmonizedAxisLink,
    premise: str,
    left_time: str = "t0",
    right_time: str = "t1",
    query_state: tuple[str, str] = ("POS", "POS"),
    transition_warrant: str = "unrestricted descriptive state space across harmonized waves",
) -> dict[str, Any]:
    """Execute mastra.history.backfill over two real native retained wave studies."""
    comparator = build_crosswave_p07_comparator(
        left_study,
        right_study,
        position_link=position_link,
        repertoire_link=repertoire_link,
    )
    all_states = tuple(
        canonical_json([p, r])
        for p in ("POS", "NEG", "OTHER_RECORDED")
        for r in ("POS", "NEG", "OTHER_RECORDED")
    )
    allowed_pairs = frozenset((s1, s2) for s1 in all_states for s2 in all_states)
    regime = mastra_history.Regime(
        before=left_time,
        after=right_time,
        allowed=allowed_pairs,
        warrant=transition_warrant,
    )
    times = {left_time: all_states, right_time: all_states}
    target_event = match(**{right_time: canonical_json(list(query_state))})
    return mastra_history.backfill(
        comparator,
        premise=premise,
        times=times,
        left=left_time,
        right=right_time,
        regimes=(regime,),
        event=target_event,
    )


def attach_external_structural_context(
    recruited: RecruitedScientificStudy,
    *,
    external_archive_root: str | Path | None = None,
    country_iso3: str | None = None,
    year: int | None = None,
    preloaded_structural_indicators: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Attach retrospective structural context (native_priority_readers.py) without minting world authority (PK-4)."""
    recruited.product._live()
    import native_priority_readers as npr

    available_files = {}
    if external_archive_root is not None:
        root = Path(external_archive_root).resolve()
        for key, rel in npr.FILES.items():
            candidate = root / rel
            available_files[key] = {
                "relative_path": rel,
                "present": candidate.is_file(),
            }

    if preloaded_structural_indicators is not None:
        _assert_no_banned_scalar_hegemony_fields(preloaded_structural_indicators, "attach_external_structural_context")

    return {
        "schema": "PYAT_STRUCTURAL_FIELD_CONTEXT_BINDING@1",
        "study_product_root": recruited.product._question_root(),
        "source_scope": recruited.source_scope,
        "country_iso3": country_iso3,
        "reference_year": year,
        "reader_module": "native_priority_readers",
        "declared_sources": available_files,
        "structural_indicators": dict(preloaded_structural_indicators or {}),
        "limits": [
            "RETROSPECTIVE_CONTEXT_ONLY",
            "NO_INDIVIDUAL_RESPONDENT_LINKAGE",
            "NO_EXPORT_AUTHORITY",
        ],
    }


def load_guarded_structural_panel_rows(
    external_archive_root: str | Path,
    panel_id: int,
    *,
    iso3: str | None = None,
    year: int | None = None,
    indicator_id: str | None = None,
    allow_aggregate_blank_iso3: bool = False,
    attempt_additive_case_sum: bool = False,
    max_returned_rows: int = 250,
) -> dict[str, Any]:
    """Read rows from one of the 36 external structural datasets with mandatory R2/R3 scale & grain guards.

    - Panel 23/24 (GSDB): blocks additive summing across overlapping multi-year/multi-target sanction cases.
    - Panels 33..35 (KNOMAD): stamps SCALE_UNRESOLVED__PRESERVE_UNIT_MULT_METADATA so UNIT_MULT=0 rows with
      'US$ million' indicator labels are never silently rescaled by 10^6 without explicit calibration.
    - Panel 36 (WB staple chokepoints): blocks the 1,786 blank-iso3 regional aggregate rows by default and
      validates indicator_id against PANEL36_STAPLE_INDICATORS.
    """
    import csv
    import gzip

    if panel_id not in EXTERNAL_STRUCTURAL_ESTATE_36:
        raise CrossWaveFieldHistoryError(f"UNKNOWN_STRUCTURAL_PANEL_ID:{panel_id}")
    meta = EXTERNAL_STRUCTURAL_ESTATE_36[panel_id]
    root = Path(external_archive_root).resolve()
    fpath = root / meta["rel_path"]
    if not fpath.is_file():
        raise CrossWaveFieldHistoryError(f"STRUCTURAL_PANEL_FILE_MISSING:{panel_id}:{fpath}")

    guard = meta.get("guard")
    if guard == "NON_ADDITIVE_CASE_EPISODES" and attempt_additive_case_sum:
        raise CrossWaveFieldHistoryError(
            f"GSDB_NON_ADDITIVE_EPISODE_GUARD: panel {panel_id} contains overlapping dyadic/multi-year sanction episodes"
        )
    if panel_id == 36 and indicator_id is not None and indicator_id not in PANEL36_STAPLE_INDICATORS:
        raise CrossWaveFieldHistoryError(f"PANEL36_UNKNOWN_STAPLE_INDICATOR:{indicator_id}")

    opener = gzip.open if fpath.name.endswith(".gz") else open
    matched: list[dict[str, Any]] = []
    matched_count = 0
    blocked_blank_iso3 = 0
    scale_status = "NATIVE_DECLARED_UNITS"
    if guard == "KNOMAD_UNIT_MULT_METADATA":
        scale_status = "SCALE_UNRESOLVED__PRESERVE_UNIT_MULT_METADATA"
    elif guard == "NON_ADDITIVE_CASE_EPISODES":
        scale_status = "EPISODE_INCIDENCE_NON_ADDITIVE"

    if iso3 is not None:
        if not isinstance(iso3, str) or not re.fullmatch(r"[A-Za-z]{3}", iso3.strip()):
            raise CrossWaveFieldHistoryError(f"INVALID_ISO3_FILTER:{iso3!r}")
        iso3_norm = iso3.strip().upper()
    else:
        iso3_norm = None

    if panel_id == 36 and iso3_norm is not None and iso3_norm in WB_PANEL36_AGGREGATE_ISO3_CODES and not allow_aggregate_blank_iso3:
        raise CrossWaveFieldHistoryError(f"PANEL36_MACRO_AGGREGATE_ISO3_FORBIDDEN:{iso3_norm}")

    with opener(fpath, "rt", encoding="utf-8", errors="replace") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            if panel_id == 36:
                r_iso = (row.get("iso3") or "").strip()
                if not r_iso:
                    if not allow_aggregate_blank_iso3:
                        blocked_blank_iso3 += 1
                        continue
                elif iso3_norm is not None and r_iso.upper() != iso3_norm:
                    continue
                if year is not None and str(row.get("year") or "").strip() != str(year):
                    continue
                if indicator_id is not None and (row.get("indicator_id") or "").strip() != indicator_id:
                    continue
            elif guard == "NON_ADDITIVE_CASE_EPISODES":
                if year is not None:
                    try:
                        by = int(row.get("begin_year") or 0)
                        ey = int(row.get("end_year") or 9999)
                    except ValueError:
                        continue
                    if not (by <= year <= ey):
                        continue
                if iso3_norm is not None:
                    if not _gsdb_row_matches_iso3(row, iso3_norm):
                        continue
            elif guard == "KNOMAD_UNIT_MULT_METADATA":
                um_raw = str(row.get("UNIT_MULT") if row.get("UNIT_MULT") is not None else "").strip()
                if not um_raw or not re.fullmatch(r"-?\d+", um_raw):
                    raise CrossWaveFieldHistoryError(f"KNOMAD_MISSING_OR_INVALID_UNIT_MULT:{panel_id}:{um_raw!r}")
                if iso3_norm is not None and (row.get("REF_AREA") or "").strip().upper() != iso3_norm:
                    continue
                if year is not None and str(row.get("TIME_PERIOD") or "").strip() != str(year):
                    continue
                if indicator_id is not None and (row.get("INDICATOR") or "").strip() != indicator_id:
                    continue
            else:
                r_iso = (row.get("iso3") or row.get("REF_AREA") or row.get("country_text_id") or "").strip()
                if iso3_norm is not None and r_iso.upper() != iso3_norm:
                    continue
                r_yr = str(row.get("year") or row.get("TIME_PERIOD") or "").strip()
                if year is not None and r_yr != str(year):
                    continue

            matched_count += 1
            if len(matched) < max_returned_rows:
                out_row = dict(row)
                if guard == "KNOMAD_UNIT_MULT_METADATA":
                    out_row["_scale_qualification"] = scale_status
                elif panel_id == 36:
                    r_iso_up = (row.get("iso3") or "").strip().upper()
                    out_row["_is_macro_aggregate_area"] = (not r_iso_up or r_iso_up in WB_PANEL36_AGGREGATE_ISO3_CODES)
                matched.append(out_row)

    return {
        "schema": "PYAT_GUARDED_STRUCTURAL_PANEL_SLICE@1",
        "panel_id": panel_id,
        "tranche": meta["tranche"],
        "domain": meta["domain"],
        "relative_path": meta["rel_path"],
        "scale_status": scale_status,
        "matched_row_count": matched_count,
        "blocked_blank_iso3_rows": blocked_blank_iso3,
        "rows": tuple(matched),
        "limits": (
            "RETROSPECTIVE_STRUCTURAL_CONTEXT_ONLY",
            "NO_INDIVIDUAL_RESPONDENT_LINKAGE",
            "NO_SCALAR_HEGEMONY_AGGREGATION",
        ),
    }


def evaluate_e117_seven_dimensions(
    dimension_evidence: Mapping[str, Mapping[str, Any] | None],
    *,
    requested_scalar_score: bool = False,
    requested_authority_claims: Sequence[str] = (),
) -> dict[str, Any]:
    """Return all 7 E117 dimensions separately (preserving unresolved slots) while permanently banning scalar scores."""
    if requested_scalar_score:
        raise ScalarHegemonyBanError("PERMANENT_BAN_SCALAR_HEGEMONY_SCORE_AND_U_EMP")
    bad_claims = sorted(set(str(c).upper() for c in requested_authority_claims) & BARRED_AUTHORITY_CLAIMS)
    if bad_claims:
        raise ScalarHegemonyBanError(f"BARRED_AUTHORITY_CLAIM_WITHOUT_COMPETENT_ISSUER:{','.join(bad_claims)}")
    unknown_keys = sorted(set(dimension_evidence.keys()) - set(E117_SEVEN_DIMENSIONS))
    if unknown_keys:
        raise CrossWaveFieldHistoryError(f"UNKNOWN_E117_DIMENSIONS:{unknown_keys!r}")

    dimensions_out: dict[str, dict[str, Any]] = {}
    for dim in E117_SEVEN_DIMENSIONS:
        ev = dimension_evidence.get(dim)
        if ev is None:
            dimensions_out[dim] = {
                "status": "UNRESOLVED",
                "evidence": None,
                "note": "Unresolved dimension preserved separately without erasing sibling dimensions.",
            }
        else:
            if not isinstance(ev, Mapping):
                raise ScalarHegemonyBanError(f"SCALAR_SCORE_FIELD_FORBIDDEN_IN_E117_DIMENSION:{dim}")
            _assert_no_banned_scalar_hegemony_fields(ev, dim)
            dimensions_out[dim] = {
                "status": str(ev.get("status") or "OBSERVED_OR_BOUNDED"),
                "evidence": dict(ev),
            }
    return {
        "schema": "PYAT_E117_SEVEN_DIMENSIONS_REPORT@1",
        "scalar_hegemony_score": None,
        "dimensions": dimensions_out,
        "resolved_count": sum(1 for v in dimensions_out.values() if v["status"] != "UNRESOLVED"),
        "unresolved_count": sum(1 for v in dimensions_out.values() if v["status"] == "UNRESOLVED"),
    }


# ============================================================================
# Order 9 (R18) T37 & T40 — Admitted External Coordinates & 7 Power Dimensions
# ============================================================================

from types import MappingProxyType as _MappingProxyType
from rawlsing_next.pre553_empirical_objects import canonical_json as _cw_canonical_json, semantic_hash as _cw_semantic_hash

T40_SEVEN_POWER_DIMENSIONS: tuple[str, ...] = (
    "prevalence",
    "cross_position_reach",
    "high_position_alignment",
    "independent_power_alignment",
    "centrality",
    "persistence",
    "organized_countercomplexes",
)

T40_TO_E117_DIMENSION_MAP: Mapping[str, str] = _MappingProxyType({
    "prevalence": "prevalence",
    "cross_position_reach": "reach",
    "high_position_alignment": "high_position_alignment",
    "independent_power_alignment": "political_institutional_alignment",
    "centrality": "geography_and_centrality",
    "persistence": "persistence_and_expansion",
    "organized_countercomplexes": "countercomplexes",
})

T40_RELATIONAL_MODALITIES: tuple[str, ...] = (
    "conversion",
    "dependency",
    "care",
    "gatekeepers",
)


def read_admitted_external_material_coordinates(
    *,
    records: Sequence[Any],
    expected_country_iso3: str,
    as_of_time: str,
) -> dict[str, Any]:
    """Read qualified external material coordinates while keeping RAS held and proving sensitivity (T37)."""
    from native_priority_readers import (
        ExternalMaterialCoordinateError,
        QualifiedExternalCoordinateRecord,
        inventory_ilo_rds_93_bodies,
    )

    if type(expected_country_iso3) is not str or not expected_country_iso3.strip():
        raise CrossWaveFieldHistoryError("expected_country_iso3 must be non-empty str")
    if type(as_of_time) is not str or not as_of_time.strip():
        raise CrossWaveFieldHistoryError("as_of_time must be non-empty str")
    if isinstance(records, (str, bytes)) or not isinstance(records, Sequence) or not records:
        raise CrossWaveFieldHistoryError("records must be a non-empty Sequence of QualifiedExternalCoordinateRecord")

    iso_exp = expected_country_iso3.strip().upper()
    admitted: list[dict[str, Any]] = []
    held_ras: list[dict[str, Any]] = []
    seen_keys: set[tuple[str, str]] = set()

    for rec in records:
        if type(rec) is not QualifiedExternalCoordinateRecord:
            raise ExternalMaterialCoordinateError("records must contain exact QualifiedExternalCoordinateRecord instances")
        meta = dict(rec.metadata)
        _assert_no_banned_scalar_hegemony_fields(meta, "read_admitted_external_material_coordinates")
        key = (rec.source_family, rec.indicator_code)
        if key in seen_keys:
            raise ExternalMaterialCoordinateError(f"Duplicate coordinate key {key}")
        seen_keys.add(key)
        if meta.get("country_iso3") != iso_exp:
            raise ExternalMaterialCoordinateError(
                f"Reader geographic guard mismatch: {meta.get('country_iso3')} != {iso_exp}"
            )
        if rec.admission_state == "HELD_RIGHTS_UNPROVEN":
            held_ras.append({
                "source_family": rec.source_family,
                "indicator_code": rec.indicator_code,
                "rights_status": meta["rights_status"],
                "content_hash": rec.content_hash,
            })
            continue
        if rec.admission_state != "ADMITTED_EXTERNAL_COORDINATE":
            raise ExternalMaterialCoordinateError(f"Unexpected coordinate admission_state: {rec.admission_state}")
        if meta["publication_time"] > as_of_time:
            raise ExternalMaterialCoordinateError("Coordinate publication_time exceeds reader as_of_time")
        if meta["expiry_time"] is not None and as_of_time >= meta["expiry_time"]:
            raise ExternalMaterialCoordinateError("Coordinate expired before reader as_of_time")
        admitted.append({
            "source_family": rec.source_family,
            "indicator_code": rec.indicator_code,
            "unit": meta["unit"],
            "valid_time": meta["valid_time"],
            "publication_time": meta["publication_time"],
            "population_scope": meta["population_scope"],
            "institution_scope": meta["institution_scope"],
            "place_scope": meta["place_scope"],
            "value": meta["value"],
            "content_hash": rec.content_hash,
        })

    if not admitted:
        raise ExternalMaterialCoordinateError("At least one admitted external coordinate is required")

    admitted_sorted = sorted(admitted, key=lambda x: (x["source_family"], x["indicator_code"]))
    held_sorted = sorted(held_ras, key=lambda x: (x["source_family"], x["indicator_code"]))
    ilo_inv = inventory_ilo_rds_93_bodies()
    vector_digest = _cw_semantic_hash(admitted_sorted)
    return {
        "schema": "PYAT_ADMITTED_EXTERNAL_COORDINATE_SLICE@1.0.0",
        "country_iso3": iso_exp,
        "as_of_time": as_of_time,
        "admitted_coordinates": admitted_sorted,
        "held_unproven_rights_coordinates": held_sorted,
        "ilo_rds_inventory_count": ilo_inv["total_bodies"],
        "ilo_rds_inventory_sha256": ilo_inv["inventory_sha256"],
        "admitted_vector_digest": vector_digest,
        "respondent_level_projection": False,
    }


@dataclass(frozen=True)
class SevenPowerDimensionsProfile:
    payload_json: str
    content_hash: str

    def __post_init__(self) -> None:
        if type(self.payload_json) is not str or not self.payload_json:
            raise CrossWaveFieldHistoryError("payload_json must be non-empty str")
        if type(self.content_hash) is not str or len(self.content_hash) != 64:
            raise CrossWaveFieldHistoryError("content_hash must be 64-hex str")
        import json as _json
        parsed = _json.loads(self.payload_json)
        if _cw_canonical_json(parsed) != self.payload_json or _cw_semantic_hash(parsed) != self.content_hash:
            raise CrossWaveFieldHistoryError("SevenPowerDimensionsProfile payload/hash integrity mismatch")

    def material(self) -> Mapping[str, Any]:
        import json as _json
        return _MappingProxyType(_json.loads(self.payload_json))


def evaluate_t40_seven_power_dimensions(
    *,
    dimension_inputs: Mapping[str, Mapping[str, Any] | None],
    relational_modalities: Mapping[str, Mapping[str, Any]],
    disposition_attachments: Sequence[Mapping[str, Any]] = (),
    requested_scalar_hegemony: bool = False,
    treat_missing_as_zero: bool = False,
    equate_public_recognition_to_private_belief: bool = False,
) -> SevenPowerDimensionsProfile:
    """Keep 7 power dimensions & 4 modalities distinct; attach dispositions only via authorized comparisons (T40)."""
    if type(requested_scalar_hegemony) is not bool or requested_scalar_hegemony:
        raise ScalarHegemonyBanError("T40 rejects single scalar hegemony score")
    if type(treat_missing_as_zero) is not bool or treat_missing_as_zero:
        raise CrossWaveFieldHistoryError("T40 rejects treating missing evidence as zero")
    if type(equate_public_recognition_to_private_belief) is not bool or equate_public_recognition_to_private_belief:
        raise CrossWaveFieldHistoryError("T40 rejects equating public recognition to private belief")

    if not isinstance(dimension_inputs, Mapping):
        raise CrossWaveFieldHistoryError("dimension_inputs must be a Mapping")
    unknown_dims = sorted(set(dimension_inputs.keys()) - set(T40_SEVEN_POWER_DIMENSIONS))
    if unknown_dims:
        raise CrossWaveFieldHistoryError(f"Unknown T40 power dimensions: {unknown_dims}")

    e117_mapped: dict[str, Mapping[str, Any] | None] = {}
    t40_dims_out: dict[str, dict[str, Any]] = {}
    for dim in T40_SEVEN_POWER_DIMENSIONS:
        raw_ev = dimension_inputs.get(dim)
        e117_key = T40_TO_E117_DIMENSION_MAP[dim]
        if raw_ev is None:
            e117_mapped[e117_key] = None
            t40_dims_out[dim] = {
                "state": "EXPLICIT_UNKNOWN",
                "authorized_value": None,
                "public_recognition": None,
                "private_belief": None,
                "contradictory_evidence": [],
                "missing_coerced_to_zero": False,
            }
        else:
            if not isinstance(raw_ev, Mapping):
                raise ScalarHegemonyBanError(f"Dimension {dim} input must be a Mapping or None, never a scalar score")
            _assert_no_banned_scalar_hegemony_fields(raw_ev, dim)
            maz = raw_ev.get("missing_as_zero", False)
            if type(maz) is not bool or maz:
                raise CrossWaveFieldHistoryError(f"Dimension {dim} illegally coerces missing evidence to zero (or non-bool flag)")
            erb = raw_ev.get("equate_recognition_and_belief", False)
            if type(erb) is not bool or erb:
                raise CrossWaveFieldHistoryError(f"Dimension {dim} illegally equates public recognition to private belief (or non-bool flag)")
            raw_val = raw_ev.get("value")
            if raw_val is None or type(raw_val) is bool or isinstance(raw_val, float):
                raise CrossWaveFieldHistoryError(f"Dimension {dim} value cannot be None, bool, or float")
            auth_ref = raw_ev.get("authority_trace_ref")
            if type(auth_ref) is not str or not auth_ref.strip():
                raise CrossWaveFieldHistoryError(f"Dimension {dim} requires non-empty authority_trace_ref")
            contradictions = list(raw_ev.get("contradictory_evidence") or ())
            for c_item in contradictions:
                if type(c_item) is not str or not c_item.strip():
                    raise CrossWaveFieldHistoryError(f"Dimension {dim} contradictory_evidence entries must be non-empty str")
            pub_rec = raw_ev.get("public_recognition")
            priv_bel = raw_ev.get("private_belief")
            if pub_rec is not None and priv_bel == "INFERRED_FROM_PUBLIC_RECOGNITION":
                raise CrossWaveFieldHistoryError(f"Dimension {dim} cannot infer private_belief from public_recognition")
            e117_mapped[e117_key] = raw_ev
            t40_dims_out[dim] = {
                "state": "AUTHORIZED_CONTESTED" if contradictions else "AUTHORIZED_VALUE",
                "authorized_value": raw_ev.get("value"),
                "authority_trace_ref": auth_ref.strip(),
                "public_recognition": pub_rec,
                "private_belief": priv_bel,
                "contradictory_evidence": contradictions,
                "missing_coerced_to_zero": False,
            }

    e117_report = evaluate_e117_seven_dimensions(e117_mapped, requested_scalar_score=False)

    if not isinstance(relational_modalities, Mapping) or set(relational_modalities.keys()) != set(T40_RELATIONAL_MODALITIES):
        raise CrossWaveFieldHistoryError(
            f"relational_modalities must explicitly specify all 4 modalities {T40_RELATIONAL_MODALITIES}"
        )
    modalities_out: dict[str, dict[str, Any]] = {}
    for mod_k in T40_RELATIONAL_MODALITIES:
        m_val = relational_modalities[mod_k]
        if not isinstance(m_val, Mapping):
            raise CrossWaveFieldHistoryError(f"Modality {mod_k} must be a Mapping")
        _assert_no_banned_scalar_hegemony_fields(m_val, f"modality.{mod_k}")
        m_status = m_val.get("status")
        if type(m_status) is not str or m_status not in {"OBSERVED", "BOUNDED", "EXPLICIT_UNKNOWN"}:
            raise CrossWaveFieldHistoryError(f"Modality {mod_k} status must be OBSERVED, BOUNDED, or EXPLICIT_UNKNOWN")
        modalities_out[mod_k] = {
            "status": m_status,
            "mechanism_note": str(m_val.get("mechanism_note") or ""),
            "trace_ref": m_val.get("trace_ref"),
        }

    if isinstance(disposition_attachments, (str, bytes)) or not isinstance(disposition_attachments, Sequence):
        raise CrossWaveFieldHistoryError("disposition_attachments must be a Sequence")
    attached_dispositions: list[dict[str, Any]] = []
    for att in disposition_attachments:
        if not isinstance(att, Mapping):
            raise CrossWaveFieldHistoryError("disposition attachment must be a Mapping")
        if att.get("comparison_authorized") is not True:
            raise CrossWaveFieldHistoryError("Dispositions may be attached ONLY through authorized comparisons")
        comp_ref = att.get("authorized_comparison_ref")
        disp_ref = att.get("disposition_cloud_ref")
        target_dim = att.get("dimension")
        if (
            type(comp_ref) is not str or not comp_ref.strip()
            or type(disp_ref) is not str or not disp_ref.strip()
            or target_dim not in T40_SEVEN_POWER_DIMENSIONS
        ):
            raise CrossWaveFieldHistoryError("Authorized disposition attachment requires dimension, authorized_comparison_ref, and disposition_cloud_ref")
        attached_dispositions.append({
            "dimension": target_dim,
            "authorized_comparison_ref": comp_ref.strip(),
            "disposition_cloud_ref": disp_ref.strip(),
        })

    doc = {
        "schema": "PYAT_T40_SEVEN_POWER_DIMENSIONS_PROFILE@1.0.0",
        "scalar_hegemony_score": None,
        "e117_resolved_count": e117_report["resolved_count"],
        "e117_unresolved_count": e117_report["unresolved_count"],
        "dimensions": t40_dims_out,
        "relational_modalities": modalities_out,
        "authorized_disposition_attachments": attached_dispositions,
        "public_recognition_equated_to_private_belief": False,
    }
    return SevenPowerDimensionsProfile(_cw_canonical_json(doc), _cw_semantic_hash(doc))


def audit_crosswave_f7_trio(
    *,
    comparable_change: Any,
    stable_comparison: Any,
    noncomparable_pair: Any,
) -> dict[str, Any]:
    """Verify a complete F7 N8E cross-wave trio (1 comparable change, 1 stable, 1 noncomparable) (T46)."""
    from PYAT_F7_HISTORICAL_CHANGE import F7DecomposedWaveChangeReceipt

    for lbl, obj in (
        ("comparable_change", comparable_change),
        ("stable_comparison", stable_comparison),
        ("noncomparable_pair", noncomparable_pair),
    ):
        if type(obj) is not F7DecomposedWaveChangeReceipt:
            raise CrossWaveFieldHistoryError(f"{lbl} must be an exact F7DecomposedWaveChangeReceipt")

    m_chg = comparable_change.material()
    m_stb = stable_comparison.material()
    m_non = noncomparable_pair.material()
    if m_chg["outcome"] != "MEASURED_CHANGE":
        raise CrossWaveFieldHistoryError(f"Expected MEASURED_CHANGE, got {m_chg['outcome']}")
    if m_stb["outcome"] != "SUPPORTED_NO_CHANGE":
        raise CrossWaveFieldHistoryError(f"Expected SUPPORTED_NO_CHANGE, got {m_stb['outcome']}")
    if m_non["outcome"] != "NONCOMPARABLE" or not m_non["noncomparability_reasons"]:
        raise CrossWaveFieldHistoryError("Expected reasoned NONCOMPARABLE outcome")

    summary = {
        "schema": "PYAT_CROSSWAVE_F7_TRIO_AUDIT@1.0.0",
        "comparable_change_hash": comparable_change.content_hash,
        "stable_comparison_hash": stable_comparison.content_hash,
        "noncomparable_pair_hash": noncomparable_pair.content_hash,
        "all_tracks_kept_distinct": bool(m_chg["tracks_kept_distinct"] and m_stb["tracks_kept_distinct"]),
        "noncomparability_reasons": list(m_non["noncomparability_reasons"]),
    }
    return {**summary, "trio_audit_digest": _cw_semantic_hash(summary)}
