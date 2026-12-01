# SOURCE_VERDICT — Latinobarómetro 2024 (Browser R1)

**Disposition: questionnaire lineage established; exact binary release lineage HOLD; source-backed questionnaire option patch proposed; no original altered.**

Commission: `678dd118966f5e0cd4838d9347e3d4c6cb0efe28`, `WORKER_COMMISSIONS/LATINOBAROMETRO_2024_BROWSER_SOURCE_RECONCILIATION/COMMISSION.md`. Inputs: source_dictionary_readstat.json (blob d12cdf0dc5c08f71592ef9438b4fa8f29f830204), codebook_comparison_projection.csv (blob dce97b55db6770cf82192fad88c0ad7b182f539f), prior_evidence/h1_matched_pairs.csv and anti_join_exact.csv. Project hashes as attested: SAV ff5cef18c87969026e7f993d09f10c38a547bf81d5d398784fb59b960b7b0a40; full CSV 59b38a10a7b2cc40190060bf1650b9045fd713f0e18dee6a4204bcccfeef0183. Neither original was opened here; no respondent records accessed. The staged extract is metadata-only. The original question_text was not in the projection. All mappings require local wording confirmation before use as bindings.

## Release and representation

- Official final aggregate release **v2024.1**, export filenames **v20250817**, listed at https://www.latinobarometro.org/latinobarometro-2024. Six formats: numeric CSV, text CSV, Excel, text Excel, SPSS, Stata. Although the landing-page generic description mentions 18, the wave-specific Spanish technical record (https://www.latinobarometro.org/documents/LAT-2024/latinobarometro-2024-fichas-tecnicas.pdf#page=2) and English technical record (https://www.latinobarometro.org/documents/LAT-2024/latinobarometro-2024-technical-records.pdf#page=1) establish 17 surveyed countries and 19,214 interviews, fieldwork August 23–October 9, 2024. The staged IDENPA country label set agrees with that 17-country scope; this corroborates wave lineage, not binary identity. No binary or respondent records downloaded.
- Official English instrument https://www.latinobarometro.org/documents/LAT-2024/latinobarometro-2024-questionnaire-eng.pdf (7 pages), Spanish https://www.latinobarometro.org/documents/LAT-2024/latinobarometro-2024-cuestionario-esp.pdf (7 pages). Inspected all seven page images of each. English Q1ST etc. versus Spanish P1ST etc.; both also contain mixed prefixes P55ST and P6NIOJ. CSV exact option wording, including truncated line endings, questionnaire special codes and mixed prefixes, is strong positive evidence of English questionnaire-derived curation (its note names a normalized raw codebook). It is not evidence of an older official data export. No independent alternate exact dictionary establishing a second CSV data representation found. The SAV metadata is a 2024 processed Spanish-variable representation, with English and Spanish value labels, expanded response batteries and negative special states; compatible with this wave's published instrument. Final export version plausible, not authenticated. Public listing does not provide a downloadable standalone aggregate 2024 codebook; do not infer exact codeframe equivalence across six exports. The official usage policy https://latinobarometro.org/agregados prohibits redistribution of datasets; no dataset redistribution here.

## Quantified accounting

```json
{
  "input_csv_rows": 195,
  "input_native_variables": 332,
  "exact_pairs": 38,
  "exact_csv_only": 157,
  "exact_native_only": 294,
  "prior_H1_pairs": 164,
  "mapped_csv_rows": 195,
  "mapped_native_variables": 295,
  "native_only": 37,
  "dispositions": {
    "VERIFIED_ITEM_COUNTERPART_DIFFERENT_CODE_FRAME": 132,
    "DIFFERENT_REPRESENTATION_POSTCODING_HOLD": 6,
    "CONFIRMED_CSV_OPTION_DEFECT": 33,
    "DIFFERENT_REPRESENTATION": 18,
    "VERIFIED_ITEM_COUNTERPART_LABEL_VARIATION": 6
  },
  "representation": {
    "SINGLE_ITEM": 149,
    "OPEN_POSTCODED": 3,
    "SCALE": 23,
    "MENTION_SLOTS": 2,
    "INDICATOR_BATTERY": 11,
    "OPEN_AGE": 3,
    "OPEN_EDUCATION": 3,
    "DATE_COMPONENTS": 1
  },
  "native_dispositions": {
    "NATIVE_ADMIN_SAMPLE_FIELD": 26,
    "NATIVE_ONLY_RESPONDENT_DEMOGRAPHIC": 2,
    "REPRESENTED_ITEM": 181,
    "MATERIAL_QUESTIONNAIRE_ITEM_OMITTED": 2,
    "REPRESENTED_MENTION_SLOT": 8,
    "REPRESENTED_INDICATOR_COMPONENT": 102,
    "REPRESENTED_DATE_FIELD": 4,
    "DERIVED_RECODE_NATIVE_LABEL": 4,
    "NATIVE_ONLY_PARTY_CLASSIFICATION_HOLD": 2,
    "NATIVE_WEIGHT": 1
  },
  "patch_operations": 69,
  "patch_rows": 33,
  "prior_exact_anti_join_data_rows": 451,
  "patch_dry_run": {
    "scope": "metadata-only comparison projection; in-memory option maps; no file mutation",
    "operations_applied": 69,
    "failures": [],
    "shared_label_sets_requiring_local_check": [
      {
        "label_set": "",
        "rows": [
          "S11",
          "S12",
          "S17",
          "S20A",
          "S21B"
        ],
        "patched": [
          "S20A"
        ]
      }
    ]
  }
}
```

195 rows each have a single disposition, explicit item and candidate native counterpart(s); 332 variables each have one coverage disposition. 38 literal-name pairs, none with full identical label maps according to independent prior review; 164 H1 hypotheses reused as candidate inventory, not authority. All H1 candidates recontextualized against the public English/Spanish instrument; Q28 suffix offsets explicitly overturned. No joins by labelsN. Original code frames and native code sets are recorded per row, including negative state labels. The counts are documentary/mapping coverage, not independently authenticated respondent-level equivalence. Native-only administrative fields are classified by actual staged labels, not inferred from name/ordinal alone. EDAD and SEXO are substantive demographic fields rather than pure administration. Four explicitly labeled recodes, two party classification fields with unresolved derivation, WT weight; no guessed recode formulas.

## Specific results

1. Q14: official p1 A/B armed forces/police; C-N distinct institutions. CSV uses flattened header stem Q14STGBSC; native per-item stems vary. F judiciary is an actual omitted item, not a suffix artifact. Q52N/P52N drug trafficking seriousness is another actual omitted item (p4). Neither row is automatically added because curation intent and original wording are not available; finite local check before addition.
2. Q28 p2: A prosperity maps P28ST; B democracy->P28ST.A; C corruption->.B; D equality->.C; E religion->.D. H1 misassigns four and misses E. Direct joins on flattened names would silently misbind. Q56N12/P56ST.12 both identify Pedro Sánchez (p5); N in both questionnaires, ST in native. P6NIOJ is printed in English and Spanish, native P6NOIJ; no spelling-only renames. S1.A/S1A punctuation is an alias. S18 A/B and S13-P/Q prefixes explicitly reconciled. Q14 C in heading not in per-item printed IDs; stable local aliases kept; exact printed item IDs supplied separately.
3. Questionnaire positive special codes 8/0 or 98/99 commonly correspond to native -1/-2; combined 0 commonly -5, and printed 9 sometimes -3. These are label-supported correspondences, not proven historical recoding operations. Never apply universal mapping by number: 0 is a valid rating and a nonmention in different fields, 8 can be substantive on scales and checklists. Native -3 means inapplicable, not DK. Q56 printed 96 unfamiliarity, 98 DK, 99 nonresponse; native 96/-1/-2. S00N printed 0 citizen; native label at 10 mistranslates pueblo as Village; CSV People is legitimate and retained. S10/S21A printed 96/97/98/99/0 vs differing -3/-6 native labels; exact mappings unresolved. S0N and some S20 states differ in breadth: do not force equality. Empty native user-missing maps describe extraction only, not semantics.
4. Multi-select indicators: Q2/4/5/6/9NCV, Q48ST, Q2/3NOIJ, S13-Q1STINT, Q4NINT, S14M. Each row retains the questionnaire choice list, maps to actual corresponding indicator fields, and identifies special-option indicators separately. Native 0/1 is not the questionnaire's option number. Q23STM and Q4NOIJ are mention slots, not binary indicators; preserve number of slots and per-slot nonresponse semantics. Q37ST.A/B are first/second ordered choices; distinct DK and nonresponse. S17 date plus split components is documented grain difference, not proof of derivation. Questionnaire S11/S12/S21B open level/year fields intentionally lack a printed closed code frame, whereas native categorization does exist. P5, P39 and S1 open responses have source-specific post-coded categories; not manual omissions of printed options. Native education, party coding and age formats need exact dictionary. Preserve supplemental states, including 97 none, 96 other/void and country-specific labels; do not replace CSV with native positive codes.
5. Routing: S1A only religion identified; Q2NINT only previous purchasers 1/2/3; Q40 coding-only; S18 A=1–3 routes S19, 4–5 routes S18.B, 6–7 routes S20. Household-head block S21/22/23 only S9=2, S22A=1–3 routes S23, 4–5 S22B. Q39 registration code only applicable for voluntary-registration countries. These are printed routes, not execution evidence. S21B English wording confusing, Spanish p6 and block context identify head; preserve wording and verify locally. Native indicators and routing must be checked without opening respondent records here.
6. **Confirmed questionnaire defects:** inverted 1/10 anchors Q7/8/9NOIJ, S00N citizen moved from 1 to 0, missing option Q6NCV 5, Q8NCVD 0, Q37A/B 8 and wrong 0 label, Q48ST omitted 8/9/10/0, all 14 Q56 rows missing 96 and conflated 98, S2 missing 8, S3 missing 4/8, S20A absent printed closed frame, S22B/S23 missing 0, truncated substantive alternatives Q10/Q11/Q26/Q2NCV/Q6NCV/Q48ST/S13. The proposed patch is an option-level edit ledger only, not a native binding rewrite. English Q37 code4 is broader than Spanish/native; no rewrite. English P6NIOJ spelling preserved. Endpoints-only scales are not treated as missing interior labels (the continuous integer domain is documented); Q56ST14 missing explicit native zero label is a hold rather than a source edit. No auto normalization of cosmetic differences.

## Evidence grades and closure

A = official printed item and staged metadata agree in content at declared grain; source-backed CSV option contradiction can be corrected at questionnaire grade. B = processed native/official representation association, exact released export not authenticated. Neither grade is respondent-equivalence or a source authorization. All 195 row bindings carry finite closure: local comparison of preserved curated question_text with exact item/page; authenticate official SPSS v20250817 archive member SHA256 and metadata-only extraction against current SAV; if hash differs compare complete names/types/bindings/label maps, encoding, release provenance, country coverage, and publisher change notes. Obtain exact codebook or publisher clarification for unresolved postcodes, derived variables, special-state recodes, age/date and selection-slot semantics. Verify true intentional omission versus curation defect for P14ST.F/P52N locally. If official archive cannot be authenticated, retain exact binary-lineage hold. No archive or ODCRISJ integration performed.

Patch application is intentionally separate. Check original CSV hash, exact old code/label, shared value_label_set siblings, response_options_substantive/special/all and count synchronization. Preserve legitimate supplementary options and all original question_text. Proposed label wording is concise paraphrase of official semantics; no changes to question text or row IDs. No raw data accessed. Independent semantic review has not occurred. The generated ledger validates counts and target coverage but does not certify semantic parity of every translation or exact alternate export.

## Additional documentary and mechanical checks

Indexed official published results, v20250817, corroborate the native P28ST/P28ST.A prosperity/democracy labels (https://www.latinobarometro.org/documents/LAT-2024/latinobarometro-2024-resultados-esp.pdf#page=57 and https://www.latinobarometro.org/documents/LAT-2024/latinobarometro-2024-resultados-por-pais.pdf#page=58). These are corroborating indexed excerpts, not a complete exact-export dictionary audit. The Spanish and English technical-record page images were inspected. Crosswalk includes same-numeric-code label differences as comparison evidence, not equality of semantic meaning. Patch dry run checks old labels, additions, endpoint moves and partition consistency against the staged projection only. Shared label-set sibling obligations are recorded in ACCOUNTING.json; no original was mutated. S20A printed 0 means no answer; native -5 is broader. All 195 mappings remain provisional for actual local binding until preserved original question_text is compared. A complete independent semantic review is outstanding.
